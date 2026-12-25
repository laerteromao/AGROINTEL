"""Interface do núcleo modular AGROINTEL Soil."""
import sys
import tempfile
from datetime import datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/"src"))
import streamlit as st
from agrointel.database import initialize_database,integrity_report
from agrointel.document_storage import attach_report_document,read_report_document,attach_report_revision,read_report_revision_document
from agrointel.backup_service import create_full_backup,restore_full_backup,list_document_anomalies,quarantine_document_anomalies
from agrointel.services import (ensure_default_organization,create_property,create_field,create_sample,list_properties,list_fields,list_samples,active_properties,active_fields,field_option_label,create_laboratory,create_report,link_report_sample,add_lab_result,review_report_sample,review_lab_result,close_report_review,list_laboratories,list_reports,list_report_samples,list_report_sample_link_history,list_lab_results,list_report_revisions,create_lab_result_catalog_link,review_lab_result_catalog_link,list_lab_result_catalog_links,list_technical_catalog,create_lab_result_normalization,review_lab_result_normalization,list_lab_result_normalizations,create_technical_source,verify_technical_source,list_technical_source_reviews,create_catalog_item,create_analytical_method,set_catalog_item_status,create_analytical_compatibility,review_analytical_compatibility,validate_analytical_compatibility,reopen_report_review,reopen_report_sample_link,update_property,archive_property,update_field,archive_field,update_sample,archive_sample,update_laboratory,archive_laboratory,list_all_laboratories)
st.set_page_config(page_title="AGROINTEL Soil",page_icon="🌱",layout="wide")
DB=initialize_database(); ORG=ensure_default_organization()
st.title("AGROINTEL Soil")
st.caption("Gestão técnica de propriedades, talhões e amostras de solo")
st.warning("Versão inicial de desenvolvimento. Não utilizar com dados reais nem emitir recomendações agronômicas.")
page=st.sidebar.radio("Navegação",["Painel","Propriedades","Talhões","Amostras","Laudos laboratoriais","Manutenção de cadastros","Catálogo técnico","Integridade do banco","Backup e restauração"])
if page=="Painel":
    p,f,s=list_properties(ORG),list_fields(ORG),list_samples(ORG)
    a,b,c=st.columns(3); a.metric("Propriedades",len(p)); b.metric("Talhões",len(f)); c.metric("Amostras",len(s))
    st.write("Banco de desenvolvimento:",str(DB)); st.info("Esta versão utiliza banco separado. O banco legado agrointel.db não é aberto nem alterado.")
