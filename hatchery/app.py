import streamlit as st

from hatchery.video import render

st.set_page_config(page_title="Hatchery", layout="centered")
st.navigation([st.Page(render, title="🎬", default=True)], position="hidden").run()
