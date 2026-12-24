# REGISTRO MESTRE DE CONTINUIDADE — AGROINTEL

**Atualizado em:** 24/12/2026  
**Finalidade:** preservar o contexto estratégico, técnico e operacional do projeto para retomada por qualquer sessão de trabalho sem depender de resumos dispersos.  
**Repositório:** https://github.com/laerteromao/AGROINTEL

> Este documento é o ponto de continuidade do projeto, não substitui a arquitetura técnica, as especificações, os registros de auditoria nem o código. Em caso de divergência, não presumir: identificar a decisão mais recente, registrar a divergência e preservar a rastreabilidade.

---

## 1. Diretriz de trabalho e autonomia

O usuário concedeu autonomia para conduzir o desenvolvimento e pediu que não sejam enviadas confirmações ou mensagens intermediárias de status. A preferência é receber entregas concretas e discutir os resultados depois.

- Trabalhar continuamente, sem pedir aprovação para tarefas técnicas rotineiras já cobertas pela autonomia.
- Não solicitar repetição de informações que já constam neste registro ou no repositório.
- Não afirmar execução, validação ou conclusão sem evidência.
- Separar claramente: implementado, testado, aprovado pelo CI, pendente e não validado.
- Não fazer merge em `main`, não alterar histórico Git e não publicar dados reais sem autorização e controles adequados.
- Trabalhar em branches isoladas, commits pequenos e rastreáveis, testes e PRs para revisão.
- Não executar ações destrutivas, irreversíveis, com custo, exposição de dados ou implantação real sem autorização específica.
- O usuário é iniciante em programação: explicar resultados em português claro, sem sobrecarregar com jargão.
- Não chamar o usuário pelo nome.

## 2. Visão do produto

**AGROINTEL — Inteligência Agronômica Aplicada**  
Primeiro produto: **AGROINTEL Soil**.

O objetivo é construir uma plataforma de inteligência agronômica que organize dados de propriedades, talhões, amostras, laudos, referências técnicas, interpretações, decisões, recomendações e operações, formando histórico longitudinal útil à gestão agronômica.

Não deve ser apenas uma calculadora de adubação. É um sistema de apoio à decisão: não substitui o agrônomo. O profissional avalia o contexto, escolhe referências, interpreta, decide e aprova.

Princípios:
- Ciência fornece referências; campo apresenta condições reais; profissional integra as duas coisas.
- Ausência de informação não significa zero, ausência de manejo ou condição negativa.
- Preservar documentos e valores originais; não sobrescrever dados históricos.
- Resultado laboratorial, cálculo, interpretação, diagnóstico, recomendação e execução são entidades distintas.
- Recomendação não significa execução; execução parcial não conclui a recomendação inteira.
- Adaptação profissional deve registrar referência original, contexto, avaliação, alteração, justificativa, responsável e resultado observado. Não transforma adaptação em validação científica.
- Atendimento pontual pode ocorrer sem cadastro completo; acompanhamento contínuo constrói histórico.
- Histórico, autoria, versões e trilha de auditoria são requisitos centrais.

## 3. Contexto agronômico inicial

Região de referência: Vale do Araguaia, Mato Grosso.  
Sistema inicial prioritário: milho (*Zea mays* L.) segunda safra, sequeiro, plantio direto, com soja como antecessora frequente — confirmar sempre por propriedade/talhão, não assumir como fato.

Cenários de produtividade previstos: 60–80, 80–100, 100–120, 120–140 sacas/ha e cenário personalizado. Uma saca corresponde a 60 kg.

Referência inicial de estudo: *Cerrado: correção do solo e adubação*, Sousa e Lobato, 2ª edição, 8ª impressão, 2017. É referência inicial, não exclusiva nem automaticamente atual. Não ativar doses/regras operacionais sem verificar fonte, cultura, região, profundidade, método e vigência.

## 4. Escopo funcional planejado

1. Cadastro e gestão de organizações, produtores, propriedades e talhões.
2. Catálogo técnico.
3. Análises laboratoriais.
4. Processamento e cálculos.
5. Referências e interpretação.
6. Avaliação e decisão profissional.
7. Recomendações e operações.
8. Histórico e inteligência longitudinal.

Fluxo pretendido: cadastro/anamnese → talhões → amostragem → laudo/importação → validação → processamento → interpretação profissional → diagnóstico → alternativas/recomendação → execução → histórico/monitoramento → nova avaliação.

A anamnese é contínua e versionada. Divisão/unificação de talhões cria novas unidades com linhagem histórica; não migrar resultados antigos automaticamente. Amostras podem cobrir um ou vários talhões, áreas independentes ou abrangência parcial/desconhecida; nunca distribuir resultados automaticamente.

## 5. Arquitetura aprovada

- Aplicação local, inicialmente em um computador.
- Python + Streamlit + SQLite.
- Monólito modular, sem nuvem, sincronização ou acesso simultâneo no MVP.
- Camadas: interface → serviços → repositórios → domínio agronômico.
- Motor determinístico e auditável separado de eventual camada probabilística/IA.
- Banco local com caminho estável; não criar bancos diferentes inadvertidamente.
- Backups automáticos, cópia externa e testes de restauração são necessários antes do uso real.
- Isolamento lógico por organização, mesmo que inicialmente haja uma organização ativa.
- Sem autenticação multiusuário validada neste estágio.

Perfis conceituais: administrador, responsável técnico, consultor, auxiliar de campo, operador de importação, produtor e usuário de consulta. Permissão de acesso não equivale a autoridade agronômica. Responsabilidade técnica deve respeitar habilitação, CREA/CFTA e ART.

## 6. Regras de dados e integridade aprovadas

- Preservar laudos originais, método analítico, unidade, profundidade, origem e histórico.
- Parâmetro e método analítico são entidades distintas; métodos não são intercambiáveis automaticamente.
- Retificação oficial deve gerar nova versão vigente, preservando a anterior como substituída/não utilizar e sinalizando avaliações/recomendações para revisão. Correção manual não é retificação oficial.
- Duplicidades devem ser sinalizadas e conferidas.
- Alterações em dados técnicos e decisões precisam de rastreabilidade completa; dados cadastrais comuns podem ter histórico simplificado.
- Fórmulas versionadas: atualização cria nova versão/cálculo, sem apagar o passado.
- Importação futura (PDF textual, OCR, Excel, manual) deve ter staging, revisão humana, confiança/consistência, original preservado, extração, correção, responsável e aprovação.
- Meteorologia e geoespacial só devem ser integrados considerando fonte, resolução, representatividade espacial/temporal e qualidade.
- Não usar `eval` para executar fórmulas armazenadas como texto.
- Dados de teste devem ser fictícios. Não inserir dados reais no repositório.

## 7. Auditoria independente — Claude, 24/12/2026

Foram examinados:
- `documentacao/PROTOCOLO_AUDITORIA_CLAUDE.md` (403 linhas)
- `ARQUITETURA_AGROINTEL_SOIL_v1.md` (5958 linhas)
- `ARQUITETURA_AGROINTEL_SOIL_v1.1.md` (1422 linhas)
- `AGROINTEL_SOIL_ESPECIFICACAO_TECNICA_v0.1.md` (773 linhas)
- cópia da arquitetura, código e banco.

Conclusão da auditoria: projeto viável, mas não pronto para dados reais nem para banco definitivo. Foram reportados 34 achados: 1 crítico, 20 altos e 13 médios. Prioridades P0 antes de dados reais; P1 antes da primeira função agronômica; P2 antes de outros usuários; P3 pode esperar.

Achados importantes:
- Falta definir documento técnico prevalente entre arquitetura v1, v1.1 e especificação.
- Contradição sobre profundidade fora de 0–20 cm; confirmar regra e fontes.
- Verificar tabela de P e classe “Muito alta” contra Circular Técnica 54 da Embrapa.
- Aplicabilidade para milho safrinha no Vale do Araguaia ainda não demonstrada; material Embrapa sugere avaliar 0–10 e 10–20 cm nos três primeiros anos de plantio direto.
- Lacunas de intervalos de classificação, por exemplo P=6,05 e argila=15,5%.
- Catálogo de combinações compatíveis matriz/parâmetro/método/unidade ainda não existe.
- Versionamento de laudo, usuários/profissionais/organização/RT, permissões, backup, LGPD operacional e staging de importação ainda incompletos.
- Recomendações precisam se vincular a propriedade/talhão e referência.
- Estados de aprovação, qualidade e execução devem permanecer separados.
- Escopo do modelo original era excessivo; seguir núcleo mínimo.

O banco antigo foi auditado em modo somente leitura: integrity_check=ok, foreign_key_check sem violações e hash igual antes/depois. Os exemplos existentes foram considerados fictícios. Isso não valida o novo fluxo nem autoriza dados reais.

## 8. GitHub — repositório e branches