elif page=="Propriedades":
    with st.form("property",clear_on_submit=True):
        name=st.text_input("Nome da propriedade*"); city=st.text_input("Município"); uf=st.text_input("UF",max_chars=2); area=st.number_input("Área total (ha), opcional",min_value=0.0,value=0.0)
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
    fields=active_fields(ORG); mapping={field_option_label(x):x["id"] for x in fields}
    with st.form("sample",clear_on_submit=True):
        code=st.text_input("Identificação interna*"); date=st.date_input("Data de coleta",value=None); top=st.number_input("Profundidade inicial (cm)",min_value=0.0,value=None); bottom=st.number_input("Profundidade final (cm)",min_value=0.0,value=None); selected=st.multiselect("Talhões abrangidos",list(mapping)); purpose=st.text_input("Finalidade"); notes=st.text_area("Observações")
        if st.form_submit_button("Salvar amostra"):
            try: create_sample(ORG,code,date.isoformat() if date else None,top,bottom,[mapping[x] for x in selected],purpose,notes); st.success("Amostra cadastrada.")
            except Exception as e: st.error(str(e))
    st.caption("Profundidades desconhecidas permanecem nulas. Vínculo territorial não comprova representatividade.")
    st.dataframe([dict(x) for x in list_samples(ORG)],use_container_width=True,hide_index=True)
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
        issued=st.date_input("Data de emissão",value=None)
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
        if current["status"] in {"accepted","rejected"}:
            with st.expander("Reabrir laudo encerrado"):
                with st.form("reopen_report_"+rid):
                    reopen_author=st.text_input("Nome do responsável pela reabertura")
                    reopen_reason=st.text_area("Motivo da reabertura")
                    if st.form_submit_button("Reabrir laudo"):
                        try:
                            reopen_report_review(ORG,rid,reopen_author,reopen_reason)
                            st.success("Laudo reaberto para nova conferência."); st.rerun()
                        except Exception as e: st.error(str(e))
        if current["document_storage_key"]:
            document_download_key=f"document_download_{rid}"
            if st.button("Preparar download do documento original",key=f"prepare_document_{rid}"):
                try:
                    st.session_state[document_download_key]=read_report_document(ORG,rid)
                except Exception as e:
                    st.error(f"Documento registrado, mas não pôde ser lido: {e}")
            if document_download_key in st.session_state:
                st.download_button("Baixar documento original",st.session_state[document_download_key],
                    file_name=current["document_filename"] or "laudo-original",
                    mime=current["document_mime_type"] or "application/octet-stream",
                    key=f"download_document_{rid}")
                if st.button("Limpar documento da memória",key=f"clear_document_{rid}"):
                    del st.session_state[document_download_key]
                    st.rerun()
        st.divider()
        st.subheader("Histórico e retificação documental")
        revisions=list_report_revisions(ORG,rid)
        for revision in revisions:
            st.write(f"**Versão {revision['version_number']}** · {revision['revision_kind']} · {revision['version_status']}")
            st.caption(f"Motivo: {revision['reason']} · Registro: {revision['created_at']} · Autor: {revision['author_label'] or 'não identificado'}")
            if revision["document_storage_key"]:
                revision_download_key=f"revision_document_download_{revision['id']}"
                if st.button(f"Preparar download da versão {revision['version_number']}",key=f"prepare_revision_{revision['id']}"):
                    try:
                        st.session_state[revision_download_key]=read_report_revision_document(ORG,revision["id"])
                    except Exception as e:
                        st.error(f"Documento da versão {revision['version_number']} indisponível: {e}")
                if revision_download_key in st.session_state:
                    st.download_button(
                        f"Baixar versão {revision['version_number']}",
                        st.session_state[revision_download_key],
                        file_name=revision["document_filename"] or f"laudo-v{revision['version_number']}",
                        mime=revision["document_mime_type"] or "application/octet-stream",
                        key=f"revision_download_{revision['id']}")
                    if st.button("Limpar versão da memória",key=f"clear_revision_{revision['id']}"):
                        del st.session_state[revision_download_key]
                        st.rerun()
        link_history=list_report_sample_link_history(ORG,rid)
        if link_history:
            with st.expander("Vínculos de amostra substituídos"):
                for old_link in link_history:
                    st.write(f"Versão {old_link['version_number']} · {old_link['laboratory_sample_label']} → {old_link['sample_code']} · substituído")
        with st.expander("Registrar nova versão / retificação"):
            st.warning("A versão anterior será preservada. Retificação oficial e correção administrativa são classificações distintas.")
            with st.form("report_revision",clear_on_submit=True):
                revision_kind=st.selectbox("Natureza",["official_correction","administrative_correction"],format_func=lambda x:"Retificação oficial emitida pelo laboratório" if x=="official_correction" else "Correção administrativa/manual")
                revision_reason=st.text_area("Motivo obrigatório")
                revision_author=st.text_input("Nome do responsável (obrigatório para retificação oficial)")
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
            if item["link_status"]=="pending":
                link_reviewer=st.text_input("Responsável pela conferência do vínculo",key="link_reviewer_"+item["sample_id"])
                c1,c2=st.columns(2)
                if c1.button("Confirmar vínculo",key="confirm_"+item["sample_id"]):
                    try: review_report_sample(ORG,rid,item["sample_id"],True,link_reviewer); st.rerun()
                    except Exception as e: st.error(str(e))
                if c2.button("Rejeitar vínculo",key="reject_"+item["sample_id"]):
                    try: review_report_sample(ORG,rid,item["sample_id"],False,link_reviewer); st.rerun()
                    except Exception as e: st.error(str(e))
            elif item["link_status"]=="rejected" and current["status"]=="pending_review":
                with st.expander("Corrigir vínculo rejeitado · "+item["sample_code"]):
                    with st.form("reopen_link_"+rid+"_"+item["sample_id"]):
                        link_author=st.text_input("Nome do responsável pela correção")
                        link_reason=st.text_area("Motivo da correção")
                        if st.form_submit_button("Reabrir vínculo"):
                            try:
                                reopen_report_sample_link(ORG,rid,item["sample_id"],link_author,link_reason)
                                st.success("Vínculo voltou para conferência."); st.rerun()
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
                st.write(f"{item['original_parameter_label']}: {item['original_value_text']} {item['original_unit_text'] or ''} · {item['quality_status']} · {item['record_status']}")
                if item["record_status"]=="active":
                    choice=st.selectbox("Conferência",["Selecione...","accepted","accepted_with_warning","restricted","rejected_for_use"],key="quality_"+item["id"])
                    result_reviewer=st.text_input("Responsável pela conferência do resultado",key="result_reviewer_"+item["id"])
                    if st.button("Salvar conferência",key="save_quality_"+item["id"]):
                        if choice=="Selecione...":
                            st.warning("Escolha explicitamente o estado de conferência.")
                        else:
                            try: review_lab_result(ORG,item["id"],choice,reviewer_label=result_reviewer); st.rerun()
                            except Exception as e: st.error(str(e))
            report_reviewer=st.text_input("Responsável pelo encerramento do laudo",key="report_reviewer_"+rid)
            if st.button("Encerrar laudo como aceito",key="accept_report_"+rid):
                try: close_report_review(ORG,rid,True,reviewer_label=report_reviewer); st.success("Laudo aceito para registro.")
                except Exception as e: st.error(str(e))
            if st.button("Encerrar laudo como rejeitado",key="reject_report_"+rid):
                try: close_report_review(ORG,rid,False,reviewer_label=report_reviewer); st.success("Laudo rejeitado.")
                except Exception as e: st.error(str(e))

        # Associação controlada ao catálogo: somente após encerramento e aceitação do laudo.
        current=next(r for r in reports if r["id"]==rid)
        if current["status"]=="accepted":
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
                            reviewer=st.text_input("Revisor responsável",key=f"catalog_reviewer_{link['id']}")
                            review_reason=st.text_area("Observação da revisão (opcional)",key=f"catalog_reason_{link['id']}")
                            decision=st.radio("Decisão",["Selecione...","Aprovar associação","Rejeitar associação"],horizontal=True,key=f"catalog_decision_{link['id']}")
                            if st.form_submit_button("Registrar decisão"):
                                if decision=="Selecione...":
                                    st.warning("Escolha explicitamente aprovar ou rejeitar.")
                                else:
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
                            norm_reviewer=st.text_input("Revisor da normalização",key=f"norm_reviewer_{norm['id']}")
                            norm_reason=st.text_area("Observação da revisão",key=f"norm_reason_{norm['id']}")
                            norm_decision=st.radio("Decisão",["Selecione...","Aprovar normalização","Rejeitar normalização"],horizontal=True,key=f"norm_decision_{norm['id']}")
                            if st.form_submit_button("Registrar revisão da normalização"):
                                if norm_decision=="Selecione...":
                                    st.warning("Escolha explicitamente aprovar ou rejeitar.")
                                else:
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

    st.dataframe([dict(x) for x in reports],use_container_width=True,hide_index=True)
