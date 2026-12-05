import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ui import render_project

render_project(
    kicker="Data Science",
    title="A typical neural network",
    summary=(
        "First TensorFlow network from the README, written while studying "
        "*AI and Machine Learning for Coders* by Laurence Moroney. The notebook "
        "builds a `Sequential` model with one `Dense` unit, compiles it with SGD and "
        "mean squared error, and fits a six-point line so the network has to guess "
        "the relationship between X and Y. The README’s objective is to learn that "
        "workflow, not to ship a dataset model."
    ),
    tools=["TensorFlow", "Keras", "NumPy"],
    links=[
        (
            "Notebook",
            "https://github.com/eliezerkapish/Machine-Learning-Projects/blob/main/01-Neural-Network-Fundamentals/A_typical_neural_network.ipynb",
        ),
    ],
)