Repositório: https://github.com/laerteromao/AGROINTEL  
Proprietário: `laerteromao`.

Branches conhecidas:
- `main`: preservar intacta.
- `protecao-repositorio`: .gitignore, requirements, README; banco removido do HEAD dessa branch, sem limpar histórico.
- `desenvolvimento-mvp`: primeiro núcleo modular.
- `hardening-mvp`: correções transacionais e validações.
- `laboratorio-mvp`: fluxo laboratorial em desenvolvimento.

PRs:
- PR #1: `desenvolvimento-mvp` → `protecao-repositorio`, rascunho.
- PR #2: `hardening-mvp` → `desenvolvimento-mvp`, rascunho.
- PR #3: `laboratorio-mvp` → `hardening-mvp`, aberto como rascunho: https://github.com/laerteromao/AGROINTEL/pull/3

Não mergear automaticamente. Verificar base/head e CI antes de qualquer proposta de integração.

## 9. Núcleo MVP implementado

Arquivos principais:
- `src/agrointel/database.py`
- `src/agrointel/services.py`
- `app_novo.py`
- `tests/test_database.py`
- `requirements.txt`
- `README.md`
- `documentacao/PLANO_TECNICO_MVP.md`
- `.github/workflows/tests.yml`

O núcleo inicial inclui banco SQLite, migrações, organizações, propriedades, talhões, amostras, vínculos amostra-talhão, laboratórios, laudos, vínculos laudo-amostra, resultados laboratoriais literais, revisão humana, auditoria básica e painel Streamlit.

O fluxo laboratorial preserva transcrição literal de parâmetro, valor e unidade; campos normalizados ficam nulos. O encerramento de laudo exige revisão de vínculos/resultados. Um vínculo laudo-amostra precisa ser confirmado antes da inclusão/revisão de resultado.

Limitações atuais, que continuam válidas até implementação e teste explícitos:
- Documento original do laudo não é armazenado; somente metadados e hash declarado.
- Sem upload/OCR/importação.
- Sem autenticação/autoria profissional.
- Sem retificação/versionamento de laudo.
- Sem catálogo completo de parâmetros, métodos e unidades.
- Sem interpretação ou recomendação agronômica.
- Hash digitado pelo operador é apenas declarado, não prova integridade do arquivo.
- Estado “accepted” significa aceite do fluxo interno, não validação agronômica.
- Não usar dados reais.

## 10. Estado técnico atual — branch laboratorio-mvp

**HEAD confirmado:** `08bf9b58f36e8031a14db4aefc735713d0e84f72`  
**Commit anterior:** `2d69b15b9f81d810b260e2337c2fdd9e6a52f9c9`  
**Última verificação de branch:** HEAD de `laboratorio-mvp` corresponde ao commit acima.

Commits recentes:
1. `fd9e372` — implementação inicial do fluxo laboratorial.
2. `e72665a` — correção de indentação de teste; CI passou.
3. `69f4501` — passou a exigir vínculo confirmado; CI teve falha por NameError no teste.
4. `0b4e187` — correção do teste.
5. `2d69b15` — migração v3 e triggers de integridade.
6. `f7480c5` — migração v4: proteção adicional de vínculos e resultados.
7. `08bf9b5` — ajuste das fronteiras transacionais dos testes da v4.

### Migração v3

Criou triggers de integridade entre organizações para:
- propriedade/talhão;
- amostra/talhão em INSERT;
- laboratório/laudo;
- laudo/amostra em INSERT;
- resultado/vínculo confirmado.

Riscos originais identificados: faltavam proteções em UPDATE para alguns vínculos; a regra permitia resultado com sample_id nulo; vínculo confirmado poderia ser rebaixado depois de receber resultados.

### Migração v4

Acrescentou:
- trigger de UPDATE para vínculo amostra-talhão;
- trigger de UPDATE para vínculo laudo-amostra;
- proibição de resultado laboratorial sem amostra;
- proteção contra alteração, rejeição ou exclusão de vínculo laudo-amostra que já tenha resultados associados.

O desenho atual bloqueia alterações silenciosas. Uma futura retificação deve ser uma operação explícita e auditada, com política própria para invalidar/revisar resultados associados.

### CI confirmado

Execução GitHub Actions:
- Run: `51635650463`
- Commit: `08bf9b58f36e8031a14db4aefc735713d0e84f72`
- Estado consultado: `completed`
- Conclusão: `success`
- URL: https://github.com/laerteromao/AGROINTEL/actions/runs/51635650463

Este CI aprovado confirma apenas que a suíte configurada passou naquele commit. Não comprova migração de bancos reais/preexistentes, segurança, completude funcional ou prontidão para produção.

## 11. Próximas tarefas — ordem de execução

### P0 — continuar antes de ampliar funcionalidades
1. Testar migrações em banco temporário criado desde versão antiga e em banco já existente v2/v3 → v4.
2. Testar rollback quando migração falha; garantir que `user_version` e schema não fiquem parcialmente atualizados.
3. Adicionar testes de integridade para triggers v3/v4 em INSERT e UPDATE entre organizações.
4. Testar proteção contra rebaixamento/exclusão/redirecionamento de vínculo com resultados.
5. Revisar todos os métodos em `services.py` e consultas/ações em `app_novo.py` para consistência de organização e estados.
6. Corrigir regras de encerramento de laudo: rejeição/aceite, vínculos rejeitados, resultados e laudos sem amostras precisam de semântica explícita.
7. Verificar comportamento com `sample_id NULL` em todos os caminhos e confirmar compatibilidade entre schema, serviço e UI.
8. Garantir testes locais reproduzíveis e CI verde no HEAD atual.

### P1 — documento e operação laboratorial
9. Definir armazenamento privado do documento original fora do repositório: nome interno UUID, hash calculado pelo sistema, limite de tamanho, tipos permitidos, caminho não controlado pelo usuário, proteção contra sobrescrita e backup.
10. Criar versão/retificação de laudo com preservação do original e sinalização de resultados/avaliações dependentes.
11. Implementar staging para importação e revisão humana.
12. Separar hash calculado do arquivo de qualquer hash declarado digitado pelo usuário.

### P1 — base técnico-científica antes de interpretação
13. Consolidar qual documento de arquitetura/especificação é prevalente.
14. Criar catálogo de matriz, parâmetro, método, unidade, profundidade, fonte, vigência e compatibilidade.
15. Resolver divergências e intervalos de classificação com referências verificáveis e aplicabilidade regional.
16. Só depois implementar cálculos e interpretação; sem doses automáticas não validadas.

### P2 — segurança e operação multiusuário
17. Autenticação, autorização por perfil e organização, LGPD, backup/restore testado, logs e recuperação.
18. Modelar autoria e responsabilidade técnica, com limites de habilitação profissional.
19. Transferência formal de acompanhamento, preservando autoria e histórico.

## 12. Estado de uso e cautelas

- Protótipo antigo `app.py` foi testado localmente pelo usuário com dados explicitamente fictícios. O banco antigo passou integrity_check e foreign_key_check.
- O novo fluxo `app_novo.py` é distinto e não deve ser considerado validado por esses testes antigos.
- Não usar dados reais de produtores, propriedades, laudos ou clientes neste estágio.
- Não publicar o PDF integral do livro de referência sem autorização.
- O arquivo `agrointel.db` chegou a estar na história do repositório público; removê-lo do HEAD não apaga o histórico Git. Tratar como risco residual e não inserir dados reais.
- Não declarar MVP pronto para produção ou recomendação agronômica.

## 13. Protocolo para a próxima sessão

Ao retomar:
1. Ler este registro mestre primeiro.
2. Consultar o HEAD real da branch `laboratorio-mvp` e estado dos PRs/CI; não presumir que este documento está atualizado.
3. Ler os trechos relevantes de `database.py`, `services.py`, `app_novo.py` e `tests/test_database.py` na branch atual.
4. Reproduzir ou ampliar testes antes de alterar regras.
5. Fazer mudanças em branch isolada, commits pequenos e CI.
6. Atualizar este registro mestre ao final de cada marco relevante, com data, commit, CI e pendências.
7. Nunca usar este registro como substituto de validação no código.

**Próximo passo imediato já definido:** auditoria de migração v1/v2/v3 para v4, testes de rollback e cobertura das triggers de integridade; depois revisar os serviços e a UI laboratorial.

---

## 14. Marco técnico — documentos originais e backup completo (24/12/2026)

**Branch:** laboratorio-mvp  
**HEAD consultado antes desta atualização:** 02d3f45e67bc02f5de416be3fb14dd18d5933745  
**PR:** #3, rascunho, de laboratorio-mvp para hardening-mvp. Não mesclado.

### Entregas

