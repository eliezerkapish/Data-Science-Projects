import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ui import render_project

render_project(
    kicker="Artificial Intelligence",
    title="Sentiment analysis with DistilBERT",
    summary=(
        "Fine-tuning notebook in Generative-AI-Projects. It loads the IMDB dataset, "
        "tokenizes text with `distilbert-base-uncased`, and trains "
        "`AutoModelForSequenceClassification` through the Hugging Face `Trainer`. "
        "The notebook’s own concept list names tokenization, pre-trained models, "
        "fine-tuning, and inference. A second notebook in the same folder repeats "
        "the same steps."
    ),
    tools=["transformers", "datasets", "PyTorch", "DistilBERT"],
    links=[
        (
            "Notebook",
            "https://github.com/eliezerkapish/Generative-AI-Projects/blob/main/Sentiment_Analysis/Sentiment_Analysis_with_Transformers.ipynb",
        ),
    ],
)
