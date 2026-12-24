
import streamlit as st

# Configuração da página
st.set_page_config(
    page_title="AGROINTEL Soil",
    page_icon="🌱",
    layout="wide"
)

# Cabeçalho
st.title("🌱 AGROINTEL Soil")

st.subheader("Inteligência Agronômica Aplicada")

st.divider()

# Apresentação
st.markdown("""
### Bem-vindo ao AGROINTEL Soil

Uma plataforma de apoio à decisão agronômica
desenvolvida para transformar dados de análises
de solo em informações úteis para o planejamento agrícola.

**Projeto inicial:** interpretação de análises de solo
e planejamento de correção e adubação.
""")

st.info("Ambiente de desenvolvimento iniciado com sucesso!")

st.caption("AGROINTEL | Versão 0.1 | Vale do Araguaia - MT")