- Migração SQLite v5: metadados document_storage_key e document_size_bytes.
- Serviço de armazenamento de documentos: PDF/PNG/JPEG, limite 20 MiB, assinatura inicial, SHA-256 calculado no backend, chave UUID, escrita atômica e prevenção de sobrescrita.
- Interface Streamlit para anexar e baixar documento original.
- Serviço backup_service: snapshot SQLite pela API de backup SQLite + documentos originais em ZIP; manifesto com versão do formato/schema, tamanho e SHA-256.
- Restauração: validação de caminhos e conteúdo, conferência de hashes, integrity_check, foreign_key_check e versão de schema; preparação em diretório temporário e tentativa de rollback na troca do banco/pasta de documentos.
- Interface de backup e restauração com confirmação explícita para a operação destrutiva.
- Documentação operacional em documentacao/ARMAZENAMENTO_DOCUMENTOS_LAUDOS.md.

### Testes e CI

- 35 testes executados com sucesso no commit 18945f6ed506c4a8cc6486ac175c6ab1b9166222.
- GitHub Actions run 51639577741: completed / success.
- Inclui backup com banco e documento, restauração conjunta, rejeição de pacote corrompido/ausente e upgrades v1, v2, v3 e v4 até schema v5.
- Execução do commit 02d3f45e67bc02f5de416be3fb14dd18d5933745 (atualização documental e PR) estava em andamento na última consulta; verificar antes de assumir como aprovada.
- Não há validação com dados reais, instalação em máquina de usuário ou teste de recuperação após falha física.

### Limitações operacionais

- Backup ZIP não é criptografado; armazenar em mídia externa protegida.
- Fechar outras instâncias do aplicativo antes de restaurar.
- Fazer backup do estado atual antes de restauração; a operação substitui banco e pasta documents/reports.
- Não há criptografia em repouso, autenticação, antivírus, retificação/versionamento de laudos ou OCR.
- Não usar dados reais de produtores ainda.

### Próximas tarefas

1. Verificar CI do HEAD mais recente.
2. Implementar versionamento/retificação formal de laudo, preservando versões e documentos originais e sinalizando resultados dependentes para revisão.
3. Criar staging de importação com revisão humana e trilha de correções.
4. Consolidar arquitetura prevalente e catálogo de matriz/parâmetro/método/unidade/profundidade/fontes antes de cálculos e interpretação.
5. Só depois construir motor agronômico determinístico e auditável.


---

## 15. Marco técnico — versionamento e retificação de laudos (24/12/2026)

**Branch:** `laboratorio-mvp`  
**PR:** #3, aberto como draft para `hardening-mvp`; não mesclado.  
**Schema:** v6.

### Implementado
- Tabela `report_revisions` com versões numeradas, tipo, motivo obrigatório, autor opcional, data, metadados do documento e estado vigente.
- Migração de laudos preexistentes para uma versão inicial v1, sem apagar registros.
- Restrição de uma única versão vigente por laudo.
- Proteção contra edição/exclusão de versões históricas; a versão inicial permite apenas completar uma vez os metadados quando o arquivo original é anexado.
- Resultados laboratoriais passam a guardar `report_revision_id`; transcrições novas são ligadas à versão vigente.
- Serviço de armazenamento de novas versões, com hash calculado, validação de assinatura/tamanho, UUID e preservação do documento anterior.
- Tipos separados: `official_correction` e `administrative_correction`; motivo obrigatório; autor opcional sem presumir identidade.
- Interface para consultar e baixar versões e registrar nova retificação.
- Testes novos para preservação de original, incremento, versão vigente, motivo, assinatura e isolamento por organização.
- README e documentação de armazenamento atualizados; descrição do PR #3 revisada.

### CI
- Run 51640761719, commit ec3683791263f1d5e1cd419d3aac9622da0c73ac: concluído com sucesso.
- Runs posteriores dos commits documentais ainda precisam ser consultados antes de declarar o HEAD final aprovado.
- A execução de CI verde confirma a suíte automatizada, não prontidão de produção.

### Limitações remanescentes deste marco
- A autenticação e autoria profissional ainda não existem; `author_label` é campo opcional informado, não identidade verificada.
- A aplicação não valida autenticidade do documento nem a legitimidade da classificação oficial; requer conferência humana.
- Não existe ainda módulo de avaliação agronômica dependente do laudo. Resultados anteriores permanecem ligados à versão histórica, mas o mecanismo de impacto/revisão de avaliações futuras deverá ser construído junto ao módulo de avaliação.
- Backup ZIP permanece sem criptografia.
- Não usar dados reais.

### Próxima sequência
1. Confirmar CI do HEAD documental mais recente e corrigir qualquer regressão.
2. Executar revisão técnica independente do fluxo v6, incluindo concorrência, rollback e integridade de backup/restauração.
3. Consolidar documento de arquitetura prevalente e especificação técnica.
4. Construir catálogo de matriz/parâmetro/método/unidade/profundidade/fontes, com lacunas e intervalos sem classificação tratados explicitamente.
5. Validar referências para milho safrinha no Vale do Araguaia antes de ativar qualquer cálculo.
6. Implementar motor determinístico versionado, com rastreabilidade de entradas, regras, fontes e revisão profissional.
7. Depois: staging de importação, autenticação, autorização, LGPD, criptografia e hardening operacional.


---

## 14. Atualização de continuidade — 24/12/2026 (retificação e migração v6)

Esta seção prevalece sobre descrições anteriores deste registro quando houver divergência de estado técnico.

### Estado confirmado
- Branch: `laboratorio-mvp`.
- HEAD consultado antes dos commits de teste/documentação: `6def10166d55c61ad7640e38a61dc758d76fc1f7`.
- CI do commit `6def101...`: **success**, 39 testes executados; inclui os testes de retificação documental.
- PR #3 permanece aberto como rascunho, de `laboratorio-mvp` para `hardening-mvp`; sem merge.
- `main` permanece intacta.
- Commits subsequentes desta sessão:
  - `17bb9af` — teste de migração v5 → v6 e backfill da linhagem dos resultados.
  - `2ab2477` — README alinhado ao estado real de implementação.
- CI dos commits acima foi disparado e ainda precisa ser confirmado. Não declarar esses commits validados até consultar o resultado.
- O commit `92a6916` corrigiu o gatilho de imutabilidade: permite somente a transição controlada de versão vigente para substituída, preservando todos os demais campos; CI desse commit falhou antes da correção da chave de armazenamento.
- O commit `6def101` também corrigiu a expressão regular da chave de documento em `read_report_revision_document`. O CI desse commit passou.

### Retificação documental — comportamento implementado
- `report_revisions` registra versões do laudo.
- Uma versão vigente por laudo, garantida por índice único parcial.
- Versões antigas não podem ser editadas ou excluídas; apenas a transição de vigente para substituída é permitida sob comparação de todos os campos.
- A versão inicial migrada pode receber metadados do documento uma única vez, quando o documento ainda não existia.
- `lab_results.report_revision_id` mantém a versão documental à qual o resultado foi transcrito.
- Tipos: `official_correction` e `administrative_correction`; o sistema registra a classificação informada, mas não verifica autenticidade institucional do documento ou identidade do autor.
- Documento original e versões são armazenados fora do SQLite/repositório, com UUID, assinatura de formato, limite de 20 MB e SHA-256 calculado no backend.
- Leitura de documento por versão é restrita ao identificador da organização.
- A retificação documental não reinterpreta resultados, não invalida automaticamente avaliações e não significa aprovação agronômica.

### Próxima validação obrigatória
1. Confirmar CI do HEAD atual, incluindo o novo teste v5 → v6 com backfill de resultados.
2. Corrigir qualquer falha antes de ampliar o fluxo.
3. Executar revisão focada de transações concorrentes, rollback de arquivos e integridade entre versões e resultados.
4. Testar o Streamlit em modo headless/smoke test e compilar os módulos.
5. Atualizar este registro com o HEAD e CI efetivamente confirmados.

### Próxima etapa de produto
Consolidar a especificação técnica prevalente v2 e a matriz de decisões antes de implementar funções agronômicas. O próximo núcleo deve modelar, sem ativar doses:
- identidade de parâmetro e unidade normalizada separadas do texto original;
- matriz, método analítico, unidade e profundidade com compatibilidade explícita;
- regra de interpretação versionada, fonte, cultura, região, vigência, entradas, saídas e responsável;
- vínculo de avaliação/recomendação com propriedade, talhão, amostra, safra e referência;
- estados separados de revisão laboratorial, aprovação profissional e execução.
Não ativar tabelas de interpretação de fertilidade nem doses operacionais sem fontes verificadas e adequação regional demonstrada.


---

## 15. Consolidação técnica v2 — 24/12/2026

