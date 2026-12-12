import sys
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ui import SENTIMENT_COLORS, render_project

NOTEBOOK_URL = (
    "https://github.com/eliezerkapish/Generative-AI-Projects/blob/main/"
    "Sentiment_Analysis/Sentiment_Analysis_with_Transformers.ipynb"
)

SAMPLES = {
    "Positive": (
        "A wonderful film from start to finish. The performances are superb, the "
        "story is gripping, and the ending left me smiling. Highly recommended."
    ),
    "Negative": (
        "A dull and disappointing movie. The plot goes nowhere, the acting is flat, "
        "and I nearly walked out halfway through. A complete waste of time."
    ),
    "Mixed": (
        "The cinematography is beautiful and the lead actor is excellent, but the "
        "script is weak and the pacing drags in the second half."
    ),
    "Neutral": (
        "The movie runs for 112 minutes and was released in theaters in the summer "
        "of 2019."
    ),
}

LABEL_COLORS = SENTIMENT_COLORS


@st.cache_resource
def load_analyzer() -> SentimentIntensityAnalyzer:
    return SentimentIntensityAnalyzer()


def classify(compound: float) -> str:
    # Standard VADER thresholds on the compound score.
    if compound >= 0.05:
        return "Positive"
    if compound <= -0.05:
        return "Negative"
    return "Neutral"


def load_sample() -> None:
    st.session_state["sentiment_text"] = SAMPLES[st.session_state["sentiment_sample"]]


render_project(
    kicker="Artificial Intelligence",
    title="Sentiment analysis with DistilBERT",
    summary=(
        "Fine-tuning notebook in Generative-AI-Projects. It loads the IMDB dataset, "
        "tokenizes text with `distilbert-base-uncased`, and trains "
        "`AutoModelForSequenceClassification` through the Hugging Face `Trainer`. "
        "The notebook’s own concept list names tokenization, pre-trained models, "
        "fine-tuning, and inference. A second notebook in the same folder repeats "
        "the same steps."
    ),
    tools=["transformers", "datasets", "PyTorch", "DistilBERT", "VADER (live demo)"],
    links=[("Notebook", NOTEBOOK_URL)],
)
st.caption(
    "The live demo below runs VADER, a small rule-based lexicon model, for instant "
    "inference within the free-tier memory limits. The linked notebook shows the "
    "DistilBERT fine-tuning pipeline."
)

analyzer = load_analyzer()

single_tab, batch_tab = st.tabs(["Single review", "Batch analysis"])

with single_tab:
    st.session_state.setdefault("sentiment_sample", "Positive")
    st.session_state.setdefault("sentiment_text", SAMPLES["Positive"])

    st.radio(
        "Sample review",
        list(SAMPLES),
        horizontal=True,
        key="sentiment_sample",
        on_change=load_sample,
    )
    text = st.text_area(
        "Review text",
        key="sentiment_text",
        height=120,
        placeholder="Type or paste a review, or pick a sample above.",
    )

    if not text.strip():
        st.info("Enter some text to score.")
    else:
        scores = analyzer.polarity_scores(text)
        label = classify(scores["compound"])
        color = LABEL_COLORS[label]

        left, right = st.columns([1, 2], gap="large")
        with left:
            st.html(
                f'<div class="card" style="min-height:auto;border-top-color:{color}">'
                f'<p class="muted" style="margin:0;font-size:0.9rem">Overall sentiment</p>'
                f'<h3 style="color:{color};font-size:1.8rem;margin:0.1rem 0 0.2rem 0">{label}</h3>'
                f'<p style="margin:0">Compound score: <b>{scores["compound"]:+.3f}</b></p>'
                f'<p class="muted" style="margin:0;font-size:0.85rem">Range: -1 to +1</p></div>'
            )
        with right:
            m1, m2, m3 = st.columns(3)
            m1.metric("Positive", f"{scores['pos']:.1%}")
            m2.metric("Neutral", f"{scores['neu']:.1%}")
            m3.metric("Negative", f"{scores['neg']:.1%}")
            order = ["Positive", "Neutral", "Negative"]
            breakdown = pd.DataFrame(
                {"Component": order, "Share": [scores["pos"], scores["neu"], scores["neg"]]}
            )
            chart = (
                alt.Chart(breakdown)
                .mark_bar(cornerRadiusEnd=4)
                .encode(
                    x=alt.X("Share:Q", scale=alt.Scale(domain=[0, 1]), axis=alt.Axis(format="%")),
                    y=alt.Y("Component:N", sort=order, title=None),
                    color=alt.Color(
                        "Component:N",
                        scale=alt.Scale(domain=order, range=[LABEL_COLORS[k] for k in order]),
                        legend=None,
                    ),
                    tooltip=["Component", alt.Tooltip("Share:Q", format=".1%")],
                )
                .properties(height=156, background="transparent")
                .configure_axis(
                    labelColor="#1E2322",
                    titleColor="#1E2322",
                    gridColor="#D0DBD4",
                    domainColor="#C5D1CA",
                    tickColor="#C5D1CA",
                )
                .configure_view(stroke=None)
            )
            st.altair_chart(chart, width="stretch")
        st.caption(
            "Positive, neutral, and negative are the shares of the text's words in each "
            "category. The compound score combines them into one value: Positive at "
            "+0.05 or above, Negative at -0.05 or below, Neutral in between."
        )

with batch_tab:
    st.caption("Paste one review per line.")
    batch_text = st.text_area(
        "Reviews",
        value="\n".join(SAMPLES.values()),
        height=160,
        key="sentiment_batch",
        label_visibility="collapsed",
    )
    lines = [line.strip() for line in batch_text.splitlines() if line.strip()]
    if not lines:
        st.info("Add at least one line to score.")
    else:
        rows = []
        for line in lines:
            s = analyzer.polarity_scores(line)
            rows.append(
                {
                    "Review": line,
                    "Sentiment": classify(s["compound"]),
                    "Compound": round(s["compound"], 4),
                    "Positive": s["pos"],
                    "Neutral": s["neu"],
                    "Negative": s["neg"],
                }
            )
        table = pd.DataFrame(rows)
        counts = table["Sentiment"].value_counts()
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Reviews", len(table))
        c2.metric("Positive", int(counts.get("Positive", 0)))
        c3.metric("Neutral", int(counts.get("Neutral", 0)))
        c4.metric("Negative", int(counts.get("Negative", 0)))
        st.dataframe(
            table,
            hide_index=True,
            width="stretch",
            column_config={
                "Review": st.column_config.TextColumn(width="large"),
                "Compound": st.column_config.NumberColumn(format="%+.3f"),
                "Positive": st.column_config.ProgressColumn(min_value=0, max_value=1, format="%.2f"),
                "Neutral": st.column_config.ProgressColumn(min_value=0, max_value=1, format="%.2f"),
                "Negative": st.column_config.ProgressColumn(min_value=0, max_value=1, format="%.2f"),
            },
        )
