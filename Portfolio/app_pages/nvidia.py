import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ui import render_project

render_project(
    kicker="Data Science",
    title="NVDA price simulation",
    summary=(
        "Downloads NVIDIA (`NVDA`) history with yfinance and runs a Monte Carlo "
        "simulation of price paths. The notebook uses NumPy and a normal distribution "
        "from SciPy, plots the simulated paths, and marks the path whose ending price "
        "is closest to the median ending price. The chart title in the notebook is "
        "“Monte Carlo Simulation of NVDA Stock Price.”"
    ),
    tools=["yfinance", "pandas", "NumPy", "SciPy", "matplotlib"],
    links=[
        (
            "Notebook",
            "https://github.com/eliezerkapish/Machine-Learning-Projects/blob/main/05-Predict-NVIDIA-Share%20Price/Predict_NVIDIA_Share_Price.ipynb",
        ),
    ],
)