- Criado `documentacao/AGROINTEL_SOIL_ESPECIFICACAO_TECNICA_v2.md`.
- A v2 passa a ser a especificação consolidada para orientar novas decisões, preservando v1.1 e v0.1 como histórico e fontes anteriores.
- O documento define a próxima fatia agronômica: catálogo controlado de matrizes, parâmetros, métodos e unidades; compatibilidade explícita; preservação de valores originais; normalização separada e versionada; revisão humana.
- Define também requisitos para referências e regras de interpretação versionadas, motor determinístico, avaliação, diagnóstico, recomendação, operação, segurança e critérios de aceite.
- A especificação não ativa tabelas, fórmulas ou doses. O primeiro trabalho agronômico será sem recomendação operacional.
- Schema atual conferido: entidades de negócio presentes incluem organizations, clients, properties, fields, seasons, samples, sample_territory_links, laboratories, reports, report_samples, lab_results, audit_events e report_revisions. Não há ainda tabelas dedicadas ao catálogo agronômico, normalização ou regras de interpretação.
- CI do commit `1c003d4`: sucesso. CI do commit `195ca30`: sucesso. O commit `17bb9af` também passou com 40 testes.
- Commit da especificação v2: `a76cd1f`. A validação de CI deste novo commit deve ser confirmada antes de declarar o documento verificado por pipeline.
- Próxima ação: validar CI da v2 e iniciar a Fatia A com migração pequena, testes de integridade e catálogo inicial restrito a itens cuja definição técnica possa ser documentada. Não popular limites de fertilidade sem fonte verificável.


### Fatia A — primeira migração do catálogo (em validação)
- Iniciada migração SQLite v7 com tabelas `technical_sources`, `matrices`, `parameters`, `measurement_units`, `analytical_methods` e `analytical_compatibilities`.
- O catálogo não recebe itens pré-aprovados nem tabelas de fertilidade. Todos os novos registros começam em estado `draft` ou fonte `unverified`.
- Compatibilidade liga matriz, parâmetro, método, unidade de entrada, unidade normalizada opcional e fonte; possui versão, vigência, condições, limitações e revisor.
- Foram adicionados testes de migração desde bancos v1–v6 até v7 e de unicidade do código de matriz.
- Commits da fatia: `5c93308` (migração/schema), `ede89b2` (primeiros testes) e `415d69d` (ajuste das expectativas de versão).
- No momento do registro, os workflows dos commits `5c93308`, `ede89b2` e `415d69d` ainda estavam em execução. Não declarar a migração v7 validada até confirmar CI do HEAD `415d69d`.
- Antes de ampliar a fatia, corrigir qualquer falha; depois adicionar serviços de catálogo com validação de referências e testes de estados, integridade referencial e isolamento.


---

## 16. Associação revisada de resultados ao catálogo — 24/12/2026

### Estado implementado
- Schema v8 acrescenta `lab_result_catalog_links`, que relaciona um resultado laboratorial a uma compatibilidade analítica aprovada e versionada.
- A migração v8 preserva os resultados e documentos existentes; o teste específico de upgrade v7 → v8 foi incluído.
- A proposta só pode ser criada para resultado com qualidade `accepted` ou `accepted_with_warning`, pertencente a laudo `accepted`.
- A compatibilidade precisa estar aprovada e dentro da vigência na proposta e na revisão.
- A associação guarda `compatibility_id` e `compatibility_version`; a aprovação revalida estado e versão.
- A revisão exige `reviewer_label`; a proposta registra justificativa e eventos de auditoria.
- A tabela tem escopo organizacional e gatilhos de integridade para impedir associação cruzada entre organizações.
- Um índice parcial impede mais de uma associação pendente/aprovada simultânea por resultado; propostas rejeitadas podem ser substituídas.
- Serviços disponíveis: `create_lab_result_catalog_link`, `review_lab_result_catalog_link`, `list_lab_result_catalog_links`.
- Interface Streamlit recebeu seção para propor associação e revisar/aprovar/rejeitar vínculos após o laudo ser aceito.
- Documentação v2 e README descrevem o comportamento e as limitações.
- Corrigido bug na listagem de associações: argumentos SQL eram passados como tupla aninhada.

### Validação automatizada
- Commit `6d85519692c31dbb1745317c3bda87a5a728b715`: CI **success**, 49 testes executados. Inclui migração v7 → v8 e testes do fluxo de associação.
- Commit `734e77dcc5606d729d52d65d46bc1b0771358508`: CI **success**, 49 testes executados; inclui correção da consulta de listagem.
- Commit `617b5a75ac3f97f2b54238161fd4f2574b8f3fdf`: interface atualizada; CI ainda precisa ser consultado antes de declarar o HEAD integralmente aprovado.
- Falhas intermediárias foram corrigidas; não confundir os runs falhos anteriores com o estado final dos commits acima.

### Limitações e cautelas
- A associação é uma decisão humana explícita; o sistema ainda não compara semanticamente o rótulo original com o parâmetro/unidade do catálogo.
- A aprovação do vínculo não converte unidades nem escreve `normalized_value` ou `normalized_unit`.
- `verify_technical_source` ainda precisa de melhoria: o parâmetro `reviewer_label` não é persistido em uma trilha própria. Não afirmar autoria rastreável da verificação de fonte até corrigir isso.
- Não há autenticação de usuário; rótulos de revisor são declarações textuais, não identidade verificada.
- O catálogo ainda não contém referências agronômicas regionais aprovadas.
- Nenhuma interpretação de fertilidade, cálculo de corretivos/adubação ou recomendação operacional foi habilitada.
- Não usar dados reais; PR #3 permanece draft e sem merge; `main` intacta.

### Próxima sequência
1. Confirmar CI da alteração de interface no commit `617b5a75`; corrigir eventual falha.
2. Fazer smoke test headless do Streamlit e validar os caminhos de associação na interface.
3. Melhorar trilha de revisão das fontes técnicas e imutabilidade/versionamento dos itens de catálogo.
4. Definir a entidade de normalização separada, vinculada a resultado original, compatibilidade e revisão humana; não sobrescrever dados transcritos.
5. Definir regras dimensionais de conversão de unidades, incluindo impossibilidade de converter quando dimensão/condição não forem equivalentes.
6. Testar concorrência, integridade de versões, isolamento organizacional, backup e restauração.
7. Só depois estudar interpretação agronômica e referências adequadas ao Vale do Araguaia; manter recomendações desativadas até validação técnica.


---

## 17. Normalização laboratorial controlada — schema v9

### Implementação
- Schema v9 cria `unit_conversion_rules` e `lab_result_normalizations`.
- Regras de conversão guardam unidades de origem/destino, fator decimal, deslocamento decimal, fonte, versão, vigência, justificativa, revisor e estado.
- Não há `eval`, fórmula arbitrária ou execução de código armazenado.
- A aprovação exige fonte técnica verificada, unidades existentes e dimensões iguais.
- Normalização exige resultado e laudo aceitos, associação de catálogo aprovada e versão compatível.
- O valor original e a unidade original são copiados literalmente para o registro de normalização; a tabela `lab_results` não é sobrescrita.
- A normalização decimal fica pendente e exige revisão humana.
- Formatos numéricos ambíguos, como `1.234,5`, são bloqueados para revisão manual em vez de inferir separadores.
- Índice parcial impede mais de uma normalização pendente/aprovada por resultado.
- Testes adicionados para migração v8 → v9, preservação do original, aprovação e rejeição de formato numérico ambíguo.

### CI confirmado
- HEAD da branch no momento da validação: `8f3de245c5ecf1699f8adafaaaff16e4bbad3b14`.
- Run `51649975435`: **success**, 52 testes executados.
- Run `51649954498`: **success**, incluindo atualização das expectativas de schema e backup.
- PR #3 continua draft e sem merge; `main` permanece intacta.

### Limitações
- Os serviços de backend estão implementados, mas a interface Streamlit ainda não expõe cadastro/aprovação de regras nem proposta/revisão de normalizações.
- A validação dimensional e de fonte não demonstra por si só que um fator de conversão é cientificamente apropriado; cada regra ainda exige revisão técnica da fonte e convenção.
- Não foram ativadas tabelas de interpretação de fertilidade, cálculos de corretivos/adubação ou recomendações.
- Não usar dados reais.

### Próxima sequência
1. Integrar à interface a revisão de fontes técnicas, regras de conversão e normalizações.
2. Completar auditoria da autoria declarada na verificação das fontes.
3. Adicionar testes negativos de regra vencida, fonte não verificada, conversão dimensional incompatível e revisão após alteração da evidência.
4. Realizar smoke test Streamlit e testes de backup/restauração no schema v9.
5. Só então iniciar pesquisa e validação agronômica regional, sem ativar doses operacionais.


---

## 18. Auditoria de fontes técnicas — schema v10

### Implementação
- Migração v10 cria `technical_source_reviews`, com FK para a fonte técnica, estado de verificação, revisor declarado, justificativa e data.
- Histórico protegido por triggers contra UPDATE e DELETE.
- `verify_technical_source` agora exige revisor e justificativa, registra cada transição e retorna o ID da revisão.
- `list_technical_source_reviews` permite consultar o histórico em ordem cronológica inversa.
- Testes cobrem ausência de revisor, múltiplas revisões e bloqueio de alteração/exclusão.
- A interface ainda não expõe gestão do catálogo/fonte; os serviços são backend.

