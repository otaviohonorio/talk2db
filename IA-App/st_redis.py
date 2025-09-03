import streamlit as st
import redis
import pickle

def redis_init():
  st.session_state.redis = redis.Redis(host='localhost', port=6379, db=0)
  if st.session_state.redis.exists("dbConfig"):
    st.session_state.dbConfig = redis_load("dbConfig")

  if st.session_state.redis.exists("db_uri"):
    st.session_state.db_uri = redis_load("db_uri")

  if st.session_state.redis.exists("iaTemplateResponse"):
    st.session_state.iaTemplateResponse = redis_load("iaTemplateResponse")

  if st.session_state.redis.exists("iaTemplateSQL"):
    st.session_state.iaTemplateSQL = redis_load("iaTemplateSQL")

  if st.session_state.redis.exists("iaFullTemplateResponse"):
    st.session_state.iaFullTemplateResponse = redis_load("iaFullTemplateResponse")

  if st.session_state.redis.exists("iaFullTemplateSQL"):
    st.session_state.iaFullTemplateSQL = redis_load("iaFullTemplateSQL")

# Função para armazenar dados JSON no Redis
def redis_save(key, data):
  d = pickle.dumps(data)
  st.session_state.redis.set(key, d)

# Função para recuperar dados JSON do Redis
def redis_load(key):
  d = st.session_state.redis.get(key)
  if d:
    return pickle.loads(d)
  return None
