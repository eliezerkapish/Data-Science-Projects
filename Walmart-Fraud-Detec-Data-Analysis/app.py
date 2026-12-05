"""Streamlit dashboard for the Walmart Central Florida missing-items analysis."""

from __future__ import annotations

import html
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from sklearn.preprocessing import LabelEncoder

APP_DIR = Path(__file__).resolve().parent
DATA_FILE = APP_DIR / "data" / "walmart-join-all-walmart-fraud-detection-QueryResult.csv"
LOGO_FILE = APP_DIR / "assets" / "walmart_logo.svg"

WALMART_BLUE = "#0071CE"
DARK_BLUE = "#004C91"
SPARK = "#FFC220"
PAGE_BG = "#F4F6F8"
HOUR_LABELS = [
    "12AM", "1AM", "2AM", "3AM", "4AM", "5AM", "6AM", "7AM",
    "8AM", "9AM", "10AM", "11AM", "12PM", "1PM", "2PM", "3PM",
    "4PM", "5PM", "6PM", "7PM", "8PM", "9PM", "10PM", "11PM",
]


def missing_product_cost(df: pd.DataFrame) -> pd.Series:
    """Retail value of the missing products on each order.

    ``p1.price``, ``p2.price``, and ``p3.price`` are the unit prices of the
    missing-product slots, filled from p1 toward p3. ``items_missing`` is how
    many of those items were missing (0–3). It is not a second multiplier:
    an order missing two products costs ``p1.price + p2.price``.
    """
    count = df["items_missing"].fillna(0).astype(int).clip(lower=0, upper=3)
    total = pd.Series(0.0, index=df.index)
    for column, minimum in (("p1.price", 1), ("p2.price", 2), ("p3.price", 3)):
        if column not in df.columns:
            continue
        total = total + df[column].where(count >= minimum, 0.0).fillna(0.0)
    return total


def _to_numeric_money(series: pd.Series) -> pd.Series:
    """Strip $ and commas if needed, then convert to float."""
    if pd.api.types.is_numeric_dtype(series):
        return series.astype(float)
    return (
        series.astype(str)
        .str.replace(r"[\$,]", "", regex=True)
        .replace({"nan": np.nan, "": np.nan, "None": np.nan})
        .astype(float)
    )


@st.cache_data(show_spinner="Loading delivery data…")
def load_data(path: str) -> pd.DataFrame:
    df = pd.read_csv(path)
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["order_amount"] = _to_numeric_money(df["order_amount"])
    for col in ("p1.price", "p2.price", "p3.price"):
        if col in df.columns:
            df[col] = _to_numeric_money(df[col])
    df["delivery_hour_int"] = pd.to_datetime(
        df["delivery_hour"], format="%H:%M:%S", errors="coerce"
    ).dt.hour
    df["has_missing"] = df["items_missing"].fillna(0) > 0
    df["missing_cost"] = missing_product_cost(df)
    return df


def missing_file_message() -> None:
    st.error("Dataset file not found.")
    st.markdown(
        f"""
The app looks for this file next to `app.py`:

`data/walmart-join-all-walmart-fraud-detection-QueryResult.csv`

Expected path in the repo:

`Walmart-Fraud-Detec-Data-Analysis/data/walmart-join-all-walmart-fraud-detection-QueryResult.csv`

This is the SQL join of orders, drivers, customers, products, and missing items
that the notebook loaded from Google Drive:

`MyDrive/WaltMart/walmart-join-all-walmart-fraud-detection-QueryResult.csv`

Upload that CSV into a `data/` folder in the project, then redeploy.
"""
    )
    st.stop()


def apply_filters(
    df: pd.DataFrame,
    regions: list[str],
    start: pd.Timestamp,
    end: pd.Timestamp,
    hour_range: tuple[int, int],
    only_missing: bool,
) -> pd.DataFrame:
    out = df[
        df["region"].isin(regions)
        & df["date"].between(pd.Timestamp(start), pd.Timestamp(end))
        & df["delivery_hour_int"].between(hour_range[0], hour_range[1])
    ]
    if only_missing:
        out = out[out["has_missing"]]
    return out


def style_bar(fig: go.Figure, ytitle: str | None = None) -> go.Figure:
    fig.update_layout(
        margin=dict(l=10, r=16, t=56, b=10),
        plot_bgcolor="white",
        paper_bgcolor="white",
        font=dict(size=13, color=DARK_BLUE, family="Arial, sans-serif"),
        title_font=dict(size=18, color=DARK_BLUE),
        yaxis_title=ytitle,
        xaxis_showgrid=False,
        yaxis_showgrid=True,
        yaxis_gridcolor="#E6EEF5",
        xaxis_linecolor="#D5E3F0",
        yaxis_linecolor="#D5E3F0",
        colorway=[WALMART_BLUE, DARK_BLUE, SPARK],
    )
    fig.update_traces(textfont_color=DARK_BLUE)
    return fig


def compact_money(value: float) -> tuple[str, str | None]:
    """Return a short dollar figure and, when shortened, the exact total."""
    if pd.isna(value):
        return "—", None
    exact = f"${value:,.0f}"
    magnitude = abs(float(value))
    sign = "-" if value < 0 else ""
    if magnitude >= 1_000_000:
        return f"{sign}${magnitude / 1_000_000:.2f}M", exact
    if magnitude >= 100_000:
        return f"{sign}${magnitude / 1_000:.1f}K", exact
    return exact, None


