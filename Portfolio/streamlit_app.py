"""Portfolio entrypoint. Deploy this file on Streamlit Community Cloud.

Page modules live in app_pages/, not pages/. A folder named pages next to
this file makes Streamlit run the legacy multipage loader and skip
st.navigation, so the sidebar sections would never appear.
"""

import streamlit as st

from ui import inject_styles

st.set_page_config(
    page_title="Eliezer Kapczynski",
    page_icon=":material/work:",
    layout="wide",
    initial_sidebar_state="expanded",
)
inject_styles()

home = st.Page("app_pages/home.py", title="Home", icon=":material/home:", default=True)

data_science = [
    st.Page(
        "app_pages/walmart.py",
        title="Walmart missing items",
        icon=":material/local_shipping:",
        url_path="walmart",
    ),
    st.Page("app_pages/airbnb.py", title="Airbnb Orlando", icon=":material/cottage:", url_path="airbnb"),
    st.Page("app_pages/bellabeat.py", title="Bellabeat", icon=":material/favorite:", url_path="bellabeat"),
    st.Page(
        "app_pages/restaurant.py",
        title="Restaurant revenue",
        icon=":material/restaurant:",
        url_path="restaurant",
    ),
    st.Page(
        "app_pages/starbucks.py",
        title="Starbucks lifetime value",
        icon=":material/payments:",
        url_path="starbucks",
    ),
    st.Page(
        "app_pages/set_point.py",
        title="Set-point regression",
        icon=":material/thermostat:",
        url_path="set-point",
    ),
    st.Page(
        "app_pages/credit_card.py",
        title="Credit-card fraud",
        icon=":material/credit_card:",
        url_path="credit-card",
    ),
    st.Page(
        "app_pages/nvidia.py",
        title="NVDA price simulation",
        icon=":material/candlestick_chart:",
        url_path="nvidia",
    ),
    st.Page(
        "app_pages/fashion_mnist.py",
        title="Fashion MNIST",
        icon=":material/checkroom:",
        url_path="fashion-mnist",
    ),
    st.Page(
        "app_pages/image_recognition.py",
        title="Image recognition",
        icon=":material/image:",
        url_path="image-recognition",
    ),
    st.Page(
        "app_pages/neural_network.py",
        title="Neural network basics",
        icon=":material/hub:",
        url_path="neural-network",
    ),
    st.Page(
        "app_pages/grades.py",
        title="Grade density",
        icon=":material/school:",
        url_path="grades",
    ),
    st.Page(
        "app_pages/movies.py",
        title="Movie data pipeline",
        icon=":material/movie:",
        url_path="movies",
    ),
]

artificial_intelligence = [
    st.Page(
        "app_pages/industrial_anomaly.py",
        title="Do Notebook à Produção — Serviço de Detecção de Anomalia Industrial",
        icon=":material/sensors:",
        url_path="industrial-anomaly",
    ),
    st.Page("app_pages/rag.py", title="RAG with FAISS", icon=":material/manage_search:", url_path="rag"),
    st.Page(
        "app_pages/sentiment.py",
        title="Sentiment analysis",
        icon=":material/sentiment_satisfied:",
        url_path="sentiment",
    ),
    st.Page("app_pages/ollama.py", title="Ollama and Llama 3.2", icon=":material/memory:", url_path="ollama"),
    st.Page(
        "app_pages/langflow.py",
        title="Langflow search agent",
        icon=":material/account_tree:",
        url_path="langflow",
    ),
    st.Page("app_pages/agent_notes.py", title="Agent notes", icon=":material/notes:", url_path="agent-notes"),
]

page = st.navigation(
    {
        "Home": [home],
        "Data Science": data_science,
        "Artificial Intelligence": artificial_intelligence,
    },
    expanded=True,
)
page.run()
