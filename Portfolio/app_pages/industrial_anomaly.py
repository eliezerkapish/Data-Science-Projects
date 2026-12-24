import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ui import render_project

render_project(
    kicker="Artificial Intelligence",
    title="Do Notebook à Produção — Serviço de Detecção de Anomalia Industrial",
    summary=(
        "Synthetic pressure-sensor anomaly detection demo. An Isolation Forest is "
        "exported to ONNX, a FastAPI service documents the `POST /predict` contract, "
        "and a Streamlit dashboard loads the committed model, scores the built-in "
        "synthetic sample or an optional CSV (`timestamp`, `tag`, `value`), and "
        "returns the same JSON shape as the API. The published demo is hosted "
        "separately on Streamlit Community Cloud."
    ),
    tools=["Isolation Forest", "ONNX", "FastAPI", "Streamlit", "pandas", "Plotly"],
    bullets=[
        "The sample CSV is synthetic data for tag `PRESSURE_SENSOR_01`. The repository states that no proprietary plant data is stored.",
        "`POST /predict` accepts `roll_mean`, `roll_std`, `roll_min`, `roll_max`, and `is_sensor_fault`, and returns `is_anomaly`, `prediction`, and `anomaly_score`.",
        "Streamlit Community Cloud hosts the dashboard. It cannot serve the FastAPI process as a public HTTP API, so the demo shows the request and response contract.",
    ],
    links=[
        (
            "Open the live app",
            "https://industrial-anomaly-detection-service-u5kxzwew2yxaseoey34u7i.streamlit.app/",
        ),
        (
            "GitHub repository",
            "https://github.com/eliezerkapish/industrial-anomaly-detection-service",
        ),
    ],
)