def inject_styles() -> None:
    st.html(
        f"""
<style>
  .stApp {{
    background: {PAGE_BG};
  }}
  header[data-testid="stHeader"] {{
    background: transparent;
  }}
  .brand-stripe {{
    height: 8px;
    border-radius: 999px;
    background: linear-gradient(90deg, {WALMART_BLUE} 0 78%, {SPARK} 78% 100%);
    margin: 0 0 0.85rem 0;
  }}
  .brand-kicker {{
    margin: 0;
    color: {WALMART_BLUE};
    font-size: 0.78rem;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
  }}
  .brand-title {{
    margin: 0.15rem 0 0.35rem 0;
    color: {DARK_BLUE};
    font-size: 2rem;
    line-height: 1.15;
    font-weight: 700;
  }}
  .brand-sub {{
    margin: 0;
    color: #3d4f63;
    font-size: 0.98rem;
    line-height: 1.45;
    max-width: 52rem;
  }}
  div[data-testid="stSidebar"] {{
    background: #ffffff;
    border-right: 1px solid #d5e3f0;
  }}
  div[data-testid="stSidebar"] h2 {{
    color: {DARK_BLUE};
  }}
  .kpi-grid {{
    display: grid;
    grid-template-columns: repeat(6, minmax(0, 1fr));
    gap: 0.75rem;
    margin: 0.15rem 0 0.25rem 0;
  }}
  .kpi-card {{
    background: #ffffff;
    border: 1px solid #d5e3f0;
    border-top: 4px solid {WALMART_BLUE};
    border-radius: 12px;
    padding: 0.85rem 0.9rem 0.8rem;
    min-width: 0;
    box-shadow: 0 1px 2px rgba(0, 76, 145, 0.06);
  }}
  .kpi-card-spark {{
    border-top-color: {SPARK};
  }}
  .kpi-label {{
    color: {DARK_BLUE};
    font-size: 0.84rem;
    font-weight: 700;
    line-height: 1.3;
  }}
  .kpi-value {{
    color: {WALMART_BLUE};
    font-size: clamp(1.35rem, 1.7vw, 1.85rem);
    font-weight: 700;
    line-height: 1.15;
    margin-top: 0.4rem;
    font-variant-numeric: tabular-nums;
    overflow-wrap: anywhere;
  }}
  .kpi-note {{
    margin-top: 0.45rem;
    color: #3d4f63;
    font-size: 0.78rem;
    font-weight: 600;
    line-height: 1.3;
  }}
  .kpi-pill {{
    display: inline-block;
    margin-top: 0.45rem;
    background: {SPARK};
    color: {DARK_BLUE};
    font-size: 0.75rem;
    font-weight: 700;
    line-height: 1.2;
    border-radius: 999px;
    padding: 0.16rem 0.5rem;
  }}
  .kpi-delta {{
    display: inline-block;
    margin-top: 0.4rem;
    font-size: 0.75rem;
    font-weight: 700;
    line-height: 1.25;
    border-radius: 999px;
    padding: 0.14rem 0.48rem;
  }}
  .kpi-delta-up {{ background: #e5f6ec; color: #0b7a43; }}
  .kpi-delta-down {{ background: #fdecec; color: #b42318; }}
  .kpi-delta-up-bad {{ background: #fdecec; color: #b42318; }}
  .kpi-delta-down-good {{ background: #e5f6ec; color: #0b7a43; }}
  .kpi-delta-flat {{ background: #eef2f6; color: #3d4f63; }}
  .period-heading {{
    margin: 0.15rem 0 0.1rem 0;
    color: {DARK_BLUE};
    font-size: 1.2rem;
    font-weight: 700;
  }}
  .period-note {{
    margin: 0 0 0.55rem 0;
    color: #3d4f63;
    font-size: 0.9rem;
  }}
  .live-banner {{
    margin: 1.15rem 0 0.7rem 0;
    background: #ffffff;
    border: 1px solid #d5e3f0;
    border-left: 6px solid {SPARK};
    border-radius: 12px;
    padding: 0.75rem 0.95rem;
  }}
  .live-kicker {{
    color: {WALMART_BLUE};
    font-size: 0.78rem;
    font-weight: 700;
    letter-spacing: 0.06em;
    text-transform: uppercase;
  }}
  .live-status {{
    margin-top: 0.2rem;
    color: {DARK_BLUE};
    font-size: 0.95rem;
  }}
  .live-head {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 0.5rem;
    flex-wrap: wrap;
  }}
  .replay-state {{
    border-radius: 999px;
    padding: 0.16rem 0.6rem;
    font-size: 0.75rem;
    font-weight: 700;
    letter-spacing: 0.04em;
    text-transform: uppercase;
  }}
  .replay-state-running {{ background: {WALMART_BLUE}; color: #ffffff; }}
  .replay-state-paused {{ background: #e6eef5; color: {DARK_BLUE}; }}
  .replay-state-finished {{ background: {SPARK}; color: {DARK_BLUE}; }}
  .live-grid {{
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 0.75rem;
    margin: 0.35rem 0 0.75rem 0;
  }}
  div[data-testid="stSidebar"] [data-testid="stRadio"] label {{
    border-radius: 8px;
    padding: 0.28rem 0.45rem;
  }}
  div[data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) {{
    background: {WALMART_BLUE};
  }}
  div[data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) p,
  div[data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) div {{
    color: #ffffff !important;
  }}
  div[data-testid="stMain"] button[kind="primary"] {{
    background: {WALMART_BLUE};
    border: 1px solid {WALMART_BLUE};
    color: #ffffff;
  }}
  div[data-testid="stMain"] button[kind="secondary"] {{
    background: #ffffff;
    border: 1px solid #d5e3f0;
    color: {DARK_BLUE};
  }}
  @media (max-width: 800px) {{
    .live-grid {{ grid-template-columns: 1fr; }}
  }}
  @media (max-width: 1200px) {{
    .kpi-grid {{ grid-template-columns: repeat(3, minmax(0, 1fr)); }}
  }}
  @media (max-width: 700px) {{
    .kpi-grid {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
    .brand-title {{ font-size: 1.55rem; }}
  }}
</style>
        """
    )


