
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
conexao.execute("PRAGMA foreign_keys = ON")
cursor = conexao.cursor()

# TABELA DE PROPRIEDADES
cursor.execute("""
CREATE TABLE IF NOT EXISTS propriedades (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL,
    produtor TEXT,
    municipio TEXT,
    area REAL
)
""")

# TABELA DE TALHÕES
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

# NOVA TABELA DE AMOSTRAS
cursor.execute("""
CREATE TABLE IF NOT EXISTS amostras (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    talhao_id INTEGER NOT NULL,
    identificacao TEXT NOT NULL,
    laboratorio TEXT,
    data_coleta TEXT NOT NULL,
    profundidade_inicial REAL NOT NULL,
    profundidade_final REAL NOT NULL,
    observacoes TEXT,
    FOREIGN KEY (talhao_id)
    REFERENCES talhoes(id)
)
""")

conexao.commit()

# IDENTIDADE
st.title("🌱 AGROINTEL Soil")
st.caption("Inteligência Agronômica Aplicada | Versão 0.3")
st.divider()

# MENU
pagina = st.sidebar.radio(
    "Navegação",
    ["Painel", "Propriedades", "Talhões", "Amostras de Solo"]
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

    amostras = pd.read_sql_query(
        "SELECT * FROM amostras", conexao
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("Propriedades", len(propriedades))
    col2.metric("Talhões", len(talhoes))
    col3.metric("Amostras", len(amostras))

    st.info(
        "Ambiente de gestão e acompanhamento "
        "de propriedades, talhões e análises de solo."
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
        st.warning("Cadastre uma propriedade primeiro.")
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

# AMOSTRAS DE SOLO
elif pagina == "Amostras de Solo":
    st.header("Cadastro de Amostras de Solo")

    talhoes = pd.read_sql_query("""
        SELECT
            t.id,
            t.nome AS talhao,
            p.nome AS propriedade
        FROM talhoes t
        JOIN propriedades p
        ON t.propriedade_id = p.id
        ORDER BY p.nome, t.nome
    """, conexao)

    if talhoes.empty:
        st.warning(
            "Cadastre uma propriedade e um talhão antes "
            "de registrar uma amostra."
        )
    else:
        opcoes = {
            f"{linha['propriedade']} - {linha['talhao']} "
            f"(ID {linha['id']})": linha["id"]
            for _, linha in talhoes.iterrows()
        }

        st.subheader("Identificação da amostra")

        with st.form("form_amostra"):
            talhao_escolhido = st.selectbox(
                "Propriedade e talhão",
                options=list(opcoes.keys())
            )

            identificacao = st.text_input(
                "Código da amostra",
                placeholder="Ex.: AM-001"
            )

            laboratorio = st.text_input(
                "Laboratório responsável"
            )

            data_coleta = st.date_input(
                "Data da coleta"
            )

            st.subheader("Profundidade de coleta")

            col1, col2 = st.columns(2)

            profundidade_inicial = col1.number_input(
                "Profundidade inicial (cm)",
                min_value=0.0,
                max_value=200.0,
                value=0.0,
                step=1.0
            )

            profundidade_final = col2.number_input(
                "Profundidade final (cm)",
                min_value=0.0,
                max_value=200.0,
                value=10.0,
                step=1.0
            )

            observacoes = st.text_area(
                "Observações",
                placeholder="Informações adicionais sobre a coleta..."
            )

            enviar = st.form_submit_button("Registrar amostra")

            if enviar:
                if not identificacao.strip():
                    st.warning("Informe o código da amostra.")

                elif profundidade_final <= profundidade_inicial:
                    st.warning(
                        "A profundidade final deve ser maior "
                        "que a profundidade inicial."
                    )

                else:
                    cursor.execute("""
                        INSERT INTO amostras (
                            talhao_id,
                            identificacao,
                            laboratorio,
                            data_coleta,
                            profundidade_inicial,
                            profundidade_final,
                            observacoes
                        )
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    """, (
                        opcoes[talhao_escolhido],
                        identificacao.strip(),
                        laboratorio.strip(),
                        data_coleta.isoformat(),
                        profundidade_inicial,
                        profundidade_final,
                        observacoes.strip()
                    ))

                    conexao.commit()
                    st.success("Amostra registrada com sucesso!")
                    st.rerun()

        st.divider()
        st.subheader("Amostras registradas")

        dados = pd.read_sql_query("""
            SELECT
                a.id,
                a.identificacao,
                p.nome AS propriedade,
                t.nome AS talhao,
                a.laboratorio,
                a.data_coleta,
                a.profundidade_inicial,
                a.profundidade_final,
                a.observacoes
            FROM amostras a
            JOIN talhoes t ON a.talhao_id = t.id
            JOIN propriedades p ON t.propriedade_id = p.id
            ORDER BY a.id DESC
        """, conexao)

        if dados.empty:
            st.info("Ainda não existem amostras registradas.")
        else:
            st.dataframe(dados, use_container_width=True)

conexao.close()
