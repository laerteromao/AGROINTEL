# AGROINTEL Soil — Especificação Técnica Inicial
## Dicionário de dados e modelo relacional
**Versão:** 0.1 — minuta técnica para revisão  
**Base:** Arquitetura AGROINTEL Soil v1.1  
**Escopo:** estrutura inicial do banco local SQLite; sem ativação de regras agronômicas não validadas.

---

## 1. Objetivo e limites

Este documento converte requisitos da arquitetura v1.1 em uma primeira proposta de entidades, campos, relacionamentos e restrições para o banco de dados.

Esta é uma **especificação inicial**, não um esquema pronto para produção. Antes de criar o banco definitivo, devem ser revisados: tipos e obrigatoriedade dos campos, cardinalidades, permissões, estados de ciclo de vida, regras de integridade e testes.

### 1.1 Princípios obrigatórios

1. Preservar dados originais; não sobrescrever silenciosamente.
2. Distinguir dado original, normalizado, calculado, interpretado e decidido.
3. Ausência de informação nunca será convertida em zero.
4. Método, parâmetro, matriz e unidade são dimensões distintas.
5. Não presumir equivalência entre métodos ou profundidades.
6. Toda alteração técnica relevante deve ser rastreável.
7. Uma recomendação não comprova execução.
8. O sistema apoia o profissional; não aprova decisões agronômicas por conta própria.
9. Atendimentos pontuais podem existir sem propriedade ou talhão previamente cadastrados.
10. Dados pertencentes a organizações diferentes devem permanecer isolados.

### 1.2 Convenções

- Chaves primárias: `id` como UUID textual (`TEXT`) gerado pela aplicação.
- Datas e horários: ISO 8601 em UTC, armazenados como `TEXT`.
- Datas sem horário: `YYYY-MM-DD`.
- Valores quantitativos: `REAL` quando a precisão decimal for adequada; `INTEGER` para contagens; valores financeiros poderão usar centavos inteiros.
- Booleanos: `INTEGER` com valores `0` e `1`.
- Campos de domínio controlado: tabelas de domínio ou `CHECK`, evitando texto livre para estados críticos.
- Exclusão: preferir arquivamento ou exclusão lógica. Não usar cascata destrutiva em registros técnicos.
- Cada tabela de negócio deve conter `created_at`, `created_by` e, quando aplicável, `updated_at`, `updated_by`.

A escolha de UUID textual é uma proposta para evitar colisões entre organizações e facilitar exportação/importação. Pode ser revista antes da implementação.

---

## 2. Visão geral dos módulos e entidades

| Módulo | Entidades principais |
|---|---|
| Organização e acesso | `organizations`, `users`, `organization_memberships`, `professionals`, `roles`, `permissions`, `role_permissions` |
| Clientes e propriedades | `clients`, `properties`, `property_contacts`, `property_profiles` |
| Território | `fields`, `field_geometry_versions`, `field_lineage`, `independent_areas` |
| Safras e histórico | `seasons`, `field_crops`, `field_operations`, `inputs`, `operation_inputs`, `field_observations` |
| Atendimento | `service_cases`, `case_links`, `anamnesis_versions`, `case_transfers` |
| Amostragem | `samples`, `sample_territory_links`, `sampling_locations` |
| Catálogo | `matrices`, `parameters`, `methods`, `units`, `parameter_methods`, `unit_conversions` |
| Laudos | `laboratories`, `documents`, `reports`, `report_versions`, `lab_results`, `result_quality_events` |
| Processamento | `formulas`, `formula_versions`, `calculations`, `calculation_inputs`, `calculation_outputs` |
| Referências e avaliação | `technical_references`, `reference_rules`, `professional_assessments`, `assessment_items`, `diagnoses` |
| Recomendação e execução | `recommendations`, `recommendation_items`, `operations`, `operation_items` |
| Auditoria e dependências | `audit_events`, `record_relations`, `dependency_links`, `record_status_history` |
| Ambiental/geoespacial (estrutura futura) | `weather_stations`, `weather_observations`, `spatial_assets` |

O catálogo poderá contemplar várias matrizes, mas o primeiro fluxo operacional deve restringir-se a análises de solo.

---

## 3. Dicionário de dados — núcleo organizacional

### 3.1 `organizations`

Representa cada consultoria ou organização usuária da plataforma.

| Campo | Tipo | Obrigatório | Regra |
|---|---|---:|---|
| `id` | TEXT | Sim | PK, UUID |
| `name` | TEXT | Sim | Nome da organização |
| `legal_name` | TEXT | Não | Razão social, se aplicável |
| `status` | TEXT | Sim | `active`, `suspended`, `closed` |
| `created_at` | TEXT | Sim | ISO 8601 |
| `created_by` | TEXT | Não | Usuário/processo inicial |

### 3.2 `users`

Conta individual de acesso. Não representa, por si só, habilitação profissional.

| Campo | Tipo | Obrigatório | Regra |
|---|---|---:|---|
| `id` | TEXT | Sim | PK |
| `display_name` | TEXT | Sim | Nome de exibição |
| `email` | TEXT | Sim | Único conforme política de conta |
| `password_hash` | TEXT | Sim | Nunca armazenar senha em texto |
| `status` | TEXT | Sim | `active`, `blocked`, `disabled` |
| `last_login_at` | TEXT | Não | ISO 8601 |
| `created_at` | TEXT | Sim | ISO 8601 |

