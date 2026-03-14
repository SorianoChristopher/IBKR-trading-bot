from flask import Flask, render_template_string

from src.app.api.endpoints import (
    NEWS_ROTATION_INTERVAL_SECONDS,
    REFRESH_INTERVAL_SECONDS,
    register_api,
)

APP_TITLE = "IBKRouteNeuve3"
APP_SUBTITLE = "An Interactive Brokers Trading Bot"

COLORS = {
    "transparent": "transparent",
    "bg_deep": "#081521",
    "bg_panel": "#0d2233",
    "border_soft": "rgba(148, 196, 255, 0.16)",
    "border_strong": "rgba(148, 196, 255, 0.24)",
    "text_primary": "#eff7ff",
    "text_secondary": "#9fb8cf",
    "text_muted": "#6f8aa3",
    "accent_blue": "#53b0ff",
    "accent_green": "#55d698",
    "accent_orange": "#ffad42",
    "accent_red": "#ff6b6b",
    "accent_purple": "#a366ff",
    "shadow_deep_color": "rgba(0, 0, 0, 0.34)",
    "body_glow_blue": "rgba(83, 176, 255, 0.14)",
    "body_glow_green": "rgba(73, 208, 143, 0.10)",
    "card_bg_start": "rgba(18, 43, 64, 0.98)",
    "card_bg_end": "rgba(10, 28, 43, 0.98)",
    "card_header_bg_start": "rgba(26, 58, 84, 0.98)",
    "card_header_bg_end": "rgba(16, 37, 56, 0.98)",
    "card_body_bg_start": "rgba(15, 35, 52, 0.82)",
    "card_body_bg_end": "rgba(8, 21, 33, 0.92)",
    "success_badge_bg": "rgba(73, 208, 143, 0.12)",
    "success_badge_border": "rgba(73, 208, 143, 0.3)",
    "primary_badge_bg": "rgba(83, 176, 255, 0.12)",
    "primary_badge_border": "rgba(83, 176, 255, 0.3)",
    "purple_badge_bg": "rgba(163, 102, 255, 0.12)",
    "purple_badge_border": "rgba(163, 102, 255, 0.3)",
    "refresh_track": "rgba(159, 184, 207, 0.14)",
    "refresh_border": "rgba(73, 208, 143, 0.24)",
    "refresh_inner_shadow": "rgba(255, 255, 255, 0.04)",
    "refresh_inner_bg_start": "rgba(21, 47, 69, 0.98)",
    "refresh_inner_bg_end": "rgba(9, 24, 37, 0.98)",
    "refresh_inner_border": "rgba(148, 196, 255, 0.12)",
    "header_bg_start": "rgba(25, 56, 84, 0.96)",
    "header_bg_end": "rgba(8, 21, 33, 0.96)",
    "header_glow_blue": "rgba(83, 176, 255, 0.08)",
    "header_glow_green": "rgba(73, 208, 143, 0.04)",
    "button_outline_bg": "rgba(255, 255, 255, 0.04)",
    "button_outline_hover_border": "rgba(83, 176, 255, 0.45)",
    "button_outline_hover_bg": "rgba(83, 176, 255, 0.12)",
    "button_primary_bg_end": "#2f86d5",
    "button_primary_text": "#06121d",
    "button_primary_hover_start": "#7ac4ff",
    "button_primary_hover_end": "#4197e6",
    "scrollbar_thumb": "rgba(159, 184, 207, 0.24)",
    "table_header_bg": "#17304a",
    "table_border": "rgba(148, 196, 255, 0.08)",
    "table_row_odd": "rgba(255, 255, 255, 0.015)",
    "table_row_hover": "rgba(83, 176, 255, 0.08)",
    "chart_fill_positive": "rgba(85, 214, 152, 0.18)",
    "chart_fill_negative": "rgba(255, 107, 107, 0.18)",
}

app = Flask(__name__)
register_api(app)


