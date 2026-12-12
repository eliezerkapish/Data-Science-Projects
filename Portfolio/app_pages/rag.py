import html
import re
import sys
from pathlib import Path

import pandas as pd
import streamlit as st
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ui import render_project

NOTEBOOK_URL = (
    "https://github.com/eliezerkapish/Generative-AI-Projects/blob/main/"
    "rag_architecture/RAG_Architecture.ipynb"
)

# The first three passages are the simulated document database from the notebook.
SAMPLE_KB = [
    "Uranium is a vital component for the production of nuclear fuel, which is used in "
    "nuclear power reactors all over the world.",
    "Uranium is a naturally occurring radioactive element, which has the atomic number of "
    "92 and corresponds to the chemical symbol U in the periodic table.",
    "Bitcoin is a form of digital currency that uses blockchain technology to support "
    "transactions between users on a decentralized network",
    "Solar panels convert sunlight into electricity using photovoltaic cells. They produce "
    "no emissions while operating and are often installed on rooftops.",
    "Wind turbines generate electricity by turning the kinetic energy of moving air into "
    "mechanical rotation, which drives a generator.",
    "Ethereum is a blockchain platform that supports smart contracts, programs that run "
    "automatically when their conditions are met.",
]

SAMPLE_QUESTIONS = [
    "What is Bitcoin?",
    "What is the atomic number of uranium?",
    "How do solar panels produce electricity?",
    "What are smart contracts?",
]


def split_passages(text: str) -> list[str]:
    return [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]


def split_sentences(passage: str) -> list[str]:
    parts = re.split(r"(?<=[.!?])\s+", passage.strip())
    return [s.strip() for s in parts if s.strip()]


def retrieve(question: str, passages: list[str], k: int) -> list[tuple[int, float]]:
    vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), sublinear_tf=True)
    matrix = vectorizer.fit_transform(passages + [question])
    scores = cosine_similarity(matrix[-1], matrix[:-1]).ravel()
    order = scores.argsort()[::-1][:k]
    return [(int(i), float(scores[i])) for i in order]


def extractive_answer(question: str, hits: list[tuple[int, float]], passages: list[str]):
    """Pick the retrieved sentences that best match the question (extractive, no generator)."""
    candidates = []
    for rank, (idx, score) in enumerate(hits, start=1):
        if score <= 0:
            continue
        for sentence in split_sentences(passages[idx]):
            candidates.append((sentence, rank, idx))
    if not candidates:
        return []
    vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), sublinear_tf=True)
    try:
        matrix = vectorizer.fit_transform([c[0] for c in candidates] + [question])
    except ValueError:
        return []
    sims = cosine_similarity(matrix[-1], matrix[:-1]).ravel()
    scored = [(*c, float(s)) for c, s in zip(candidates, sims) if s > 0]
    scored.sort(key=lambda x: x[3], reverse=True)
    # Keep the best sentence, plus a second one only if it is nearly as relevant.
    chosen = [c for c in scored[:2] if c[3] >= 0.5 * scored[0][3]] if scored else []
    # Keep the original passage order so the answer reads naturally.
    chosen.sort(key=lambda x: (x[1], candidates.index((x[0], x[1], x[2]))))
    return chosen


def highlight(passage: str, question: str, vectorizer: TfidfVectorizer) -> str:
    """Escape the passage and mark words whose stemmed form also appears in the question."""
    analyzer = vectorizer.build_analyzer()
    q_terms = set(analyzer(question))
    out = []
    for token in re.split(r"(\W+)", passage):
        stems = analyzer(token) if token.strip() else []
        safe = html.escape(token)
        if stems and any(t in q_terms for t in stems):
            safe = f'<mark style="background:#f3e6c8;color:inherit;padding:0 2px;border-radius:3px">{safe}</mark>'
        out.append(safe)
    return "".join(out)


def load_question() -> None:
    st.session_state["rag_question"] = st.session_state["rag_preset"]