### 3.3 `organization_memberships`

Vínculo entre usuário e organização. Permite que um usuário participe de mais de uma organização.

| Campo | Tipo | Obrigatório | Regra |
|---|---|---:|---|
| `id` | TEXT | Sim | PK |
| `organization_id` | TEXT | Sim | FK `organizations` |
| `user_id` | TEXT | Sim | FK `users` |
| `status` | TEXT | Sim | `invited`, `active`, `suspended`, `ended` |
| `valid_from` | TEXT | Sim | Início do vínculo |
| `valid_until` | TEXT | Não | Fim, se encerrado |
| `created_at` | TEXT | Sim | ISO 8601 |

Restrição: combinação organização/usuário não deve ter dois vínculos ativos simultâneos.

### 3.4 `professionals`

Dados profissionais separados da conta de usuário.

| Campo | Tipo | Obrigatório | Regra |
|---|---|---:|---|
| `id` | TEXT | Sim | PK |
| `user_id` | TEXT | Sim | FK `users`, único quando houver conta |
| `full_name` | TEXT | Sim | Nome profissional |
| `council` | TEXT | Não | Ex.: CREA |
| `registration_number` | TEXT | Não | Registro, quando informado |
| `uf` | TEXT | Não | UF do registro |
| `qualification_notes` | TEXT | Não | Observações verificadas |
| `status` | TEXT | Sim | `active`, `inactive`, `under_review` |

O cadastro não valida automaticamente habilitação, atribuições ou ART. Essa verificação é um procedimento organizacional/profissional.

### 3.5 Perfis e permissões

Tabelas propostas: `roles`, `permissions`, `role_permissions`, `membership_roles`.

A autorização deverá considerar simultaneamente:
- usuário;
- organização;
- perfil;
- escopo (organização, propriedade, atendimento ou registro);
- ação;
- habilitação profissional, quando a ação for técnica.

Não implementar autorização apenas ocultando botões na interface. Toda operação deverá ser validada na camada de serviço.

---

## 4. Dicionário de dados — clientes e território

### 4.1 `clients`

| Campo | Tipo | Obrigatório | Regra |
|---|---|---:|---|
| `id` | TEXT | Sim | PK |
| `organization_id` | TEXT | Sim | FK |
| `name` | TEXT | Sim | Nome ou razão social |
| `client_type` | TEXT | Não | `individual`, `company`, `other` |
| `phone` | TEXT | Não | Contato |
| `email` | TEXT | Não | Contato |
| `municipality` | TEXT | Não | Município |
| `state` | TEXT | Não | UF |
| `status` | TEXT | Sim | `active`, `inactive`, `archived` |
| `created_at` | TEXT | Sim | ISO 8601 |

Não exigir CPF/CNPJ ou outros dados pessoais sem finalidade definida e necessidade demonstrada.

### 4.2 `properties`

| Campo | Tipo | Obrigatório | Regra |
|---|---|---:|---|
| `id` | TEXT | Sim | PK |
| `organization_id` | TEXT | Sim | FK |
| `client_id` | TEXT | Não | FK `clients`; vínculo pode ser acrescentado depois |
| `name` | TEXT | Sim | Nome da propriedade |
| `municipality` | TEXT | Não | Município |
| `state` | TEXT | Não | UF |
| `total_area_ha` | REAL | Não | Área informada, ha |
| `activity_description` | TEXT | Não | Atividade produtiva |
| `status` | TEXT | Sim | `active`, `inactive`, `archived` |
| `created_at` | TEXT | Sim | ISO 8601 |

### 4.3 `fields` (talhões)

| Campo | Tipo | Obrigatório | Regra |
|---|---|---:|---|
| `id` | TEXT | Sim | PK estável |
| `organization_id` | TEXT | Sim | FK |
| `property_id` | TEXT | Sim | FK `properties` |
| `code` | TEXT | Sim | Código interno |
| `name` | TEXT | Não | Nome |
| `area_ha` | REAL | Não | Área vigente informada/calculada |
| `status` | TEXT | Sim | `active`, `inactive`, `archived` |
| `valid_from` | TEXT | Sim | Início de validade |
| `valid_until` | TEXT | Não | Fim de validade |
| `created_at` | TEXT | Sim | ISO 8601 |

Restrição: `code` deve ser único dentro da propriedade, considerando a política de códigos adotada.

### 4.4 `field_geometry_versions`

Armazena versões espaciais sem sobrescrever limites anteriores.

Campos: `id`, `field_id`, `geometry_format`, `geometry_data`, `crs`, `area_ha`, `valid_from`, `valid_until`, `source`, `notes`, `created_at`, `created_by`.

A geometria pode ser armazenada inicialmente como GeoJSON em texto. A validação geométrica e o sistema de coordenadas deverão ser definidos antes do módulo geoespacial.

### 4.5 `field_lineage`

Registra divisão e unificação.

