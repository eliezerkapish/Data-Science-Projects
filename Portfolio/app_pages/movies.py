import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ui import render_project

render_project(
    kicker="Data Science",
    title="Movie data pipeline",
    summary=(
        "A short collection pipeline. The notebook’s objective is to pull movie "
        "fields such as title, genre, and release date from The Movie Database (TMDb) "
        "with the `requests` library. It calls the popular-movies endpoint, builds a "
        "pandas frame with id, title, release date, vote average, vote count, overview, "
        "and genre ids, and reads the API key from the `TMDB_API_KEY` environment "
        "variable rather than pasting it into the file."
    ),
    tools=["requests", "pandas", "TMDb API"],
    links=[
        (
            "Notebook",
            "https://github.com/eliezerkapish/Data-Engineering-Projects/blob/main/Data-Pipeline-for-Movie-Data-Analysis/Pipeline_for_Movies_Data_Analysis.ipynb",
        ),
    ],
)