def render_header() -> None:
    st.html('<div class="brand-stripe"></div>')
    if LOGO_FILE.exists():
        logo_col, text_col = st.columns([1, 3.2], vertical_alignment="center")
        with logo_col:
            st.image(str(LOGO_FILE), width=250)
        with text_col:
            st.html(
                """
<div class="brand-copy">
  <p class="brand-kicker">Central Florida e-commerce · 2023</p>
  <h1 class="brand-title">Walmart Delivery Missing Items &amp; Fraud Detection</h1>
  <p class="brand-sub">Exploratory analysis of missing items to flag possible theft, fulfillment gaps, and high-risk drivers or customers. Unofficial portfolio project — not affiliated with Walmart.</p>
</div>
                """
            )
    else:
        st.html(
            """
<div class="brand-copy">
  <h1 class="brand-title">Walmart Delivery Missing Items &amp; Fraud Detection</h1>
</div>
            """
            )


_DELTA_CLASS = {
    "up": "kpi-delta-up",
    "down": "kpi-delta-down",
    "up-bad": "kpi-delta-up-bad",
    "down-good": "kpi-delta-down-good",
    "flat": "kpi-delta-flat",
}


def render_kpi_cards(cards: list[tuple]) -> None:
    """cards: label, value, note, note style, optional delta text, delta style."""
    parts: list[str] = []
    for index, card in enumerate(cards):
        label, value, note, kind = card[:4]
        delta_text = card[4] if len(card) > 4 else None
        delta_kind = card[5] if len(card) > 5 else "flat"
        accent = " kpi-card-spark" if index % 2 else ""
        extra = ""
        if delta_text:
            css = _DELTA_CLASS.get(str(delta_kind), "kpi-delta-flat")
            extra += f'<div class="kpi-delta {css}">{html.escape(str(delta_text))}</div>'
        if note:
            note_css = "kpi-pill" if kind == "pill" else "kpi-note"
            extra += f'<div class="{note_css}">{html.escape(note)}</div>'
        parts.append(
            f'<article class="kpi-card{accent}">'
            f'<div class="kpi-label">{html.escape(label)}</div>'
            f'<div class="kpi-value">{html.escape(value)}</div>'
            f"{extra}</article>"
        )
    st.html(f'<div class="kpi-grid">{"".join(parts)}</div>')


def period_start(dates: pd.Series, grain: str) -> pd.Series:
    if grain == "Day":
        return dates.dt.normalize()
    if grain == "Week":
        return dates.dt.to_period("W-SUN").dt.start_time
    return dates.dt.to_period("M").dt.to_timestamp()


def period_label(start: pd.Timestamp, grain: str) -> str:
    start = pd.Timestamp(start)
    if grain == "Day":
        return f"{start.strftime('%b')} {start.day}, {start.year}"
    if grain == "Week":
        return f"Week of {start.strftime('%b')} {start.day}, {start.year}"
    return f"{start.strftime('%B')} {start.year}"


def kpi_snapshot(df: pd.DataFrame) -> dict[str, float]:
    n_orders = int(len(df))
    n_defective = int(df["has_missing"].sum()) if n_orders else 0
    n_missing = int(df["items_missing"].sum()) if n_orders else 0
    pct = n_defective / n_orders * 100 if n_orders else 0.0
    avg = float(df.loc[df["has_missing"], "items_missing"].mean()) if n_defective else 0.0
    products = stacked_missing_products(df)
    median_price = float(products["price"].median()) if not products.empty else float("nan")
    order_value = float(df["order_amount"].sum()) if n_orders else 0.0
    return {
        "orders": n_orders,
        "defective": n_defective,
        "missing_items": n_missing,
        "pct": pct,
        "avg": avg,
        "median_price": median_price,
        "order_value": order_value,
    }


def _delta_kind(diff: float, inverse: bool) -> str:
    if abs(diff) < 1e-9:
        return "flat"
    if diff > 0:
        return "up-bad" if inverse else "up"
    return "down-good" if inverse else "down"


def format_delta(
    current: float,
    previous: float | None,
    *,
    inverse: bool,
    grain: str,
    style: str,
) -> tuple[str, str]:
    """style is count, decimal, money, or price."""
    word = {"Day": "day", "Week": "week", "Month": "month"}[grain]
    if previous is None or (isinstance(previous, float) and pd.isna(previous)):
        return f"First {word} in view", "flat"
    if pd.isna(current):
        return f"No price this {word}", "flat"
    diff = float(current) - float(previous)
    kind = _delta_kind(diff, inverse)
    if kind == "flat":
        return f"No change vs prior {word}", "flat"
    arrow = "▲" if diff > 0 else "▼"
    magnitude = abs(diff)
    if style == "count":
        body = f"{magnitude:,.0f}"
    elif style == "decimal":
        body = f"{magnitude:.2f}"
    elif style == "price":
        body = f"${magnitude:,.2f}"
    elif magnitude >= 1_000_000:
        body = f"${magnitude / 1_000_000:.2f}M"
    elif magnitude >= 10_000:
        body = f"${magnitude / 1_000:.1f}K"
    elif magnitude >= 100:
        body = f"${magnitude:,.0f}"
    else:
        body = f"${magnitude:,.2f}"
    return f"{arrow} {body} vs prior {word}", kind


