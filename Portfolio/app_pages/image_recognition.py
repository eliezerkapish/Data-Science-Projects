import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ui import render_project

render_project(
    kicker="Data Science",
    title="Image recognition",
    summary=(
        "TensorFlow/Keras image model. The notebook installs TensorFlow, Keras, "
        "split-folders, and OpenCV, builds generators with ResNet50 preprocessing, "
        "and loads `ResNet50` with ImageNet weights and `include_top=False`. It "
        "evaluates accuracy on a test generator and saves `CropModel.keras`. The same "
        "notebook is also in the Data Science Projects repository."
    ),
    tools=["TensorFlow", "Keras", "ResNet50", "OpenCV"],
    links=[
        (
            "Notebook",
            "https://github.com/eliezerkapish/Machine-Learning-Projects/blob/main/03-Image-Recognition-Model/Image_Recognition_Model_In_Python.ipynb",
        ),
        (
            "Copy in Data-Science-Projects",
            "https://github.com/eliezerkapish/Data-Science-Projects/blob/main/Image_Recognition_Model_In_Python.ipynb",
        ),
    ],
)
