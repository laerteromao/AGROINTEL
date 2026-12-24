"""Interface do núcleo modular AGROINTEL Soil."""
import sys
import json
import tempfile
import time
from datetime import datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/"src"))
import streamlit as st
from agrointel.database import initialize_database,integrity_report,set_current_actor
from agrointel.auth import (ROLES,auth_status,create_initial_admin,authenticate,get_user,list_users,list_auth_events,create_user,set_user_status,change_password,record_logout)
from agrointel.document_storage import attach_report_document,read_report_document,attach_report_revision,read_report_revision_document
from agrointel.backup_service import create_full_backup,restore_full_backup
from agrointel.services import (ensure_default_organization,create_property,create_field,create_sample,list_properties,list_fields,list_samples,active_properties,active_fields,create_laboratory,create_report,link_report_sample,add_lab_result,review_report_sample,review_lab_result,close_report_review,list_laboratories,list_reports,list_report_samples,list_lab_results,list_report_revisions,create_lab_result_catalog_link,review_lab_result_catalog_link,list_lab_result_catalog_links,list_technical_catalog,list_catalog_item_reviews,list_analytical_compatibility_reviews,list_catalog_item_metadata_reviews,create_lab_result_normalization,review_lab_result_normalization,list_lab_result_normalizations,create_technical_source,verify_technical_source,list_technical_source_reviews,create_catalog_item,create_analytical_method,set_catalog_item_status,create_analytical_compatibility,review_analytical_compatibility,create_catalog_item_version,create_analytical_compatibility_version,list_catalog_item_versions,list_analytical_compatibility_versions,update_catalog_item_metadata,update_analytical_compatibility_metadata,export_catalog_audit_history_json,list_operational_audit_events)
st.set_page_config(page_title="AGROINTEL Soil",page_icon="🌱",layout="wide")
DB=initialize_database()
set_current_actor(None)
st.title("AGROINTEL Soil")
st.caption("Gestão técnica de propriedades, talhões e amostras de solo")

auth_state=auth_status()
if not auth_state["users_exist"]:
    st.subheader("Configuração inicial segura")
    st.info("Crie a primeira conta administradora. Não existe senha padrão; a senha será armazenada como hash PBKDF2.")
    with st.form("initial_admin_setup",clear_on_submit=False):
        setup_name=st.text_input("Nome do administrador",key="setup_display_name")
        setup_username=st.text_input("Nome de usuário",key="setup_username")
        setup_password=st.text_input("Senha (mínimo de 12 caracteres)",type="password",key="setup_password")
        setup_confirmation=st.text_input("Confirme a senha",type="password",key="setup_password_confirm")
        if st.form_submit_button("Criar administrador",key="setup_admin_submit"):
            try:
                create_initial_admin(setup_username,setup_name,setup_password,setup_confirmation)
                st.success("Conta criada. Entre com suas credenciais.")
                st.rerun()
            except Exception as e: st.error(str(e))
    st.stop()

session_user=st.session_state.get("agrointel_user")
if session_user:
    current_user=get_user(session_user.get("id"))
    last_activity=st.session_state.get("agrointel_last_activity",0)
    if not current_user or current_user["status"]!="active" or time.time()-last_activity>1800:
        st.session_state.pop("agrointel_user",None)
        st.session_state.pop("agrointel_last_activity",None)
        session_user=None
    else:
        session_user=current_user
if not session_user:
    st.subheader("Acesso ao AGROINTEL Soil")
    with st.form("login_form",clear_on_submit=True):
        login_username=st.text_input("Usuário",key="login_username")
        login_password=st.text_input("Senha",type="password",key="login_password")
        if st.form_submit_button("Entrar",key="login_submit"):
            user,error=authenticate(login_username,login_password)
            if error:
                st.error(error)
            else:
                st.session_state["agrointel_user"]=user
                st.session_state["agrointel_last_activity"]=time.time()
                st.rerun()
    st.caption("A sessão expira após 30 minutos sem atividade. Cinco falhas em 15 minutos bloqueiam novas tentativas.")
    st.stop()

USER=get_user(session_user["id"])
st.session_state["agrointel_last_activity"]=time.time()
if USER["must_change_password"]:
    st.subheader("Troca obrigatória da senha inicial")
    st.warning("Antes de acessar o sistema, defina uma senha pessoal. A senha inicial fornecida pelo administrador não poderá ser reutilizada.")
    with st.form("forced_password_change",clear_on_submit=True):
        forced_current=st.text_input("Senha inicial atual",type="password",key="forced_password_current")
        forced_new=st.text_input("Nova senha (mínimo de 12 caracteres)",type="password",key="forced_password_new")
        forced_confirm=st.text_input("Confirme a nova senha",type="password",key="forced_password_confirm")
        if st.form_submit_button("Salvar nova senha",key="forced_password_submit"):
            try:
                change_password(USER["id"],forced_current,forced_new,forced_confirm)
                st.success("Senha atualizada. O acesso foi liberado.")
                st.rerun()
            except Exception as e: st.error(str(e))
    st.stop()
ROLE=USER["role"]
set_current_actor(USER["id"])
CAN_REVIEW=ROLE in {"administrator","responsible_technician"}
def reviewer_input(label,key=None):
    return st.text_input(label,value=USER["display_name"],disabled=True,key=key)
ORG=ensure_default_organization()
st.warning("Versão inicial de desenvolvimento. Não utilizar com dados reais nem emitir recomendações agronômicas.")
with st.sidebar:
    st.caption(f"Conectado: {USER['display_name']} · {ROLES[ROLE]}")
    if st.button("Sair",key="logout_button"):
        record_logout(USER["id"])
        set_current_actor(None)
        st.session_state.pop("agrointel_user",None)
        st.session_state.pop("agrointel_last_activity",None)
        st.rerun()
    with st.expander("Alterar minha senha"):
        with st.form("change_own_password",clear_on_submit=True):
            current_password=st.text_input("Senha atual",type="password")
            new_password=st.text_input("Nova senha (mínimo de 12 caracteres)",type="password")
            confirm_new_password=st.text_input("Confirme a nova senha",type="password")
            if st.form_submit_button("Atualizar senha"):
                try:
                    change_password(USER["id"],current_password,new_password,confirm_new_password)
                    st.success("Senha atualizada.")
                except Exception as e: st.error(str(e))

PAGE_ACCESS={
 "administrator":["Painel","Propriedades","Talhões","Amostras","Laudos laboratoriais","Catálogo técnico","Integridade do banco","Backup e restauração","Usuários e acesso"],
 "responsible_technician":["Painel","Propriedades","Talhões","Amostras","Laudos laboratoriais","Catálogo técnico","Integridade do banco","Backup e restauração"],
 "consultant":["Painel","Propriedades","Talhões","Amostras","Laudos laboratoriais"],
 "field_assistant":["Painel","Propriedades","Talhões","Amostras"],
 "data_entry":["Painel","Amostras","Laudos laboratoriais"],
}
page=st.sidebar.radio("Navegação",PAGE_ACCESS[ROLE])
if page not in PAGE_ACCESS[ROLE]:
    st.error("Seu perfil não possui permissão para acessar esta página.")
    st.stop()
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
    st.dataframe([dict(x) for x in list_properties(ORG)],width="stretch",hide_index=True)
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
    st.dataframe([dict(x) for x in list_fields(ORG)],width="stretch",hide_index=True)