def render_period_kpis(view: pd.DataFrame) -> None:
    grain_col, which_col = st.columns([1.1, 1.5], vertical_alignment="bottom")
    grain = grain_col.radio(
        "KPI period",
        ["Day", "Week", "Month"],
        index=2,
        horizontal=True,
        key="kpi_grain",
    )
    period_values = period_start(view["date"], grain)
    periods = sorted(pd.Series(period_values.dropna().unique()))
    labels = [period_label(pd.Timestamp(period), grain) for period in periods]
    state_key = f"kpi_which_{grain}"
    if not labels:
        st.info("No dated orders in the current filters.")
        return
    if st.session_state.get(state_key) not in labels:
        st.session_state[state_key] = labels[-1]
    selected = which_col.selectbox("Which period", labels, key=state_key)
    chosen_index = labels.index(selected)
    chosen = periods[chosen_index]
    current_df = view.loc[period_values == chosen]
    previous_df = (
        view.loc[period_values == periods[chosen_index - 1]] if chosen_index else None
    )
    current = kpi_snapshot(current_df)
    previous = kpi_snapshot(previous_df) if previous_df is not None else None
    word = {"Day": "day", "Week": "week", "Month": "month"}[grain]
    if previous is None:
        compare = f"First {word} in the current filters."
    else:
        compare = f"Compared with {labels[chosen_index - 1]}."
    st.html(
        f'<p class="period-heading">{html.escape(selected)}</p>'
        f'<p class="period-note">{html.escape(compare)} '
        "Sidebar filters limit which orders fall in this period.</p>"
    )
    order_short, order_exact = compact_money(current["order_value"])
    median_label = (
        "—" if pd.isna(current["median_price"]) else f"${current['median_price']:,.2f}"
    )
    prev_orders = None if previous is None else previous["orders"]
    prev_defective = None if previous is None else previous["defective"]
    prev_missing = None if previous is None else previous["missing_items"]
    prev_avg = None if previous is None else previous["avg"]
    prev_median = None if previous is None else previous["median_price"]
    prev_value = None if previous is None else previous["order_value"]
    render_kpi_cards(
        [
            (
                "Orders",
                f"{int(current['orders']):,}",
                None,
                "",
                *format_delta(current["orders"], prev_orders, inverse=False, grain=grain, style="count"),
            ),
            (
                "Orders with missing items",
                f"{int(current['defective']):,}",
                f"{current['pct']:.1f}% of orders",
                "pill",
                *format_delta(
                    current["defective"], prev_defective, inverse=True, grain=grain, style="count"
                ),
            ),
            (
                "Missing items",
                f"{int(current['missing_items']):,}",
                None,
                "",
                *format_delta(
                    current["missing_items"], prev_missing, inverse=True, grain=grain, style="count"
                ),
            ),
            (
                "Avg missing per order",
                f"{current['avg']:.2f}",
                "Defective orders only",
                "muted",
                *format_delta(current["avg"], prev_avg, inverse=True, grain=grain, style="decimal"),
            ),
            (
                "Median item price",
                median_label,
                "Missing products",
                "muted",
                *format_delta(
                    current["median_price"], prev_median, inverse=False, grain=grain, style="price"
                ),
            ),
            (
                "Order value",
                order_short,
                order_exact,
                "muted",
                *format_delta(
                    current["order_value"], prev_value, inverse=False, grain=grain, style="money"
                ),
            ),
        ]
    )


def prepare_replay(view: pd.DataFrame) -> pd.DataFrame:
    clock = pd.to_datetime(view["delivery_hour"], format="%H:%M:%S", errors="coerce")
    timestamp = (
        view["date"]
        + pd.to_timedelta(clock.dt.hour.fillna(0), unit="h")
        + pd.to_timedelta(clock.dt.minute.fillna(0), unit="m")
        + pd.to_timedelta(clock.dt.second.fillna(0), unit="s")
    )
    return view.assign(_replay_ts=timestamp).sort_values(
        ["_replay_ts", "o.order_id"], kind="mergesort"
    )


def _format_replay_clock(ts: pd.Timestamp) -> str:
    ts = pd.Timestamp(ts)
    hour = ts.hour % 12 or 12
    suffix = "AM" if ts.hour < 12 else "PM"
    return f"{ts.strftime('%b')} {ts.day}, {ts.year} · {hour}:{ts.minute:02d} {suffix}"


def missing_counts_by_product(df: pd.DataFrame) -> pd.Series:
    """Count one missing item per filled product slot, up to items_missing.

    p1, p2, and p3 are the missing products on an order. Each counted slot
    adds one item under that product name, so the counts match items_missing
    instead of repeating the order total on every slot.
    """
    if df.empty:
        return pd.Series(dtype="int64")
    count = df["items_missing"].fillna(0).astype(int).clip(lower=0, upper=3)
    names: list[pd.Series] = []
    for slot, minimum in ((1, 1), (2, 2), (3, 3)):
        column = f"p{slot}.product_name"
        if column not in df.columns:
            continue
        name = df[column]
        keep = (count >= minimum) & name.notna()
        cleaned = name.loc[keep].astype(str).str.strip()
        cleaned = cleaned[~cleaned.isin(["", "nan", "None"])]
        names.append(cleaned)
    if not names:
        return pd.Series(dtype="int64")
    return pd.concat(names, ignore_index=True).value_counts()


def _ranked_missing(totals: pd.Series, top_n: int = 8) -> pd.Series:
    ranked = totals.sort_values(ascending=False).head(top_n)
    return ranked[ranked > 0].sort_values()


def _missing_bar_figure(ranked: pd.Series, title: str) -> go.Figure:
    fig = px.bar(
        ranked,
        x=ranked.values,
        y=ranked.index.astype(str),
        orientation="h",
        title=title,
        color_discrete_sequence=[WALMART_BLUE],
        text=ranked.values.astype(int),
    )
    fig.update_traces(textposition="outside", cliponaxis=False)
    fig = style_bar(fig, None)
    fig.update_layout(height=400, margin=dict(l=16, r=48, t=56, b=64))
    fig.update_yaxes(title="", automargin=True)
    fig.update_xaxes(title="Missing items", automargin=True, title_standoff=8)
    if int(ranked.max()) <= 12:
        fig.update_xaxes(dtick=1)
    return fig


