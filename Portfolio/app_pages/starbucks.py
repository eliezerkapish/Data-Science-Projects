import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ui import render_project

render_project(
    kicker="Data Science",
    title="Starbucks lifetime value",
    summary=(
        "Linear regression on a Starbucks table. The notebook drops `USER_ID`, uses "
        "`LTV` as the target, and holds out a test split. It prints coefficients, an "
        "intercept, and a test R² of 0.924."
    ),
    tools=["pandas", "scikit-learn", "matplotlib"],
    links=[
        (
            "Notebook",
            "https://github.com/eliezerkapish/Data-Science-Projects/blob/main/Starbucks-Life-Time-Value-Prediction/Starbucks_Life_Time_Value_Prediction.ipynb",
        ),
    ],
)