elif page=="Amostras":
    fields=active_fields(ORG); mapping={f"{x['code']} — {x['name'] or ''}":x["id"] for x in fields}
    with st.form("sample",clear_on_submit=True):
        code=st.text_input("Identificação interna*"); date=st.date_input("Data de coleta",value=None); top=st.number_input("Profundidade inicial (cm)",min_value=0.0,value=0.0); bottom=st.number_input("Profundidade final (cm)",min_value=0.0,value=0.0); selected=st.multiselect("Talhões abrangidos",list(mapping)); purpose=st.text_input("Finalidade"); notes=st.text_area("Observações")
        if st.form_submit_button("Salvar amostra"):
            try: create_sample(ORG,code,date.isoformat() if date else None,top if bottom>0 else None,bottom if bottom>0 else None,[mapping[x] for x in selected],purpose,notes); st.success("Amostra cadastrada.")
            except Exception as e: st.error(str(e))
    st.caption("Profundidades desconhecidas permanecem nulas. Vínculo territorial não comprova representatividade.")
    st.dataframe([dict(x) for x in list_samples(ORG)],width="stretch",hide_index=True)
elif page=="Laudos laboratoriais":
    st.subheader("Laboratórios")
    with st.form("laboratory",clear_on_submit=True):
        lab_name=st.text_input("Nome do laboratório")
        if st.form_submit_button("Cadastrar laboratório"):
            try: create_laboratory(ORG,lab_name); st.success("Laboratório cadastrado.")
            except Exception as e: st.error(str(e))
    labs=list_laboratories(ORG); lab_map={"Não informado":None}
    lab_map.update({x["name"]:x["id"] for x in labs})
    st.divider(); st.subheader("Registrar laudo")
    with st.form("report",clear_on_submit=True):
        code=st.text_input("Identificação do laudo*"); lab_choice=st.selectbox("Laboratório",list(lab_map))
        issued=st.text_input("Data de emissão (texto original, opcional)")
        uploaded=st.file_uploader("Documento original (PDF, PNG ou JPEG; até 20 MB)",type=["pdf","png","jpg","jpeg"])
        notes=st.text_area("Observações")
        if st.form_submit_button("Registrar laudo"):
            try:
                report_id=create_report(ORG,code,lab_map[lab_choice],issued or None,notes=notes)
                if uploaded is not None:
                    attach_report_document(ORG,report_id,uploaded.name,uploaded.getvalue())
                st.success("Laudo registrado como pendente de conferência.")
            except Exception as e: st.error(str(e))
    reports=list_reports(ORG)
    if reports:
        labels={f"{r['report_code']} · {r['status']}":r["id"] for r in reports}
        selected=st.selectbox("Laudo para trabalhar",list(labels)); rid=labels[selected]
        current=next(r for r in reports if r["id"]==rid)
        if current["document_storage_key"]:
            try:
                st.download_button("Baixar documento original",read_report_document(ORG,rid),file_name=current["document_filename"] or "laudo-original",mime=current["document_mime_type"] or "application/octet-stream")
            except Exception as e:
                st.error(f"Documento registrado, mas não pôde ser lido: {e}")
        st.divider()
        st.subheader("Histórico e retificação documental")
        revisions=list_report_revisions(ORG,rid)
        for revision in revisions:
            st.write(f"**Versão {revision['version_number']}** · {revision['revision_kind']} · {revision['version_status']}")
            st.caption(f"Motivo: {revision['reason']} · Registro: {revision['created_at']} · Autor: {revision['author_label'] or 'não identificado'}")
            if revision["document_storage_key"]:
                try:
                    st.download_button(
                        f"Baixar versão {revision['version_number']}",
                        read_report_revision_document(ORG,revision["id"]),
                        file_name=revision["document_filename"] or f"laudo-v{revision['version_number']}",
                        mime=revision["document_mime_type"] or "application/octet-stream",
                        key=f"revision_download_{revision['id']}")
                except Exception as e:
                    st.error(f"Documento da versão {revision['version_number']} indisponível: {e}")
        if CAN_REVIEW:
            with st.expander("Registrar nova versão / retificação"):
                st.warning("A versão anterior será preservada. Retificação oficial e correção administrativa são classificações distintas.")
                with st.form("report_revision",clear_on_submit=True):
                    revision_kind=st.selectbox("Natureza",["official_correction","administrative_correction"],format_func=lambda x:"Retificação oficial emitida pelo laboratório" if x=="official_correction" else "Correção administrativa/manual")
                    revision_reason=st.text_area("Motivo obrigatório")
                    revision_author=st.text_input("Autor/responsável (opcional)")
                    revision_file=st.file_uploader("Novo documento (PDF, PNG ou JPEG; até 20 MB)",type=["pdf","png","jpg","jpeg"],key="revision_document")
                    if st.form_submit_button("Registrar nova versão"):
                        try:
                            if revision_file is None: raise ValueError("Anexe o novo documento.")
                            result=attach_report_revision(ORG,rid,revision_file.name,revision_file.getvalue(),revision_kind,revision_reason,revision_author)
                            st.success(f"Versão {result['version_number']} registrada. A versão anterior foi preservada.")
                            st.rerun()
                        except Exception as e: st.error(f"Retificação não registrada: {e}")
        st.caption("Transcrição manual. O documento original, quando anexado, é armazenado localmente fora do banco e do repositório. Nenhum valor é convertido ou interpretado.")
        samples=list_samples(ORG); sample_map={s["sample_code"]:s["id"] for s in samples}
        with st.form("report_link",clear_on_submit=True):
            sample_label=st.text_input("Código da amostra no laudo")
            internal=st.selectbox("Amostra interna",list(sample_map) if sample_map else ["Nenhuma amostra cadastrada"])
            if st.form_submit_button("Vincular amostra"):
                try:
                    if not sample_map: raise ValueError("Cadastre uma amostra primeiro.")
                    link_report_sample(ORG,rid,sample_map[internal],sample_label); st.success("Vínculo criado como pendente.")
                except Exception as e: st.error(str(e))
        linked=list_report_samples(ORG,rid)
        for item in linked:
            st.write(f"{item['laboratory_sample_label']} → {item['sample_code']} · {item['link_status']}")
            if item["link_status"]=="pending" and CAN_REVIEW:
                c1,c2=st.columns(2)
                if c1.button("Confirmar vínculo",key="confirm_"+item["sample_id"]):
                    try: review_report_sample(ORG,rid,item["sample_id"],True); st.rerun()
                    except Exception as e: st.error(str(e))
                if c2.button("Rejeitar vínculo",key="reject_"+item["sample_id"]):
                    try: review_report_sample(ORG,rid,item["sample_id"],False); st.rerun()
                    except Exception as e: st.error(str(e))
        current=next(r for r in reports if r["id"]==rid)
        if current["status"]=="pending_review":
            st.markdown("**Transcrever resultado exatamente como no laudo**")
            confirmed=[x for x in linked if x["link_status"]=="confirmed"]
            confirmed_map={x["sample_code"]:x["sample_id"] for x in confirmed}
            if confirmed_map:
                with st.form("lab_result",clear_on_submit=True):
                    internal_sample=st.selectbox("Amostra confirmada",list(confirmed_map))
                    parameter=st.text_input("Parâmetro (rótulo original)"); value=st.text_input("Valor original (não converter)")
                    unit=st.text_input("Unidade original"); result_notes=st.text_area("Observações da transcrição")
                    if st.form_submit_button("Adicionar resultado"):
                        try: add_lab_result(ORG,rid,confirmed_map[internal_sample],parameter,value,unit,result_notes); st.success("Resultado transcrito como não conferido.")
                        except Exception as e: st.error(str(e))
            for item in list_lab_results(ORG,rid):
                st.write(f"{item['original_parameter_label']}: {item['original_value_text']} {item['original_unit_text'] or ''} · {item['quality_status']}")
                if item["quality_status"]=="unreviewed" and CAN_REVIEW:
                    choice=st.selectbox("Conferência",["accepted","accepted_with_warning","restricted","rejected_for_use"],key="quality_"+item["id"])
                    if st.button("Salvar conferência",key="save_quality_"+item["id"]):
                        try: review_lab_result(ORG,item["id"],choice); st.rerun()
                        except Exception as e: st.error(str(e))
            if CAN_REVIEW and st.button("Encerrar laudo como aceito",key="accept_report_"+rid):
                try: close_report_review(ORG,rid,True); st.success("Laudo aceito para registro.")
                except Exception as e: st.error(str(e))
            if CAN_REVIEW and st.button("Encerrar laudo como rejeitado",key="reject_report_"+rid):
                try: close_report_review(ORG,rid,False); st.success("Laudo rejeitado.")
                except Exception as e: st.error(str(e))

        # Associação controlada ao catálogo: somente após encerramento e aceitação do laudo.
        current=next(r for r in reports if r["id"]==rid)
        if current["status"]=="accepted" and CAN_REVIEW:
            st.divider()
            st.subheader("Associação revisada ao catálogo técnico")
            catalog=list_technical_catalog()
            approved=[x for x in catalog["compatibilities"] if x["status"]=="approved"]
            result_rows=list_lab_results(ORG,rid)
            for result in result_rows:
                st.markdown(f"**{result['original_parameter_label']} · {result['original_value_text']} {result['original_unit_text'] or ''}**")
                if result["quality_status"] not in {"accepted","accepted_with_warning"}:
                    st.caption("Resultado sem aceite para uso; associação bloqueada.")
                    continue
                existing=list_lab_result_catalog_links(ORG,result["id"])
                for link in existing:
                    st.write(f"Associação: {link['status']} · versão {link['compatibility_version']} · revisor: {link['reviewer_label'] or 'pendente'}")
                    st.caption(f"Justificativa: {link['reason']}")
                    if link["status"]=="pending_review":
                        with st.form(f"catalog_review_{link['id']}"):
                            reviewer=reviewer_input("Revisor autenticado",key=f"catalog_reviewer_{link['id']}")
                            review_reason=st.text_area("Observação da revisão (opcional)",key=f"catalog_reason_{link['id']}")
                            decision=st.radio("Decisão",["Aprovar associação","Rejeitar associação"],horizontal=True,key=f"catalog_decision_{link['id']}")
                            if st.form_submit_button("Registrar decisão"):
                                try:
                                    review_lab_result_catalog_link(ORG,link["id"],decision=="Aprovar associação",reviewer,review_reason)
                                    st.success("Revisão registrada."); st.rerun()
                                except Exception as e: st.error(str(e))
                # Normalização controlada: nesta interface só é proposta sem conversão.
                # Conversões entre unidades dependem de regra própria aprovada e ainda não são expostas.
                approved_links=[x for x in existing if x["status"]=="approved"]
                normalizations=list_lab_result_normalizations(ORG,result["id"])
                for norm in normalizations:
                    st.write(f"Normalização: {norm['normalized_value_decimal']} {norm['normalized_unit_symbol']} · {norm['status']} · revisor: {norm['reviewer_label'] or 'pendente'}")
                    st.caption(f"Valor/unidade originais preservados: {norm['original_value_text']} {norm['original_unit_text'] or ''} · {norm['reason']}")
                    if norm["status"]=="pending_review":
                        with st.form(f"normalization_review_{norm['id']}"):
                            norm_reviewer=reviewer_input("Revisor autenticado",key=f"norm_reviewer_{norm['id']}")
                            norm_reason=st.text_area("Observação da revisão",key=f"norm_reason_{norm['id']}")
                            norm_decision=st.radio("Decisão",["Aprovar normalização","Rejeitar normalização"],horizontal=True,key=f"norm_decision_{norm['id']}")
                            if st.form_submit_button("Registrar revisão da normalização"):
                                try:
                                    review_lab_result_normalization(ORG,norm["id"],norm_decision=="Aprovar normalização",norm_reviewer,norm_reason)
                                    st.success("Revisão da normalização registrada."); st.rerun()
                                except Exception as e: st.error(str(e))
                active_norms=[x for x in normalizations if x["status"] in {"pending_review","approved"}]
                if approved_links and not active_norms:
                    with st.expander("Propor normalização do resultado"):
                        st.caption("A proposta preserva o texto original. Nesta etapa, somente é permitida normalização numérica sem conversão de unidade.")
                        norm_link_labels={f"Compatibilidade v{x['compatibility_version']} · {x['reason']}":x["id"] for x in approved_links}
                        with st.form(f"normalization_create_{result['id']}"):
                            norm_link_choice=st.selectbox("Associação aprovada",list(norm_link_labels))
                            norm_why=st.text_area("Justificativa da normalização")
                            if st.form_submit_button("Propor normalização"):
                                try:
                                    create_lab_result_normalization(ORG,result["id"],norm_link_labels[norm_link_choice],norm_why)
                                    st.success("Normalização proposta para revisão humana."); st.rerun()
                                except Exception as e: st.error(str(e))
                elif not approved_links:
                    st.caption("A normalização depende primeiro de uma associação aprovada ao catálogo.")
                active=[x for x in existing if x["status"] in {"pending_review","approved"}]
                if not active and approved:
                    labels={}
                    for comp in approved:
                        matrix=next((x["name"] for x in catalog["matrices"] if x["id"]==comp["matrix_id"]),"Matriz")
                        param=next((x["preferred_name"] for x in catalog["parameters"] if x["id"]==comp["parameter_id"]),"Parâmetro")
                        method=next((x["name"] for x in catalog["methods"] if x["id"]==comp["method_id"]),"Método")
                        unit=next((x["symbol"] for x in catalog["units"] if x["id"]==comp["input_unit_id"]),"Unidade")
                        labels[f"{matrix} · {param} · {method} · {unit} · v{comp['version_number']}"]=comp["id"]
                    with st.form(f"catalog_link_{result['id']}"):
                        chosen=st.selectbox("Compatibilidade aprovada",list(labels))
                        why=st.text_area("Justificativa para propor a associação")
                        if st.form_submit_button("Propor associação"):
                            try:
                                create_lab_result_catalog_link(ORG,result["id"],labels[chosen],why)
                                st.success("Proposta criada e aguardando revisão humana."); st.rerun()
                            except Exception as e: st.error(str(e))
                elif not approved and not active:
                    st.caption("Nenhuma compatibilidade aprovada disponível. O catálogo permanece sem uso operacional.")

    st.dataframe([dict(x) for x in reports],width="stretch",hide_index=True)
