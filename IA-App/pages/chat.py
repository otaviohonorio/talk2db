import os
import re
import time
import mysql.connector
import streamlit as st
import sqlalchemy
import datetime
from sqlalchemy import create_engine
from streamlit_option_menu import option_menu
from langchain_core.messages import AIMessage, HumanMessage
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_community.utilities import SQLDatabase
from langchain_core.output_parsers import StrOutputParser
from langchain_openai import ChatOpenAI

def init_database(db_uri, tables) -> SQLDatabase:
  engine = create_engine(db_uri)
  if not tables:
    return SQLDatabase(engine, view_support = True)
  else:
    return SQLDatabase(engine, view_support = True, include_tables=tables)

def get_sql_chain(db):
  template = st.session_state.iaFullTemplateSQL

  prompt = ChatPromptTemplate.from_template(template)
  
  #llm = ChatOpenAI(model="gpt-4-turbo", temperature=0.5)
  llm = ChatOpenAI(model="gpt-4o", temperature=0.5)
  #llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.1, max_tokens = 4096)
 
  tables = st.session_state.dbConfig["tables"]
  def get_schema(tables):
    s = db.get_table_info(table_names = tables)
    return s
 
  return (
    RunnablePassthrough.assign(schema=lambda _: get_schema(tables))
    | prompt
    | llm
    | StrOutputParser()
  )
    
def get_response(user_query: str, db: SQLDatabase, chat_history: list):
  sql_chain = get_sql_chain(db)

  template = st.session_state.iaFullTemplateResponse
  
  prompt = ChatPromptTemplate.from_template(template)
  
  #llm = ChatOpenAI(model="gpt-4-turbo", temperature=0.5)
  llm = ChatOpenAI(model="gpt-4o", temperature=0.5)
  #llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.1, max_tokens = 4096)
  
  chain = (
    RunnablePassthrough.assign(query=sql_chain).assign(
      schema=lambda _: db.get_table_info(),
      response=lambda vars: db.run(vars["query"]),
    )
    | prompt
    | llm
    | StrOutputParser()
  )
  
  return chain.invoke({
    "question": user_query,
    "chat_history": chat_history,
  })
   
def parseResponse(response):
  scriptPattern = r'<script>(.*?)</script>'
  script = re.search(scriptPattern, response, re.DOTALL)
  if script:
    if script.group(1):
      exec(os.linesep.join([s for s in script.group(1).splitlines() if s]))
    if response.partition('</script>')[2]:
      st.markdown(response.partition('</script>')[2])
  elif '<script>' in response and '</script>' not in response:
    st.error('A resposta da pergunta atingiu os limites da API. Infelizmente não consigo mostrar os resultados. Tente especificar, filtrar ou limitar os dados na pergunta para que eu possa dar uma resposta adequada.')
  else:
    print(f'>>> RESPONSE 2: ({response})')
    st.markdown(response) 

def promptResponse(user_query, db, chat_history):
  retry_conn_db = 1
  response = None
  error = None
  while True:
    try:
      response = get_response(user_query, db, chat_history)
      print(f'>>> RESPONSE: ({response})')
      break
    except Exception as e:
      error = str(e)
      print(f'>>> Exception error: ({error})')
      if "Connection not available" in str(e):
        print('>>> Connection not available')
        if retry_conn_db < 3:
          print(">>> Retry "+str(retry_conn_db))
          response = get_response(user_query, db, chat_history)
      elif "Can't connect to" in str(e):
        print(">>> Can't connect to")
        if retry_conn_db < 3:
          with st.spinner("Initializing the database connection..."):
            db = init_database(st.session_state.db_uri, st.session_state.dbConfig["tables"])
            st.session_state.db = db
            print(">>> Retry with reconnect "+str(retry_conn_db))
            st.success("Connected to database!")
            response = get_response(user_query, db, chat_history)
      else:
        break

    if retry_conn_db > 3:
      print("Erro: Conexão não está disponível.")
      break

    retry_conn_db += 1

  if error is not None and response is None:
    print(">>> CHAT ERROR MESSAGE")
    print(error)
    st.error(error)
    return

  return response

st.title("Neoson's Chat")

if 'dbConfig' not in st.session_state or 'db_uri' not in st.session_state:
  with st.spinner('Redirect to database configuration...'):
    st.switch_page("pages/db.py")

if 'iaTemplateSQL' not in st.session_state:
  with st.spinner('Redirect to template configuration...'):
    st.switch_page("pages/templateSQL.py")

if 'iaTemplateResponse' not in st.session_state:
  with st.spinner('Redirect to template configuration...'):
    st.switch_page("pages/templateResponse.py")

if 'db' not in st.session_state:
  with st.spinner("Initializing the database connection..."):
    try:
      db = init_database(st.session_state.db_uri, st.session_state.dbConfig["tables"])
      st.session_state.db = db
      st.success("Connected to database! I'm ready to start helping you")
    except Exception as e:
      print(">>> Connection error")
      print(str(e))
      st.error(e)

if 'chat_history' not in st.session_state:
  st.session_state.chat_history = []

for idx, message in enumerate(st.session_state.chat_history):
  if isinstance(message, AIMessage):
    with st.chat_message("AI"):
      parseResponse(message.content)
  elif isinstance(message, HumanMessage):
    with st.chat_message("Human"):
      st.markdown(message.content)

user_query = st.chat_input("Type a message...")
if user_query is not None and user_query.strip() != "":
  print(f"QUESTION: ({user_query})")
  st.session_state.chat_history.append(HumanMessage(content=user_query))

  with st.chat_message("Human"):
    st.markdown(user_query)
  
  with st.chat_message("AI"):
    with st.spinner(""):
      response = promptResponse(user_query, st.session_state.db, st.session_state.chat_history)
      if response is not None:
        parseResponse(response)
        st.session_state.chat_history.append(AIMessage(content=response))