### Normalização e regras
- Interface de resultados inclui proposta de normalização sem conversão e revisão humana.
- Regras de conversão revisadas não podem ser sobrescritas; devem receber nova versão.
- Aprovação de normalização revalida estado, versão, vigência, fonte e unidades da regra.
- A interface ainda não cadastra nem aprova regras de conversão; conversões continuam indisponíveis pela UI.

### Validação
- Schema atual: v10.
- Migração v9 → v10 e atualização de bancos antigos cobertas por testes.
- CI deve ser confirmado no HEAD mais recente antes de considerar esta etapa validada.
- Não inserir dados reais; PR #3 permanece draft e sem merge; `main` intacta.

### Próximas ações
1. Confirmar CI completo do schema v10 e corrigir eventuais falhas.
2. Testar backup/restauração com banco v10 e documentos armazenados.
3. Criar interface de gestão do catálogo e revisão de fontes com distinção clara entre declaração do revisor e identidade autenticada.
4. Adicionar testes de imutabilidade/versionamento de normalizações e regras de conversão.
5. Só depois iniciar validação científica regional de matrizes, parâmetros, métodos e referências.


## 19. Interface inicial de gestão do catálogo técnico

Em 24/12/2026 foi adicionada à interface Streamlit a página **Catálogo técnico**, separada em quatro áreas:
- Fontes técnicas: cadastro bibliográfico/normativo, estado inicial não verificado, revisão com revisor e justificativa e consulta ao histórico append-only.
- Matrizes, parâmetros e unidades: cadastro controlado em rascunho e listagem. A interface bloqueia aprovação até existir trilha própria de revisão auditável.
- Métodos analíticos: cadastro em rascunho condicionado à existência de fonte verificada. Aprovação permanece bloqueada enquanto a revisão específica não registrar revisor e justificativa.
- Compatibilidades: cadastro em rascunho somente quando os itens relacionados já estiverem aprovados; revisão com identificação do revisor, respeitando as validações do serviço.

Nenhum item agronômico real foi pré-carregado. Nenhuma dose, fórmula ou interpretação foi habilitada. A página ainda não substitui autenticação, controle de permissões ou validação técnica independente. Próxima evolução: criar trilha append-only para revisão de matrizes, parâmetros, unidades e métodos, com revisor, justificativa e versionamento; ampliar revisão de compatibilidade para justificativa obrigatória e histórico próprio.


---

## 20. Auditoria pós-interface do catálogo — lacunas para schema v11

**Data:** 24/12/2026  
**Branch de auditoria:** `catalogo-auditoria-mvp`  
**Base:** `laboratorio-mvp` em `a07f7a5307ac30d0c0081db84c6f5380e767b805`  
**Documento detalhado:** `documentacao/AUDITORIA_CATALOGO_SCHEMA_V10.md`

### Estado verificado
- A branch `laboratorio-mvp` permanece em `a07f7a5307ac30d0c0081db84c6f5380e767b805`.
- CI do HEAD: run `51653263450`, concluído com sucesso.
- PR #3 segue draft, base `hardening-mvp`, head `laboratorio-mvp`, sem merge.
- Foi criada a branch isolada `catalogo-auditoria-mvp` a partir de `laboratorio-mvp`; `main` e as branches existentes não foram alteradas.
- Foi criado o relatório de auditoria estática das tabelas, serviços e interface do catálogo. Nenhum código funcional ou banco foi alterado nesta etapa.

### Achados que exigem correção
1. `set_catalog_item_status` permite alterar o estado de matrizes, parâmetros, unidades e métodos sem revisor/justificativa e sem histórico. A proteção atualmente existente na UI pode ser contornada por chamada direta ao serviço.
2. `review_analytical_compatibility` registra rótulo de revisor, mas não exige justificativa nem preserva histórico append-only.
3. O schema v10 não fornece trilha geral de versão/snapshot para metadados de matrizes, parâmetros, unidades, métodos e compatibilidades.
4. Testes atuais não cobrem bypass dos serviços, alterações diretas, múltiplas revisões de compatibilidade ou imutabilidade dos respectivos históricos.

### Próxima etapa técnica
Desenvolver migração v11 em branch isolada, com:
- histórico append-only de revisão de itens de catálogo e compatibilidades;
- revisor e justificativa obrigatórios;
- snapshots/versionamento suficientes para reconstruir decisões anteriores;
- triggers SQLite contra UPDATE/DELETE do histórico e contra transições de estado sem revisão correspondente;
- proteção de metadados aprovados e mecanismo explícito de nova versão;
- testes de migração v10→v11, bypass SQL direto, concorrência, escopo, backup e restauração.

### Limites
Auditoria estática; não foram executados testes locais ou smoke test Streamlit nesta etapa. Não houve validação agronômica. Nenhum item real foi aprovado e nenhuma recomendação foi habilitada. A branch nova contém somente documentação de auditoria até este registro.


---

## 21. Auditoria append-only do catálogo técnico — schema v11

**Data:** 24/12/2026  
**Branch:** `catalogo-auditoria-mvp`  
**Base preservada:** `laboratorio-mvp` em `a07f7a5307ac30d0c0081db84c6f5380e767b805`  
**Commit funcional validado:** `fce4f1f34c566a1196ced20727814a38725ad065`  
**CI:** run `51655853435`, sucesso; compilação sintática e 55 testes aprovados.  
**Relatório detalhado:** `documentacao/AUDITORIA_CATALOGO_SCHEMA_V10.md`.

### Implementação
- Schema incrementado para v11.
- Criadas trilhas append-only `catalog_item_reviews` e `analytical_compatibility_reviews`.
- Revisões registram estado anterior/novo, versão, revisor declarado, justificativa, data e snapshot JSON.
- Triggers SQLite exigem revisor e justificativa em transições de estado e impedem UPDATE/DELETE dos históricos.
- Triggers bloqueiam alteração de metadados de itens/compatibilidades já aprovados, suspensos ou obsoletos.
- Aprovação de métodos exige fonte verificada também no banco.
- Aprovação de compatibilidades exige itens relacionados aprovados, fonte verificada, dimensões compatíveis e unidade normalizada aprovada quando informada.
- Serviços de domínio exigem revisor e justificativa; consultas de histórico foram adicionadas.
- Interface de catálogo permite revisar itens e consultar históricos de itens e compatibilidades.
- Workflow CI agora compila os módulos Python antes de executar a suíte.

### Migração v10→v11
Estados legados `approved`, `suspended` e `obsolete` de matrizes, parâmetros, unidades, métodos e compatibilidades foram reabertos como `under_review`. A migração registra evento atribuído explicitamente a `migração schema v11`, explicando que não havia trilha completa para sustentar a aprovação anterior. Isso evita inventar autoria humana ou manter aprovação sem evidência auditável. Teste dedicado verifica esse comportamento.

### Testes e validação
- CI run `51655853435`: sucesso.
- `python -m py_compile app_novo.py src/agrointel/*.py`: sucesso.
- `python -m unittest discover -s tests -v`: 55 testes, todos aprovados.
- Cobertura adicionada: exigência de justificativa, bloqueio de bypass direto, histórico imutável, bloqueio de metadados aprovados e migração v10→v11.
- Não foi executado smoke test manual da UI nem teste operacional de backup/restauração fora da suíte automatizada.

### Limitações e salvaguardas
- Identificação do revisor permanece textual e não autenticada.
- Existe campo `version_number`, mas o fluxo formal de criação/encadeamento de novas versões de itens ainda precisa ser desenvolvido. Metadados aprovados estão bloqueados; nova versão requer novo registro, sem relação formal de substituição nesta etapa.
- Edições de metadados enquanto em rascunho ainda não possuem trilha individual.
- Nenhum dado real ou item agronômico foi cadastrado/aprovado; cálculos, interpretações e recomendações permanecem bloqueados.
- `main`, `laboratorio-mvp` e PR #3 não foram alterados/mesclados por esta etapa.

### Próxima etapa
1. Implementar fluxo formal de nova versão com relação explícita de substituição e preservação de vínculos históricos.
2. Criar trilha auditável para edições de metadados em rascunho e revisar os controles de autoria.
3. Executar smoke test Streamlit e teste completo de backup/restauração com schema v11.
4. Revisar segurança de transições concorrentes e cenários de bypass direto no banco.
5. Somente depois iniciar validação científica regional; manter recomendações desabilitadas.


---

## 22. Smoke test automatizado da interface Streamlit

**Data:** 24/12/2026  
**Branch:** `catalogo-auditoria-mvp`  
**Base funcional:** schema v11  
**Commits desta etapa:** `b5e2cea5b180b12eb9ed143dfa8e0f79bc3a2d3e` (script de smoke test) e `ac8e212f1fa1694d13b2d06fdc5f0677b3c578e7` (workflow CI).

