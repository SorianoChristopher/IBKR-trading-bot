from __future__ import annotations

from collections import deque
import csv
from datetime import datetime, timedelta, timezone
import os
from pathlib import Path
from typing import Iterable

import finnhub


FINNHUB_API_KEY_ENV_VAR = "FINNHUB_API_KEY"
FINNHUB_NEWS_CATEGORY_ENV_VAR = "FINNHUB_NEWS_CATEGORY"
FINNHUB_DEFAULT_NEWS_CATEGORY = "general"
NEWS_CSV_RELATIVE_PATH = "data/news.csv"
NEWS_CSV_HEADERS = ("fetched_at", "title")


class NewsHandler:
	def __init__(
		self,
		fetch_interval_seconds: float,
		max_items: int,
		stale_window_seconds: float | None = None,
		fetch_batch_size: int = 3,
		initial_fetch_count: int = 2,
		initial_headlines_target: int = 6,
		csv_path: str | Path | None = None,
	) -> None:
		self._fetch_interval_seconds = max(0.1, float(fetch_interval_seconds))
		self._fetch_batch_size = max(1, int(fetch_batch_size))
		self._initial_fetch_count = max(1, int(initial_fetch_count))
		self._initial_headlines_target = max(1, int(initial_headlines_target))
		self._news_category = os.getenv(
			FINNHUB_NEWS_CATEGORY_ENV_VAR,
			FINNHUB_DEFAULT_NEWS_CATEGORY,
		).strip() or FINNHUB_DEFAULT_NEWS_CATEGORY
		self._stale_window_seconds = max(
			0.1,
			float(
				stale_window_seconds
				if stale_window_seconds is not None
				else fetch_interval_seconds
			),
		)
		self._csv_path = self._resolve_csv_path(csv_path)
		self._window: deque[tuple[datetime, str]] = deque(maxlen=max_items)
		self._last_fetch_at: datetime | None = None
		self._finnhub_client: finnhub.Client | None = None

		self._ensure_storage()
		self._load_from_csv()
		pruned_count = self._prune_stale_entries(reference_time=self._now_utc())
		if pruned_count:
			self._persist_window()

	@property
	def count(self) -> int:
		return len(self._window)

	@staticmethod
	def _now_utc() -> datetime:
		return datetime.now(timezone.utc)

	@staticmethod
	def _repository_root() -> Path:
		# helpers -> api -> app -> src -> repository root
		return Path(__file__).resolve().parents[4]

	def _resolve_csv_path(self, csv_path: str | Path | None) -> Path:
		if csv_path is None:
			return self._repository_root() / NEWS_CSV_RELATIVE_PATH

		candidate = Path(csv_path)
		if candidate.is_absolute():
			return candidate

		return self._repository_root() / candidate

	def _ensure_storage(self) -> None:
		self._csv_path.parent.mkdir(parents=True, exist_ok=True)

		if self._csv_path.exists():
			return

		with self._csv_path.open("w", encoding="utf-8", newline="") as csv_file:
			writer = csv.DictWriter(csv_file, fieldnames=NEWS_CSV_HEADERS)
			writer.writeheader()

	@staticmethod
	def _parse_fetched_at(raw_timestamp: str) -> datetime | None:
		if not raw_timestamp:
			return None

		normalized_timestamp = raw_timestamp.strip()
		if normalized_timestamp.endswith("Z"):
			normalized_timestamp = normalized_timestamp[:-1] + "+00:00"

		try:
			parsed = datetime.fromisoformat(normalized_timestamp)
		except ValueError:
			return None

		if parsed.tzinfo is None:
			parsed = parsed.replace(tzinfo=timezone.utc)

		return parsed.astimezone(timezone.utc)

	def _load_from_csv(self) -> None:
		entries: list[tuple[datetime, str]] = []

		try:
			with self._csv_path.open("r", encoding="utf-8", newline="") as csv_file:
				reader = csv.DictReader(csv_file)
				if not reader.fieldnames:
					return

				if not set(NEWS_CSV_HEADERS).issubset(set(reader.fieldnames)):
					self._log_status(
						"CSV schema mismatch, expected headers fetched_at,title"
					)
					return

				for row in reader:
					title = str(row.get("title", "")).strip()
					fetched_at_raw = str(row.get("fetched_at", "")).strip()

					if not title:
						continue

					fetched_at = self._parse_fetched_at(fetched_at_raw)
					if fetched_at is None:
						continue

					entries.append((fetched_at, title))
		except FileNotFoundError:
			return
		except Exception as exc:
			self._log_status(f"Failed to load CSV: {exc}")
			return

		entries.sort(key=lambda item: item[0])

		for fetched_at, title in entries:
			self._upsert_title(title=title, fetched_at=fetched_at)

		if self._window:
			self._last_fetch_at = max(fetched_at for fetched_at, _ in self._window)

	def _persist_window(self) -> None:
		rows = sorted(self._window, key=lambda item: item[0])

		with self._csv_path.open("w", encoding="utf-8", newline="") as csv_file:
			writer = csv.DictWriter(csv_file, fieldnames=NEWS_CSV_HEADERS)
			writer.writeheader()
			for fetched_at, title in rows:
				writer.writerow(
					{
						"fetched_at": fetched_at.isoformat(),
						"title": title,
					}
				)

	def _upsert_title(self, title: str, fetched_at: datetime) -> None:
		for index, (_, existing_title) in enumerate(self._window):
			if existing_title == title:
				del self._window[index]
				break

		self._window.append((fetched_at, title))

	def _prune_stale_entries(self, reference_time: datetime) -> int:
		if not self._window:
			return 0

		cutoff = reference_time - timedelta(seconds=self._stale_window_seconds)
		removed_count = 0

		while self._window and self._window[0][0] < cutoff:
			self._window.popleft()
			removed_count += 1

		if not self._window:
			self._last_fetch_at = None
		elif removed_count:
			self._last_fetch_at = max(fetched_at for fetched_at, _ in self._window)

		return removed_count

	def _log_status(self, message: str) -> None:
		timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
		print(f"[NewsHandler] {timestamp} | {message}")

	def _get_finnhub_client(self) -> finnhub.Client | None:
		if self._finnhub_client is not None:
			return self._finnhub_client

		api_key = os.getenv(FINNHUB_API_KEY_ENV_VAR, "").strip()
		if not api_key:
			self._log_status(
				f"Fetch skipped: env var {FINNHUB_API_KEY_ENV_VAR} is missing"
			)
			return None

		self._finnhub_client = finnhub.Client(api_key=api_key)
		return self._finnhub_client

	def _fetch_remote_news(self, *, offset: int = 0, limit: int | None = None) -> list[str]:
		client = self._get_finnhub_client()
		if client is None:
			return []

		effective_limit = max(1, int(limit or self._fetch_batch_size))
		effective_offset = max(0, int(offset))

		try:
			response = client.general_news(self._news_category, min_id=0)
		except Exception as exc:
			self._log_status(f"Fetch failed on finnhub/general_news: {exc}")
			return []

		if not isinstance(response, list):
			self._log_status(
				"Fetch failed on finnhub/general_news: unexpected payload shape"
			)
			return []

		start_index = effective_offset
		end_index = start_index + effective_limit
		batch = response[start_index:end_index]

		titles: list[str] = []
		for item in batch:
			if not isinstance(item, dict):
				continue

			headline_value = item.get("headline") or item.get("title")
			if not isinstance(headline_value, str):
				continue

			cleaned_title = headline_value.strip()
			if cleaned_title:
				titles.append(cleaned_title)

		self._log_status(
			f"Fetch completed on finnhub/general_news ({self._news_category}): {len(titles)} headline(s) received (offset={effective_offset}, limit={effective_limit})"
		)
		return titles

	def _get_initial_news(self) -> list[str]:
		collected_titles: list[str] = []
		seen_titles: set[str] = set()

		for fetch_index in range(self._initial_fetch_count):
			batch_titles = self._fetch_remote_news(
				offset=fetch_index * self._fetch_batch_size,
				limit=self._fetch_batch_size,
			)
			for title in batch_titles:
				if title in seen_titles:
					continue
				seen_titles.add(title)
				collected_titles.append(title)

			if len(collected_titles) >= self._initial_headlines_target:
				break

		self._log_status(
			f"Initial warm-up: {len(collected_titles)} unique headline(s) after {self._initial_fetch_count} fetch(es)"
		)

		return collected_titles[: self._initial_headlines_target]

	def refresh_if_needed(self, force: bool = False) -> bool:
		now = self._now_utc()
		pruned_count = self._prune_stale_entries(reference_time=now)
		if pruned_count:
			self._persist_window()
			self._log_status(f"Removed {pruned_count} stale headline(s)")

		should_fetch = (
			force
			or self._last_fetch_at is None
			or (now - self._last_fetch_at).total_seconds() >= self._fetch_interval_seconds
		)

		if not should_fetch:
			remaining_seconds = 0.0
			if self._last_fetch_at is not None:
				elapsed_seconds = (now - self._last_fetch_at).total_seconds()
				remaining_seconds = max(0.0, self._fetch_interval_seconds - elapsed_seconds)

			self._log_status(
				f"Fetch skipped: rate-limited, next fetch in ~{remaining_seconds:.0f}s"
			)
			return False

		is_initial_bootstrap = self._last_fetch_at is None and self.count < self._initial_headlines_target
		if is_initial_bootstrap:
			latest_titles = self._get_initial_news()
		else:
			latest_titles = self._fetch_remote_news(limit=self._fetch_batch_size)

		self._last_fetch_at = now
		if latest_titles:
			self.add_titles(latest_titles, fetched_at=now)
		self._log_status(
			f"Window size: {len(self._window)} / {self._window.maxlen}"
		)
		return True

	def add_titles(self, titles: Iterable[str], fetched_at: datetime | None = None) -> None:
		effective_fetched_at = fetched_at or self._now_utc()
		added_count = 0

		for title in titles:
			cleaned_title = str(title).strip()
			if not cleaned_title:
				continue

			# Keep unique entries while moving refreshed headlines to the end.
			self._upsert_title(title=cleaned_title, fetched_at=effective_fetched_at)
			added_count += 1

		if added_count:
			self._persist_window()

	def get_visible_titles(self, count: int, start_index: int = 0) -> list[str]:
		ordered = [title for _, title in reversed(self._window)]
		if not ordered or count <= 0:
			return []

		max_visible = min(count, len(ordered))
		start = start_index % len(ordered)

		return [ordered[(start + idx) % len(ordered)] for idx in range(max_visible)]