Campos: `id`, `source_field_id`, `result_field_id`, `relation_type` (`split_into`, `merged_into`, `boundary_reorganization`), `effective_date`, `reason`, `created_by`, `created_at`.

Uma divisão pode gerar vários vínculos de origem; uma unificação pode reunir várias unidades anteriores. Não copiar análises automaticamente para os novos talhões.

### 4.6 `independent_areas`

Representa área de amostragem ainda não vinculada a talhão.

Campos: `id`, `organization_id`, `property_id` opcional, `name`, `description`, `geometry_data` opcional, `crs` opcional, `created_at`, `created_by`.

---

## 5. Safras, anamnese e atendimento

### 5.1 `seasons`

| Campo | Tipo | Obrigatório | Regra |
|---|---|---:|---|
| `id` | TEXT | Sim | PK |
| `organization_id` | TEXT | Sim | FK |
| `property_id` | TEXT | Não | FK, se escopo da propriedade |
| `name` | TEXT | Sim | Ex.: Safra 2026/27 |
| `start_date` | TEXT | Não | Data |
| `end_date` | TEXT | Não | Data |
| `status` | TEXT | Sim | `planned`, `in_progress`, `closed`, `archived` |

A safra não deve ser automaticamente atribuída a toda análise pela proximidade de datas.

### 5.2 `field_crops`

Vínculo entre talhão, safra e cultivo.

Campos: `id`, `field_id`, `season_id`, `crop_name`, `cultivar`, `predecessor_crop`, `sowing_date`, `harvest_date`, `system_type`, `water_regime`, `target_yield_value`, `target_yield_unit`, `actual_yield_value`, `actual_yield_unit`, `status`, `created_at`, `created_by`.

Uma safra pode ter cultivos diferentes em talhões diferentes. A produtividade-alvo é cenário de planejamento, não garantia.

### 5.3 `service_cases`

Atendimento técnico, inclusive pontual.

Campos: `id`, `organization_id`, `client_id` opcional, `property_id` opcional, `field_id` opcional, `case_code`, `purpose`, `description`, `opened_at`, `closed_at`, `status`, `lead_professional_id` opcional, `created_by`, `created_at`.

Estados propostos: `draft`, `open`, `waiting_information`, `under_review`, `completed`, `cancelled`, `archived`.

O atendimento pode iniciar sem cliente/propriedade/talhão completos. Vínculos posteriores devem ser registrados em histórico.

### 5.4 `case_links`

Tabela para vínculos múltiplos ou adicionados posteriormente.

Campos: `id`, `case_id`, `entity_type`, `entity_id`, `link_role`, `valid_from`, `valid_until`, `reason`, `created_by`, `created_at`.

Usar apenas para vínculos polimórficos controlados pela aplicação, com validação explícita de existência e organização. Para relações centrais e estáveis, preferir FKs dedicadas.

### 5.5 `anamnesis_versions`

Campos: `id`, `organization_id`, `property_id`, `field_id` opcional, `version_number`, `reference_date`, `information_json`, `completeness_status`, `notes`, `created_by`, `created_at`.

`information_json` guarda respostas estruturadas e versionadas. Informações críticas que exigirem pesquisa, filtro ou validação frequente deverão migrar para tabelas próprias, não permanecer indefinidamente em JSON.

Cada item de anamnese deverá registrar estado: `not_requested`, `requested_not_provided`, `unknown`, `not_applicable`, `required_for_operation`, `provided`.

### 5.6 `case_transfers`

Campos: `id`, `case_id`, `from_professional_id`, `to_professional_id`, `reason`, `scope_description`, `requested_at`, `accepted_at`, `status`, `review_notes`, `created_by`.

Estados: `pending_acceptance`, `accepted`, `rejected`, `cancelled`. A transferência não altera autoria histórica.

---

## 6. Amostras e abrangência territorial

### 6.1 `samples`

| Campo | Tipo | Obrigatório | Regra |
|---|---|---:|---|
| `id` | TEXT | Sim | PK |
| `organization_id` | TEXT | Sim | FK |
| `sample_code` | TEXT | Sim | Código interno |
| `case_id` | TEXT | Não | FK atendimento |
| `collected_at` | TEXT | Não | Data/hora |
| `collector_professional_id` | TEXT | Não | FK profissional |
| `depth_top_value` | REAL | Não | Profundidade inicial |
| `depth_bottom_value` | REAL | Não | Profundidade final |
| `depth_unit_id` | TEXT | Não | FK unidade |
| `purpose` | TEXT | Não | Finalidade |
| `sampling_strategy` | TEXT | Não | Estratégia conhecida |
| `subsample_count` | INTEGER | Não | Número informado |
| `location_status` | TEXT | Sim | `known`, `partial`, `unknown` |
| `representativeness_status` | TEXT | Sim | `not_assessed`, `under_review`, `accepted_with_notes`, `rejected_for_use` |
| `notes` | TEXT | Não | Observações |
| `created_at` | TEXT | Sim | ISO 8601 |

O campo `representativeness_status` registra avaliação humana; o sistema não deverá inferi-la apenas pela existência de coordenadas.

### 6.2 `sample_territory_links`