elif page=="Catálogo técnico":
    st.subheader("Catálogo técnico controlado")
    st.warning("Registros começam como rascunho. Não cadastre referências agronômicas como aprovadas sem conferência documental e técnica.")
    st.download_button(
        "Exportar trilha de auditoria do catálogo (JSON)",
        data=export_catalog_audit_history_json(),
        file_name="agrointel_catalog_audit.json",
        mime="application/json",
    )
    catalog=list_technical_catalog()
    tab_sources,tab_items,tab_methods,tab_compat=st.tabs(["Fontes técnicas","Matrizes, parâmetros e unidades","Métodos analíticos","Compatibilidades"])
    with tab_sources:
        st.markdown("**Cadastrar fonte bibliográfica ou normativa**")
        with st.form("technical_source_create",clear_on_submit=True):
            title=st.text_input("Título da fonte*")
            institution=st.text_input("Instituição/editora")
            authors=st.text_input("Autores")
            edition=st.text_input("Edição")
            year=st.number_input("Ano de publicação",min_value=1000,max_value=2200,value=2026)
            identifier=st.text_input("ISBN, DOI ou identificador")
            url=st.text_input("URL")
            locator=st.text_input("Página, capítulo, tabela ou seção")
            notes=st.text_area("Notas")
            if st.form_submit_button("Cadastrar fonte como não verificada"):
                try:
                    create_technical_source(title,institution or None,authors or None,edition or None,int(year),identifier or None,url or None,locator or None,notes=notes or None)
                    st.success("Fonte cadastrada como não verificada."); st.rerun()
                except Exception as e: st.error(str(e))
        for source in catalog["sources"]:
            with st.expander(f"{source['title']} · {source['verification_status']}"):
                st.caption(f"{source['institution'] or 'Instituição não informada'} · {source['publication_year'] or 'Ano não informado'} · {source['locator'] or 'Localizador não informado'}")
                st.write(source["url"] or "Sem URL registrada")
                history=list_technical_source_reviews(source["id"])
                for event in history:
                    st.write(f"{event['created_at']} · {event['verification_status']} · {event['reviewer_label']}: {event['reason']}")
                if source["verification_status"]!="verified":
                    with st.form(f"source_review_{source['id']}"):
                        decision=st.selectbox("Resultado da revisão",["under_review","verified","rejected"],format_func=lambda x:{"under_review":"Em análise","verified":"Verificada","rejected":"Rejeitada"}[x])
                        reviewer=reviewer_input("Revisor autenticado")
                        reason=st.text_area("Justificativa obrigatória")
                        if st.form_submit_button("Registrar revisão da fonte"):
                            try:
                                verify_technical_source(source["id"],decision,reviewer,reason)
                                st.success("Revisão registrada no histórico imutável."); st.rerun()
                            except Exception as e: st.error(str(e))
    with tab_items:
        st.caption("Cadastro de itens sem aprovação automática.")
        kind=st.selectbox("Tipo de item",["matrices","parameters","measurement_units"],format_func=lambda x:{"matrices":"Matriz","parameters":"Parâmetro","measurement_units":"Unidade de medida"}[x])
        with st.form("catalog_item_create",clear_on_submit=True):
            code=st.text_input("Código único*")
            name=st.text_input("Nome preferencial ou símbolo*")
            dimension=st.text_input("Dimensão física (ex.: massa/volume)")
            unit_name=st.text_input("Nome por extenso (obrigatório para unidade)")
            description=st.text_area("Descrição")
            definition=st.text_area("Definição da unidade")
            if st.form_submit_button("Cadastrar como rascunho"):
                try:
                    create_catalog_item(kind,code,name,dimension or None,description or None,unit_name or None,definition or None)
                    st.success("Item cadastrado como rascunho."); st.rerun()
                except Exception as e: st.error(str(e))

        st.markdown("**Editar metadados de rascunhos com justificativa**")
        metadata_specs=[
            ("Matrizes","matrices",catalog["matrices"],"name","description"),
            ("Parâmetros","parameters",catalog["parameters"],"preferred_name","description"),
            ("Unidades","measurement_units",catalog["units"],"symbol","name"),
        ]
        for metadata_label,metadata_table,metadata_rows,primary_field,secondary_field in metadata_specs:
            draft_rows=[x for x in metadata_rows if x["status"]=="draft"]
            if draft_rows:
                metadata_options={f"{x['code']} · {x[primary_field]} · {x['id'][:8]}":x["id"] for x in draft_rows}
                with st.form(f"edit_draft_{metadata_table}",clear_on_submit=True):
                    metadata_choice=st.selectbox(f"{metadata_label}: item em rascunho",list(metadata_options))
                    primary_value=st.text_input("Novo nome/símbolo (opcional)")
                    secondary_value=st.text_input("Novo campo complementar (opcional)")
                    metadata_reviewer=reviewer_input("Revisor autenticado")
                    metadata_reason=st.text_area("Justificativa da edição")
                    if st.form_submit_button("Salvar edição auditada"):
                        try:
                            changes={}
                            if primary_value.strip(): changes[primary_field]=primary_value.strip()
                            if secondary_value.strip(): changes[secondary_field]=secondary_value.strip()
                            update_catalog_item_metadata(metadata_table,metadata_options[metadata_choice],changes,metadata_reviewer,metadata_reason)
                            st.success("Metadados atualizados; antes/depois registrados em histórico imutável.")
                            st.rerun()
                        except Exception as e: st.error(str(e))

        for key,label in [("matrices","Matrizes"),("parameters","Parâmetros"),("units","Unidades")]:
            st.markdown(f"**{label}**")
            st.dataframe([dict(x) for x in catalog[key]],width="stretch",hide_index=True)
        st.markdown("**Revisão de matrizes, parâmetros e unidades**")
        review_tables={"Matrizes":("matrices",catalog["matrices"]),"Parâmetros":("parameters",catalog["parameters"]),"Unidades":("measurement_units",catalog["units"])}
        for review_label,(review_table,review_rows) in review_tables.items():
            candidates=[x for x in review_rows if x["status"] in {"draft","under_review","approved"}]
            if candidates:
                options={f"{x['code']} · {x['status']} · {x['id'][:8]}":x["id"] for x in candidates}
                with st.form(f"review_{review_table}"):
                    selected=st.selectbox(f"{review_label}: item para revisar",list(options))
                    next_status=st.selectbox("Decisão",["under_review","approved","suspended","obsolete"])
                    reviewer_item=reviewer_input("Revisor autenticado")
                    reason_item=st.text_area("Justificativa obrigatória")
                    if st.form_submit_button("Registrar revisão do item"):
                        try:
                            set_catalog_item_status(review_table,options[selected],next_status,reviewer_item,reason_item)
                            st.success("Revisão registrada no histórico imutável."); st.rerun()
                        except Exception as e: st.error(str(e))
            for reviewed_item in review_rows:
                item_history=list_catalog_item_reviews(review_table,reviewed_item["id"])
                metadata_history=list_catalog_item_metadata_reviews(review_table,reviewed_item["id"])
                if metadata_history:
                    with st.expander(f"Histórico de metadados {review_label.lower()}: {reviewed_item['code']}"):
                        st.dataframe([dict(x) for x in metadata_history],width="stretch",hide_index=True)
                if item_history:
                    with st.expander(f"Histórico {review_label.lower()}: {reviewed_item['code']}"):
                        st.dataframe([dict(x) for x in item_history],width="stretch",hide_index=True)


        st.markdown("**Criar nova versão de item aprovado/suspenso**")
        version_tables={
            "Matrizes":("matrices",catalog["matrices"],"name"),
            "Parâmetros":("parameters",catalog["parameters"],"preferred_name"),
            "Unidades":("measurement_units",catalog["units"],"symbol"),
        }
        for version_label,(version_table,version_rows,label_field) in version_tables.items():
            version_candidates=[x for x in version_rows if x["status"] in {"approved","suspended"}]
            if version_candidates:
                version_options={f"{x['code']} · v{x['version_number']} · {x['status']}":x["id"] for x in version_candidates}
                with st.form(f"create_version_{version_table}",clear_on_submit=True):
                    source_choice=st.selectbox(f"{version_label}: versão de origem",list(version_options))
                    successor_code=st.text_input("Novo código único")
                    successor_label=st.text_input("Novo nome/símbolo")
                    successor_dimension=""
                    successor_description=""
                    successor_full_name=""
                    successor_definition=""
                    if version_table=="matrices":
                        successor_description=st.text_area("Descrição atualizada (opcional)")
                    elif version_table=="parameters":
                        successor_dimension=st.text_input("Dimensão atualizada (opcional)")
                        successor_description=st.text_area("Descrição atualizada (opcional)")
                    else:
                        successor_full_name=st.text_input("Nome completo atualizado (opcional)")
                        successor_dimension=st.text_input("Dimensão atualizada (opcional)")
                        successor_definition=st.text_area("Definição atualizada (opcional)")
                    successor_reviewer=reviewer_input("Revisor autenticado pela sucessão")
                    successor_reason=st.text_area("Justificativa da nova versão")
                    if st.form_submit_button("Criar sucessora como rascunho"):
                        try:
                            changes={label_field:successor_label} if successor_label.strip() else {}
                            if successor_dimension.strip(): changes["dimension"]=successor_dimension.strip()
                            if successor_description.strip(): changes["description"]=successor_description.strip()
                            if successor_full_name.strip(): changes["name"]=successor_full_name.strip()
                            if successor_definition.strip(): changes["definition"]=successor_definition.strip()
                            create_catalog_item_version(
                                version_table,version_options[source_choice],successor_code,
                                successor_reviewer,successor_reason,changes=changes,
                            )
                            st.success("Nova versão criada como rascunho; a versão anterior foi preservada e marcada como obsoleta.")
                            st.rerun()
                        except Exception as e: st.error(str(e))
        for reviewed_item in catalog["matrices"] + catalog["parameters"] + catalog["units"]:
            lineage_table=("matrices" if reviewed_item in catalog["matrices"] else
                           "parameters" if reviewed_item in catalog["parameters"] else "measurement_units")
            lineage=list_catalog_item_versions(lineage_table,reviewed_item["id"])
            if len(lineage)>1:
                with st.expander(f"Linhagem de versões: {reviewed_item['code']}"):
                    st.dataframe([dict(x) for x in lineage],width="stretch",hide_index=True)

    with tab_methods:
        st.markdown("**Cadastrar método analítico**")
        verified_sources=[x for x in catalog["sources"] if x["verification_status"]=="verified"]
        if not verified_sources: st.info("Cadastre e verifique uma fonte técnica antes de vincular métodos.")
        else:
            source_map={f"{x['title']} ({x['id'][:8]})":x["id"] for x in verified_sources}
            with st.form("analytical_method_create",clear_on_submit=True):
                method_code=st.text_input("Código do método*")
                method_name=st.text_input("Nome do método*")
                method_source=st.selectbox("Fonte técnica verificada",list(source_map))
                method_version=st.text_input("Versão/edição do método")
                method_description=st.text_area("Descrição")
                method_limits=st.text_area("Limitações")
                if st.form_submit_button("Cadastrar método como rascunho"):
                    try:
                        create_analytical_method(method_code,method_name,source_map[method_source],method_description or None,method_version or None,method_limits or None)
                        st.success("Método cadastrado como rascunho."); st.rerun()
                    except Exception as e: st.error(str(e))
        for reviewed_method in catalog["methods"]:
            method_history=list_catalog_item_reviews("analytical_methods",reviewed_method["id"])
            metadata_history=list_catalog_item_metadata_reviews("analytical_methods",reviewed_method["id"])
            if metadata_history:
                with st.expander(f"Histórico de metadados do método: {reviewed_method['code']}"):
                    st.dataframe([dict(x) for x in metadata_history],width="stretch",hide_index=True)
            if method_history:
                with st.expander(f"Histórico do método: {reviewed_method['code']}"):
                    st.dataframe([dict(x) for x in method_history],width="stretch",hide_index=True)
        st.dataframe([dict(x) for x in catalog["methods"]],width="stretch",hide_index=True)

        method_drafts=[x for x in catalog["methods"] if x["status"]=="draft"]
        if method_drafts:
            method_draft_options={f"{x['code']} · {x['name']} · {x['id'][:8]}":x["id"] for x in method_drafts}
            with st.form("edit_draft_method",clear_on_submit=True):
                method_draft=st.selectbox("Método em rascunho para editar",list(method_draft_options))
                new_method_name=st.text_input("Novo nome do método (opcional)")
                new_method_description=st.text_area("Nova descrição (opcional)")
                edit_method_reviewer=reviewer_input("Revisor autenticado da edição do método")
                edit_method_reason=st.text_area("Justificativa da edição do método")
                if st.form_submit_button("Salvar edição auditada do método"):
                    try:
                        changes={}
                        if new_method_name.strip(): changes["name"]=new_method_name.strip()
                        if new_method_description.strip(): changes["description"]=new_method_description.strip()
                        update_catalog_item_metadata("analytical_methods",method_draft_options[method_draft],changes,edit_method_reviewer,edit_method_reason)
                        st.success("Metadados do método atualizados e auditados.")
                        st.rerun()
                    except Exception as e: st.error(str(e))

        method_candidates=[x for x in catalog["methods"] if x["status"] in {"draft","under_review","approved"}]
        if method_candidates:
            method_options={f"{x['code']} · {x['status']} · {x['id'][:8]}":x["id"] for x in method_candidates}
            with st.form("review_analytical_method"):
                selected_method=st.selectbox("Método para revisar",list(method_options))
                method_status=st.selectbox("Decisão do método",["under_review","approved","suspended","obsolete"])
                method_reviewer=reviewer_input("Revisor autenticado pelo método")
                method_reason=st.text_area("Justificativa da revisão do método")
                if st.form_submit_button("Registrar revisão do método"):
                    try:
                        set_catalog_item_status("analytical_methods",method_options[selected_method],method_status,method_reviewer,method_reason)
                        st.success("Revisão do método registrada no histórico imutável."); st.rerun()
                    except Exception as e: st.error(str(e))



        method_version_candidates=[x for x in catalog["methods"] if x["status"] in {"approved","suspended"}]
        method_verified_source_map={f"{x['title']} · {x['id'][:8]}":x["id"] for x in catalog["sources"] if x["verification_status"]=="verified"}
        if method_version_candidates:
            method_version_options={f"{x['code']} · v{x['version_number']} · {x['status']}":x["id"] for x in method_version_candidates}
            source_method_choice=st.selectbox("Método de origem para nova versão",list(method_version_options),key="method_successor_source")
            source_method_id=method_version_options[source_method_choice]
            source_method_row=next(x for x in method_version_candidates if x["id"]==source_method_id)
            if method_verified_source_map:
                source_values=list(method_verified_source_map.values())
                with st.form("create_version_analytical_methods",clear_on_submit=True):
                    successor_code=st.text_input("Novo código do método")
                    successor_name=st.text_input("Novo nome do método")
                    successor_source=st.selectbox(
                        "Fonte verificada da nova versão",list(method_verified_source_map),
                        index=source_values.index(source_method_row["source_id"]) if source_method_row["source_id"] in source_values else 0,
                    )
                    successor_version_label=st.text_input("Versão/edição atualizada (opcional)")
                    successor_description=st.text_area("Descrição atualizada (opcional)")
                    successor_limitations=st.text_area("Limitações atualizadas (opcional)")
                    successor_reviewer=reviewer_input("Revisor autenticado da nova versão do método")
                    successor_reason=st.text_area("Justificativa da nova versão do método")
                    if st.form_submit_button("Criar nova versão do método"):
                        try:
                            changes={"source_id":method_verified_source_map[successor_source]}
                            if successor_name.strip(): changes["name"]=successor_name.strip()
                            if successor_version_label.strip(): changes["version_label"]=successor_version_label.strip()
                            if successor_description.strip(): changes["description"]=successor_description.strip()
                            if successor_limitations.strip(): changes["limitations"]=successor_limitations.strip()
                            if changes["source_id"]==source_method_row["source_id"]: changes.pop("source_id")
                            create_catalog_item_version(
                                "analytical_methods",source_method_id,successor_code,
                                successor_reviewer,successor_reason,changes=changes,
                            )
                            st.success("Nova versão do método criada como rascunho.")
                            st.rerun()
                        except Exception as e: st.error(str(e))
            else:
                st.info("Verifique uma nova fonte técnica antes de criar a sucessora do método.")
        for method_row in catalog["methods"]:
            lineage=list_catalog_item_versions("analytical_methods",method_row["id"])
            if len(lineage)>1:
                with st.expander(f"Linhagem do método: {method_row['code']}"):
                    st.dataframe([dict(x) for x in lineage],width="stretch",hide_index=True)

    with tab_compat:
        st.markdown("**Cadastrar compatibilidade analítica**")
        approved_matrices=[x for x in catalog["matrices"] if x["status"]=="approved"]
        approved_parameters=[x for x in catalog["parameters"] if x["status"]=="approved"]
        approved_units=[x for x in catalog["units"] if x["status"]=="approved"]
        approved_methods=[x for x in catalog["methods"] if x["status"]=="approved"]
        verified_sources=[x for x in catalog["sources"] if x["verification_status"]=="verified"]
        if not all([approved_matrices,approved_parameters,approved_units,approved_methods,verified_sources]):
            st.info("A compatibilidade só pode ser criada quando matriz, parâmetro, unidade e método estiverem aprovados e houver fonte verificada.")
        else:
            matrix_map={x["code"]+" · "+x["name"]:x["id"] for x in approved_matrices}
            param_map={x["code"]+" · "+x["preferred_name"]:x["id"] for x in approved_parameters}
            unit_map={x["code"]+" · "+x["symbol"]:x["id"] for x in approved_units}
            method_map={x["code"]+" · "+x["name"]:x["id"] for x in approved_methods}
            source_map={x["title"]:x["id"] for x in verified_sources}
            with st.form("compatibility_create",clear_on_submit=True):
                cm=st.selectbox("Matriz",list(matrix_map))
                cp=st.selectbox("Parâmetro",list(param_map))
                cmethod=st.selectbox("Método",list(method_map))
                cu=st.selectbox("Unidade de entrada",list(unit_map))
                cn=st.selectbox("Unidade normalizada (opcional)",["Nenhuma"]+list(unit_map))
                cs=st.selectbox("Fonte verificada",list(source_map))
                conditions=st.text_area("Condições de aplicação")
                limitations=st.text_area("Limitações")
                st.caption("Novas compatibilidades começam em v1; sucessoras são criadas pelo fluxo de versionamento.")
                valid_from=st.text_input("Vigente a partir de (AAAA-MM-DD, opcional)")
                valid_until=st.text_input("Vigente até (AAAA-MM-DD, opcional)")
                if st.form_submit_button("Cadastrar compatibilidade como rascunho"):
                    try:
                        create_analytical_compatibility(matrix_map[cm],param_map[cp],method_map[cmethod],unit_map[cu],unit_map[cn] if cn!="Nenhuma" else None,source_map[cs],conditions or None,limitations or None,1,valid_from or None,valid_until or None)
                        st.success("Compatibilidade cadastrada como rascunho."); st.rerun()
                    except Exception as e: st.error(str(e))
        st.dataframe([dict(x) for x in catalog["compatibilities"]],width="stretch",hide_index=True)
        reviewed_compatibilities=[x for x in catalog["compatibilities"] if x["status"] in {"approved","suspended","obsolete"}]
        if reviewed_compatibilities:
            history_map={f"{x['id'][:8]} · v{x['version_number']} · {x['status']}":x["id"] for x in reviewed_compatibilities}
            history_choice=st.selectbox("Histórico da compatibilidade",list(history_map))
            st.dataframe([dict(x) for x in list_analytical_compatibility_reviews(history_map[history_choice])],width="stretch",hide_index=True)
            metadata_history=list_catalog_item_metadata_reviews("analytical_compatibilities",history_map[history_choice])
            if metadata_history:
                st.dataframe([dict(x) for x in metadata_history],width="stretch",hide_index=True)


        compatibility_suspendable=[x for x in catalog["compatibilities"] if x["status"]=="approved"]
        if compatibility_suspendable:
            suspend_options={f"v{x['version_number']} · {x['id'][:8]}":x["id"] for x in compatibility_suspendable}
            with st.form("suspend_approved_compatibility",clear_on_submit=True):
                suspend_choice=st.selectbox("Compatibilidade aprovada para suspensão",list(suspend_options))
                suspend_reviewer=reviewer_input("Revisor autenticado da suspensão")
                suspend_reason=st.text_area("Justificativa da suspensão")
                if st.form_submit_button("Suspender compatibilidade aprovada"):
                    try:
                        review_analytical_compatibility(
                            suspend_options[suspend_choice],False,suspend_reviewer,suspend_reason,
                        )
                        st.success("Compatibilidade suspensa. Uma nova versão poderá ser criada sem alterar vínculos antigos.")
                        st.rerun()
                    except Exception as e: st.error(str(e))

        compatibility_version_candidates=[x for x in catalog["compatibilities"] if x["status"] in {"approved","suspended"}]
        approved_matrix_map={f"{x['code']} · v{x['version_number']} · {x['name']}":x["id"] for x in catalog["matrices"] if x["status"]=="approved"}
        approved_parameter_map={f"{x['code']} · v{x['version_number']} · {x['preferred_name']}":x["id"] for x in catalog["parameters"] if x["status"]=="approved"}
        approved_method_map={f"{x['code']} · v{x['version_number']} · {x['name']}":x["id"] for x in catalog["methods"] if x["status"]=="approved"}
        approved_unit_map={f"{x['code']} · v{x['version_number']} · {x['symbol']}":x["id"] for x in catalog["units"] if x["status"]=="approved"}
        verified_source_map={f"{x['title']} · {x['id'][:8]}":x["id"] for x in catalog["sources"] if x["verification_status"]=="verified"}
        if compatibility_version_candidates:
            compatibility_version_options={f"v{x['version_number']} · {x['id'][:8]} · {x['status']}":x["id"] for x in compatibility_version_candidates}
            source_compatibility_choice=st.selectbox("Compatibilidade de origem para nova versão",list(compatibility_version_options),key="compatibility_successor_source")
            source_compatibility_id=compatibility_version_options[source_compatibility_choice]
            source_compatibility_row=next(x for x in compatibility_version_candidates if x["id"]==source_compatibility_id)
            if not all([approved_matrix_map,approved_parameter_map,approved_method_map,approved_unit_map,verified_source_map]):
                st.info("Para criar uma sucessora, mantenha matriz, parâmetro, método, unidade e fonte verificada aprovados. Se algum foi substituído, aprove primeiro a versão sucessora.")
            else:
                matrix_values=list(approved_matrix_map.values())
                parameter_values=list(approved_parameter_map.values())
                method_values=list(approved_method_map.values())
                unit_values=list(approved_unit_map.values())
                source_values=list(verified_source_map.values())
                normalized_options=["Nenhuma"]+list(approved_unit_map)
                normalized_values=[None]+unit_values
                with st.form("create_compatibility_successor",clear_on_submit=True):
                    successor_matrix=st.selectbox(
                        "Matriz da nova versão",list(approved_matrix_map),
                        index=matrix_values.index(source_compatibility_row["matrix_id"]) if source_compatibility_row["matrix_id"] in matrix_values else 0,
                    )
                    successor_parameter=st.selectbox(
                        "Parâmetro da nova versão",list(approved_parameter_map),
                        index=parameter_values.index(source_compatibility_row["parameter_id"]) if source_compatibility_row["parameter_id"] in parameter_values else 0,
                    )
                    successor_method=st.selectbox(
                        "Método da nova versão",list(approved_method_map),
                        index=method_values.index(source_compatibility_row["method_id"]) if source_compatibility_row["method_id"] in method_values else 0,
                    )
                    successor_input_unit=st.selectbox(
                        "Unidade de entrada da nova versão",list(approved_unit_map),
                        index=unit_values.index(source_compatibility_row["input_unit_id"]) if source_compatibility_row["input_unit_id"] in unit_values else 0,
                    )
                    successor_normalized_unit=st.selectbox(
                        "Unidade normalizada da nova versão",normalized_options,
                        index=normalized_values.index(source_compatibility_row["normalized_unit_id"]) if source_compatibility_row["normalized_unit_id"] in normalized_values else 0,
                    )
                    successor_source=st.selectbox(
                        "Fonte verificada da nova versão",list(verified_source_map),
                        index=source_values.index(source_compatibility_row["source_id"]) if source_compatibility_row["source_id"] in source_values else 0,
                    )
                    successor_conditions=st.text_area("Condições revisadas (opcional)")
                    successor_limitations=st.text_area("Limitações revisadas (opcional)")
                    successor_reviewer=reviewer_input("Revisor autenticado pela nova versão")
                    successor_reason=st.text_area("Justificativa da nova versão")
                    if st.form_submit_button("Criar sucessora da compatibilidade"):
                        try:
                            changes={
                                "matrix_id":approved_matrix_map[successor_matrix],
                                "parameter_id":approved_parameter_map[successor_parameter],
                                "method_id":approved_method_map[successor_method],
                                "input_unit_id":approved_unit_map[successor_input_unit],
                                "normalized_unit_id":approved_unit_map[successor_normalized_unit] if successor_normalized_unit!="Nenhuma" else None,
                                "source_id":verified_source_map[successor_source],
                            }
                            if successor_conditions.strip(): changes["conditions"]=successor_conditions
                            if successor_limitations.strip(): changes["limitations"]=successor_limitations
                            for key in ("matrix_id","parameter_id","method_id","input_unit_id","normalized_unit_id","source_id"):
                                if changes[key]==source_compatibility_row[key]:
                                    changes.pop(key)
                            create_analytical_compatibility_version(
                                source_compatibility_id,successor_reviewer,successor_reason,changes,
                            )
                            st.success("Nova versão criada como rascunho; vínculos laboratoriais antigos continuam associados à versão original.")
                            st.rerun()
                        except Exception as e: st.error(str(e))
        for compatibility_row in catalog["compatibilities"]:
            lineage=list_analytical_compatibility_versions(compatibility_row["id"])
            metadata_history=list_catalog_item_metadata_reviews("analytical_compatibilities",compatibility_row["id"])
            if metadata_history:
                with st.expander(f"Histórico de metadados da compatibilidade: {compatibility_row['id'][:8]}"):
                    st.dataframe([dict(x) for x in metadata_history],width="stretch",hide_index=True)
            if len(lineage)>1:
                with st.expander(f"Linhagem da compatibilidade: {compatibility_row['id'][:8]}"):
                    st.dataframe([dict(x) for x in lineage],width="stretch",hide_index=True)


        compatibility_drafts=[x for x in catalog["compatibilities"] if x["status"]=="draft"]
        if compatibility_drafts:
            compatibility_draft_options={f"v{x['version_number']} · {x['id'][:8]}":x["id"] for x in compatibility_drafts}
            with st.form("edit_draft_compatibility",clear_on_submit=True):
                draft_compatibility=st.selectbox("Compatibilidade em rascunho para editar",list(compatibility_draft_options))
                new_conditions=st.text_area("Novas condições (opcional)")
                new_limitations=st.text_area("Novas limitações (opcional)")
                edit_compat_reviewer=reviewer_input("Revisor autenticado da edição da compatibilidade")
                edit_compat_reason=st.text_area("Justificativa da edição da compatibilidade")
                if st.form_submit_button("Salvar edição auditada da compatibilidade"):
                    try:
                        changes={}
                        if new_conditions.strip(): changes["conditions"]=new_conditions
                        if new_limitations.strip(): changes["limitations"]=new_limitations
                        update_analytical_compatibility_metadata(
                            compatibility_draft_options[draft_compatibility],changes,
                            edit_compat_reviewer,edit_compat_reason,
                        )
                        st.success("Metadados da compatibilidade atualizados e auditados.")
                        st.rerun()
                    except Exception as e: st.error(str(e))

        reviewable=[x for x in catalog["compatibilities"] if x["status"] in {"draft","under_review"}]
        if reviewable:
            comp_map={f"v{x['version_number']} · {x['id'][:8]} · {x['status']}":x["id"] for x in reviewable}
            with st.form("compatibility_review"):
                comp=st.selectbox("Compatibilidade para revisar",list(comp_map))
                reviewer=reviewer_input("Revisor autenticado")
                approve=st.radio("Decisão",["Aprovar","Suspender"],horizontal=True)
                compatibility_reason=st.text_area("Justificativa obrigatória")
                if st.form_submit_button("Registrar revisão"):
                    try:
                        review_analytical_compatibility(comp_map[comp],approve=="Aprovar",reviewer,compatibility_reason)
                        st.success("Revisão da compatibilidade registrada."); st.rerun()
                    except Exception as e: st.error(str(e))

