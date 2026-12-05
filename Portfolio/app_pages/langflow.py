import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ui import render_project

render_project(
    kicker="Artificial Intelligence",
    title="Langflow search agent",
    summary=(
        "The README’s objective is to learn Langflow fundamentals with Tavily as a "
        "search agent that integrates with “Grob,” spelled that way in the file. "
        "The folder holds a Langflow export, `search_tavily_agent.json`, and a "
        "flowchart image. There is no separate Python training script in the folder."
    ),
    tools=["Langflow", "Tavily"],
    links=[
        (
            "Flow export",
            "https://github.com/eliezerkapish/Generative-AI-Projects/blob/main/search_tavily_agent/search_tavily_agent.json",
        ),
    ],
)