Campos: `id`, `sample_id`, `territory_type` (`field`, `independent_area`), `territory_id`, `coverage_description`, `area_ha` opcional, `confidence_status`, `valid_from`, `valid_until`, `created_by`, `created_at`.

A aplicação deve validar que o território pertence à organização correta. Uma amostra multi-talhão não autoriza distribuir resultados automaticamente.

### 6.3 `sampling_locations`

Campos: `id`, `sample_id`, `latitude`, `longitude`, `altitude_m` opcional, `crs`, `location_accuracy_m` opcional, `geometry_data` opcional, `source`, `recorded_at`, `created_by`.

Não armazenar precisão fictícia. Coordenadas e polígonos devem preservar CRS e origem.

---

## 7. Catálogo de matrizes, parâmetros, métodos e unidades

### 7.1 `matrices`

Campos: `id`, `code`, `name`, `description`, `status`.

Valores iniciais possíveis: `soil`, `plant_tissue`, `irrigation_water`, `fertilizer`, `liming_material`, `substrate`, `other`.

### 7.2 `parameters`

Campos: `id`, `code`, `name`, `symbol`, `description`, `group_name`, `data_type`, `default_unit_id` opcional, `status`, `created_at`.

`data_type` proposto: `numeric`, `text`, `boolean`, `categorical`. Não usar o nome do parâmetro como identificador único.

### 7.3 `parameter_matrices`

Campos: `parameter_id`, `matrix_id`. PK composta. Impede assumir que um parâmetro pertence a todas as matrizes.

### 7.4 `methods`

Campos: `id`, `code`, `name`, `description`, `principle`, `procedure_reference`, `status`, `validation_status`, `version_label`.

### 7.5 `parameter_methods`

Campos: `id`, `parameter_id`, `matrix_id`, `method_id`, `valid_from`, `valid_until`, `notes`.

Define combinações permitidas/descritas; não declara equivalência entre métodos.

### 7.6 `units`

Campos: `id`, `symbol`, `name`, `dimension`, `status`.

A dimensão permite detectar incompatibilidades básicas, mas não autoriza conversões sem regra.

### 7.7 `unit_conversions`

Campos: `id`, `parameter_id`, `matrix_id`, `from_unit_id`, `to_unit_id`, `formula_expression`, `conditions_json`, `reference_id` opcional, `version`, `validation_status`, `valid_from`, `valid_until`, `created_by`.

Conversão automática somente se regra aprovada e condições satisfeitas. Não converter método analítico por meio desta tabela.

---

## 8. Laboratórios, documentos, laudos e resultados

### 8.1 `laboratories`

Campos: `id`, `name`, `organization_identifier` opcional, `contact` opcional, `status`, `notes`.

### 8.2 `documents`

Representa o arquivo original preservado.

| Campo | Tipo | Obrigatório | Regra |
|---|---|---:|---|
| `id` | TEXT | Sim | PK |
| `organization_id` | TEXT | Sim | FK |
| `file_name` | TEXT | Sim | Nome original |
| `storage_key` | TEXT | Sim | Caminho/chave interna, não URL pública |
| `mime_type` | TEXT | Sim | Tipo MIME |
| `file_size_bytes` | INTEGER | Sim | Tamanho |
| `sha256_hash` | TEXT | Sim | Integridade |
| `received_at` | TEXT | Sim | ISO 8601 |
| `source_description` | TEXT | Não | Origem |
| `status` | TEXT | Sim | `available`, `missing`, `archived`, `quarantined` |
| `created_by` | TEXT | Sim | Usuário/processo |

O arquivo deve ficar fora da pasta pública da aplicação. Backup precisa incluir banco e arquivos. O hash identifica o conteúdo, não prova autenticidade do laboratório.

### 8.3 `reports`

Representa o laudo lógico recebido.

Campos: `id`, `organization_id`, `laboratory_id` opcional, `report_code`, `issued_at`, `received_at`, `status`, `current_version_id` opcional, `case_id` opcional, `notes`, `created_by`, `created_at`.

### 8.4 `report_versions`

Campos: `id`, `report_id`, `document_id`, `version_number`, `version_type` (`original`, `official_correction`, `manual_transcription`), `supersedes_version_id` opcional, `correction_reason`, `extraction_mode`, `extraction_model_version`, `extraction_confidence` opcional, `review_status`, `reviewed_by`, `reviewed_at`, `created_at`.

A retificação oficial e a correção manual são tipos diferentes. A versão anterior permanece preservada.

### 8.5 `lab_results`

Um registro por resultado individual.