elif page=="Usuários e acesso" and ROLE=="administrator":
    st.subheader("Gestão de usuários e perfis")
    st.warning("Contas administradoras adicionais não podem ser criadas pela interface. Guarde a senha do administrador inicial em local seguro.")
    with st.form("create_user_form",clear_on_submit=True):
        new_username=st.text_input("Nome de usuário")
        new_display_name=st.text_input("Nome de exibição")
        new_role=st.selectbox("Perfil",[(k,v) for k,v in ROLES.items() if k!="administrator"],format_func=lambda x:x[1])
        new_user_password=st.text_input("Senha inicial (mínimo de 12 caracteres)",type="password")
        new_user_password_confirm=st.text_input("Confirme a senha inicial",type="password")
        if st.form_submit_button("Criar conta"):
            try:
                if new_user_password != new_user_password_confirm:
                    raise ValueError("As senhas não coincidem.")
                create_user(USER["id"],new_username,new_display_name,new_user_password,new_role[0])
                st.success("Conta criada. Compartilhe a senha inicial por canal seguro e oriente a troca no primeiro acesso.")
                st.rerun()
            except Exception as e: st.error(str(e))
    st.divider()
    st.subheader("Eventos recentes de segurança")
    st.dataframe([dict(x) for x in list_auth_events(100)],width="stretch",hide_index=True)
    st.divider()
    for account in list_users():
        with st.container(border=True):
            st.write(f"**{account['display_name']}** · {account['username']} · {ROLES[account['role']]}")
            st.caption(f"Status: {account['status']} · Último acesso: {account['last_login_at'] or 'nunca'} · Troca de senha: {'pendente' if account['must_change_password'] else 'concluída'}")
            if account["id"]!=USER["id"]:
                label="Desativar conta" if account["status"]=="active" else "Reativar conta"
                if st.button(label,key=f"user_status_{account['id']}"):
                    try:
                        set_user_status(USER["id"],account["id"],account["status"]!="active")
                        st.success("Status da conta atualizado.")
                        st.rerun()
                    except Exception as e: st.error(str(e))