### Implementação
- Criado `tests/smoke_streamlit.py`, que inicia a aplicação Streamlit em processo separado e em modo headless.
- O teste utiliza diretório temporário exclusivo via `AGROINTEL_DATA_DIR`, evitando acessar ou alterar banco de usuário.
- Verifica o endpoint de saúde interno do Streamlit e a resposta HTTP da página principal.
- Encerra o processo ao final, inclusive em caso de falha ou timeout.
- O workflow `.github/workflows/tests.yml` agora executa o smoke test após compilação e testes unitários.

### Escopo e limites
- O smoke test comprova inicialização e resposta HTTP; não comprova interação visual completa, usabilidade, autenticação ou correção agronômica.
- A suíte `tests/test_backup_service.py` já cobre criação de backup, restauração de banco/documento, integridade e rejeição de pacote corrompido. Esses testes são automatizados; ainda não foi realizado ensaio operacional manual fora do CI.
- O CI desta alteração precisa concluir com sucesso antes de considerar o smoke test validado.

### Próxima etapa técnica
1. Confirmar o resultado do CI do commit `ac8e212f1fa1694d13b2d06fdc5f0677b3c578e7`; corrigir eventual falha do smoke test.
2. Especificar e implementar versionamento formal do catálogo com relação explícita de substituição, sem reaproveitar ou sobrescrever IDs referenciados por resultados laboratoriais.
3. Criar trilha auditável de edições de metadados em rascunho e testar concorrência/transições.
4. Manter recomendações agronômicas e cadastro de dados reais bloqueados até validação científica regional independente.


---

## 23. Versionamento formal do catálogo — schema v12

**Data:** 24/12/2026  
**Branch:** `catalogo-auditoria-mvp`  
**Commit de schema:** `eee069bd4a1b8be0836964e4d0e30795241922be`  
**Commit de serviços:** `d63f101a6733b51fc1ee8938de3f9214dbe48564`  
**Commit de interface:** `97152c61dbfa47c982bded51430b9758e7b2b9be`

### Entregas
- Schema v12 adiciona `supersedes_id` a matrizes, parâmetros, unidades, métodos e compatibilidades.
- Triggers validam predecessor obsoleto, versão sucessora consecutiva e imutabilidade da relação.
- Índices únicos impedem sucessoras concorrentes para o mesmo predecessor.
- Novos registros-raiz devem iniciar em v1; compatibilidades iniciais passam pelo mesmo controle.
- Serviços criam versões sucessoras como rascunho, aposentam o predecessor na mesma transação e mantêm os IDs históricos.
- Vínculos de resultados laboratoriais permanecem associados à compatibilidade e versão originalmente usadas.
- Interface permite criar e consultar linhagens de versões.

