import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ui import render_project

render_project(
    kicker="Data Science",
    title="Restaurant revenue factors",
    summary=(
        "The README describes an analysis of restaurant variables to see which ones "
        "move with revenue. Named fields include marketing budget, social media "
        "followers, seating capacity, average meal price, parking, weekend and weekday "
        "reservations, ambience score, service quality score, chef experience, and years. "
        "The notebook concatenates CSV and Excel inputs, converts fields to numbers, "
        "and plots a correlation matrix against revenue."
    ),
    tools=["pandas", "matplotlib", "seaborn"],
    links=[
        (
            "Notebook",
            "https://github.com/eliezerkapish/Data-Science-Projects/blob/main/Restaurant-Data-Analysis-Business-Case/Restaurant_Data_Analysis_Business_Case.ipynb",
        ),
    ],
)
