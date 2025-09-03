import streamlit as st
from st_redis import *
from streamlit_tags import st_tags, st_tags_sidebar
import time

user = None
password = None
host = None
port = None
database = None
dbVersionSelected = None
tables = []

if "dbConfig" in st.session_state:
  user = st.session_state.dbConfig["user"]
  password = st.session_state.dbConfig["password"]
  host = st.session_state.dbConfig["host"]
  port = st.session_state.dbConfig["port"]
  database = st.session_state.dbConfig["database"]
  dbVersionSelected = st.session_state.dbConfig["dbVersion"]
  tables = st.session_state.dbConfig["tables"]

st.title("Connection Database")
st.subheader("Settings")

db_options = ["MySQL", "MSSQL"]

if dbVersionSelected is None or dbVersionSelected not in db_options:
    db_index = 0
else:
    db_index = db_options.index(dbVersionSelected)

dbVersion = st.selectbox(
  "Database",
  db_options,
  index=db_index,
  placeholder="Select Database..."
)

host = st.text_input("Host", value=host)
port = st.text_input("Port", value=port)
user = st.text_input("User", value=user)
password = st.text_input("Password", type="password", value=password)
database = st.text_input("Database", value=database)
tables = st_tags(
  label='Include specific tables',
  text='Press enter to add more',
  value=tables
)

if st.button("Save"):
  st.session_state.dbConfig = {
    "host": host,
    "port": port,
    "user": user,
    "password": password,
    "database": database,
    "dbVersion": dbVersion,
    "tables": tables
  }

  if dbVersion == "MySQL":
    st.session_state.db_uri = f"mysql+mysqlconnector://{user}:{password}@{host}:{port}/{database}"
  if dbVersion == "MSSQL":
    driver = 'ODBC+Driver+17+for+SQL+Server'
    st.session_state.db_uri = 'mssql+pyodbc:///?odbc_connect=Driver='+driver+';Server='+st.session_state["Host"]+';DATABASE='+st.session_state["Database"]+';Uid='+st.session_state["User"]+';Pwd='+st.session_state["Password"]+';Encrypt=yes;TrustServerCertificate=no;'

  redis_save('dbConfig', st.session_state.dbConfig)
  redis_save('db_uri', st.session_state.db_uri)

  print("-> SAVE DATABASE CONFIGURATION")
  print(st.session_state.dbConfig)
  print(st.session_state.db_uri)

  st.success("Database configuration saved")

  if "iaTemplateSQL" not in st.session_state:
    with st.spinner('Redirect to write template...'):
      st.switch_page("pages/templateSQL.py")

  with st.spinner('Redirect to chat...'):
    st.switch_page("pages/chat.py")
