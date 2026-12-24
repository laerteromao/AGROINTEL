
import streamlit as st
import sqlite3
import pandas as pd

# CONFIGURAÇÃO
st.set_page_config(
    page_title="AGROINTEL Soil",
    page_icon="🌱",
    layout="wide"
)

# BANCO DE DADOS
conexao = sqlite3.connect("agrointel.db")
cursor = conexao.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS propriedades (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL,
    produtor TEXT,
    municipio TEXT,
    area REAL
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS talhoes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    propriedade_id INTEGER NOT NULL,
    nome TEXT NOT NULL,
    area REAL,
    cultura_anterior TEXT,
    sistema_cultivo TEXT,
    FOREIGN KEY (propriedade_id)
    REFERENCES propriedades(id)
)
""")

conexao.commit()

# IDENTIDADE
st.title("🌱 AGROINTEL Soil")
st.caption("Inteligência Agronômica Aplicada | Versão 0.2")
st.divider()

# MENU
pagina = st.sidebar.radio(
    "Navegação",
    ["Painel", "Propriedades", "Talhões"]
)

# PAINEL
if pagina == "Painel":
    st.header("Painel de Gestão")

    propriedades = pd.read_sql_query(
        "SELECT * FROM propriedades", conexao
    )

    talhoes = pd.read_sql_query(
        "SELECT * FROM talhoes", conexao
    )

    col1, col2 = st.columns(2)

    col1.metric("Propriedades cadastradas", len(propriedades))
    col2.metric("Talhões cadastrados", len(talhoes))

    st.info(
        "Bem-vindo ao ambiente de gestão do AGROINTEL Soil."
    )

# PROPRIEDADES
elif pagina == "Propriedades":
    st.header("Cadastro de Propriedades")

    with st.form("form_propriedade"):
        nome = st.text_input("Nome da propriedade")
        produtor = st.text_input("Nome do produtor")
        municipio = st.text_input("Município / UF")
        area = st.number_input(
            "Área total (hectares)",
            min_value=0.0,
            step=1.0
        )

        enviar = st.form_submit_button("Cadastrar propriedade")

        if enviar:
            if nome.strip():
                cursor.execute("""
                    INSERT INTO propriedades
                    (nome, produtor, municipio, area)
                    VALUES (?, ?, ?, ?)
                """, (nome, produtor, municipio, area))

                conexao.commit()
                st.success("Propriedade cadastrada!")
                st.rerun()
            else:
                st.warning("Informe o nome da propriedade.")

    st.divider()
    st.subheader("Propriedades registradas")

    dados = pd.read_sql_query(
        "SELECT * FROM propriedades", conexao
    )

    st.dataframe(dados, use_container_width=True)

# TALHÕES
elif pagina == "Talhões":
    st.header("Cadastro de Talhões")

    propriedades = pd.read_sql_query(
        "SELECT id, nome FROM propriedades", conexao
    )

    if propriedades.empty:
        st.warning(
            "Cadastre uma propriedade antes de cadastrar talhões."
        )
    else:
        opcoes = {
            f"{linha['nome']} (ID {linha['id']})": linha["id"]
            for _, linha in propriedades.iterrows()
        }

        with st.form("form_talhao"):
            propriedade = st.selectbox(
                "Propriedade",
                options=list(opcoes.keys())
            )

            nome_talhao = st.text_input("Identificação do talhão")

            area_talhao = st.number_input(
                "Área do talhão (hectares)",
                min_value=0.0,
                step=1.0
            )

            cultura = st.selectbox(
                "Cultura anterior",
                ["Soja", "Milho", "Algodão", "Feijão", "Outra"]
            )

            sistema = st.selectbox(
                "Sistema de cultivo",
                ["Plantio direto", "Preparo convencional", "Outro"]
            )

            enviar = st.form_submit_button("Cadastrar talhão")

            if enviar:
                if nome_talhao.strip():
                    cursor.execute("""
                        INSERT INTO talhoes
                        (propriedade_id, nome, area,
                         cultura_anterior, sistema_cultivo)
                        VALUES (?, ?, ?, ?, ?)
                    """, (
                        opcoes[propriedade],
                        nome_talhao,
                        area_talhao,
                        cultura,
                        sistema
                    ))

                    conexao.commit()
                    st.success("Talhão cadastrado!")
                    st.rerun()
                else:
                    st.warning("Informe a identificação do talhão.")

        st.divider()
        st.subheader("Talhões registrados")

        dados = pd.read_sql_query("""
            SELECT
                t.id,
                p.nome AS propriedade,
                t.nome AS talhao,
                t.area,
                t.cultura_anterior,
                t.sistema_cultivo
            FROM talhoes t
            JOIN propriedades p
            ON t.propriedade_id = p.id
        """, conexao)

        st.dataframe(dados, use_container_width=True)

conexao.close()
