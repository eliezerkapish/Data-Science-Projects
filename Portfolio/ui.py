"""Shared layout for the portfolio pages."""

from __future__ import annotations

import html
import sys
from pathlib import Path

import streamlit as st

PORTFOLIO_DIR = Path(__file__).resolve().parent
if str(PORTFOLIO_DIR) not in sys.path:
    sys.path.insert(0, str(PORTFOLIO_DIR))

# EL.AI palette. Coral is the primary accent; teal is the secondary accent.
# Bright coral is reserved for large fills. Small text uses the deeper coral
# or teal so it stays readable on the sage canvas.
SAGE = "#E8EFEA"
SAGE_CARD = "#F7FAF8"
SAGE_LINE = "#D0DBD4"
INK = "#1E2322"
INK_SOFT = "#2C3533"
MUTED = "#4A5753"
CORAL = "#E57A56"
CORAL_DEEP = "#A3472C"
CORAL_HOVER = "#D06848"
TEAL = "#266558"
TEAL_INK = "#1B4A40"
TEAL_WASH = "#D5E4DE"
HIGHLIGHT = "#F6D3C6"
CHARCOAL = "#242629"
SIDEBAR_TEXT = "#F4F1EC"
SIDEBAR_MUTED = "#E7E4DE"
SIDEBAR_ELEVATED = "#2E3238"

SENTIMENT_COLORS = {
    "Positive": TEAL,
    "Neutral": "#6B5640",
    "Negative": "#A33B32",
}


