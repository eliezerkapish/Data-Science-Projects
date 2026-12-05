import streamlit as st

st.html('<p class="hero-kicker">Portfolio</p>')
st.title("Eliezer Kapczynski")
st.html('<p class="hero-role">Applied Data Scientist &amp; Automation Engineer</p>')
st.markdown(
    """
<div class="lede">

Public notebooks and one Streamlit app, grouped the way the repositories are organized: exploratory analysis and classical machine learning, then smaller generative-AI experiments. The GitHub profile reads “Industrial AI Engineer | Applied Machine Learning | Process Optimization.”

</div>
""",
    unsafe_allow_html=True,
)
st.link_button("GitHub", "https://github.com/eliezerkapish", type="primary")

st.html(
    """
<div class="card-grid">
  <article class="card">
    <h3>Data Science</h3>
    <p>Exploratory studies and classical models from the Data Science, Machine Learning, and Data Engineering repositories, including the live Walmart missing-items dashboard.</p>
  </article>
  <article class="card">
    <h3>Artificial Intelligence</h3>
    <p>Notebooks and a Langflow export from Generative-AI-Projects: DistilBERT sentiment, a small RAG stack, Ollama, and a search-agent flow.</p>
  </article>
  <article class="card">
    <h3>How to read this</h3>
    <p>Each page links to the repo it describes. Figures are included only when that notebook prints or states them.</p>
  </article>
</div>
"""
)