elif page=="Catálogo técnico":
    st.subheader("Catálogo técnico controlado")
    st.warning("Registros começam como rascunho. Não cadastre referências agronômicas como aprovadas sem conferência documental e técnica.")
    catalog=list_technical_catalog()
    tab_sources,tab_items,tab_methods,tab_compat=st.tabs(["Fontes técnicas","Matrizes, parâmetros e unidades","Métodos analíticos","Compatibilidades"])
    with tab_sources:
        st.markdown("**Cadastrar fonte bibliográfica ou normativa**")
        with st.form("technical_source_create",clear_on_submit=True):
            title=st.text_input("Título da fonte*")
            institution=st.text_input("Instituição/editora")
            authors=st.text_input("Autores")
            edition=st.text_input("Edição")
            year=st.number_input("Ano de publicação",min_value=1000,max_value=2200,value=None)
            identifier=st.text_input("ISBN, DOI ou identificador")
            url=st.text_input("URL")
            locator=st.text_input("Página, capítulo, tabela ou seção")
            notes=st.text_area("Notas")
            if st.form_submit_button("Cadastrar fonte como não verificada"):
                try:
                    create_technical_source(title,institution or None,authors or None,edition or None,int(year) if year is not None else None,identifier or None,url or None,locator or None,notes=notes or None)
                    st.success("Fonte cadastrada como não verificada."); st.rerun()
                except Exception as e: st.error(str(e))
        for source in catalog["sources"]:
            with st.expander(f"{source['title']} · {source['verification_status']}"):
                st.caption(f"{source['institution'] or 'Instituição não informada'} · {source['publication_year'] or 'Ano não informado'} · {source['locator'] or 'Localizador não informado'}")
                st.write(source["url"] or "Sem URL registrada")
                history=list_technical_source_reviews(source["id"])
                for event in history:
                    st.write(f"{event['created_at']} · {event['verification_status']} · {event['reviewer_label']}: {event['reason']}")
                source_options={"verified":["under_review","rejected"],"under_review":["verified","rejected"],"rejected":["under_review","verified"]}[source["verification_status"]]
                with st.form(f"source_review_{source['id']}"):
                    decision=st.selectbox("Resultado da revisão",source_options,format_func=lambda x:{"under_review":"Em análise","verified":"Verificada","rejected":"Rejeitada"}[x])
                    reviewer=st.text_input("Revisor responsável")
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
            dimension_options=["dimensionless","mass_concentration","molar_concentration","charge_concentration","mass_fraction","volume_fraction","length","area","volume","mass","time","temperature","pressure","electrical_conductivity"]
            dimension=st.selectbox("Dimensão controlada",dimension_options) if kind in {"parameters","measurement_units"} else None
            unit_name=st.text_input("Nome por extenso (obrigatório para unidade)")
            description=st.text_area("Descrição")
            definition=st.text_area("Definição da unidade")
            if st.form_submit_button("Cadastrar como rascunho"):
                try:
                    create_catalog_item(kind,code,name,dimension or None,description or None,unit_name or None,definition or None)
                    st.success("Item cadastrado como rascunho."); st.rerun()
                except Exception as e: st.error(str(e))
        for key,label,table in [("matrices","Matrizes","matrices"),("parameters","Parâmetros","parameters"),("units","Unidades","measurement_units")]:
            st.markdown(f"**{label}**")
            st.dataframe([dict(x) for x in catalog[key]],use_container_width=True,hide_index=True)
            for item in catalog[key]:
                transitions={"draft":["under_review"],"under_review":["approved","suspended"],
                             "approved":["suspended","obsolete"],"suspended":["under_review","obsolete"],
                             "obsolete":[]}.get(item["status"],[])
                if transitions:
                    with st.expander(f"Revisar {item['code']} · {item['status']}"):
                        with st.form(f"catalog_review_{table}_{item['id']}"):
                            next_status=st.selectbox("Próximo estado",transitions,key=f"catalog_status_{item['id']}")
                            item_reviewer=st.text_input("Responsável pela revisão",key=f"catalog_reviewer_{item['id']}")
                            item_reason=st.text_area("Motivo obrigatório",key=f"catalog_reason_{item['id']}")
                            if st.form_submit_button("Registrar revisão do item"):
                                try:
                                    set_catalog_item_status(table,item["id"],next_status,item_reviewer,item_reason)
                                    st.success("Estado do item atualizado com autoria e justificativa."); st.rerun()
                                except Exception as e: st.error(str(e))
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
        st.dataframe([dict(x) for x in catalog["methods"]],use_container_width=True,hide_index=True)
        for method in catalog["methods"]:
            transitions={"draft":["under_review"],"under_review":["approved","suspended"],
                         "approved":["suspended","obsolete"],"suspended":["under_review","obsolete"],
                         "obsolete":[]}.get(method["status"],[])
            if transitions:
                with st.expander(f"Revisar método {method['code']} · {method['status']}"):
                    with st.form(f"method_review_{method['id']}"):
                        next_status=st.selectbox("Próximo estado",transitions,key=f"method_status_{method['id']}")
                        method_reviewer=st.text_input("Responsável pela revisão",key=f"method_reviewer_{method['id']}")
                        method_reason=st.text_area("Motivo obrigatório",key=f"method_reason_{method['id']}")
                        if st.form_submit_button("Registrar revisão do método"):
                            try:
                                set_catalog_item_status("analytical_methods",method["id"],next_status,method_reviewer,method_reason)
                                st.success("Estado do método atualizado."); st.rerun()
                            except Exception as e: st.error(str(e))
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
                version=st.number_input("Versão",min_value=1,value=1)
                valid_from=st.date_input("Vigente a partir de",value=None)
                valid_until=st.date_input("Vigente até",value=None)
                if st.form_submit_button("Cadastrar compatibilidade como rascunho"):
                    try:
                        create_analytical_compatibility(matrix_map[cm],param_map[cp],method_map[cmethod],unit_map[cu],unit_map[cn] if cn!="Nenhuma" else None,source_map[cs],conditions or None,limitations or None,int(version),valid_from or None,valid_until or None)
                        st.success("Compatibilidade cadastrada como rascunho."); st.rerun()
                    except Exception as e: st.error(str(e))
        st.dataframe([dict(x) for x in catalog["compatibilities"]],use_container_width=True,hide_index=True)
        for compatibility_row in catalog["compatibilities"]:
            if compatibility_row["status"]=="approved":
                valid,validation_reason=validate_analytical_compatibility(compatibility_row["id"])
                if not valid:
                    st.warning(f"Compatibilidade {compatibility_row['id'][:8]} permanece aprovada no histórico, mas está bloqueada para novos usos: {validation_reason}")
        reviewable=[x for x in catalog["compatibilities"] if x["status"] in {"draft","under_review"} or (x["status"]=="suspended" and x["review_decision"]=="rejected")]
        if reviewable:
            comp_map={f"v{x['version_number']} · {x['id'][:8]} · {x['status']}":x["id"] for x in reviewable}
            with st.form("compatibility_review"):
                comp=st.selectbox("Compatibilidade para revisar",list(comp_map))
                reviewer=st.text_input("Revisor responsável")
                reason=st.text_area("Motivo obrigatório da decisão")
                approve=st.radio("Decisão",["Selecione...","Aprovar","Rejeitar"],horizontal=True)
                if st.form_submit_button("Registrar revisão"):
                    if approve=="Selecione...":
                        st.warning("Escolha explicitamente aprovar ou rejeitar.")
                    else:
                        try:
                            review_analytical_compatibility(comp_map[comp],approve=="Aprovar",reviewer,reason)
                            st.success("Revisão da compatibilidade registrada."); st.rerun()
                        except Exception as e: st.error(str(e))