@app.route("/")
def dashboard():
    # Dynamic dashboard driven by /api/data updates.
    html_template = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{ appTitle }}</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        :root {
            --transparent: {{ colors.transparent }};
            --bg-deep: {{ colors.bg_deep }};
            --bg-panel: {{ colors.bg_panel }};
            --border-soft: {{ colors.border_soft }};
            --border-strong: {{ colors.border_strong }};
            --text-primary: {{ colors.text_primary }};
            --text-secondary: {{ colors.text_secondary }};
            --text-muted: {{ colors.text_muted }};
            --accent-blue: {{ colors.accent_blue }};
            --accent-green: {{ colors.accent_green }};
            --accent-orange: {{ colors.accent_orange }};
            --accent-red: {{ colors.accent_red }};
            --accent-purple: {{ colors.accent_purple }};
            --shadow-deep: 0 24px 48px {{ colors.shadow_deep_color }};
            --body-glow-blue: {{ colors.body_glow_blue }};
            --body-glow-green: {{ colors.body_glow_green }};
            --card-bg-start: {{ colors.card_bg_start }};
            --card-bg-end: {{ colors.card_bg_end }};
            --card-header-bg-start: {{ colors.card_header_bg_start }};
            --card-header-bg-end: {{ colors.card_header_bg_end }};
            --card-body-bg-start: {{ colors.card_body_bg_start }};
            --card-body-bg-end: {{ colors.card_body_bg_end }};
            --success-badge-bg: {{ colors.success_badge_bg }};
            --success-badge-border: {{ colors.success_badge_border }};
            --primary-badge-bg: {{ colors.primary_badge_bg }};
            --primary-badge-border: {{ colors.primary_badge_border }};
            --purple-badge-bg: {{ colors.purple_badge_bg }};
            --purple-badge-border: {{ colors.purple_badge_border }};
            --refresh-track: {{ colors.refresh_track }};
            --refresh-border: {{ colors.refresh_border }};
            --refresh-inner-shadow: {{ colors.refresh_inner_shadow }};
            --refresh-inner-bg-start: {{ colors.refresh_inner_bg_start }};
            --refresh-inner-bg-end: {{ colors.refresh_inner_bg_end }};
            --refresh-inner-border: {{ colors.refresh_inner_border }};
            --header-bg-start: {{ colors.header_bg_start }};
            --header-bg-end: {{ colors.header_bg_end }};
            --header-glow-blue: {{ colors.header_glow_blue }};
            --header-glow-green: {{ colors.header_glow_green }};
            --button-outline-bg: {{ colors.button_outline_bg }};
            --button-outline-hover-border: {{ colors.button_outline_hover_border }};
            --button-outline-hover-bg: {{ colors.button_outline_hover_bg }};
            --button-primary-bg-end: {{ colors.button_primary_bg_end }};
            --button-primary-text: {{ colors.button_primary_text }};
            --button-primary-hover-start: {{ colors.button_primary_hover_start }};
            --button-primary-hover-end: {{ colors.button_primary_hover_end }};
            --scrollbar-thumb: {{ colors.scrollbar_thumb }};
            --table-header-bg: {{ colors.table_header_bg }};
            --table-border: {{ colors.table_border }};
            --table-row-odd: {{ colors.table_row_odd }};
            --table-row-hover: {{ colors.table_row_hover }};
            --chart-line-positive: {{ colors.accent_green }};
            --chart-line-negative: {{ colors.accent_red }};
            --chart-fill-positive: {{ colors.chart_fill_positive }};
            --chart-fill-negative: {{ colors.chart_fill_negative }};
        }
        body {
            background:
                radial-gradient(circle at top left, var(--body-glow-blue), var(--transparent) 32%),
                radial-gradient(circle at top right, var(--body-glow-green), var(--transparent) 28%),
                linear-gradient(180deg, var(--bg-panel) 0%, var(--bg-deep) 100%);
            color: var(--text-primary);
            padding: 20px;
            min-height: 100vh;
        }
        .container {
            min-height: calc(100vh - 40px);
            display: flex;
            flex-direction: column;
        }
        .dashboard-grid {
            align-items: stretch;
            flex: 1 1 auto;
            min-height: 0;
        }
        .dashboard-grid > div {
            display: flex;
            min-height: 0;
        }
        .dashboard-card {
            background: linear-gradient(180deg, var(--card-bg-start), var(--card-bg-end));
            border: 1px solid var(--border-soft);
            border-radius: 0px;
            box-shadow: var(--shadow-deep);
            backdrop-filter: blur(16px);
            width: 100%;
            height: 100%;
            display: flex;
            flex-direction: column;
            overflow: hidden;
        }
        .dashboard-card .card-header {
            background: linear-gradient(180deg, var(--card-header-bg-start), var(--card-header-bg-end));
            border-bottom: 1px solid var(--border-strong);
            color: var(--text-primary);
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 12px;
            padding: 14px 18px;
        }
        .card-header-meta {
            display: flex;
            align-items: center;
            gap: 10px;
            flex-shrink: 0;
        }
        .dashboard-card .card-body {
            background: linear-gradient(180deg, var(--card-body-bg-start), var(--card-body-bg-end));
            display: flex;
            flex-direction: column;
            flex: 1;
            min-height: 0;
        }
        .section-title {
            margin: 0;
            font-size: 1rem;
            font-weight: 700;
            letter-spacing: 0.01em;
            color: var(--text-primary);
        }
        .section-badge {
            border-radius: 999px;
            font-size: 0.72rem;
            font-weight: 700;
            letter-spacing: 0.05em;
            padding: 6px 10px;
            text-transform: uppercase;
            border: 1px solid var(--transparent);
        }
        .section-badge-success {
            background: var(--success-badge-bg);
            border-color: var(--success-badge-border);
            color: var(--accent-green);
        }
        .section-badge-primary {
            background: var(--primary-badge-bg);
            border-color: var(--primary-badge-border);
            color: var(--accent-blue);
        }
        .section-badge-purple {
            background: var(--purple-badge-bg);
            border-color: var(--purple-badge-border);
            color: var(--accent-purple);
        }
        .refresh-indicator {
            --refresh-indicator-color: var(--accent-orange);
            width: 12px;
            height: 12px;
            border-radius: 50%;
            margin-right: 16px;
            background-color: var(--refresh-indicator-color);
            border: 1px solid var(--refresh-inner-border);
            box-shadow: 0 0 0 2px var(--header-bg-end), 0 0 10px var(--refresh-indicator-color);
            transition: background-color 800ms ease, border-color 800ms ease, box-shadow 800ms ease;
        }
        .refresh-indicator.is-ok {
            --refresh-indicator-color: var(--accent-green);
        }
        .refresh-indicator.is-stale {
            --refresh-indicator-color: var(--accent-orange);
        }
        .header-bar {
            background:
                linear-gradient(135deg, var(--header-bg-start), var(--header-bg-end)),
                linear-gradient(90deg, var(--header-glow-blue), var(--header-glow-green));
            border: 1px solid var(--border-strong);
            border-radius: 0px;
            box-shadow: var(--shadow-deep);
            padding: 18px 22px;
            margin-bottom: 24px;
        }
        .header-left h1 {
            margin: 0;
            color: var(--text-primary);
            font-size: 1.9rem;
            letter-spacing: 0.01em;
        }
        .header-left p {
            margin: 6px 0 0;
            color: var(--text-secondary);
        }
        .header-actions {
            display: flex;
            gap: 10px;
            align-items: center;
            justify-content: flex-end;
        }
        .available-balance {
            font-size: 1.5rem;
            font-weight: 700;
            color: var(--text-primary);
            margin: 4px 50px;
            white-space: nowrap;
        }
        .header-actions .refresh-indicator {
            flex-shrink: 0;
        }
        .header-actions .btn {
            min-width: 110px;
            border-radius: 999px;
            font-weight: 600;
            border-width: 1px;
            box-shadow: none;
        }
        .header-actions .btn-outline-light {
            border-color: var(--border-strong);
            color: var(--text-primary);
            background: var(--button-outline-bg);
        }
        .header-actions .btn-outline-light:hover {
            border-color: var(--button-outline-hover-border);
            background: var(--button-outline-hover-bg);
            color: var(--text-primary);
        }
        .header-actions .btn-light {
            background: linear-gradient(135deg, var(--accent-blue), var(--button-primary-bg-end));
            border-color: var(--transparent);
            color: var(--button-primary-text);
        }
        .header-actions .btn-light:hover {
            background: linear-gradient(135deg, var(--button-primary-hover-start), var(--button-primary-hover-end));
            color: var(--button-primary-text);
        }
        .kpi-value {
            font-size: 2rem;
            font-weight: 700;
            color: var(--text-primary);
        }
        .kpi-subtitle {
            font-size: 0.9rem;
            color: var(--text-secondary);
        }
        .chart-wrap {
            height: auto;
            min-height: 260px;
            flex: 1;
        }
        .news-bar {
            background: linear-gradient(135deg, var(--card-bg-start), var(--card-bg-end));
            border: 1px solid var(--border-soft);
            box-shadow: var(--shadow-deep);
            display: flex;
            align-items: stretch;
            gap: 18px;
            margin-top: 20px;
            margin-bottom: 20px;
            min-height: 116px;
            padding: 18px 20px;
            flex-shrink: 0;
        }
        .news-badge {
            flex-shrink: 0;
            align-self: center;
        }
        .news-viewport {
            flex: 1;
            min-width: 0;
            overflow: hidden;
            display: flex;
            align-items: center;
        }
        .news-track {
            --news-gap: 18px;
            --news-separator-size: 28px;
            display: flex;
            align-items: center;
            gap: var(--news-gap);
            width: max-content;
            will-change: transform;
        }
        .news-track.is-animating {
            transition: transform 1.65s ease;
        }
        .news-item {
            flex: 0 0 calc((100% - (2 * var(--news-separator-size)) - (4 * var(--news-gap))) / 3);
            min-width: 0;
            color: var(--text-secondary);
            font-size: 0.92rem;
            line-height: 1.35;
            text-align: center;
            white-space: normal;
            overflow: hidden;
            display: -webkit-box;
            -webkit-box-orient: vertical;
            -webkit-line-clamp: 3;
            min-height: 4.05em;
        }
        .news-separator {
            width: var(--news-separator-size);
            height: 72px;
            display: inline-flex;
            align-items: center;
            justify-content: center;
            flex-shrink: 0;
            position: relative;
        }
        .news-separator::before {
            content: '';
            width: 2px;
            height: 100%;
            border-radius: 999px;
            background: linear-gradient(180deg, var(--border-soft), var(--accent-blue), var(--border-soft));
        }
        .positions-card {
            overflow: hidden;
        }
        .positions-card .card-body {
            flex: 1;
            min-height: 0;
            overflow: hidden;
        }
        .positions-card .table-responsive {
            height: 100%;
            overflow-y: auto;
        }
        .positions-card .table-responsive::-webkit-scrollbar {
            width: 10px;
        }
        .positions-card .table-responsive::-webkit-scrollbar-thumb {
            background: var(--scrollbar-thumb);
            border-radius: 999px;
        }
        #positionsTable th {
            background-color: var(--table-header-bg);
            color: var(--text-primary);
            border-bottom: none;
            box-shadow: 0 1px 0 var(--border-strong);
            font-size: 0.85rem;
            font-weight: 700;
            letter-spacing: 0.02em;
            position: sticky;
            top: 0;
            z-index: 1;
        }
        #positionsTable {
            margin-bottom: 0;
            color: var(--text-primary);
        }
        #positionsTable td,
        #positionsTable th {
            vertical-align: middle;
        }
        #positionsTable td {
            color: var(--text-primary);
            background: var(--transparent);
            border-color: var(--table-border);
        }
        #positionsTable tbody tr:nth-child(odd) td {
            background: var(--table-row-odd);
        }
        #positionsTable tbody tr:hover td {
            background: var(--table-row-hover);
        }
        #positionsTable tbody tr:last-child td {
            border-bottom: 0;
        }
        @media (max-width: 767.98px) {
            .container {
                min-height: auto;
            }
            .dashboard-grid {
                flex: 0 0 auto;
            }
            .chart-wrap {
                min-height: 224px;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header-bar">
            <div class="row align-items-center g-3">
                <div class="col-md-8 header-left">
                    <h1>{{ appTitle }}</h1>
                    <p class="mb-0">{{ appSubtitle }}</p>
                </div>
                <div class="col-md-4">
                    <div class="header-actions">
                        <span class="available-balance" id="availableBalance">Balance: --</span>
                        <div class="refresh-indicator" id="refreshIndicator" title="Update status" aria-label="Update status"></div>
                    </div>
                </div>
            </div>
        </div>
        
        <div class="row dashboard-grid g-3">
            <div class="col-md-6">
                <div class="card dashboard-card">
                    <div class="card-header">
                        <h5 class="section-title">Portfolio Value</h5>
                        <div class="card-header-meta">
                            <span class="section-badge section-badge-success">Live</span>
                        </div>
                    </div>
                    <div class="card-body">
                        <div class="kpi-value" id="portfolioValue">$0.00</div>
                        <div class="kpi-subtitle">Last update: <span id="lastUpdated">-</span></div>
                        <div class="chart-wrap mt-3">
                            <canvas id="portfolioChart"></canvas>
                        </div>
                    </div>
                </div>
            </div>
            <div class="col-md-6">
                <div class="card dashboard-card positions-card">
                    <div class="card-header">
                        <h5 class="section-title" id="positionsTitle">0 positions</h5>
                        <span class="section-badge section-badge-primary">Tracked</span>
                    </div>
                    <div class="card-body p-0">
                        <div class="table-responsive">
                            <table class="table table-striped mb-0" id="positionsTable">
                                <thead>
                                    <tr>
                                        <th>Symbol</th>
                                        <th>Qty</th>
                                        <th>Price</th>
                                        <th>Market Value</th>
                                    </tr>
                                </thead>
                                <tbody id="positionsBody"></tbody>
                            </table>
                        </div>
                    </div>
                </div>
            </div>
        </div>

        <div class="news-bar">
            <div class="news-viewport">
                <div class="news-track" id="newsTrack"></div>
            </div>
            <span class="section-badge section-badge-purple news-badge">News</span>
        </div>
    </div>

    <script>
        const refreshIntervalSeconds = {{ refreshIntervalSeconds }};
        const refreshIntervalMs = refreshIntervalSeconds * 1000;
        const refreshIndicator = document.getElementById('refreshIndicator');
        const availableBalance = document.getElementById('availableBalance');
        const positionsTitle = document.getElementById('positionsTitle');
        const themeStyles = getComputedStyle(document.documentElement);
        const positionsCard = document.querySelector('.positions-card');
        const newsTrack = document.getElementById('newsTrack');
        const chartLinePositiveColor = themeStyles.getPropertyValue('--chart-line-positive').trim();
        const chartLineNegativeColor = themeStyles.getPropertyValue('--chart-line-negative').trim();
        const chartFillPositiveColor = themeStyles.getPropertyValue('--chart-fill-positive').trim();
        const chartFillNegativeColor = themeStyles.getPropertyValue('--chart-fill-negative').trim();
        const chartTickColor = themeStyles.getPropertyValue('--text-secondary').trim();
        const chartGridColor = themeStyles.getPropertyValue('--border-soft').trim();
        const chartPointStrokeColor = themeStyles.getPropertyValue('--bg-deep').trim();
        let newsRotationIntervalMs = {{ newsRotationIntervalSeconds * 1000 }};
        let newsRotationTimerId = null;
        let isNewsAnimating = false;
        let pendingNewsTitles = null;

        function setRefreshIndicatorState(state, label) {
            refreshIndicator.classList.remove('is-ok', 'is-stale');

            if (state) {
                refreshIndicator.classList.add(state);
            }

            refreshIndicator.title = label;
            refreshIndicator.setAttribute('aria-label', label);
        }

        function syncPositionsCardHeight() {
            const portfolioCard = document.querySelector('.dashboard-grid .col-md-6:first-child .dashboard-card');
            if (portfolioCard && positionsCard) {
                positionsCard.style.maxHeight = portfolioCard.offsetHeight + 'px';
            }
        }

        window.addEventListener('resize', syncPositionsCardHeight);
        syncPositionsCardHeight();

        const chartContext = document.getElementById('portfolioChart');
        const portfolioChart = new Chart(chartContext, {
            type: 'line',
            data: {
                labels: [],
                datasets: []
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                animation: false,
                plugins: {
                    legend: { display: false }
                },
                scales: {
                    x: {
                        ticks: {
                            color: chartTickColor,
                            maxRotation: 0,
                            autoSkip: true,
                            maxTicksLimit: 8,
                        },
                        grid: {
                            color: chartGridColor,
                        },
                        border: {
                            color: chartGridColor,
                        },
                    },
                    y: {
                        ticks: {
                            color: chartTickColor,
                        },
                        grid: {
                            color: chartGridColor,
                        },
                        border: {
                            color: chartGridColor,
                        },
                    }
                }
            }
        });

        function formatCurrency(value) {
            return new Intl.NumberFormat('en-US', {
                style: 'currency',
                currency: 'USD'
            }).format(value);
        }

        function renderPositions(positions) {
            const body = document.getElementById('positionsBody');
            positionsTitle.textContent = `${positions.length} position${positions.length === 1 ? '' : 's'}`;
            body.innerHTML = positions.map((position) => `
                <tr>
                    <td>${position.symbol}</td>
                    <td>${position.qty}</td>
                    <td>${formatCurrency(position.price)}</td>
                    <td>${formatCurrency(position.market_value)}</td>
                </tr>
            `).join('');
        }

        function buildSegmentDatasets(values) {
            const segmentDatasets = [];

            if (values.length === 1) {
                segmentDatasets.push({
                    label: 'Portfolio Value',
                    data: [values[0]],
                    borderColor: chartLinePositiveColor,
                    backgroundColor: chartFillPositiveColor,
                    borderWidth: 2,
                    tension: 0,
                    fill: true,
                    pointRadius: 0,
                    pointHoverRadius: 0,
                    spanGaps: false,
                });
                return segmentDatasets;
            }

            for (let index = 1; index < values.length; index += 1) {
                const previousValue = values[index - 1];
                const currentValue = values[index];
                const isPositiveDelta = currentValue >= previousValue;
                const segmentData = new Array(values.length).fill(null);

                segmentData[index - 1] = previousValue;
                segmentData[index] = currentValue;

                segmentDatasets.push({
                    label: 'Portfolio Segment',
                    data: segmentData,
                    borderColor: isPositiveDelta ? chartLinePositiveColor : chartLineNegativeColor,
                    backgroundColor: isPositiveDelta ? chartFillPositiveColor : chartFillNegativeColor,
                    borderWidth: 2,
                    tension: 0,
                    fill: 'origin',
                    pointRadius: 0,
                    pointHoverRadius: 0,
                    spanGaps: false,
                });
            }

            segmentDatasets.push({
                label: 'Portfolio Points',
                data: values,
                showLine: false,
                fill: false,
                pointRadius: 2.8,
                pointHoverRadius: 4,
                pointBorderWidth: 1.2,
                pointBorderColor: chartPointStrokeColor,
                pointBackgroundColor: values.map((value, index) => {
                    if (index === 0 || value >= values[index - 1]) {
                        return chartLinePositiveColor;
                    }

                    return chartLineNegativeColor;
                }),
            });

            return segmentDatasets;
        }

        function updateChart(history) {
            const values = history.map((point) => point.value);

            portfolioChart.data.labels = history.map((point) => point.label);
            portfolioChart.data.datasets = buildSegmentDatasets(values);
            portfolioChart.update('none');
        }

        function renderNewsTrack(titles) {
            const segments = [];
            const visibleTitles = titles.slice(0, 4);

            for (let index = 0; index < visibleTitles.length; index += 1) {
                segments.push(`<span class="news-item">${visibleTitles[index]}</span>`);

                if (index < visibleTitles.length - 1) {
                    segments.push('<span class="news-separator" aria-hidden="true"></span>');
                }
            }

            newsTrack.innerHTML = segments.join('');
            newsTrack.classList.remove('is-animating');
            newsTrack.style.transform = 'translateX(0)';
        }

        function startNewsRotationTimer() {
            if (newsRotationTimerId) {
                clearInterval(newsRotationTimerId);
            }

            newsRotationTimerId = setInterval(rotateNewsItems, newsRotationIntervalMs);
        }

        async function fetchNewsPayload(rotate) {
            const endpoint = rotate ? '/api/news/rotate' : '/api/news';
            const response = await fetch(endpoint);

            if (!response.ok) {
                throw new Error('Failed to fetch news data');
            }

            const payload = await response.json();

            if (payload.rotation_interval_seconds) {
                const nextIntervalMs = payload.rotation_interval_seconds * 1000;

                if (nextIntervalMs !== newsRotationIntervalMs || !newsRotationTimerId) {
                    newsRotationIntervalMs = nextIntervalMs;
                    startNewsRotationTimer();
                }
            }

            return payload;
        }

        function getNewsShiftWidth() {
            const firstItem = newsTrack.querySelector('.news-item');
            const firstSeparator = newsTrack.querySelector('.news-separator');

            if (!firstItem || !firstSeparator) {
                return 0;
            }

            const trackStyles = getComputedStyle(newsTrack);
            const gap = parseFloat(trackStyles.gap || '0');

            return firstItem.getBoundingClientRect().width + firstSeparator.getBoundingClientRect().width + (gap * 2);
        }

        function rotateNewsItems() {
            if (isNewsAnimating) {
                return;
            }

            fetchNewsPayload(true).then((payload) => {
                pendingNewsTitles = payload.titles || [];

                const shiftWidth = getNewsShiftWidth();

                if (!shiftWidth) {
                    renderNewsTrack(pendingNewsTitles);
                    pendingNewsTitles = null;
                    return;
                }

                isNewsAnimating = true;
                newsTrack.classList.add('is-animating');

                requestAnimationFrame(() => {
                    newsTrack.style.transform = `translateX(-${shiftWidth}px)`;
                });
            }).catch((error) => {
                console.error(error);
            });
        }

        newsTrack.addEventListener('transitionend', (event) => {
            if (event.propertyName !== 'transform' || !isNewsAnimating) {
                return;
            }

            isNewsAnimating = false;
            renderNewsTrack(pendingNewsTitles || []);
            pendingNewsTitles = null;
        });

        async function initializeNews() {
            try {
                const payload = await fetchNewsPayload(false);
                renderNewsTrack(payload.titles || []);
            } catch (error) {
                console.error(error);
                renderNewsTrack([]);
            }
        }

        async function refreshDashboard() {
            try {
                const response = await fetch('/api/data');

                if (!response.ok) {
                    throw new Error('Failed to fetch dashboard data');
                }

                const payload = await response.json();
                const hasNewData = payload.has_new_data !== false;
                const formattedAvailableBalance = payload.available_balance === null
                    ? '--'
                    : formatCurrency(payload.available_balance);

                document.getElementById('portfolioValue').textContent = formatCurrency(payload.portfolio_value);
                document.getElementById('lastUpdated').textContent = payload.timestamp;
                availableBalance.textContent = `Balance: ${formattedAvailableBalance}`;
                updateChart(payload.history);
                renderPositions(payload.positions);
                if (hasNewData) {
                    setRefreshIndicatorState('is-ok', 'Update successful');
                } else {
                    setRefreshIndicatorState('is-stale', 'Update successful (no new data)');
                }
            } catch (error) {
                console.error(error);
                setRefreshIndicatorState('is-stale', 'Update failed');
            }
        }

        setRefreshIndicatorState('is-stale', 'Waiting for first successful update');
        initializeNews();
        refreshDashboard();
        setInterval(refreshDashboard, refreshIntervalMs);
    </script>
</body>
</html>
    """

    variables = {
        "appTitle": APP_TITLE,
        "appSubtitle": APP_SUBTITLE,
        "colors": COLORS,
        "refreshIntervalSeconds": REFRESH_INTERVAL_SECONDS,
        "newsRotationIntervalSeconds": NEWS_ROTATION_INTERVAL_SECONDS,
    }

    return render_template_string(html_template, **variables)


if __name__ == "__main__":
    app.run(debug=True)
