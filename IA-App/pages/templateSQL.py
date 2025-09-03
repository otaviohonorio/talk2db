import streamlit as st
from st_redis import *

iaTemplateSQL = ""
if 'iaTemplateSQL' in st.session_state:
  iaTemplateSQL = st.session_state.iaTemplateSQL

st.title("IA Template - SQL")

fixedTemplate = """
    Question: What are the artists' names?
    SQL Query: SELECT Name FROM Artist;
    
    <SCHEMA>{schema}</SCHEMA>

    Histórico de conversas: {chat_history}

    Sua vez:
    
    Question: {question}
    SQL Query:
"""

iaTemplateSQL = st.text_area("Template:", value=iaTemplateSQL, height=400)
fullTemplate = iaTemplateSQL + fixedTemplate

if st.button("Save"):
  st.session_state.iaTemplateSQL = iaTemplateSQL
  st.session_state.iaFullTemplateSQL = fullTemplate
  redis_save('iaTemplateSQL', st.session_state.iaTemplateSQL)
  redis_save('iaFullTemplateSQL', st.session_state.iaFullTemplateSQL)
  st.success("Template saved!")

  if "iaTemplateResponse" not in st.session_state:
    with st.spinner('Redirect to template configuration...'):
      st.switch_page("pages/templateResponse.py")

  with st.spinner('Redirect to chat...'):
    st.switch_page("pages/chat.py")
