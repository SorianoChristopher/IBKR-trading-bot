from collections import deque
from datetime import datetime, timedelta
import random

from flask import Blueprint, Flask, jsonify, g

from src.app.api.helpers.NewsHandler import NewsHandler
from src.bot.account_data import IBKRAccountDataLoader

REFRESH_INTERVAL_SECONDS = 1
NEWS_ROTATION_INTERVAL_SECONDS = 4.48
NEWS_FETCH_INTERVAL_SECONDS = 30
NEWS_STALE_WINDOW_SECONDS = 30 * 60
NEWS_FETCH_BATCH_SIZE = 3
NEWS_INITIAL_FETCH_COUNT = 2
NEWS_INITIAL_HEADLINES_TARGET = 6

MAX_POINTS = 30
NEWS_VISIBLE_ITEMS = 4
NEWS_WINDOW_SIZE = 40

portfolio_history = deque(maxlen=MAX_POINTS)
latest_market_snapshot = None
last_market_snapshot_at = None
last_available_balance = None
news_offset = 0
news_handler = None

positions_state = [
    {"symbol": "AAPL", "qty": 12, "price": 191.42},
    {"symbol": "MSFT", "qty": 8, "price": 427.10},
    {"symbol": "TSLA", "qty": 5, "price": 202.65},
    {"symbol": "NVDA", "qty": 6, "price": 114.84},
    {"symbol": "AMD", "qty": 10, "price": 88.57},
    {"symbol": "INTC", "qty": 15, "price": 33.28},
    {"symbol": "GOOGL", "qty": 3, "price": 128.34},
    {"symbol": "AMZN", "qty": 2, "price": 132.45},
    {"symbol": "META", "qty": 7, "price": 214.76},
    {"symbol": "NFLX", "qty": 4, "price": 316.22},
    {"symbol": "PYPL", "qty": 9, "price": 64.19},
    {"symbol": "ADBE", "qty": 5, "price": 331.88},
]

api_bp = Blueprint("api", __name__, url_prefix="/api")

def _get_data_loader() -> IBKRAccountDataLoader:
    if not hasattr(g, "data_loader"):
        g.data_loader = IBKRAccountDataLoader()
        g.data_loader.connect()
    return g.data_loader

def _close_data_loader(e=None):
    data_loader = getattr(g, "data_loader", None)
    if data_loader is not None:
        data_loader.disconnect()


def _get_news_handler() -> NewsHandler:
    global news_handler

    if news_handler is None:
        news_handler = NewsHandler(
            fetch_interval_seconds=NEWS_FETCH_INTERVAL_SECONDS,
            stale_window_seconds=NEWS_STALE_WINDOW_SECONDS,
            fetch_batch_size=NEWS_FETCH_BATCH_SIZE,
            initial_fetch_count=NEWS_INITIAL_FETCH_COUNT,
            initial_headlines_target=NEWS_INITIAL_HEADLINES_TARGET,
            max_items=NEWS_WINDOW_SIZE,
        )

    return news_handler


def _load_account_balance() -> float | None:
    try:
        loader = _get_data_loader()
        account_data = loader.load_account_data()
        return float(account_data.balance)
    except Exception:
        return None

def _seed_history() -> None:
    base_value = 10000.0
    start_time = datetime.now() - timedelta(
        seconds=REFRESH_INTERVAL_SECONDS * (MAX_POINTS - 1)
    )

    for i in range(MAX_POINTS):
        base_value += random.uniform(-90, 90)
        portfolio_history.append(
            {
                "label": (
                    start_time + timedelta(seconds=REFRESH_INTERVAL_SECONDS * i)
                ).strftime("%H:%M:%S"),
                "value": round(base_value, 2),
            }
        )


def _build_market_snapshot() -> dict:
    global last_available_balance

    for position in positions_state:
        position["price"] = round(
            max(1.0, position["price"] + random.uniform(-1.2, 1.2)), 2
        )

    timestamp = datetime.now().strftime("%H:%M:%S")
    positions = []
    total_value = 0.0

    for position in positions_state:
        market_value = round(position["qty"] * position["price"], 2)
        total_value += market_value
        positions.append(
            {
                "symbol": position["symbol"],
                "qty": position["qty"],
                "price": position["price"],
                "market_value": market_value,
            }
        )

    total_value = round(total_value, 2)
    account_balance = _load_account_balance()
    if account_balance is not None:
        last_available_balance = round(account_balance, 2)

    portfolio_history.append({"label": timestamp, "value": total_value})

    return {
        "timestamp": timestamp,
        "portfolio_value": total_value,
        "available_balance": last_available_balance,
        "history": list(portfolio_history),
        "positions": positions,
    }


def get_market_snapshot(force_refresh: bool = False) -> dict:
    global latest_market_snapshot, last_market_snapshot_at

    now = datetime.now()
    should_refresh = (
        force_refresh
        or latest_market_snapshot is None
        or last_market_snapshot_at is None
        or (now - last_market_snapshot_at).total_seconds() >= REFRESH_INTERVAL_SECONDS
    )

    if should_refresh:
        latest_market_snapshot = _build_market_snapshot()
        last_market_snapshot_at = now

    assert latest_market_snapshot is not None
    return latest_market_snapshot


def get_news_payload() -> dict:
    handler = _get_news_handler()
    handler.refresh_if_needed()
    visible_titles = handler.get_visible_titles(
        count=NEWS_VISIBLE_ITEMS,
        start_index=news_offset,
    )

    return {
        "titles": visible_titles,
        "rotation_interval_seconds": NEWS_ROTATION_INTERVAL_SECONDS,
    }


def rotate_news_payload() -> dict:
    global news_offset

    handler = _get_news_handler()
    handler.refresh_if_needed()

    if handler.count > 0:
        news_offset = (news_offset + 1) % handler.count
    else:
        news_offset = 0

    return get_news_payload()


@api_bp.route("/data")
def data():
    previous_snapshot_time = last_market_snapshot_at
    snapshot = get_market_snapshot()
    has_new_data = (
        previous_snapshot_time is None
        or last_market_snapshot_at != previous_snapshot_time
    )

    return jsonify(
        {
            **snapshot,
            "has_new_data": has_new_data,
        }
    )


@api_bp.route("/news")
def news_data():
    return jsonify(get_news_payload())


@api_bp.route("/news/rotate")
def news_rotate_data():
    return jsonify(rotate_news_payload())


def register_api(app: Flask) -> None:
    app.register_blueprint(api_bp)
    app.teardown_appcontext(_close_data_loader)


_seed_history()
