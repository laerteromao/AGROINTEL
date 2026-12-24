"""Interface do núcleo modular AGROINTEL Soil."""
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/"src"))
import streamlit as st
from agrointel.database import initialize_database,integrity_report
from agrointel.services import ensure_default_organization,create_property,create_field,create_sample,list_properties,list_fields,list_samples,active_properties,active_fields
st.set_page_config(page_title="AGROINTEL Soil",page_icon="🌱",layout="wide")
DB=initialize_database(); ORG=ensure_default_organization()
st.title("AGROINTEL Soil")
st.caption("Gestão técnica de propriedades, talhões e amostras de solo")
st.warning("Versão inicial de desenvolvimento. Não utilizar com dados reais nem emitir recomendações agronômicas.")
page=st.sidebar.radio("Navegação",["Painel","Propriedades","Talhões","Amostras","Integridade do banco"])
if page=="Painel":
    p,f,s=list_properties(ORG),list_fields(ORG),list_samples(ORG)
    a,b,c=st.columns(3); a.metric("Propriedades",len(p)); b.metric("Talhões",len(f)); c.metric("Amostras",len(s))
    st.write("Banco de desenvolvimento:",str(DB)); st.info("Esta versão utiliza banco separado. O banco legado agrointel.db não é aberto nem alterado.")
elif page=="Propriedades":
    with st.form("property",clear_on_submit=True):
        name=st.text_input("Nome da propriedade*"); city=st.text_input("Município"); uf=st.text_input("UF",value="MT",max_chars=2); area=st.number_input("Área total (ha), opcional",min_value=0.0,value=0.0)
        if st.form_submit_button("Salvar propriedade"):
            try: create_property(ORG,name,city,uf,area or None); st.success("Propriedade cadastrada.")
            except Exception as e: st.error(str(e))
    st.dataframe([dict(x) for x in list_properties(ORG)],use_container_width=True,hide_index=True)
elif page=="Talhões":
    props=active_properties(ORG)
    if not props: st.info("Cadastre uma propriedade primeiro.")
    else:
        options={f"{x['name']} ({x['id'][:8]})":x["id"] for x in props}
        with st.form("field",clear_on_submit=True):
            parent=st.selectbox("Propriedade",list(options)); code=st.text_input("Código do talhão*"); name=st.text_input("Nome"); area=st.number_input("Área (ha), opcional",min_value=0.0,value=0.0); crop=st.text_input("Cultura anterior, se conhecida"); system=st.selectbox("Sistema",["Não informado","Plantio direto","Preparo convencional","Cultivo mínimo","Outro"])
            if st.form_submit_button("Salvar talhão"):
                try: create_field(ORG,options[parent],code,name,area or None,crop,"" if system=="Não informado" else system); st.success("Talhão cadastrado.")
                except Exception as e: st.error(str(e))
    st.dataframe([dict(x) for x in list_fields(ORG)],use_container_width=True,hide_index=True)
elif page=="Amostras":
    fields=active_fields(ORG); mapping={f"{x['code']} — {x['name'] or ''}":x["id"] for x in fields}
    with st.form("sample",clear_on_submit=True):
        code=st.text_input("Identificação interna*"); date=st.date_input("Data de coleta",value=None); top=st.number_input("Profundidade inicial (cm)",min_value=0.0,value=0.0); bottom=st.number_input("Profundidade final (cm)",min_value=0.0,value=0.0); selected=st.multiselect("Talhões abrangidos",list(mapping)); purpose=st.text_input("Finalidade"); notes=st.text_area("Observações")
        if st.form_submit_button("Salvar amostra"):
            try: create_sample(ORG,code,date.isoformat() if date else None,top if bottom>0 else None,bottom if bottom>0 else None,[mapping[x] for x in selected],purpose,notes); st.success("Amostra cadastrada.")
            except Exception as e: st.error(str(e))
    st.caption("Profundidades desconhecidas permanecem nulas. Vínculo territorial não comprova representatividade.")
    st.dataframe([dict(x) for x in list_samples(ORG)],use_container_width=True,hide_index=True)
else:
    report=integrity_report(); st.json(report)
    if report["integrity"]=="ok" and not report["foreign_key_violations"]: st.success("Verificações estruturais básicas aprovadas.")
    else: st.error("Inconsistência encontrada; preserve o banco e investigue.")
st.divider(); st.caption("AGROINTEL Soil · núcleo modular em desenvolvimento · motor agronômico ainda desabilitado")
