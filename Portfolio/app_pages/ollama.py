import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ui import render_project

render_project(
    kicker="Artificial Intelligence",
    title="Ollama with Llama 3.2",
    summary=(
        "Setup notebook whose stated objective is to test Ollama with Llama 3.2. "
        "The README, which says it was tried on Ubuntu Jammy, installs Ollama, sets "
        "`OLLAMA_HOST` to `0.0.0.0:11434`, starts `ollama serve`, and expects the "
        "server at http://127.0.0.1:11434 after the model loads."
    ),
    tools=["Ollama", "Llama 3.2", "Python"],
    links=[
        (
            "Notebook",
            "https://github.com/eliezerkapish/Generative-AI-Projects/blob/main/ollama/Ollama.ipynb",
        ),
    ],
)
