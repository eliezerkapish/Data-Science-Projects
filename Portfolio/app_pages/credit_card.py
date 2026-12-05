import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ui import render_project

render_project(
    kicker="Data Science",
    title="Credit-card fraud detection",
    summary=(
        "Classification notebook that reads `creditcard_2023.csv` from Google Drive. "
        "It scales features, fits a `RandomForestClassifier`, and reports a confusion "
        "matrix, a classification report, and an ROC curve with AUC. The same file also "
        "runs cross-validation plus grid search and randomized search."
    ),
    tools=["pandas", "scikit-learn", "RandomForest", "ROC / AUC"],
    links=[
        (
            "Notebook",
            "https://github.com/eliezerkapish/Machine-Learning-Projects/blob/main/04-Credit-Card%20Fraud-Detection/Credit_Card_Fraud_Detection_using_ML.ipynb",
        ),
    ],
)
