import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ui import render_project

render_project(
    kicker="Data Science",
    title="Linear regression for set-point prediction",
    summary=(
        "The README frames this as a study of linear regression for a stove temperature "
        "set point. It names efficiency and ambient delta temperature among the variables, "
        "with the set point as the control variable the model predicts. The notebook loads "
        "`bakery_5days.csv` from Google Drive, drops the date, plots a correlation matrix, "
        "and fits scikit-learn’s `LinearRegression`, scoring it with mean absolute error."
    ),
    tools=["pandas", "scikit-learn", "matplotlib", "seaborn"],
    links=[
        (
            "Notebook",
            "https://github.com/eliezerkapish/Machine-Learning-Projects/blob/main/02-Linear-Regression-for-Set-Point-Prediction/Linear_Regression_for_Set_Point_Prediction.ipynb",
        ),
    ],
)