render_project(
    kicker="Artificial Intelligence",
    title="RAG with FAISS",
    summary=(
        "A small retrieval-augmented generation walkthrough. The README says it was "
        "based on Scoras Academy’s “Projetos Práticos de IA.” Documents are embedded "
        "with `all-MiniLM-L6-v2`, indexed in FAISS, and passed to a T5-small sequence "
        "model to generate an answer. The notebook simulates the document set in code "
        "rather than connecting to an external corpus."
    ),
    tools=["sentence-transformers", "FAISS", "T5-small", "transformers", "TF-IDF (live demo)"],
    links=[("Notebook", NOTEBOOK_URL)],
)
st.caption(
    "The live demo below shows the same indexing, retrieval, and answering steps with "
    "scikit-learn TF-IDF vectors and cosine similarity, which runs instantly without "
    "downloading models. The linked notebook uses sentence embeddings, FAISS, and T5-small."
)

st.subheader("1. Knowledge base")
kb_text = st.text_area(
    "Passages (separate passages with a blank line)",
    value="\n\n".join(SAMPLE_KB),
    height=220,
    key="rag_kb",
)
passages = split_passages(kb_text)
st.caption(f"{len(passages)} passage(s) indexed. The first three are the notebook's simulated documents.")

st.subheader("2. Question and retrieval")
st.session_state.setdefault("rag_question", SAMPLE_QUESTIONS[0])
q_col, k_col = st.columns([3, 1])
with q_col:
    st.selectbox(
        "Sample question",
        SAMPLE_QUESTIONS,
        key="rag_preset",
        on_change=load_question,
    )
    question = st.text_input("Question", key="rag_question", placeholder="Ask a question about the passages")
with k_col:
    max_k = max(1, min(5, len(passages)))
    top_k = st.slider("Top-k passages", 1, max_k, min(2, max_k), key="rag_k") if max_k > 1 else 1

if not passages:
    st.info("Add at least one passage to the knowledge base.")
    st.stop()
if not question.strip():
    st.info("Type a question or pick a sample question.")
    st.stop()

try:
    hits = retrieve(question, passages, top_k)
    hits = [(i, score) for i, score in hits if score > 0]
    if not hits:
        st.warning("No passage shares terms with this question, so nothing relevant was retrieved.")
        st.stop()
    if len(hits) < top_k:
        st.caption(f"Only {len(hits)} passage(s) share terms with this question.")
except ValueError:
    st.warning("The passages or the question contain only common words. Add more text.")
    st.stop()

hl_vectorizer = TfidfVectorizer(stop_words="english")
hl_vectorizer.fit(passages + [question])
rows = []
cards = []
for rank, (idx, score) in enumerate(hits, start=1):
    rows.append({"Rank": rank, "Passage": f"#{idx + 1}", "Cosine similarity": score, "Text": passages[idx]})
    pct = max(0.0, min(1.0, score)) * 100
    cards.append(
        f'<article class="card" style="min-height:auto;margin-bottom:0.6rem">'
        f'<h3>#{rank} · Passage {idx + 1} <span style="color:#8a6432;font-weight:600">'
        f"{score:.3f}</span></h3>"
        f'<div style="background:#eef3f8;border-radius:999px;height:8px;margin:0.3rem 0 0.6rem 0">'
        f'<div style="background:#1f4e79;width:{pct:.1f}%;height:8px;border-radius:999px"></div></div>'
        f"<p>{highlight(passages[idx], question, hl_vectorizer)}</p></article>"
    )
st.html("".join(cards))
with st.expander("Scores table"):
    st.dataframe(
        pd.DataFrame(rows),
        hide_index=True,
        width="stretch",
        column_config={
            "Cosine similarity": st.column_config.ProgressColumn(min_value=0, max_value=1, format="%.3f"),
            "Text": st.column_config.TextColumn(width="large"),
        },
    )

st.subheader("3. Grounded answer")
answer = extractive_answer(question, hits, passages)
if not answer:
    st.warning("No passage shares terms with this question, so there is nothing to ground an answer on.")
else:
    lines = []
    for sentence, rank, idx, _ in answer:
        lines.append(
            f"<p style='margin:0.2rem 0'>{html.escape(sentence)} "
            f"<span class='pill'>from passage {idx + 1} (rank #{rank})</span></p>"
        )
    st.html(
        '<div class="card" style="min-height:auto;border-top-color:#8a6432">'
        + "".join(lines)
        + "</div>"
    )
    st.caption(
        "The answer is extractive: it quotes the sentences from the retrieved passages that "
        "best match the question, so every statement is traceable to a source passage. In the "
        "notebook, T5-small generates the answer from the same retrieved context instead."
    )