| Campo | Tipo | Obrigatório | Regra |
|---|---|---:|---|
| `id` | TEXT | Sim | PK |
| `report_version_id` | TEXT | Sim | FK |
| `sample_id` | TEXT | Não | FK, até vínculo ser confirmado |
| `parameter_id` | TEXT | Não | FK; nulo se não identificado |
| `method_id` | TEXT | Não | FK; nulo se desconhecido |
| `matrix_id` | TEXT | Sim | FK |
| `value_numeric` | REAL | Não | Valor numérico |
| `value_text` | TEXT | Não | Valor textual |
| `qualifier` | TEXT | Não | Ex.: menor que, maior que |
| `unit_id` | TEXT | Não | FK |
| `original_parameter_label` | TEXT | Sim | Texto original do laudo |
| `original_value_text` | TEXT | Sim | Valor exatamente transcrito |
| `original_unit_text` | TEXT | Não | Unidade original |
| `result_origin` | TEXT | Sim | `lab_determined`, `lab_calculated`, `agrointel_calculated`, `manual_entry` |
| `source_location` | TEXT | Não | Página/célula/trecho |
| `quality_status` | TEXT | Sim | `unreviewed`, `accepted`, `accepted_with_warning`, `restricted`, `rejected_for_use` |
| `created_at` | TEXT | Sim | ISO 8601 |

Regras:
- Ausência de resultado não gera linha com zero.
- Valores abaixo/ acima do limite devem preservar qualificador e texto original.
- Se método ou parâmetro não for identificado, o resultado ainda pode ser armazenado sem inventar o vínculo.
- Resultados calculados pelo AGROINTEL deverão também apontar para cálculo e entradas; não devem ser disfarçados como resultado laboratorial.

### 8.6 `result_quality_events`

Campos: `id`, `lab_result_id`, `issue_code`, `severity`, `description`, `detected_by`, `detected_at`, `resolution_status`, `resolution_note`, `resolved_by`, `resolved_at`.

Severidade proposta: `info`, `warning`, `operation_restriction`, `blocking`. A classificação final depende de regras específicas aprovadas.

---

## 9. Fórmulas, cálculos e rastreabilidade

### 9.1 `formulas`

Campos: `id`, `code`, `name`, `purpose`, `status`, `created_at`.

### 9.2 `formula_versions`

Campos: `id`, `formula_id`, `version_number`, `expression`, `input_schema_json`, `output_schema_json`, `unit_rules_json`, `preconditions_json`, `reference_id` opcional, `validation_status`, `approved_by` opcional, `approved_at` opcional, `effective_from`, `effective_until`.

Uma versão não deve ser editada depois de utilizada em cálculo aprovado. Correção gera nova versão.

### 9.3 `calculations`

Campos: `id`, `organization_id`, `case_id` opcional, `formula_version_id`, `purpose`, `status`, `executed_at`, `executed_by`, `software_version`, `input_fingerprint`, `result_summary_json`, `limitations_json`.

Estados propostos: `created`, `executed`, `valid`, `invalidated`, `superseded`, `failed`.

### 9.4 `calculation_inputs`

Campos: `id`, `calculation_id`, `source_type`, `source_id`, `input_key`, `value_snapshot_json`, `unit_id` opcional.

O snapshot preserva exatamente os valores usados naquele cálculo. `source_type/source_id` deverá ser validado pela aplicação.

### 9.5 `calculation_outputs`

Campos: `id`, `calculation_id`, `output_key`, `value_numeric` opcional, `value_text` opcional, `unit_id` opcional, `parameter_id` opcional.

### 9.6 `dependency_links`

Campos: `id`, `source_type`, `source_id`, `dependent_type`, `dependent_id`, `dependency_role`, `created_at`.

Permite localizar cálculos, avaliações, diagnósticos e recomendações dependentes de uma informação alterada ou invalidada. Deve haver restrição contra ciclos inválidos no grafo de dependências.

---

## 10. Referências, avaliação, diagnóstico e recomendação

### 10.1 `technical_references`

Campos: `id`, `title`, `authors`, `institution`, `edition`, `publication_year`, `publisher`, `source_uri`, `region_scope`, `crop_scope`, `system_scope`, `limitations`, `review_status`, `reviewed_by`, `reviewed_at`, `version_label`.

### 10.2 `reference_rules`

Uma referência bibliográfica pode conter várias regras/tabelas independentes.

Campos: `id`, `reference_id`, `rule_code`, `rule_name`, `page_or_table`, `matrix_id`, `parameter_id`, `method_id`, `depth_top`, `depth_bottom`, `depth_unit_id`, `water_regime`, `crop`, `system_type`, `soil_texture_condition`, `prem_condition`, `input_schema_json`, `rule_data_json`, `precision_policy`, `validation_status`, `approved_by`, `approved_at`.

A regra deve registrar todas as condições de aplicação. Não cadastrar faixas ou doses sem transcrição conferida e validação profissional.

### 10.3 `professional_assessments`

Campos: `id`, `case_id`, `professional_id`, `assessment_date`, `context_snapshot_json`, `limitations_json`, `conclusion`, `status`, `version_number`, `supersedes_assessment_id` opcional, `created_at`.

### 10.4 `assessment_items`

Campos: `id`, `assessment_id`, `item_type`, `item_id`, `usage_decision`, `reason`.

Registra resultados, cálculos e referências considerados ou excluídos, com justificativa.

### 10.5 `diagnoses`

Campos: `id`, `assessment_id`, `case_id`, `professional_id`, `diagnosis_text`, `limitations`, `status`, `version_number`, `supersedes_diagnosis_id` opcional, `created_at`.

Diagnóstico inconclusivo é um estado permitido; não forçar conclusão quando os dados forem insuficientes.

