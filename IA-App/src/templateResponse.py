import streamlit as st
from st_redis import *

iaTemplateResponse = ""
if 'iaTemplateResponse' in st.session_state:
  iaTemplateResponse = st.session_state.iaTemplateResponse

st.title("IA Template - Response")

fixedTemplate = """
<SCHEMA>{schema}</SCHEMA>

Histórico de conversas: {chat_history}
SQL Query: <SQL>{query}</SQL>
User question: {question}
SQL Response: {response}
"""

iaTemplateResponse = st.text_area("Template:", value=iaTemplateResponse, height=400)
fullTemplate = iaTemplateResponse + fixedTemplate

if st.button("Save"):
  st.session_state.iaTemplateResponse = iaTemplateResponse
  st.session_state.iaFullTemplateResponse = fullTemplate
  redis_save('iaTemplateResponse', st.session_state.iaTemplateResponse)
  redis_save('iaFullTemplateResponse', st.session_state.iaFullTemplateResponse)
  st.success("Template saved!")

  with st.spinner('Redirect to chat...'):
    st.switch_page("src/chat.py")
