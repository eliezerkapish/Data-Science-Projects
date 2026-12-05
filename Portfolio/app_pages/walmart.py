import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ui import render_project

render_project(
    kicker="Data Science",
    title="Walmart Delivery Missing Items & Fraud Detection",
    summary=(
        "Exploratory analysis of a joined 2023 Central Florida e-commerce delivery "
        "table: orders, drivers, customers, and missing-product slots. The Streamlit "
        "dashboard filters that table, compares six KPIs across a day, week, or month "
        "with the previous period, and replays the filtered orders in delivery order. "
        "The replay tracks a running missing-item count, a time series, and rankings "
        "by driver, region, and product. The correlation view encodes categories with "
        "scikit-learn’s LabelEncoder. The notebook did not train a predictive model."
    ),
    tools=["Streamlit", "pandas", "Plotly", "scikit-learn"],
    bullets=[
        "Period cards cover orders, orders with missing items, missing-item count, average missing items on defective orders, median missing-product price, and order value.",
        "Missing-product cost on the replay is the sum of the filled slot prices `p1.price`, `p2.price`, and `p3.price`, limited to `items_missing` slots.",
    ],
    links=[
        ("Open the live app", "https://eliezer-walmart-fraud.streamlit.app/"),
        (
            "Project folder",
            "https://github.com/eliezerkapish/Data-Science-Projects/tree/main/Walmart-Fraud-Detec-Data-Analysis",
        ),
    ],
)