def _render_missing_bars(container, totals: pd.Series, title: str, key: str) -> None:
    ranked = _ranked_missing(totals)
    if ranked.empty:
        container.info("No missing items in the orders replayed so far.")
        return
    container.plotly_chart(
        _missing_bar_figure(ranked, title),
        width="stretch",
        height=420,
        theme=None,
        key=key,
    )


def _cumulative_points(prefix: pd.DataFrame, column: str, max_points: int = 300) -> pd.DataFrame:
    cumulative = prefix[column].cumsum()
    count = len(prefix)
    if count <= max_points:
        index = np.arange(count)
    else:
        index = np.linspace(0, count - 1, max_points).astype(int)
        index[-1] = count - 1
        index = np.unique(index)
    return pd.DataFrame(
        {
            "time": prefix["_replay_ts"].iloc[index].to_numpy(),
            "value": cumulative.iloc[index].to_numpy(),
        }
    )


def _toggle_replay() -> None:
    """Flip play/pause before the script reruns, so the label updates immediately."""
    playing = bool(st.session_state.get("replay_playing", False))
    cursor = int(st.session_state.get("replay_cursor", 0))
    total = int(st.session_state.get("replay_total", 0))
    if (not playing) and total and cursor >= total:
        st.session_state["replay_cursor"] = 0
    st.session_state["replay_playing"] = not playing


def _reset_replay() -> None:
    st.session_state["replay_cursor"] = 0
    st.session_state["replay_playing"] = False


def _replay_signature(params: dict) -> tuple:
    return (
        tuple(sorted(params["regions"])),
        str(pd.Timestamp(params["start"]).date()),
        str(pd.Timestamp(params["end"]).date()),
        int(params["hour_range"][0]),
        int(params["hour_range"][1]),
        bool(params["only_missing"]),
    )


@st.fragment(run_every=1)
def live_feed_panel() -> None:
    """Replay filtered 2023 orders in chronological order."""
    params = st.session_state.get("replay_params")
    if not params or not DATA_FILE.exists():
        return
    signature = _replay_signature(params)
    if st.session_state.get("replay_applied_sig") != signature:
        st.session_state["replay_applied_sig"] = signature
        st.session_state["replay_cursor"] = 0
        st.session_state["replay_playing"] = False

    source = load_data(str(DATA_FILE))
    filtered = apply_filters(
        source,
        list(params["regions"]),
        params["start"],
        params["end"],
        tuple(params["hour_range"]),
        bool(params["only_missing"]),
    )
    replay = prepare_replay(filtered)
    total = len(replay)
    st.session_state["replay_total"] = total
    playing = bool(st.session_state.get("replay_playing", False))
    cursor = int(st.session_state.get("replay_cursor", 0))
    cursor = min(max(cursor, 0), total)
    banner_slot = st.empty()

    play_col, reset_col = st.columns(2, gap="small")
    play_col.button(
        "Pause" if playing else "Play",
        icon=":material/pause:" if playing else ":material/play_arrow:",
        type="primary",
        key="replay_play_pause",
        width="stretch",
        on_click=_toggle_replay,
    )
    reset_col.button(
        "Reset",
        icon=":material/restart_alt:",
        type="secondary",
        key="replay_reset",
        width="stretch",
        on_click=_reset_replay,
    )
    speed = int(
        st.selectbox(
            "Orders / sec",
            [1, 5, 10, 25, 50, 100, 250],
            index=4,
            key="replay_speed",
        )
    )
    if playing and cursor < total:
        cursor = min(total, cursor + speed)
    if cursor >= total and total:
        playing = False
    st.session_state["replay_playing"] = playing
    st.session_state["replay_cursor"] = cursor

    prefix = replay.iloc[:cursor]
    missing_so_far = int(prefix["items_missing"].sum()) if cursor else 0
    cost_so_far = float(prefix["missing_cost"].sum()) if cursor else 0.0
    cost_short, cost_exact = compact_money(cost_so_far)
    if cursor and total:
        as_of = _format_replay_clock(prefix["_replay_ts"].iloc[-1])
        status = f"As of {as_of} · {cursor:,} of {total:,} filtered orders"
    elif total:
        status = f"Paused at the start · {total:,} filtered orders ready"
    else:
        status = "No orders match the sidebar filters."
    if cursor >= total and total:
        status = f"Replay complete · {as_of} · {total:,} orders"
        replay_state = "Finished"
    elif playing:
        replay_state = "Running"
    else:
        replay_state = "Paused"
    state_class = {
        "Running": "replay-state-running",
        "Paused": "replay-state-paused",
        "Finished": "replay-state-finished",
    }[replay_state]
    if cursor and total:
        progress_label = as_of
    else:
        progress_label = "Not started"
    banner_slot.html(
        '<div class="live-banner">'
        '<div class="live-head">'
        '<div class="live-kicker">Simulated real-time replay of 2023 data</div>'
        f'<span class="replay-state {state_class}">{replay_state}</span>'
        "</div>"
        f'<div class="live-status">{html.escape(status)}</div>'
        "</div>"
    )
    st.progress(0.0 if not total else cursor / total, text=progress_label)
    st.html(
        '<div class="live-grid">'
        f'<article class="kpi-card"><div class="kpi-label">Missing items so far</div>'
        f'<div class="kpi-value">{missing_so_far:,}</div></article>'
        f'<article class="kpi-card kpi-card-spark"><div class="kpi-label">Cost of missing items</div>'
        f'<div class="kpi-value">{html.escape(cost_short)}</div>'
        + (
            f'<div class="kpi-note">{html.escape(cost_exact)}</div>'
            if cost_exact
            else ""
        )
        + "</article>"
        f'<article class="kpi-card"><div class="kpi-label">Orders arrived</div>'
        f'<div class="kpi-value">{cursor:,}</div></article>'
        "</div>"
    )
    st.caption(
        "Cost sums the unit prices in `p1.price`, `p2.price`, and `p3.price`, "
        "one price per missing item. Historical 2023 orders are played back in "
        "delivery order; nothing here is a live Walmart feed."
    )
    if cursor == 0:
        st.info("Press Play to replay filtered orders from the first delivery forward.")
        return

    series = _cumulative_points(prefix, "items_missing")
    fig_missing = px.line(
        series,
        x="time",
        y="value",
        markers=len(series) <= 40,
        title="Missing items over time",
        color_discrete_sequence=[WALMART_BLUE],
    )
    fig_missing.update_traces(line=dict(color=WALMART_BLUE, width=3))
    fig_missing.update_xaxes(title="")
    fig_missing = style_bar(fig_missing, "Running count")
    fig_missing.update_layout(
        height=360,
        margin=dict(l=78, r=24, t=56, b=64),
    )
    fig_missing.update_xaxes(automargin=True)
    fig_missing.update_yaxes(automargin=True, title_standoff=12)
    st.plotly_chart(
        fig_missing,
        width="stretch",
        height=380,
        theme=None,
        key="replay_missing_line",
    )

    driver_col, region_col = st.columns(2)
    _render_missing_bars(
        driver_col,
        prefix.groupby("driver_name")["items_missing"].sum(),
        "Missing items per driver",
        "replay_driver_bars",
    )
    _render_missing_bars(
        region_col,
        prefix.groupby("region")["items_missing"].sum(),
        "Missing items per region",
        "replay_region_bars",
    )
    _render_missing_bars(
        st,
        missing_counts_by_product(prefix),
        "Missing items per product",
        "replay_product_bars",
    )