def inject_styles() -> None:
    st.html(
        f"""
<style>
  [data-testid="stAppViewContainer"] {{
    background-color: {SAGE} !important;
    background-image: radial-gradient(rgba(30, 35, 34, 0.075) 1px, transparent 1px) !important;
    background-size: 18px 18px !important;
  }}
  [data-testid="stMain"],
  [data-testid="stMainBlockContainer"],
  [data-testid="stBottom"] {{
    background: transparent !important;
  }}
  header[data-testid="stHeader"] {{
    background: transparent !important;
  }}
  section[data-testid="stSidebar"] {{
    background-color: {CHARCOAL} !important;
    background-image: radial-gradient(rgba(244, 241, 236, 0.09) 1px, transparent 1px) !important;
    background-size: 16px 16px !important;
  }}
  [data-testid="stSidebarContent"] {{
    background: transparent !important;
  }}

  /* Section labels (Home, Data Science, Artificial Intelligence) sit above
     the page links. The arrow stays visible so expand/collapse is obvious. */
  [data-testid="stNavSectionHeader"] {{
    font-size: 1.15rem !important;
    font-weight: 800 !important;
    color: {SIDEBAR_TEXT} !important;
    letter-spacing: 0.012em;
    line-height: 1.25 !important;
    margin-top: 0.95rem !important;
    margin-bottom: 0.4rem !important;
  }}
  [data-testid="stNavSectionHeader"] > span,
  [data-testid="stNavSectionHeader"] > span * {{
    font-size: 1.15rem !important;
    font-weight: 800 !important;
    color: {SIDEBAR_TEXT} !important;
    letter-spacing: 0.012em !important;
  }}
  [data-testid="stNavSectionHeader"] > div {{
    visibility: visible !important;
    opacity: 1 !important;
    color: {CORAL} !important;
  }}
  [data-testid="stNavSectionHeader"] > div,
  [data-testid="stNavSectionHeader"] > div * {{
    color: {CORAL} !important;
    fill: {CORAL} !important;
  }}
  a[data-testid="stSidebarNavLink"] {{
    color: {SIDEBAR_MUTED} !important;
    border-radius: 8px !important;
  }}
  a[data-testid="stSidebarNavLink"] span {{
    font-size: 0.95rem !important;
    font-weight: 500 !important;
    color: {SIDEBAR_MUTED} !important;
  }}
  a[data-testid="stSidebarNavLink"]:hover {{
    background-color: {SIDEBAR_ELEVATED} !important;
  }}
  a[data-testid="stSidebarNavLink"]:hover span {{
    color: {SIDEBAR_TEXT} !important;
  }}
  a[data-testid="stSidebarNavLink"][aria-current="page"] {{
    background-color: rgba(229, 122, 86, 0.18) !important;
    box-shadow: inset 3px 0 0 {CORAL} !important;
  }}
  a[data-testid="stSidebarNavLink"][aria-current="page"] span {{
    color: {SIDEBAR_TEXT} !important;
    font-weight: 700 !important;
  }}

  .hero-kicker,
  .project-kicker {{
    display: inline-block;
    margin: 0 0 0.75rem 0;
    background: {CORAL};
    color: {INK};
    font-size: 0.78rem;
    font-weight: 800;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    padding: 0.4rem 0.72rem;
    border-radius: 2px;
    line-height: 1.2;
  }}
  .hero-role {{
    margin: 0.15rem 0 0.65rem 0;
    color: {TEAL};
    font-size: 1.28rem;
    font-weight: 700;
  }}
  .lede {{
    max-width: 42rem;
    color: {INK_SOFT};
    font-size: 1.05rem;
    line-height: 1.55;
  }}
  .card-grid {{
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 0.8rem;
    margin: 1.1rem 0 0.4rem 0;
  }}
  .card {{
    background: {SAGE_CARD};
    border: 1px solid {SAGE_LINE};
    border-top: 4px solid {CORAL};
    border-radius: 12px;
    padding: 0.95rem 1rem 1rem;
    min-height: 9.5rem;
  }}
  .card h3 {{
    margin: 0 0 0.35rem 0;
    color: {INK};
    font-size: 1.05rem;
  }}
  .card p {{
    margin: 0;
    color: {INK_SOFT};
    line-height: 1.45;
    font-size: 0.95rem;
  }}
  .answer-card {{
    border-top-color: {TEAL};
  }}
  .pills {{
    display: flex;
    flex-wrap: wrap;
    gap: 0.4rem;
    margin: 0.3rem 0 0.8rem 0;
  }}
  .pill {{
    display: inline-block;
    background: {TEAL};
    color: #F7FAF8;
    border-radius: 999px;
    padding: 0.2rem 0.65rem;
    font-size: 0.8rem;
    font-weight: 700;
    white-space: nowrap;
    vertical-align: baseline;
  }}
  .muted {{
    color: {MUTED};
  }}
  .term-hit {{
    background: {HIGHLIGHT};
    color: {INK};
    padding: 0 2px;
    border-radius: 3px;
  }}
  .score-value {{
    color: {CORAL_DEEP};
    font-weight: 700;
  }}
  .score-track {{
    background: {TEAL_WASH};
    border-radius: 999px;
    height: 8px;
    margin: 0.35rem 0 0.65rem 0;
  }}
  .score-fill {{
    background: {TEAL};
    height: 8px;
    border-radius: 999px;
  }}

  [data-testid="stBaseButton-primary"],
  [data-testid="stBaseLinkButton-primary"] {{
    background-color: {CORAL} !important;
    border: 1px solid {CORAL_HOVER} !important;
    color: {INK} !important;
  }}
  [data-testid="stBaseButton-primary"] *,
  [data-testid="stBaseLinkButton-primary"] * {{
    color: {INK} !important;
  }}
  [data-testid="stBaseButton-primary"]:hover,
  [data-testid="stBaseLinkButton-primary"]:hover {{
    background-color: {CORAL_HOVER} !important;
    border-color: {CORAL_DEEP} !important;
    color: {INK} !important;
  }}
  [data-testid="stBaseButton-secondary"],
  [data-testid="stBaseLinkButton-secondary"] {{
    background-color: {SAGE_CARD} !important;
    border: 1px solid {TEAL} !important;
    color: {TEAL_INK} !important;
  }}
  [data-testid="stBaseButton-secondary"] *,
  [data-testid="stBaseLinkButton-secondary"] * {{
    color: {TEAL_INK} !important;
  }}
  [data-testid="stMetric"] {{
    background: {SAGE_CARD};
    border: 1px solid {SAGE_LINE};
    border-top: 3px solid {TEAL};
    border-radius: 10px;
    padding: 0.55rem 0.75rem 0.45rem;
  }}
  [data-testid="stMetricLabel"],
  [data-testid="stMetricLabel"] * {{
    color: {MUTED} !important;
  }}
  [data-testid="stMetricValue"],
  [data-testid="stMetricValue"] * {{
    color: {INK} !important;
  }}
  a[data-testid="stPageLink"] {{
    color: {TEAL_INK};
  }}

  @media (max-width: 900px) {{
    .card-grid {{ grid-template-columns: 1fr; }}
  }}
</style>
        """
    )


def render_project(
    *,
    kicker: str,
    title: str,
    summary: str,
    tools: list[str],
    links: list[tuple[str, str]],
    bullets: list[str] | None = None,
) -> None:
    st.html(f'<p class="project-kicker">{html.escape(kicker)}</p>')
    st.title(title)
    st.markdown(summary)
    if tools:
        pills = "".join(f'<span class="pill">{html.escape(tool)}</span>' for tool in tools)
        st.html(f'<div class="pills">{pills}</div>')
    if bullets:
        st.markdown("\n".join(f"- {item}" for item in bullets))
    if links:
        columns = st.columns(len(links))
        for index, (column, (label, url)) in enumerate(zip(columns, links)):
            column.link_button(
                label,
                url,
                type="primary" if index == 0 else "secondary",
                width="stretch",
            )
    st.caption("Written from the public repository. No results were added beyond what that repo shows.")
