import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ui import render_project

render_project(
    kicker="Data Science",
    title="Airbnb Orlando",
    summary=(
        "Exploratory notebook for an investor question stated in the file: whether "
        "buying 10 holiday homes is a good investment, based on the performance of "
        "the analysis. It loads several tables — Airbnb listings, buy-a-vacation-home, "
        "investment options, bedrooms by month, a rental agency, and an occupancy "
        "calendar — and uses pandas with matplotlib and seaborn."
    ),
    tools=["pandas", "matplotlib", "seaborn", "Google Colab"],
    links=[
        (
            "Notebook",
            "https://github.com/eliezerkapish/Data-Science-Projects/blob/main/Airbnb-Orlando-Data-Analysis/Airbnb_Orlando.ipynb",
        ),
    ],
)
