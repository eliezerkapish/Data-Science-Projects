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
  .stTabs [data-baseweb="tab-list"] {{
    gap: 0.15rem;
    border-bottom: 2px solid #d5e3f0;
  }}
  .stTabs [data-baseweb="tab"] {{
    color: {DARK_BLUE};
    font-weight: 600;
  }}
  .stTabs [aria-selected="true"] {{
    color: {WALMART_BLUE} !important;
  }}
  .stTabs [data-baseweb="tab-highlight"] {{
    background-color: {SPARK} !important;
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
  <h1 class="brand-title">Walmart Missing-Items &amp; Fraud Signals</h1>
  <p class="brand-sub">Exploratory analysis of missing items to flag possible theft, fulfillment gaps, and high-risk drivers or customers. Unofficial portfolio project — not affiliated with Walmart.</p>
</div>
                """
            )
    else:
        st.html(
            """
<div class="brand-copy">
  <h1 class="brand-title">Walmart Missing-Items &amp; Fraud Signals</h1>
</div>
            """
        )
    if LOGO_FILE.exists():
        st.sidebar.image(str(LOGO_FILE), width=180)


def render_kpi_cards(cards: list[tuple[str, str, str | None, str]]) -> None:
    """cards: label, value, optional note, note style ('pill', 'muted', or '')."""
    parts: list[str] = []
    for index, (label, value, note, kind) in enumerate(cards):
        accent = " kpi-card-spark" if index % 2 else ""
        note_html = ""
        if note:
            css = "kpi-pill" if kind == "pill" else "kpi-note"
            note_html = f'<div class="{css}">{html.escape(note)}</div>'
        parts.append(
            f'<article class="kpi-card{accent}">'
            f'<div class="kpi-label">{html.escape(label)}</div>'
            f'<div class="kpi-value">{html.escape(value)}</div>'
            f"{note_html}</article>"
        )
    st.html(f'<div class="kpi-grid">{"".join(parts)}</div>')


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
        page_title="Walmart Missing-Items Analysis",
        page_icon="🛒",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    inject_styles()
    render_header()

    if not DATA_FILE.exists():
        missing_file_message()

    df = load_data(str(DATA_FILE))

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

    n_orders = len(view)
    n_defective = int(view["has_missing"].sum())
    n_missing = int(view["items_missing"].sum())
    pct_defective = n_defective / n_orders * 100 if n_orders else 0
    avg_missing = (
        view.loc[view["has_missing"], "items_missing"].mean() if n_defective else 0
    )
    products = stacked_missing_products(view)
    median_price = products["price"].median() if not products.empty else np.nan
    order_value = float(view["order_amount"].sum())
    order_value_short, order_value_exact = compact_money(order_value)
    median_label = "—" if pd.isna(median_price) else f"${median_price:,.2f}"

    overview, preview, hours, people, products_tab, corr_tab, insights = st.tabs(
        [
            "Overview",
            "Data preview",
            "Hours & trend",
            "Drivers, customers & regions",
            "Products",
            "Correlation",
            "Insights",
        ]
    )

    with overview:
        render_kpi_cards(
            [
                ("Orders", f"{n_orders:,}", None, ""),
                (
                    "Orders with missing items",
                    f"{n_defective:,}",
                    f"{pct_defective:.1f}% of orders",
                    "pill",
                ),
                ("Missing items", f"{n_missing:,}", None, ""),
                (
                    "Avg missing per order",
                    f"{avg_missing:.2f}",
                    "Defective orders only",
                    "muted",
                ),
                ("Median item price", median_label, "Missing products", "muted"),
                ("Order value", order_value_short, order_value_exact, "muted"),
            ]
        )

    with preview:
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

    with hours:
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

    with people:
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

    with products_tab:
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

    with corr_tab:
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

    with insights:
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