def stacked_missing_products(df: pd.DataFrame) -> pd.DataFrame:
    """One row per missing product slot (p1, p2, p3) with a unit price."""
    frames = []
    for i in (1, 2, 3):
        part = df[["items_missing", f"p{i}.product_name", f"p{i}.category", f"p{i}.price"]].copy()
        part = part.rename(
            columns={
                f"p{i}.product_name": "product_name",
                f"p{i}.category": "category",
                f"p{i}.price": "price",
            }
        )
        part = part.dropna(subset=["product_name"])
        part["slot"] = f"p{i}"
        frames.append(part)
    if not frames:
        return pd.DataFrame(columns=["items_missing", "product_name", "category", "price", "slot"])
    return pd.concat(frames, ignore_index=True)


def correlation_frame(df: pd.DataFrame) -> pd.DataFrame:
    features = df[
        [
            "order_amount",
            "items_missing",
            "p1.price",
            "customer_age",
            "age",
            "trips",
            "delivery_hour_int",
            "driver_name",
            "customer_name",
            "p1.product_name",
            "region",
        ]
    ].copy()
    features = features.rename(columns={"delivery_hour_int": "delivery_hour"})
    features = features.dropna()
    features["driver"] = LabelEncoder().fit_transform(features["driver_name"].astype(str))
    features["customer"] = LabelEncoder().fit_transform(features["customer_name"].astype(str))
    features["product"] = LabelEncoder().fit_transform(features["p1.product_name"].astype(str))
    features["region"] = LabelEncoder().fit_transform(features["region"].astype(str))
    return features[
        [
            "order_amount",
            "items_missing",
            "p1.price",
            "customer_age",
            "age",
            "trips",
            "delivery_hour",
            "driver",
            "customer",
            "product",
            "region",
        ]
    ]