### Testes e observações
- Migrações anteriores atualizadas para alcançar schema v12.
- Testes cobrem sucessão, imutabilidade da linhagem, bloqueio de sucessora duplicada e preservação de vínculos laboratoriais.
- CI do commit `97152c61`: sucesso, com compilação, testes e smoke test da interface.  
  [Execução 51657130640](https://github.com/laerteromao/AGROINTEL/actions/runs/51657130640).
- A implementação foi ampliada depois dessa execução; considerar o CI final mais recente como critério definitivo.

## 24. Auditoria de metadados de rascunho — schema v13

**Data:** 24/12/2026  
**Branch:** `catalogo-auditoria-mvp`  
**Commit de schema:** `1a71eba4524bde91a4b15065d0391f7649843d95`  
**Commit de serviços:** `4c54fff0ba505487cf38a2b3592bb5313c80f31c`  
**Commit de interface:** `07c6b261e5f9ac858b3525478ba11e94a5e3a092`

### Entregas
- Schema v13 cria `catalog_item_metadata_reviews`, com snapshots anterior/posterior e contexto de autoria.
- Matrizes, parâmetros, unidades, métodos e compatibilidades só podem ter metadados editados em estado `draft`.
- Triggers exigem revisor e justificativa em alterações via serviço ou SQL direto.
- Histórico de metadados é append-only.
- Contexto de autoria é consumido após cada edição, exigindo nova justificativa na próxima alteração.
- Serviços e interface oferecem edição controlada de rascunhos e consulta do histórico.

### Validação intermediária
- CI do commit `0faa56ad89f5b387fa2140029b84de15fa61df9e`: 61 testes aprovados, compilação, smoke test Streamlit e ensaio ponta a ponta de backup/restauração com schema v13 aprovados.  
  [Execução 51657387256](https://github.com/laerteromao/AGROINTEL/actions/runs/51657387256).
- CI do commit `31d1098ff8c9a06a815c26c6596d5beb25e675d0`: também concluiu com sucesso, incluindo compilação, 61 testes, smoke test e backup/restauração.  
  [Execução 51657437990](https://github.com/laerteromao/AGROINTEL/actions/runs/51657437990).
- Depois desses resultados foram acrescentados controles de versão-raiz, atualizações condicionais para concorrência e bloqueio de redecisão final de compatibilidade. O CI do HEAD mais recente deve ser consultado antes de declarar toda a sequência validada.

### Limitações e salvaguardas
- Rótulo de revisor não é autenticação ou assinatura digital.
- Registros legados de compatibilidade com número de versão maior que 1 não recebem predecessor presumido.
- Não foi executado ensaio manual visual da interface nem teste operacional em ambiente de usuário.
- Nenhum dado agronômico real foi inserido ou aprovado; cálculos, interpretação e recomendações permanecem bloqueados.
- `main`, `laboratorio-mvp` e PR #3 não foram alterados ou mesclados.

### Próxima etapa
1. Confirmar CI verde no HEAD atual e corrigir qualquer falha.
2. Verificar o diff completo e revisar os controles de sucessão/concorrência.
3. Acrescentar exportação legível dos históricos para auditoria externa, sem permitir edição.
4. Fazer revisão de segurança da interface e dos serviços antes de qualquer validação de conteúdo agronômico.


---

## 25. Revisão adicional de linhagem, concorrência e PR de revisão

**Data:** 24/12/2026  
**Branch:** `catalogo-auditoria-mvp`

### Controles adicionais
- Triggers v13 impedem que itens ou compatibilidades aprovados, suspensos ou obsoletos retornem a `draft`, evitando reabertura para contornar a proteção de metadados/versionamento.
- A consulta de linhagem agora reconstrói toda a cadeia de predecessores e sucessores quando chamada a partir de qualquer versão.
- Serviços de criação de sucessora verificam o resultado da atualização condicional do predecessor.
- Revisões de estado de itens e compatibilidades verificam `rowcount` para rejeitar decisões baseadas em leitura concorrente obsoleta.
- Compatibilidades que já receberam decisão final não podem ser revisadas novamente para sobrescrever a autoria/justificativa sem novo evento.

### Testes adicionais
- Reabertura de registro aprovado como rascunho é rejeitada por trigger.
- Consulta da linhagem completa a partir do registro sucessor.
- Repetição de decisão final de compatibilidade é rejeitada.
- Migração v12→v13 verifica a presença dos triggers de proteção.

### Pull request de revisão
- Criado PR #4 como draft: [AGROINTEL Soil: versionamento auditável do catálogo (schema v12/v13)](https://github.com/laerteromao/AGROINTEL/pull/4).
- Base: `laboratorio-mvp`; head: `catalogo-auditoria-mvp`.
- O PR está aberto para revisão, não foi mesclado e permanece draft.
- PR #3 permanece aberto e draft; PR #2 também permanece aberto e draft.
- `main` continua preservada. A branch `laboratorio-mvp` não foi alterada.
- A abertura do PR não autoriza merge automático; qualquer integração deve aguardar revisão deliberada.

### CI
- CI das etapas anteriores v12/v13 foi aprovado, incluindo 61 testes, smoke test Streamlit e ensaio de backup/restauração.
- Os controles adicionais de concorrência, reabertura e linhagem estão sendo revalidados no CI do HEAD atual.
- Não considerar a sequência final validada até o run associado ao HEAD atual concluir com sucesso.

### Limites mantidos
Nenhum dado agronômico real, matriz, parâmetro, unidade, método ou compatibilidade foi aprovado por esta etapa. Recomendações e interpretações permanecem desabilitadas. A identificação de revisor ainda é textual e não autenticada.


---

## 26. Auditoria de fontes, dependências aprovadas e exportação JSON

**Data:** 24/12/2026  
**Branch:** `catalogo-auditoria-mvp`

### Fontes técnicas
- A alteração de `verification_status` agora exige revisor e justificativa no banco.
- Trigger gera evento em `technical_source_reviews` com snapshot JSON dos metadados da fonte.
- Metadados da fonte ficam bloqueados depois que a revisão começa; correções exigem novo registro.
- Fontes revisadas não podem retornar a `unverified`.
- O contexto de revisão é limpo após o evento; alterações isoladas de revisor/justificativa são bloqueadas.
- Registros de revisão anteriores ao v13 recebem `snapshot_json='{}'` quando o conteúdo anterior não foi preservado. Não foi fabricado snapshot retroativo.

### Dependências técnicas
- Fontes verificadas não podem ser rebaixadas enquanto métodos, compatibilidades ou regras de conversão aprovadas dependerem delas.
- Matrizes, parâmetros, métodos e unidades aprovados não podem ser suspensos enquanto houver compatibilidades aprovadas dependentes.
- Unidades também são protegidas contra suspensão enquanto regras de conversão aprovadas as utilizarem.
- A sequência operacional exige suspender a dependência aprovada antes de suspender o item/fonte de origem.
- Compatibilidades aprovadas podem ser suspensas com justificativa; a reativação passa por uma nova versão, sem regravar a decisão anterior.

### Proteção de autoria e exportação
- Contextos de autoria não podem ser reescritos isoladamente depois de um evento.
- Criada exportação JSON consolidada de revisões de fontes, estados de itens, compatibilidades e metadados.
- Interface inclui controle de suspensão de compatibilidade e download da trilha de auditoria.
- Criado `tests/test_streamlit_app.py` com AppTest para renderizar a tela de catálogo, formulários de versionamento, suspensão e exportação.

### Validação
- CI do commit `9f539452`: 65 testes aprovados, AppTest de catálogo, compilação, smoke test headless e backup/restauração com schema v13 aprovados.  
  [Execução 51659514236](https://github.com/laerteromao/AGROINTEL/actions/runs/51659514236).
- A atualização de `st.dataframe` para `width="stretch"` e a versão mínima do Streamlit para 1.50 foram adicionadas depois. CI do HEAD `1da3b5a4217b8e350bf5ef749d068bee35ef98a6` está em andamento:
  [Execução 51659593503](https://github.com/laerteromao/AGROINTEL/actions/runs/51659593503).

### Estado de revisão
- PR #4 permanece draft, aberto e sem merge, com base em `laboratorio-mvp`.
- `main` e `laboratorio-mvp` permanecem preservadas.
- PR #3 e PR #2 permanecem abertos e draft.
- Nenhum dado agronômico real foi inserido; interpretação, cálculo e recomendação continuam bloqueados.


---

## 27. Sucessoras com atualização de referências e validação ampliada

**Data:** 24/12/2026  
**Branch:** `catalogo-auditoria-mvp`

### Interface e serviços
- O formulário de sucessão de compatibilidades permite escolher as versões aprovadas de matriz, parâmetro, método, unidade de entrada, unidade normalizada e fonte verificada.
- Isso permite que uma compatibilidade sucessora passe a apontar para uma matriz/parâmetro/método/unidade sucessora, sem alterar os vínculos de resultados laboratoriais à versão antiga.
- Serviços e testes cobrem sucessoras de parâmetros, unidades e métodos, além da sucessão de compatibilidade com troca de matriz.
- A tela de catálogo é exercitada por AppTest, incluindo os controles de suspensão, sucessão e exportação JSON.

### CI validado
- Commit `de9bf4364a558e2572928b420fe8bbf2573541b0`: **66 testes aprovados**, compilação, AppTest, smoke test headless e ensaio de backup/restauração com schema v13 aprovados.  
  [Execução 51659990377](https://github.com/laerteromao/AGROINTEL/actions/runs/51659990377).
- Execução de validação do PR #4 também concluída com sucesso: [51660002846](https://github.com/laerteromao/AGROINTEL/actions/runs/51660002846).
- Commit documental `5e44a2044c665706b5d6404cd33134b4495a9918` foi criado após esse CI; o run do HEAD documental deve concluir para fechar a validação da branch.

### Estado
PR #4 permanece draft, sem merge. Nenhuma branch protegida foi alterada. Nenhum conteúdo agronômico real foi aprovado e as funções de recomendação continuam bloqueadas.


---

## 28. Campos ampliados de sucessão e atualização de fonte do método

**Data:** 24/12/2026  
**Branch:** `catalogo-auditoria-mvp`

### Interface
- Nova versão de matriz permite atualizar nome e descrição.
- Nova versão de parâmetro permite atualizar nome preferencial, dimensão e descrição.
- Nova versão de unidade permite atualizar símbolo, nome, dimensão e definição.
- Nova versão de método permite selecionar uma fonte técnica verificada e atualizar nome, edição, descrição e limitações.
- A sucessora de compatibilidade permite escolher novamente todos os itens aprovados e a fonte verificada, podendo apontar para as versões sucessoras recém-aprovadas.
- A seleção dos itens relacionados é feita antes do envio do formulário para manter a origem e as opções coerentes.

### Testes
- Teste de serviço cobre sucessoras de parâmetro, unidade e método.
- Teste de método cobre substituição da fonte por outra fonte verificada.
- Teste de compatibilidade cobre substituição da matriz e preservação do vínculo laboratorial antigo.
- AppTest verifica a presença dos formulários de sucessão de métodos e compatibilidades.

### CI
- Commit final validado `9bab4c319d6055b2706a8d6d3c49ee28bd8fd2f0`: **66 testes aprovados**, compilação, AppTest, smoke test headless e backup/restauração aprovados.  
  [CI push 51660509574](https://github.com/laerteromao/AGROINTEL/actions/runs/51660509574).
- Validação do PR #4 no mesmo commit também aprovada: [CI pull request 51660517573](https://github.com/laerteromao/AGROINTEL/actions/runs/51660517573).


---

## 29. Fechamento da validação documental

**Data:** 24/12/2026  
**Commit documental:** 859a9c535448b28b356a2802d49e577acef03d80

- CI do commit documental concluiu com sucesso: **66 testes**, compilação, AppTest da tela de catálogo, smoke test Streamlit e backup/restauração v13.
- [CI push 51660660223](https://github.com/laerteromao/AGROINTEL/actions/runs/51660660223).
- [CI pull request 51660670114](https://github.com/laerteromao/AGROINTEL/actions/runs/51660670114).
- PR #4 continua aberto e draft, sem merge.
- main permanece em ff0fc31af838943eebc31e556c368cc242681dc9.
- laboratorio-mvp permanece em a07f7a5307ac30d0c0081db84c6f5380e767b805.
- Branch de trabalho: catalogo-auditoria-mvp; nenhuma alteração foi aplicada às duas branches preservadas.

**Conclusão da etapa:** versionamento v12, auditoria de metadados/fontes v13, dependências, exportação JSON e interface de sucessão estão implementados e cobertos por CI. A validação científica regional, a autenticação e o uso operacional continuam fora do escopo desta etapa.


---

## 30. Autenticação local, perfis e segurança de execução — schema v14

**Data:** 24/12/2026  
**Branch:** `catalogo-auditoria-mvp`

### Implementação
- Migração v13→v14: tabelas `users` e `auth_events`, índice de conta administradora única e triggers de imutabilidade/proteção do último administrador.
- Novo módulo `src/agrointel/auth.py`: PBKDF2-HMAC-SHA256 com salt aleatório, 600.000 iterações, validação de senha, login, bloqueio de tentativas, troca de senha, criação/desativação de contas e consulta de eventos.
- Primeira execução exige criação de administrador; sem senha padrão.
- Sessão da interface expira após 30 minutos sem atividade observada.
- Perfis: administrador, responsável técnico, consultor, auxiliar de campo e operador de dados.
- Navegação condicionada ao perfil; aprovações de laudos/resultados, catálogo e retificações restritas ao administrador/responsável técnico.
- Página de gestão de contas e eventos de segurança disponível apenas ao administrador.
- Configuração `.streamlit/config.toml` limita a escuta a `127.0.0.1`, mantém CORS/XSRF e desativa arquivos estáticos.
- `SECURITY.md` e `documentacao/SEGURANCA_LOCAL_V1.md` adicionados.
- Workflow separado de auditoria de dependências e guarda para exceção temporária de CVE no Pillow.

### Testes e ajustes decorrentes do CI
- Testes novos cobrem hash, login, bloqueio, criação/desativação, autorização de contas, proteção do último administrador, troca de senha, imutabilidade e migração v13→v14.
- AppTest cobre login e restrição de navegação para auxiliar de campo.
- Testes de migração anteriores foram atualizados para a versão final 14.
- Teste de backup/restauração agora espera schema v14.
- O CI inicial revelou expectativas antigas de schema v13 e um advisory transitivo do Pillow; as expectativas foram corrigidas e a exceção de dependência foi isolada com guarda automática.

### Limitações de segurança
- A autorização ainda é aplicada na camada Streamlit; os serviços não recebem identidade autenticada em cada chamada.
- Eventos operacionais e rótulos de revisor não estão vinculados criptograficamente ao usuário autenticado.
- Sem MFA, recuperação de administrador, criptografia em repouso ou isolamento multi-organização.
- Usuários com acesso ao computador/SQLite podem contornar controles de interface; uso apenas local.
- A exceção Pillow é temporária e não significa ausência de vulnerabilidades.

### Validação
- **Pendente:** CI do HEAD atualizado após correções e documentação. Não considerar schema v14/autenticação aprovado até execução verde de testes, smoke test, backup/restauração e guarda de dependências.


---

## 31. Troca obrigatória de senha inicial — schema v15

**Data:** 24/12/2026  
**Branch:** `catalogo-auditoria-mvp`

- Migração v14→v15 adiciona `users.must_change_password`.
- Contas criadas pelo administrador começam com troca obrigatória; primeiro login não libera navegação antes de senha pessoal.
- A nova senha deve ser diferente da senha inicial e seguir a política de 12 caracteres, letras e números.
- A conta administradora inicial escolhe sua senha na primeira configuração.
- `list_users` mostra se a troca está pendente.
- Testes de migração para bancos v13/v14, teste do sinalizador em conta nova e AppTest do fluxo de troca foram adicionados.
- PBKDF2-HMAC-SHA256 elevado para 600.000 iterações, seguindo a recomendação OWASP para PBKDF2-HMAC-SHA256; hashes armazenam algoritmo, custo e salt para permitir evolução futura.
- Testes/CI do HEAD com schema v15 ainda precisam concluir antes de declarar esta etapa validada.


---

## 32. Integridade de documentos e restauração segura de backups

**Data:** 24/12/2026

- Leitura de originais e retificações agora recalcula SHA-256 e rejeita divergência em relação ao banco.
- Restauração valida metadados, nomes, caminhos, compressão, quantidade/tamanho de arquivos e hash antes de substituir dados.
- Extração ZIP em blocos de 1 MiB reduz pico de memória; limite total de restauração permanece 2 GiB.
- Nomes internos de documentos são restritos a UUID hexadecimal com extensões PDF/PNG/JPEG; caminhos aninhados e traversal são rejeitados.
- Interface permite restaurar backup por upload até 20 MB ou por caminho local completo para pacotes maiores.
- Testes cobrem adulteração de documentos, caminhos ZIP aninhados e compressão não permitida.
- CI do HEAD deve validar os novos testes antes do fechamento da etapa.


---

## 33. Autoria autenticada e auditoria operacional append-only — schema v16

**Data:** 24/12/2026

- Migração v15→v16 adiciona `audit_events.actor_user_id` como FK para `users.id`.
- `database.set_current_actor()` e `current_actor_id()` conectam o usuário da sessão às transações SQLite.
- Todos os 16 pontos de inserção de auditoria em serviços e armazenamento documental registram o ator.
- Trigger rejeita ator inativo/inexistente; UPDATE e DELETE de eventos operacionais são bloqueados.
- Registros legados recebem `actor_user_id=NULL`; não há tentativa de inferir quem realizou ações passadas.
- O rótulo de revisor permanece descritivo; a FK melhora rastreabilidade, mas não equivale a assinatura digital.
- Testes cobrem autoria em criação de propriedade/documento, nulidade histórica, bloqueio de ator inativo, consulta da trilha e imutabilidade.
- Tela de integridade permite consultar os 200 eventos operacionais mais recentes e exportar JSON.
- CI do schema v16 concluído com sucesso no HEAD documental 6affe61d; ver seção 35.


---

## 34. Operação local no Windows e proteção de arquivos

**Data:** 24/12/2026

- Criado `iniciar_agrointel.bat`: verifica o Python Launcher, cria ambiente virtual, instala dependências na primeira execução e inicia Streamlit.
- O inicializador define `AGROINTEL_DATA_DIR` para `%LOCALAPPDATA%\\AGROINTEL\\data`, mantendo banco, documentos e backups fora do repositório.
- `.gitignore` agora exclui `/data/`, `/backups/`, arquivos ZIP, relatórios temporários do pip-audit e `.streamlit/secrets.toml`.
- README documenta instalação, inicialização e primeiro cadastro do administrador.
- A aplicação continua vinculada a `127.0.0.1`; o inicializador não publica serviço na rede.
- Teste AppTest cobre a tela de primeira execução e a criação explícita do administrador.


---

## 35. Validação final da etapa — HEAD 6affe61d

**Data:** 24/12/2026  
**Commit:** `6affe61db70ad5ae58d68d69301fdb80261ff14c`

- **97 testes automatizados aprovados** em 16,75 s.
- Compilação Python aprovada.
- AppTest aprovado, incluindo primeiro cadastro do administrador, login, troca obrigatória de senha, restrições por perfil e auditoria operacional.
- Smoke test headless: Streamlit iniciou e respondeu HTTP 200.
- Backup/restauração ponta a ponta: banco, documento, schema v16 e integridade restaurados.
- Auditoria de dependências aprovada com a exceção temporária do Pillow estritamente monitorada.
- CI push: https://github.com/laerteromao/AGROINTEL/actions/runs/51664823515
- CI pull request: https://github.com/laerteromao/AGROINTEL/actions/runs/51664828966
- Auditoria de dependências: https://github.com/laerteromao/AGROINTEL/actions/runs/51664823509
- PR #4 continua aberto e draft; nenhuma integração foi realizada.
- Dados reais e recomendações agronômicas continuam bloqueados.


---

## 36. Manutenção de dependências e privilégios mínimos no CI

**Data:** 24/12/2026

- GitHub Actions atualizados para `actions/checkout@v5` e `actions/setup-python@v6`, compatíveis com runtime Node 24.
- Workflow de testes recebeu permissão mínima `contents: read`.
- Workflow de auditoria de dependências mantém permissão mínima `contents: read`.
- Dependabot configurado para atualizações semanais de dependências Python e GitHub Actions.
- CI após a atualização dos actions e configuração Dependabot concluiu com sucesso no HEAD 044958fd; ver seção 37.


---

## 37. Fechamento do HEAD atual — Node 24, Dependabot e 97 testes

**Data:** 24/12/2026  
**HEAD:** `044958fda25dc83abf8f3a4e838d5aaf15ee39a3`

- **97 testes automatizados aprovados**.
- Compilação Python, AppTest, smoke test headless e backup/restauração com schema v16 aprovados.
- Actions atualizados para checkout v5/setup-python v6; nenhum passo falhou.
- Auditoria de dependências passou com a única exceção temporária monitorada do Pillow.
- Dependabot semanal habilitado para pip e GitHub Actions.
- CI push: https://github.com/laerteromao/AGROINTEL/actions/runs/51665095960
- CI pull request: https://github.com/laerteromao/AGROINTEL/actions/runs/51665101400
- Auditoria push: https://github.com/laerteromao/AGROINTEL/actions/runs/51665095973
- Auditoria pull request: https://github.com/laerteromao/AGROINTEL/actions/runs/51665101417
- PR #4 continua aberto e draft, sem merge.
- Branches `main` e `laboratorio-mvp` permanecem preservadas.


---

## 38. Validação do HEAD documental final

**Data:** 24/12/2026  
**HEAD:** `44387898f3033ebf6c3de1d2fc610c7046cb7e6c`

- Os documentos de continuidade e manutenção foram atualizados após o fechamento da seção 37.
- CI do HEAD documental concluiu com sucesso: **97 testes**, compilação, AppTest, smoke test Streamlit e backup/restauração v16.
- CI push: https://github.com/laerteromao/AGROINTEL/actions/runs/51665244296
- CI pull request: https://github.com/laerteromao/AGROINTEL/actions/runs/51665251210
- Auditoria de dependências push: https://github.com/laerteromao/AGROINTEL/actions/runs/51665244299
- Auditoria de dependências pull request: https://github.com/laerteromao/AGROINTEL/actions/runs/51665251214
- Nenhuma branch protegida foi alterada e nenhum PR foi mesclado.


---

## 39. Confirmação final do HEAD 35daa063

**Data:** 24/12/2026  
**HEAD:** `35daa0633191580351fd0a8dbcb35a7b0833a6d0`

- CI do HEAD documental final concluído com sucesso.
- **97 testes aprovados** em 11,596 s.
- Compilação, AppTest, smoke test HTTP 200 e backup/restauração com schema v16 aprovados.
- Auditoria de dependências e guarda do advisory temporário aprovadas.
- CI push: https://github.com/laerteromao/AGROINTEL/actions/runs/51665412758
- CI pull request: https://github.com/laerteromao/AGROINTEL/actions/runs/51665418612
- Auditoria de dependências push: https://github.com/laerteromao/AGROINTEL/actions/runs/51665412848
- Auditoria de dependências pull request: https://github.com/laerteromao/AGROINTEL/actions/runs/51665418591
- Nenhuma alteração foi aplicada a `main` ou `laboratorio-mvp`; PR #4 permanece draft e sem merge.
