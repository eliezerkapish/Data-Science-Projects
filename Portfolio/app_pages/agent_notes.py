import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ui import render_project

render_project(
    kicker="Artificial Intelligence",
    title="Notes on LLM agents",
    summary=(
        "The `agent` folder is a README, not a runnable app. It describes an agent "
        "as a system that uses language models to plan steps and call tools, including "
        "another model, rather than as a model by itself. It points to the LLM Agent "
        "survey for the reference list."
    ),
    tools=["Notes only"],
    links=[
        (
            "README",
            "https://github.com/eliezerkapish/Generative-AI-Projects/blob/main/agent/README.md",
        ),
    ],
)