elif page=="Backup e restauração":
    st.subheader("Backup completo")
    st.warning("O pacote inclui o banco SQLite e todos os documentos originais. Guarde-o em local externo protegido.")
    if st.button("Gerar backup completo",type="primary"):
        try:
            backup_dir=Path(DB).parent/"backups"
            backup_path=backup_dir/f"agrointel_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.zip"
            result=create_full_backup(backup_path)
            st.session_state["last_backup_path"]=str(backup_path)
            st.success(f"Backup criado: {result['files']} arquivos · {result['size_bytes']} bytes.")
        except Exception as e: st.error(f"Falha ao criar backup: {e}")
    backup_path=st.session_state.get("last_backup_path")
    if backup_path and Path(backup_path).is_file():
        st.download_button("Baixar pacote de backup",Path(backup_path).read_bytes(),file_name=Path(backup_path).name,mime="application/zip")
    st.divider()
    st.subheader("Restaurar backup")
    st.error("A restauração substitui o banco e a pasta de documentos atuais. Faça um backup antes e feche outras instâncias do AGROINTEL.")
    uploaded_backup=st.file_uploader("Selecionar pacote ZIP de backup (até 20 MB)",type=["zip"],key="restore_backup")
    local_backup_path=st.text_input("Ou informe o caminho local completo do ZIP (para backups maiores)")
    st.caption("O caminho deve existir no computador que executa o AGROINTEL. O serviço valida o manifesto, os hashes e o banco antes de substituir os dados.")
    confirm_restore=st.checkbox("Confirmo que desejo substituir os dados locais pelo conteúdo deste backup.")
    has_backup=bool(uploaded_backup or local_backup_path.strip())
    if st.button("Restaurar pacote",disabled=not (has_backup and confirm_restore)):
        try:
            if local_backup_path.strip():
                result=restore_full_backup(Path(local_backup_path.strip()))
            else:
                with tempfile.NamedTemporaryFile(suffix=".zip",delete=False) as temp:
                    temp.write(uploaded_backup.getvalue())
                    temp_path=Path(temp.name)
                try:
                    result=restore_full_backup(temp_path)
                finally:
                    temp_path.unlink(missing_ok=True)
            st.success(f"Restauração concluída. Versão do banco: {result['schema_version']}; documentos: {result['documents_restored']}. Reinicie o aplicativo.")
        except Exception as e: st.error(f"Restauração não realizada: {e}")
else:
    report=integrity_report(); st.json(report)
    if report["integrity"]=="ok" and not report["foreign_key_violations"]: st.success("Verificações estruturais básicas aprovadas.")
    else: st.error("Inconsistência encontrada; preserve o banco e investigue.")
    st.divider()
    st.subheader("Auditoria operacional")
    operational_events=[dict(x) for x in list_operational_audit_events(ORG,200)]
    st.dataframe(operational_events,width="stretch",hide_index=True)
    st.download_button(
        "Exportar auditoria operacional JSON",
        json.dumps(operational_events,ensure_ascii=False,indent=2),
        file_name="agrointel_auditoria_operacional.json",
        mime="application/json",
    )
st.divider(); st.caption("AGROINTEL Soil · núcleo modular em desenvolvimento · motor agronômico ainda desabilitado")