### 10.6 `recommendations`

Campos: `id`, `case_id`, `diagnosis_id`, `professional_id`, `recommendation_code`, `objective`, `crop_context_json`, `area_ha`, `method_description`, `timing_description`, `justification`, `limitations`, `status`, `version_number`, `supersedes_recommendation_id` opcional, `approved_at`, `created_at`.

Estados propostos: `draft`, `under_review`, `approved`, `rejected`, `cancelled`, `superseded`, `completed_partially`, `completed`.

Aprovação deve exigir usuário com autorização e habilitação compatíveis, conforme matriz de permissões. O sistema não deve gerar dose operacional a partir de regra não validada.

### 10.7 `recommendation_items`

Campos: `id`, `recommendation_id`, `item_type`, `input_id` opcional, `practice_description`, `quantity_value` opcional, `unit_id` opcional, `area_ha` opcional, `rate_value` opcional, `rate_unit_id` opcional, `application_method`, `notes`.

Itens podem representar insumo ou prática. Quantidades podem ficar vazias enquanto não houver base técnica validada.

---

## 11. Operações executadas e histórico

### 11.1 `inputs`

Cadastro de insumos, sem assumir equivalência comercial ou composição não documentada.

Campos: `id`, `organization_id`, `name`, `brand` opcional, `category`, `composition_json` opcional, `registration_info` opcional, `status`.

### 11.2 `operations`

Representa execução real declarada ou conferida.

Campos: `id`, `organization_id`, `case_id` opcional, `field_id` opcional, `season_id` opcional, `recommendation_id` opcional, `operation_type`, `performed_at`, `area_ha`, `execution_status`, `reported_by`, `verified_by` opcional, `verification_status`, `equipment_description` opcional, `method_description` opcional, `evidence_document_id` opcional, `notes`.

Distinguir:
- operação planejada;
- operação declarada pelo produtor;
- operação conferida profissionalmente.

### 11.3 `operation_items`

Campos: `id`, `operation_id`, `input_id` opcional, `quantity_value`, `unit_id`, `area_ha` opcional, `rate_value` opcional, `rate_unit_id` opcional, `notes`.

Uma recomendação pode originar várias operações. A soma executada deve ser calculada a partir dos registros efetivos, sem marcar automaticamente a recomendação como integralmente executada.

### 11.4 `field_observations`

Campos: `id`, `organization_id`, `field_id` opcional, `property_id` opcional, `season_id` opcional, `observed_at`, `observation_type`, `description`, `source`, `confirmation_status`, `created_by`.

---

## 12. Auditoria, histórico de estado e integridade

### 12.1 `audit_events`

Campos: `id`, `organization_id`, `actor_user_id` opcional, `actor_process`, `entity_type`, `entity_id`, `action`, `before_snapshot_json` opcional, `after_snapshot_json` opcional, `reason` opcional, `occurred_at`, `result`.

Não registrar senhas, tokens, segredos ou conteúdo sensível desnecessário.

### 12.2 `record_status_history`

Campos: `id`, `entity_type`, `entity_id`, `old_status`, `new_status`, `reason`, `changed_by`, `changed_at`.

### 12.3 `record_relations`

Campos: `id`, `source_type`, `source_id`, `target_type`, `target_id`, `relation_type`, `reason`, `created_by`, `created_at`.

Usar para relações históricas como substituição, revisão, retificação e supersessão, com validação pela aplicação.

### 12.4 Regras de integridade

1. Todas as FKs devem estar habilitadas (`PRAGMA foreign_keys = ON`).
2. Toda entidade de negócio deve ter `organization_id` quando pertencer ao escopo de uma organização.
3. A aplicação deve validar que FKs relacionadas pertencem à mesma organização.
4. Não permitir exclusão em cascata de laudos, resultados, cálculos, avaliações, diagnósticos, recomendações ou operações.
5. Exclusão lógica não deve tornar registros invisíveis à auditoria.
6. IDs são imutáveis.
7. Dados originais do laudo não são editados; correções criam novo registro ou evento de correção.
8. A versão vigente de um laudo deve pertencer ao próprio laudo.
9. Um laudo substituído não pode alimentar novos cálculos.
10. Uma fórmula usada não pode ser alterada retroativamente.
11. Uma recomendação aprovada deve apontar para diagnóstico e profissional responsáveis.
12. Uma operação deve permanecer distinguível da recomendação que a originou.
13. Não aceitar referências cruzadas entre organizações.
14. Datas de validade devem ser coerentes (`valid_until` posterior a `valid_from`).
15. Profundidade final deve ser maior que a inicial quando ambas estiverem presentes.

---

## 13. Relacionamentos — visão ER simplificada

