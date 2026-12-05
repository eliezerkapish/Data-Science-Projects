import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ui import render_project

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
    tools=["sentence-transformers", "FAISS", "T5-small", "transformers"],
    links=[
        (
            "Notebook",
            "https://github.com/eliezerkapish/Generative-AI-Projects/blob/main/rag_architecture/RAG_Architecture.ipynb",
        ),
    ],
)
