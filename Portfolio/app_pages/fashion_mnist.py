import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ui import render_project

render_project(
    kicker="Data Science",
    title="Fashion MNIST",
    summary=(
        "Image classification with TensorFlow and Keras on the built-in Fashion MNIST "
        "set. The notebook says Keras already provides the 70,000 images split into "
        "training and test sets, scales pixel values by 255, and then covers longer "
        "training, overfitting, and stopping training."
    ),
    tools=["TensorFlow", "Keras", "Fashion MNIST"],
    links=[
        (
            "Notebook",
            "https://github.com/eliezerkapish/Machine-Learning-Projects/blob/main/06-Fashion-MNIST-Tensorflow/06-Fashion-MNIST-Tensorflow.ipynb",
        ),
    ],
)