```mermaid
erDiagram
    ORGANIZATIONS ||--o{ ORGANIZATION_MEMBERSHIPS : has
    USERS ||--o{ ORGANIZATION_MEMBERSHIPS : joins
    ORGANIZATIONS ||--o{ CLIENTS : manages
    CLIENTS ||--o{ PROPERTIES : owns_or_uses
    PROPERTIES ||--o{ FIELDS : contains
    FIELDS ||--o{ FIELD_CROPS : has
    SEASONS ||--o{ FIELD_CROPS : groups
    PROPERTIES ||--o{ SERVICE_CASES : contextualizes
    SERVICE_CASES ||--o{ SAMPLES : receives
    SAMPLES ||--o{ SAMPLE_TERRITORY_LINKS : covers
    FIELDS ||--o{ SAMPLE_TERRITORY_LINKS : linked_to
    REPORTS ||--o{ REPORT_VERSIONS : versions
    REPORT_VERSIONS ||--o{ LAB_RESULTS : contains
    SAMPLES ||--o{ LAB_RESULTS : identifies
    PARAMETERS ||--o{ LAB_RESULTS : classifies
    METHODS ||--o{ LAB_RESULTS : describes
    FORMULA_VERSIONS ||--o{ CALCULATIONS : executes
    CALCULATIONS ||--o{ CALCULATION_INPUTS : consumes
    CALCULATIONS ||--o{ CALCULATION_OUTPUTS : produces
    SERVICE_CASES ||--o{ PROFESSIONAL_ASSESSMENTS : has
    PROFESSIONAL_ASSESSMENTS ||--o{ DIAGNOSES : supports
    DIAGNOSES ||--o{ RECOMMENDATIONS : supports
    RECOMMENDATIONS ||--o{ OPERATIONS : may_generate
```

O diagrama é conceitual. As tabelas de ligação e validações adicionais descritas no dicionário são necessárias para a implementação real.

---

## 14. Estados iniciais por entidade

| Entidade | Estados propostos | Observação |
|---|---|---|
| Organização | active, suspended, closed | Encerramento não apaga histórico |
| Membro | invited, active, suspended, ended | Vínculo com organização |
| Cliente/propriedade/talhão | active, inactive, archived | Não confundir arquivado com excluído |
| Atendimento | draft, open, waiting_information, under_review, completed, cancelled, archived | Atendimento pontual permitido |
| Amostra | registered, collected, linked, under_review, archived | Representatividade é avaliação separada |
| Documento | available, missing, archived, quarantined | Integridade do arquivo |
| Versão de laudo | extracted, pending_review, accepted, rejected, superseded | Retificação preserva versão anterior |
| Resultado | unreviewed, accepted, accepted_with_warning, restricted, rejected_for_use | Armazenamento não implica uso |
| Cálculo | created, executed, valid, invalidated, superseded, failed | Reprodutibilidade |
| Referência/regra | survey, drafting, pending_review, approved_for_scope, rejected, deprecated | Aprovação delimitada |
| Avaliação | draft, under_review, finalized, superseded | Autoria preservada |
| Diagnóstico | draft, inconclusive, finalized, under_review, superseded | Pode ser inconclusivo |
| Recomendação | draft, under_review, approved, rejected, cancelled, superseded, completed_partially, completed | Aprovação profissional |
| Operação | planned, reported, verified, disputed, cancelled | Declaração e conferência separadas |
| Transferência | pending_acceptance, accepted, rejected, cancelled | Exige aceite do destinatário |

Os estados são uma proposta inicial. Antes do código, cada entidade deverá ter uma tabela de transições permitidas, ator autorizado e efeitos colaterais.

---

## 15. Matriz inicial de qualidade de dados

| Ocorrência | Armazenar original? | Uso permitido por padrão | Próxima ação |
|---|---:|---|---|
| Método desconhecido | Sim | Consulta; restringir interpretação dependente do método | Consultar laboratório ou identificar com origem |
| Unidade incompatível | Sim | Não executar cálculo dependente da unidade | Conferir unidade e regra de conversão |
| Profundidade divergente | Sim | Avaliação profissional com ressalva | Registrar referência e decisão |
| OCR com baixa confiança | Sim, como extração provisória | Não aprovar automaticamente | Conferência humana |
| Parâmetro não mapeado | Sim | Sem cálculo dependente do parâmetro | Mapear ou manter não identificado |
| Resultado ausente | Não criar valor zero | Não usar como zero | Solicitar dado, se necessário |
| Valor fora de faixa plausível | Sim | Restringir até revisão conforme regra | Conferir laudo e regra de plausibilidade |
| Laudo oficialmente substituído | Sim, arquivado | Não usar em novos cálculos | Usar versão vigente |
| Divergência laboratório/cálculo | Preservar ambos | Não substituir silenciosamente | Revisão técnica |
| Vínculo territorial incerto | Sim | Não presumir representatividade | Revisão profissional |

A severidade final deve ser definida por operação dependente. Um alerta não deve bloquear indiscriminadamente todo o laudo.

---

## 16. Regras de implementação SQLite

1. Ativar `PRAGMA foreign_keys = ON` em toda conexão.
2. Usar transações para importação de laudo, retificação e aprovação de recomendação.
3. Criar índices para FKs e buscas frequentes: organização, propriedade, talhão, atendimento, amostra, laudo, data e estado.
4. Aplicar `UNIQUE` em códigos dentro do escopo correto.
5. Usar `CHECK` para domínios simples e validações numéricas básicas.
6. Manter migrações SQL numeradas e versionadas no Git.
7. Não editar manualmente o banco em produção; usar migrações e ferramentas controladas.
8. Fazer backup consistente do banco e dos documentos.
9. Testar restauração em ambiente separado.
10. Guardar versão da aplicação e da estrutura do banco.

