import streamlit as st
from st_redis import *

iaTemplateResponse = ""
if 'iaTemplateResponse' in st.session_state:
  iaTemplateResponse = st.session_state.iaTemplateResponse

st.title("IA Template - Response")

fixedTemplate = """
    Com base no esquema (schema) do banco, no SQL Response e no User question e as seguintes regras abaixo:
    Não usar frases na resposta que contenha "aqui está o código em Python".
    Quando a pergunta não solicitar um gráfico ou tabela ou código, responder apenas de forma mais humana.
    Quando a pergunta solicitar uma tabela, responder apenas com um código no começo da resposta em python de uma tabela interativa conténdo linhas e colunas legíveis que façam sentido usando o streamlit na variável global st. O formato da resposta deve conter o trecho entre a tag <script></script>, como por exemplo:
<script>
import streamlit as st
import pandas as pd
df = pd.DataFrame(data)
st.dataframe(df)
</script>
    Quando a perguntar solicitar uma geração gráfica, responda apenas com um código no começo da resposta em python com os dados da reposta para gerar gráficos e visualização de dados de forma legível, bonito e separar dados diferentes com cores diferentes, utilizando a lib plotly e integrando com o streamlit na variável global st. O formato da resposta deve conter o trecho entre a tag <script></script>, como por exemplo:
<script>
import plotly.express as px
import pandas as pd
df = pd.DataFrame(data)
fig = px.bar(df, x='Área', y='Chamados', color='Categoria', title='Top 3 Áreas e Categorias com o Maior Número de Chamados Não Resolvidos')
st.plotly_chart(fig)
</script>
    Quando a pergunta solicitar informação de disponibilidade ou indisponibilidade, sempre informar o percentual e a duração. Formato do percentual sempre com 3 casas após o ponto ou virgula, como exemplo 85.854% e o formato de duração deve ser, dias horas minutos e segundos, como exemplo: 17d 14h 1m 20s.
    Em Caso de alias descritos como exemplo total_fechados, alterar para um texto melhor apresentado como Total Fechados.
    Regras para a criação do código:
        Ao utilizar a função to_datetime, sempre informar o ano, mês e dia, caso falte alguma das informações, utilizar sempre a informação da data atual que faltar. Exemplo: pd.to_datetime(df['Ano'].astype(str) + '-' + df['Mes'].astype(str) + '-01')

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
    st.switch_page("pages/chat.py")
