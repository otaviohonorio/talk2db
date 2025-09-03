import streamlit as st
import json
from st_redis import *
from dotenv import load_dotenv
import os

redis_init()
os.environ["OPENAI_API_KEY"] = 'sk-fqPBVl2XkIo9B3cNBnbPT3BlbkFJVYaUlahhyrwe'
load_dotenv()

st.set_page_config(page_title="OpMon Chat", page_icon=":speech_balloon:")

if "shared" not in st.session_state:
  st.session_state["shared"] = True

src = [
  st.Page("src/chat.py", title="Chat", icon=":material/chat:"),
  st.Page("src/db.py", title="Database configuration", icon=":material/database:"),
  st.Page("src/templateSQL.py", title="IA Training - SQL", icon=":material/article:"),
  st.Page("src/templateResponse.py", title="IA Training - Response", icon=":material/article:"),
]

pg = st.navigation(src)
pg.run()
