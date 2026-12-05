import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ui import render_project

render_project(
    kicker="Data Science",
    title="Grade probability density",
    summary=(
        "Notebook titled “Calculating the probability density of student’s grades.” "
        "It reads an Excel grade table from Google Drive, computes the mean and "
        "standard deviation of the Grade column, and plots how the density changes "
        "across grades. A note in the notebook says the curve suggests that 50% of "
        "the students would probably be graded with 70."
    ),
    tools=["pandas", "NumPy", "matplotlib"],
    links=[
        (
            "Notebook",
            "https://github.com/eliezerkapish/Machine-Learning-Projects/blob/main/07-Grade-Probability-Density/07-Grade%20Probability%20Density.ipynb",
        ),
    ],
)