def main() -> None:
    st.set_page_config(
        page_title="Walmart Delivery Missing Items & Fraud Detection",
        page_icon="🛒",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    inject_styles()
    render_header()

    if not DATA_FILE.exists():
        missing_file_message()

    df = load_data(str(DATA_FILE))

    if LOGO_FILE.exists():
        st.sidebar.image(str(LOGO_FILE), width=168)
    st.sidebar.header("Sections")
    section = st.sidebar.radio(
        "Sections",
        [
            "Overview",
            "Data preview",
            "Hours & trend",
            "Drivers, customers & regions",
            "Products",
            "Correlation",
            "Insights",
        ],
        label_visibility="collapsed",
        key="nav_section",
    )
    st.sidebar.divider()
    st.sidebar.header("Filters")
    all_regions = sorted(df["region"].dropna().unique())
    regions = st.sidebar.multiselect("Region", all_regions, default=all_regions)
    min_date, max_date = df["date"].min().date(), df["date"].max().date()
    date_range = st.sidebar.date_input(
        "Date range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
    )
    if isinstance(date_range, tuple) and len(date_range) == 2:
        start_date, end_date = date_range
    else:
        start_date, end_date = min_date, max_date
    hour_range = st.sidebar.slider("Delivery hour", 0, 23, (0, 23))
    only_missing = st.sidebar.checkbox("Only orders with missing items", value=False)

    if not regions:
        st.warning("Select at least one region.")
        st.stop()

    view = apply_filters(df, regions, start_date, end_date, hour_range, only_missing)
    if view.empty:
        st.warning("No orders match the current filters.")
        st.stop()

    st.session_state["replay_params"] = {
        "regions": list(regions),
        "start": pd.Timestamp(start_date),
        "end": pd.Timestamp(end_date),
        "hour_range": (int(hour_range[0]), int(hour_range[1])),
        "only_missing": bool(only_missing),
    }

    n_orders = len(view)
    n_defective = int(view["has_missing"].sum())
    n_missing = int(view["items_missing"].sum())
    pct_defective = n_defective / n_orders * 100 if n_orders else 0
    avg_missing = (
        view.loc[view["has_missing"], "items_missing"].mean() if n_defective else 0
    )
    products = stacked_missing_products(view)
    median_price = products["price"].median() if not products.empty else np.nan

    if section == "Overview":
        render_period_kpis(view)
        live_feed_panel()

    elif section == "Data preview":
        st.subheader("Data preview")
        st.write(
            "Joined orders, drivers, customers, and missing-product details "
            f"({n_orders:,} rows in the current filter)."
        )
        preview_cols = [
            "date",
            "o.order_id",
            "order_amount",
            "region",
            "items_delivered",
            "items_missing",
            "delivery_hour",
            "driver_name",
            "customer_name",
            "p1.product_name",
            "p1.category",
            "p1.price",
        ]
        st.dataframe(
            view[preview_cols].head(50),
            width='stretch',
            hide_index=True,
        )
        st.caption(
            "Source file: `data/walmart-join-all-walmart-fraud-detection-QueryResult.csv` "
            "(SQL join used in the original notebook)."
        )

    elif section == "Hours & trend":
        left, right = st.columns(2)
        by_hour = (
            view.groupby("delivery_hour_int", dropna=True)["items_missing"]
            .sum()
            .reindex(range(24), fill_value=0)
            .reset_index()
        )
        by_hour["label"] = [HOUR_LABELS[h] for h in by_hour["delivery_hour_int"]]
        fig_hour = px.bar(
            by_hour,
            x="label",
            y="items_missing",
            title="Missing items by delivery hour",
            color_discrete_sequence=[WALMART_BLUE],
        )
        fig_hour.update_xaxes(title="")
        left.plotly_chart(style_bar(fig_hour, "Number of missing items"), width='stretch')
        left.caption(
            "Peaks in the early morning and late evening can point to restocking gaps, "
            "low staffing, or suspicious activity."
        )

        trend = (
            view.groupby(view["date"].dt.to_period("M"))["items_missing"]
            .sum()
            .reset_index()
        )
        trend["date"] = trend["date"].dt.to_timestamp()
        fig_trend = px.line(
            trend,
            x="date",
            y="items_missing",
            markers=True,
            title="Trend of missing items over time",
            color_discrete_sequence=[DARK_BLUE],
        )
        fig_trend.update_traces(
            line=dict(color=DARK_BLUE, width=3),
            marker=dict(color=SPARK, size=9, line=dict(color=WALMART_BLUE, width=1)),
        )
        fig_trend.update_xaxes(title="Month")
        right.plotly_chart(
            style_bar(fig_trend, "Number of missing items"),
            width='stretch',
        )
        right.caption(
            "Monthly totals swing up and down through 2023, which may reflect seasonality "
            "or changes in the fulfillment process."
        )

    elif section == "Drivers, customers & regions":
        c1, c2 = st.columns(2)
        top_drivers = (
            view.groupby("driver_name")["items_missing"]
            .sum()
            .sort_values(ascending=False)
            .head(10)
            .sort_values()
        )
        fig_drv = px.bar(
            top_drivers,
            x=top_drivers.values,
            y=top_drivers.index,
            orientation="h",
            title="Top 10 drivers with most missing items",
            color_discrete_sequence=[WALMART_BLUE],
            text=top_drivers.values.astype(int),
        )
        fig_drv.update_traces(textposition="outside")
        fig_drv.update_yaxes(title="")
        c1.plotly_chart(
            style_bar(fig_drv, "Number of missing items"),
            width='stretch',
        )
        c1.caption(
            "Recurring missing items on the same driver can be a fraud or handling signal."
        )

        default_driver = (
            top_drivers.index[-1] if len(top_drivers) else None
        )
        driver_names = sorted(view["driver_name"].dropna().unique())
        if default_driver and default_driver in driver_names:
            default_index = driver_names.index(default_driver)
        else:
            default_index = 0
        chosen = c2.selectbox(
            "Deliveries by region for a selected driver",
            driver_names,
            index=default_index,
        )
        drv = view[view["driver_name"] == chosen]["region"].value_counts().reset_index()
        drv.columns = ["region", "deliveries"]
        fig_drv_reg = px.bar(
            drv,
            x="region",
            y="deliveries",
            title=f"Deliveries by region for {chosen}",
            color_discrete_sequence=[WALMART_BLUE],
        )
        c2.plotly_chart(style_bar(fig_drv_reg, "Number of deliveries"), width='stretch')

        c3, c4 = st.columns(2)
        by_region = (
            view.groupby("region")["items_missing"].sum().sort_values(ascending=False).reset_index()
        )
        fig_reg = px.bar(
            by_region,
            x="region",
            y="items_missing",
            title="Missing items by region",
            color_discrete_sequence=[DARK_BLUE],
            text="items_missing",
        )
        fig_reg.update_traces(textposition="outside")
        fig_reg.update_xaxes(title="")
        c3.plotly_chart(style_bar(fig_reg, "Number of missing items"), width='stretch')

        top_cust = (
            view.groupby("customer_name")["items_missing"]
            .sum()
            .sort_values(ascending=False)
            .head(10)
            .sort_values()
        )
        fig_cust = px.bar(
            top_cust,
            x=top_cust.values,
            y=top_cust.index,
            orientation="h",
            title="Top 10 customers with most missing items",
            color_discrete_sequence=[SPARK],
            text=top_cust.values.astype(int),
        )
        fig_cust.update_traces(textposition="outside")
        fig_cust.update_yaxes(title="")
        c4.plotly_chart(
            style_bar(fig_cust, "Number of missing items"),
            width='stretch',
        )
        c4.caption(
            "Customers who repeatedly report missing items may deserve a closer review."
        )

    elif section == "Products":
        if products.empty:
            st.info("No missing-product details in the current filter.")
        else:
            # The notebook multiplies items_missing * unit price per slot; do the same.
            priced = products.copy()
            priced["loss"] = priced["items_missing"] * priced["price"]
            by_cat = (
                priced.groupby("category", dropna=False)
                .agg(missing_items=("items_missing", "sum"), total_loss=("loss", "sum"))
                .sort_values("missing_items", ascending=False)
                .reset_index()
            )
            p1, p2 = st.columns(2)
            fig_cat = px.bar(
                by_cat,
                x="category",
                y="missing_items",
                title="Missing items by product category",
                color_discrete_sequence=[WALMART_BLUE],
                text="missing_items",
            )
            fig_cat.update_traces(textposition="outside")
            fig_cat.update_xaxes(title="Product category", tickangle=-30)
            p1.plotly_chart(style_bar(fig_cat, "Number of missing items"), width='stretch')

            fig_cat_val = px.bar(
                by_cat,
                x="category",
                y="missing_items",
                title="Missing items by category, with estimated loss",
                color_discrete_sequence=[SPARK],
                text=by_cat["total_loss"].map(lambda v: f"${v:,.0f}"),
            )
            fig_cat_val.update_traces(textposition="outside")
            fig_cat_val.update_xaxes(title="Product category", tickangle=-30)
            p2.plotly_chart(
                style_bar(fig_cat_val, "Number of missing items"),
                width='stretch',
            )
            p2.caption("Blue labels in the notebook are shown here as dollar amounts on the bars.")

            top_prod = (
                priced.groupby("product_name")
                .agg(
                    missing_items=("items_missing", "sum"),
                    unit_price=("price", "first"),
                )
                .sort_values("missing_items", ascending=False)
                .head(10)
                .sort_values("missing_items")
                .reset_index()
            )
            p3, p4 = st.columns(2)
            fig_prod = px.bar(
                top_prod,
                x="missing_items",
                y="product_name",
                orientation="h",
                title="Top 10 most missing items by product name",
                color_discrete_sequence=[WALMART_BLUE],
                text="missing_items",
            )
            fig_prod.update_traces(textposition="outside")
            fig_prod.update_yaxes(title="")
            p3.plotly_chart(
                style_bar(fig_prod, "Number of missing items"),
                width='stretch',
            )

            fig_prod_price = px.bar(
                top_prod,
                x="missing_items",
                y="product_name",
                orientation="h",
                title="Top 10 most missing items with unit price",
                color_discrete_sequence=[WALMART_BLUE],
                text=top_prod["unit_price"].map(lambda v: f"${v:.2f}"),
            )
            fig_prod_price.update_traces(textposition="outside", textfont_color=DARK_BLUE)
            fig_prod_price.update_yaxes(title="")
            p4.plotly_chart(
                style_bar(fig_prod_price, "Number of missing items"),
                width='stretch',
            )
            st.caption(
                "Pantry and perishable groceries often dominate the missing-item list, "
                "which points to forecasting and fulfillment gaps as well as possible theft."
            )

    elif section == "Correlation":
        st.write(
            "The notebook did not train a predictive model. It encoded categorical fields "
            "with `LabelEncoder` and plotted a correlation heatmap to look for relationships "
            "with `items_missing`."
        )
        feat = correlation_frame(view)
        if feat.empty or len(feat) < 3:
            st.info("Not enough complete rows to compute the correlation heatmap.")
        else:
            corr = feat.corr()
            fig_hm = px.imshow(
                corr,
                text_auto=".2f",
                color_continuous_scale=[
                    [0.0, DARK_BLUE],
                    [0.5, "#F4F6F8"],
                    [1.0, SPARK],
                ],
                zmin=-1,
                zmax=1,
                aspect="auto",
                title="Correlation heatmap: features vs missing items",
            )
            fig_hm.update_layout(
                margin=dict(l=10, r=10, t=56, b=10),
                height=560,
                font=dict(color=DARK_BLUE, family="Arial, sans-serif"),
                title_font=dict(size=18, color=DARK_BLUE),
                paper_bgcolor="white",
                plot_bgcolor="white",
            )
            st.plotly_chart(fig_hm, width='stretch')
            st.caption(f"Computed on {len(feat):,} rows with complete p1 product and price data.")
            st.markdown(
                """
**How to read this (from the original analysis):**

- **Driver age** often has a modest negative relationship with missing items, which may mean
  more experienced drivers handle orders more carefully.
- **Product price (`p1.price`)** may be lower among frequently missing supermarket items.
- **Region and delivery hour** usually show little linear correlation with missing items,
  so timing and location may matter more as operational context than as a straight-line effect.
"""
            )

    elif section == "Insights":
        st.subheader("Findings")
        st.markdown(
            f"""
- **Peak-hour risk.** Missing items concentrate in the early morning and late evening,
  which can reflect restocking, low staffing, or suspicious activity.
- **About {pct_defective:.1f}% of orders** in the current filter are missing at least one item
  ({n_defective:,} of {n_orders:,}). Defective orders average about **{avg_missing:.1f} missing item**.
- **Low-cost products** are hit most often. The median unit price among missing products is
  **{"—" if pd.isna(median_price) else f"${median_price:,.2f}"}**. High-value electronics appear
  less often but matter more in dollar terms.
- **Perishables and pantry items** (and products such as coffee, cheese, and bacon in the
  original charts) dominate the missing-item counts, pointing to forecasting and supply-chain gaps.
- **Drivers and customers** with repeated missing-item reports are useful investigation leads.
  Region totals alone did not line up with any single driver's delivery map in the original study.
"""
        )
        st.subheader("Data gaps")
        st.markdown(
            """
The source tables describe orders, drivers, customers, and reported missing items, but they
do not include store stock levels or what was actually loaded onto the truck. Those fields
would help show *when* and *where* an item was lost.
"""
        )
        st.subheader("Recommendations")
        st.markdown(
            """
- **Review inventory management** for products that go missing often, especially perishables.
- **Improve demand forecasting** to reduce stockouts during peak hours.
- Monitor drivers and customers with repeated missing-item incidents for possible fraud.
"""
        )


if __name__ == "__main__":
    main()