elif page=="Manutenção de cadastros":
    st.subheader("Edição e arquivamento auditáveis")
    st.caption("As alterações exigem responsável e motivo. O histórico anterior é preservado; não há exclusão física.")
    tab_props,tab_fields,tab_samples,tab_labs=st.tabs(["Propriedades","Talhões","Amostras","Laboratórios"])
    with tab_props:
        props=[x for x in list_properties(ORG) if x["status"]=="active"]
        if props:
            pmap={f"{x['name']} · {x['id'][:8]}":x for x in props}
            pkey=st.selectbox("Propriedade",list(pmap),key="maint_prop")
            p=pmap[pkey]
            with st.form("maint_property_update"):
                pname=st.text_input("Nome",value=p["name"])
                pmunicipality=st.text_input("Município",value=p["municipality"] or "")
                pstate=st.text_input("UF",value=p["state"] or "MT",max_chars=2)
                parea=st.number_input("Área total (ha)",min_value=0.0,value=float(p["total_area_ha"] or 0))
                pauthor=st.text_input("Responsável")
                preason=st.text_area("Motivo")
                if st.form_submit_button("Salvar alterações da propriedade"):
                    try:
                        update_property(ORG,p["id"],pname,pmunicipality,pstate,parea or None,pauthor,preason)
                        st.success("Propriedade atualizada com trilha de auditoria."); st.rerun()
                    except Exception as e: st.error(str(e))
            with st.form("maint_property_archive"):
                p_archive_author=st.text_input("Responsável pelo arquivamento",key="p_archive_author")
                p_archive_reason=st.text_area("Motivo do arquivamento",key="p_archive_reason")
                if st.form_submit_button("Arquivar propriedade"):
                    try:
                        archive_property(ORG,p["id"],p_archive_author,p_archive_reason)
                        st.success("Propriedade arquivada."); st.rerun()
                    except Exception as e: st.error(str(e))
        else: st.info("Não há propriedades ativas.")
    with tab_fields:
        fields=[x for x in list_fields(ORG) if x["status"]=="active"]
        if fields:
            fmap={f"{x['property_name']} · {x['code']} · {x['id'][:8]}":x for x in fields}
            fkey=st.selectbox("Talhão",list(fmap),key="maint_field")
            field=fmap[fkey]
            with st.form("maint_field_update"):
                fcode=st.text_input("Código",value=field["code"])
                fname=st.text_input("Nome",value=field["name"] or "")
                farea=st.number_input("Área (ha)",min_value=0.0,value=float(field["area_ha"] or 0))
                fcrop=st.text_input("Cultura anterior",value=field["previous_crop"] or "")
                fsystem=st.text_input("Sistema de cultivo",value=field["cultivation_system"] or "")
                fauthor=st.text_input("Responsável")
                freason=st.text_area("Motivo")
                if st.form_submit_button("Salvar alterações do talhão"):
                    try:
                        update_field(ORG,field["id"],fcode,fname,farea or None,fcrop,fsystem,fauthor,freason)
                        st.success("Talhão atualizado com trilha de auditoria."); st.rerun()
                    except Exception as e: st.error(str(e))
            with st.form("maint_field_archive"):
                f_archive_author=st.text_input("Responsável pelo arquivamento",key="f_archive_author")
                f_archive_reason=st.text_area("Motivo do arquivamento",key="f_archive_reason")
                if st.form_submit_button("Arquivar talhão"):
                    try:
                        archive_field(ORG,field["id"],f_archive_author,f_archive_reason)
                        st.success("Talhão arquivado."); st.rerun()
                    except Exception as e: st.error(str(e))
        else: st.info("Não há talhões ativos.")
    with tab_samples:
        samples=[x for x in list_samples(ORG) if x["status"]=="active"]
        if samples:
            smap={f"{x['sample_code']} · {x['id'][:8]}":x for x in samples}
            skey=st.selectbox("Amostra",list(smap),key="maint_sample")
            sample=smap[skey]
            with st.form("maint_sample_update"):
                scode=st.text_input("Identificação",value=sample["sample_code"])
                scollected=st.text_input("Data de coleta (AAAA-MM-DD)",value=sample["collected_at"] or "")
                stop=st.number_input("Profundidade inicial (cm)",min_value=0.0,value=sample["depth_top_cm"])
                sbottom=st.number_input("Profundidade final (cm)",min_value=0.0,value=sample["depth_bottom_cm"])
                spurpose=st.text_input("Finalidade",value=sample["purpose"] or "")
                snotes=st.text_area("Observações",value=sample["notes"] or "")
                sauthor=st.text_input("Responsável")
                sreason=st.text_area("Motivo")
                if st.form_submit_button("Salvar alterações da amostra"):
                    try:
                        update_sample(ORG,sample["id"],scode,scollected or None,stop,sbottom,spurpose,snotes,sauthor,sreason)
                        st.success("Amostra atualizada com trilha de auditoria."); st.rerun()
                    except Exception as e: st.error(str(e))
            with st.form("maint_sample_archive"):
                s_archive_author=st.text_input("Responsável pelo arquivamento",key="s_archive_author")
                s_archive_reason=st.text_area("Motivo do arquivamento",key="s_archive_reason")
                if st.form_submit_button("Arquivar amostra"):
                    try:
                        archive_sample(ORG,sample["id"],s_archive_author,s_archive_reason)
                        st.success("Amostra arquivada."); st.rerun()
                    except Exception as e: st.error(str(e))
        else: st.info("Não há amostras ativas.")
    with tab_labs:
        laboratories=list_all_laboratories(ORG)
        active_labs=[x for x in laboratories if x["status"]=="active"]
        if active_labs:
            lmap={f"{x['name']} · {x['id'][:8]}":x for x in active_labs}
            lkey=st.selectbox("Laboratório",list(lmap),key="maint_lab")
            lab=lmap[lkey]
            with st.form("maint_lab_update"):
                lname=st.text_input("Nome",value=lab["name"])
                lauthor=st.text_input("Responsável")
                lreason=st.text_area("Motivo")
                if st.form_submit_button("Salvar alterações do laboratório"):
                    try:
                        update_laboratory(ORG,lab["id"],lname,lauthor,lreason)
                        st.success("Laboratório atualizado com trilha de auditoria."); st.rerun()
                    except Exception as e: st.error(str(e))
            with st.form("maint_lab_archive"):
                l_archive_author=st.text_input("Responsável pelo arquivamento",key="l_archive_author")
                l_archive_reason=st.text_area("Motivo do arquivamento",key="l_archive_reason")
                if st.form_submit_button("Arquivar laboratório"):
                    try:
                        archive_laboratory(ORG,lab["id"],l_archive_author,l_archive_reason)
                        st.success("Laboratório arquivado."); st.rerun()
                    except Exception as e: st.error(str(e))
        else: st.info("Não há laboratórios ativos.")
    st.divider()
    st.caption("Registros arquivados permanecem preservados e não aparecem nas opções de novos cadastros.")

