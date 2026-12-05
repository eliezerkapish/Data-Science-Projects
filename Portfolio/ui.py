"""Shared layout for the portfolio pages."""

from __future__ import annotations

import html
import sys
from pathlib import Path

import streamlit as st

PORTFOLIO_DIR = Path(__file__).resolve().parent
if str(PORTFOLIO_DIR) not in sys.path:
    sys.path.insert(0, str(PORTFOLIO_DIR))


def inject_styles() -> None:
    st.html(
        """
<style>
  .stApp { background: #f6f4f1; }
  header[data-testid="stHeader"] { background: transparent; }
  .hero-kicker {
    margin: 0;
    color: #8a6432;
    font-size: 0.78rem;
    font-weight: 700;
    letter-spacing: 0.12em;
    text-transform: uppercase;
  }
  .hero-role {
    margin: 0.15rem 0 0.6rem 0;
    color: #1f4e79;
    font-size: 1.25rem;
    font-weight: 600;
  }
  .lede {
    max-width: 42rem;
    color: #243140;
    font-size: 1.05rem;
    line-height: 1.55;
  }
  .card-grid {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 0.8rem;
    margin: 1.1rem 0 0.4rem 0;
  }
  .card {
    background: #ffffff;
    border: 1px solid #e6dfd6;
    border-top: 4px solid #1f4e79;
    border-radius: 12px;
    padding: 0.95rem 1rem 1rem;
    min-height: 9.5rem;
  }
  .card h3 {
    margin: 0 0 0.35rem 0;
    color: #13293d;
    font-size: 1.05rem;
  }
  .card p {
    margin: 0;
    color: #3d4c5c;
    line-height: 1.45;
    font-size: 0.95rem;
  }
  .pills { display: flex; flex-wrap: wrap; gap: 0.4rem; margin: 0.3rem 0 0.8rem 0; }
  .pill {
    background: #eef3f8;
    color: #1f4e79;
    border-radius: 999px;
    padding: 0.18rem 0.6rem;
    font-size: 0.8rem;
    font-weight: 600;
  }
  .project-kicker {
    margin: 0 0 0.15rem 0;
    color: #8a6432;
    font-size: 0.78rem;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
  }
  @media (max-width: 900px) {
    .card-grid { grid-template-columns: 1fr; }
  }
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