### 16.1 Índices iniciais sugeridos

- `organization_memberships(organization_id, user_id, status)`
- `clients(organization_id, name)`
- `properties(organization_id, client_id)`
- `fields(property_id, status)`
- `samples(organization_id, sample_code)`
- `sample_territory_links(sample_id)`
- `reports(organization_id, report_code)`
- `report_versions(report_id, version_number)`
- `lab_results(report_version_id, parameter_id)`
- `calculations(case_id, executed_at)`
- `dependency_links(source_type, source_id)`
- `service_cases(organization_id, status, opened_at)`
- `audit_events(organization_id, entity_type, entity_id, occurred_at)`

---

## 17. Decisões ainda necessárias antes do esquema SQL definitivo

| ID | Decisão | Proposta inicial | Situação |
|---|---|---|---|
| D-01 | Identificador | UUID textual | Proposta; confirmar |
| D-02 | Datas | ISO 8601 UTC | Proposta; confirmar |
| D-03 | Precisão numérica | REAL para valores laboratoriais; avaliar DECIMAL textual para casos críticos | Requer teste |
| D-04 | Arquivos | Diretório privado por organização + hash SHA-256 | Requer desenho de armazenamento |
| D-05 | Geometrias | GeoJSON + CRS no primeiro estágio | Futuro; não bloquear núcleo |
| D-06 | Vínculos polimórficos | Usar apenas onde necessário, com validação da aplicação | Requer revisão |
| D-07 | JSON | Apenas para estruturas variáveis; campos pesquisáveis em colunas/tabelas | Proposta |
| D-08 | Exclusão | Arquivamento/exclusão lógica e política de retenção | Requer política formal |
| D-09 | Permissões | RBAC + escopo + autorização profissional | Requer matriz detalhada |
| D-10 | Estados | Estados por entidade e transições explícitas | Requer aprovação |
| D-11 | Concorrência | SQLite local, um processo principal de escrita | Compatível com fase local |
| D-12 | Migrações | Scripts SQL versionados | Proposta |

---

## 18. Sequência recomendada de construção

**Fase A — Fundação**
1. Repositório e estrutura do projeto.
2. Migração inicial SQLite.
3. Organizações, usuários e memberships.
4. Clientes, propriedades, talhões.
5. Atendimento pontual.
6. Auditoria mínima.

**Fase B — Amostragem e laudos**
7. Amostras e vínculos territoriais.
8. Matrizes, parâmetros, métodos e unidades.
9. Laboratórios, documentos, laudos e resultados manuais.
10. Controle de qualidade e retificação.

**Fase C — Processamento**
11. Fórmulas versionadas.
12. Cálculos com snapshots de entradas.
13. Dependências e invalidação.
14. Referências técnicas e regras ainda desativadas até aprovação.

**Fase D — Decisão profissional**
15. Avaliações.
16. Diagnósticos.
17. Recomendações e itens.
18. Operações e acompanhamento.

Importação automática, IA, meteorologia e geoprocessamento ficam para etapas posteriores, após a base ser testada.

---

## 19. Casos de teste de aceitação do modelo

1. Criar atendimento sem propriedade e vinculá-lo depois, preservando histórico.
2. Criar propriedade com dois talhões e amostra vinculada a ambos, sem distribuir resultados.
3. Importar laudo com método desconhecido e preservar o resultado sem inferir método.
4. Registrar amostra 0–10 cm e referência 0–20 cm sem conversão automática.
5. Retificar laudo e impedir que a versão substituída alimente novos cálculos.
6. Corrigir fórmula e identificar todos os cálculos dependentes da versão antiga.
7. Atualizar resultado original somente por retificação/correção rastreada, nunca por sobrescrita silenciosa.
8. Criar recomendação para 120 ha e registrar execução de 80 ha como parcial.
9. Dividir talhão e preservar análises na unidade territorial original.
10. Impedir acesso cruzado entre organizações.
11. Impedir auxiliar de campo ou operador de importação de aprovar recomendação.
12. Restaurar backup contendo banco e documentos e verificar hashes.

---

## 20. Critérios para considerar esta especificação pronta para SQL

A minuta poderá ser convertida em migrações SQL quando:

- [ ] Campos e tipos das entidades do núcleo forem revisados.
- [ ] Relações e cardinalidades forem aprovadas.
- [ ] Padrão de IDs e datas for confirmado.
- [ ] Estados e transições forem aprovados.
- [ ] Matriz de permissões for detalhada.
- [ ] Regras de integridade e exclusão forem revisadas.
- [ ] Estratégia de armazenamento e backup de documentos for definida.
- [ ] Casos de teste de aceitação forem transformados em testes automatizados.
- [ ] Não houver regra agronômica não validada ativada por padrão.

**Conclusão:** esta versão fornece uma base técnica inicial para revisão e discussão. Ela não substitui a aprovação do usuário nem a validação profissional, de segurança e de software. Nenhuma dose ou recomendação agronômica está habilitada por este documento.