elif page=="Backup e restauração":
    st.subheader("Backup completo")
    st.warning("O pacote inclui o banco SQLite e todos os documentos originais. Guarde-o em local externo protegido.")
    anomalies=list_document_anomalies()
    if anomalies:
        st.warning("Há arquivos não reconhecidos ou sem vínculo no banco. Revise antes de gerar o backup.")
        st.dataframe(anomalies,use_container_width=True,hide_index=True)
        confirm_quarantine=st.checkbox("Confirmo mover os arquivos listados para a pasta de quarentena.")
        if st.button("Mover arquivos listados para quarentena",disabled=not confirm_quarantine):
            try:
                moved=quarantine_document_anomalies(confirmed=True)
                st.success(f"{len(moved)} arquivo(s) movido(s) para quarentena. Os arquivos foram preservados.")
                st.rerun()
            except Exception as e:
                st.error(f"Não foi possível concluir a quarentena: {e}")
    if st.button("Gerar backup completo",type="primary"):
        try:
            backup_dir=Path(DB).parent/"backups"
            backup_path=backup_dir/f"agrointel_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.zip"
            result=create_full_backup(backup_path)
            st.session_state["last_backup_path"]=str(backup_path)
            st.session_state.pop("last_backup_download_data",None)
            st.success(f"Backup criado: {result['files']} arquivos · {result['size_bytes']} bytes.")
        except Exception as e: st.error(f"Falha ao criar backup: {e}")
    backup_path=st.session_state.get("last_backup_path")
    if backup_path and Path(backup_path).is_file():
        if st.button("Preparar download do backup",key="prepare_backup_download"):
            try:
                st.session_state["last_backup_download_data"]=Path(backup_path).read_bytes()
            except Exception as e:
                st.error(f"Não foi possível carregar o backup para download: {e}")
        if "last_backup_download_data" in st.session_state:
            st.download_button("Baixar pacote de backup",st.session_state["last_backup_download_data"],
                file_name=Path(backup_path).name,mime="application/zip",key="download_backup")
            if st.button("Limpar backup da memória",key="clear_backup_download"):
                del st.session_state["last_backup_download_data"]
                st.rerun()
    st.divider()
    st.subheader("Restaurar backup")
    st.error("A restauração substitui o banco e a pasta de documentos atuais. Faça um backup antes e feche outras instâncias do AGROINTEL.")
    uploaded_backup=st.file_uploader("Selecionar pacote ZIP de backup",type=["zip"],key="restore_backup")
    confirm_restore=st.checkbox("Confirmo que desejo substituir os dados locais pelo conteúdo deste backup.")
    if st.button("Restaurar pacote",disabled=not (uploaded_backup and confirm_restore)):
        try:
            with tempfile.NamedTemporaryFile(suffix=".zip",delete=False) as temp:
                uploaded_backup.seek(0)
                shutil.copyfileobj(uploaded_backup,temp,length=1024*1024)
                temp.flush()
                temp_path=Path(temp.name)
            try:
                result=restore_full_backup(temp_path)
                st.success(f"Restauração concluída. Versão do banco: {result['schema_version']}; documentos: {result['documents_restored']}. Reinicie o aplicativo.")
            finally: temp_path.unlink(missing_ok=True)
        except Exception as e: st.error(f"Restauração não realizada: {e}")
else:
    report=integrity_report(); st.json(report)
    if report["integrity"]=="ok" and not report["foreign_key_violations"]: st.success("Verificações estruturais básicas aprovadas.")
    else: st.error("Inconsistência encontrada; preserve o banco e investigue.")
st.divider(); st.caption("AGROINTEL Soil · núcleo modular em desenvolvimento · motor agronômico ainda desabilitado")
