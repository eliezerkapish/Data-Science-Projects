import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ui import render_project

render_project(
    kicker="Data Science",
    title="Bellabeat",
    summary=(
        "Business-case notebook on Bellabeat, described in the file as a maker of "
        "health-focused products for women. The stated questions are how consumers "
        "use the device, and which insights could guide marketing. The business task "
        "in the notebook is to identify growth opportunities from trends in smart-device "
        "usage. The workflow covers cleaning, merging, summaries, charts, and a "
        "scikit-learn linear regression with mean squared error."
    ),
    tools=["pandas", "matplotlib", "Plotly", "scikit-learn"],
    links=[
        (
            "Notebook",
            "https://github.com/eliezerkapish/Data-Science-Projects/blob/main/Bellabeat-Data-Analysis-Business-Case/Bellabeat.ipynb",
        ),
    ],
)
