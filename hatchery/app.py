import streamlit as st

from hatchery.video import render

st.set_page_config(page_title="Hatchery", layout="centered")
st.navigation([st.Page(render, title="Video", icon=":material/video_frame_save:", default=True)], position="hidden").run()
