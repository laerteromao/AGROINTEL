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

## 20. Hardening independente — continuidade em 25/12/2026

**Branch isolada:** `hardening-auditoria-20261225`  
**Base:** `a07f7a5307ac30d0c0081db84c6f5380e767b805`  
**Regra:** não mesclar em `main`, não alterar histórico Git, não usar dados reais e não habilitar OCR, IA, cálculos ou recomendações.

### Auditoria de referência

O relatório integral do Claude foi recuperado do arquivo de conversa `Markdown colado.md` (25/12/2026). Ele registra 3 achados críticos, 8 altos, 6 médios e 2 baixos. A sequência operacional solicitada pelo proprietário é:
1. C-01, C-03, A-01, A-05, A-06, M-02.
2. C-02, A-08, M-01.
3. A-07, A-04, A-03, A-02, M-03.
4. M-04, B-01, B-02.

Decisões do proprietário para o ciclo do laudo: retificação reabre o laudo inteiro; resultados anteriores ficam substituídos; reabertura exige nome e motivo; nesta fase, a mesma pessoa pode propor e aprovar, com registro.

### Estado confirmado nesta branch

- C-01 — implementado em `aba601866a0e50bc27c58347e0c58221ca13bbab`; CI run `51733037432`: success.
- C-03 — serviço e interface atualizados em `b5dbb6a00d5e975dfa89abcb810dd8e526a5fc47` e `23f46572d25a57b8b6a6bd648068ab9972a5ca28`; teste de regressão em `eaa47ae04297192595bcff56c4a05d9969c46842`; CI runs `51733186997`, `51733205589` e `51733216748`: success. A lista agora diferencia talhões de propriedades distintas e usa o ID do talhão como valor.
- **Desvio de processo em C-03:** a implementação foi commitada antes do teste de regressão, portanto não há evidência de teste vermelho anterior à correção. O teste atual passa no CI. Não reescrever histórico; todos os itens seguintes devem seguir estritamente teste primeiro, correção depois, teste verde e commit rastreável.
- O commit `26d4a8fe40cc658c5648c4e3e62b540ebc907052` habilitou o workflow de CI nesta branch. Os runs intermediários `51732800885`, `51732846260` e `51732855075` falharam durante a construção dos testes de C-01; as versões finais dos testes e a correção foram aprovadas nos runs acima.
- O HEAD funcional confirmado até aqui é `eaa47ae04297192595bcff56c4a05d9969c46842`. A atualização deste registro cria um novo commit documental; confirmar o CI desse commit antes de iniciar o próximo item.

### Próximos itens e critérios

Próximo item: A-01 (fixar Streamlit em localhost). Depois A-05, A-06 e M-02, nessa ordem. Para cada falha: adicionar primeiro teste que reproduza o problema, confirmar que falha, corrigir, confirmar suíte inteira verde e então commitar. Não avançar se a suíte falhar.

Itens restantes: C-02, A-08, M-01, A-07, A-04, A-03, A-02, M-03, M-04, B-01 e B-02. Se um item não puder ser concluído com segurança, registrar a razão e prosseguir somente com itens independentes.

### Restrições e pendências não autorizadas

- Não remover `agrointel.db` nem limpar histórico da branch `main`; o relatório classifica isso como decisão pendente.
- Não alterar visibilidade pública do repositório.
- Não tratar a aprovação por rótulo digitado como autenticação real.
- Não usar dados reais.
- A-01 limita a escuta de rede a localhost; não implementa autenticação.
- O relatório completo deve permanecer preservado como artefato de auditoria na continuidade do projeto.


### Atualização de execução — A-01 bloqueado por CI (25/12/2026)

- Confirmado: o commit documental anterior `b53c62d8fd4c6e698545f196a1de16bc1b7ed643` recebeu GitHub Actions run `51737443245`, conclusão `success`.
- A-01: criado primeiro o teste `tests/test_streamlit_security.py`, commit `3a30ba4856b06f7639e1a9e952a9cfb9121913ef`. O teste exige `.streamlit/config.toml` com `server.address = "localhost"`.
- O teste ainda não foi executado: a API de commits registra o commit, mas não disparou workflow; o status do commit permanece pending e não há run correspondente. A integração GitHub disponível permite ler e commitar arquivos, mas não oferece execução/dispatch manual do workflow. Não declarar teste vermelho nem corrigir antes da evidência exigida.
- **Bloqueio:** aguardar CI acionável ou disponibilizar mecanismo de execução do workflow/testes. Não avançar A-01, A-05, A-06 ou M-02 até a suíte inteira ser executada e passar.
- Próxima ação exata: executar o workflow `AGROINTEL Soil tests` para o SHA `3a30ba4856b06f7639e1a9e952a9cfb9121913ef`; confirmar falha esperada do novo teste; então adicionar `.streamlit/config.toml` com `[server]\naddress = "localhost"`, confirmar suíte verde e commitar a correção.


### Atualização de execução — A-01 concluído e A-05 corrigido (25/12/2026)

- A-01 — concluído: o teste de segurança de rede foi executado no CI e confirmou a ausência inicial da configuração. A correção adicionou `.streamlit/config.toml` com `[server]\naddress = "localhost"`. Commit da correção: `1f9b770435daac398f8ea1cd8e20c6ec80f68c49`; GitHub Actions run `51738414713`: success, suíte completa.
- A-05 — teste de regressão: commit `4f3105908586583463d7da9fa3ee47a53b705bf1`; run `51738675992` executou 58 testes e falhou somente nos subcasos `1.234` e `12.345`, pois o parser não os rejeitava. Os casos censurados `<0,1` e `≤0,1` já eram rejeitados pela validação decimal.
- Causa identificada no código: a expressão regular do parser continha escape duplicado para o ponto decimal, impedindo a detecção do padrão de milhar ambíguo.
- Correção A-05 commitada separadamente em `48a39f0750cc2c78877c34f3df2e3dccf13dba0e` (`fix: rejeita separadores laboratoriais ambíguos`), ajustando o escape para reconhecer o ponto literal. O diff foi conferido. **CI deste commit ainda não apareceu na consulta; A-05 permanece pendente de suíte completa verde.**
- Não avançar para A-06/M-02 enquanto o CI de `48a39f0750cc2c78877c34f3df2e3dccf13dba0e` não confirmar a suíte completa. Não declarar teste verde com base apenas na inspeção do diff.
- Observação de processo: a API de commits não dispara imediatamente um run em toda operação; consultar novamente os runs do SHA antes de concluir que não houve execução. Não usar run de SHA anterior como substituto.


### Atualização de execução — A-05 e A-06 concluídos (25/12/2026)

- A-05 — concluído: o teste vermelho identificou que `1.234` e `12.345` eram aceitos; a expressão regular tinha escape duplicado. Correção no commit `48a39f0750cc2c78877c34f3df2e3dccf13dba0e`. CI run `51738982980`: success. Os formatos censurados `<0,1` e `≤0,1` já eram bloqueados pela validação numérica.
- A-06 — teste primeiro: commit `1002423ce410b9c74a89a26f41ded84c73e1347f`; CI run `51739073663`: falhou apenas nos dois novos testes (leitura de documento adulterado e geração de backup com documento adulterado/ausente), confirmando a falha.
- A-06 — correções: `ea78801b1e09a6e98f1cc4f48061e9c4aa84cf43` verifica SHA-256 e tamanho ao ler documentos atuais e versões; `7e32d1bb2a7d8743b67587494d6997a48a882e76` cruza arquivos físicos com registros e hashes do snapshot SQLite e também valida a correspondência banco/manifesto na restauração; `99619c54c934633914b0cab1d877f6a71c6ed287` corrige a expressão regular de nome interno usada no backup.
- CI do commit final A-06: run `51739231164`, suíte completa concluída com **success**. O teste comprova a rejeição de adulteração e ausência de documento no backup; a restauração também confere se os documentos do pacote correspondem aos registros e hashes do banco.
- A-01, A-05 e A-06 estão concluídos. Próximo item: M-02. Continuar com teste primeiro, CI vermelho esperado, correção, suíte verde e commit separado. Não avançar se a suíte não passar.


### Atualização de execução — M-02 concluído (25/12/2026)

- Testes de interface criados primeiro no commit `75fd2072acd80822db7426755129b913067bc695`. CI run `51739372427` falhou nos quatro casos previstos: profundidades iniciavam em zero, UF em MT, ano da fonte em 2026 e estado de conferência em `accepted`.
- Correção no commit `9b9c64eefdd6118a4aae61de20873c821f31094d`: profundidades inicial/final começam vazias e são enviadas independentemente ao serviço (que rejeita preenchimento parcial); UF começa vazia; ano da fonte começa vazio e permanece opcional; conferência exige seleção explícita antes de gravar.
- Os testes usam `streamlit.testing.v1.AppTest` para abrir as páginas e verificar os valores efetivos dos controles, além de preparar um laudo e resultado fictícios em banco temporário.
- CI run `51739484817` no commit de correção: **success**, suíte completa.
- M-02 concluído. Próximo item: C-02, respeitando teste vermelho, correção, suíte verde e commit.


### Atualização de execução — C-02 concluído: ciclo completo de retificação oficial (25/12/2026)

- Testes primeiro: commit `8d2c71b48b6ebda094be886cd6853a18f4e59bfb`; CI run `51739667020` falhou nos casos esperados: não existia estado de substituição, não havia histórico de vínculos por versão e o nome do responsável não era obrigatório.
- Migração de banco v11: commit `692eccdefaa391c8d6579dae28e5e6bd0c408353`. Acrescenta `lab_results.record_status` (`active/superseded`), associa `report_samples` à revisão vigente, cria histórico imutável de vínculos substituídos, valida a revisão atual em novos vínculos/resultados e protege registros substituídos.
- Serviço de retificação: commit `02837aead33fd1510cc1e4b1c0c190859ed0d9fd`. Retificação oficial exige nome do responsável e motivo; arquiva vínculos antigos, marca resultados e associações como substituídos, substitui normalizações, remove apenas os vínculos ativos após arquivamento e reabre o laudo inteiro como `pending_review`. Correção administrativa não dispara esse ciclo.
- Serviços e interface: commits `b64ce7ac5e70c72f272b3107ddf0798eac159279`, `593ab043ae306e329cacbc36767dbe62691e712a`, `29bc6c1598b4f6dc0c7385a318948a6cd562f40d`, `cb366f33580c7ef26ee63aa2c22c480fed712752` e `fcc64f342994400bc4d20dc03c7c3137f28b96e1`: novas transcrições e vínculos pertencem à revisão vigente; operações em resultados substituídos são bloqueadas; histórico de vínculos fica consultável; resultados antigos aparecem como substituídos.
- Proteções adicionais no banco contra associação/normalização de resultados substituídos: commits `4498583ec43915f11ed3da7b1f31189f1463b009` e `f7051fd4dc012a3d1dd91287c9135fd529e9ed0f`.
- Testes de migração, integridade e atualização do esquema v11: commits `2d989dc0daa35aa8c63e34862a29ffa46e227494`, `4a2f0337ef0c50bb7fc1a942518761b469c20124`, `3c266d9ddd1a3ecc2769e1c2b3ca36cefb79d65d`, `422316593d853877edd41ef99a2c6f1e64337b83`, `a7a8f6a327c9be5f4e0a42e5055c5d4c89fd3e52`, `fce178b0e27c503764b3be0008e06422f66d99c0` e `2fa0c4d0968db774a400c4684575230d748c4bc3`.
- CI final do commit `2fa0c4d0968db774a400c4684575230d748c4bc3`: run `51740248145`, suíte completa **success**. O teste valida reabertura, preservação do resultado antigo, substituição do vínculo, novo resultado associado à revisão nova, obrigatoriedade do responsável e imutabilidade do histórico.
- C-02 concluído. Próximo item: A-08.


### Atualização de execução — A-08 parcialmente concluído: recuperação operacional (25/12/2026)

- Testes primeiro: commit `30afe8990cfdc833888986f3ee84c51dc2f8048f`; CI run `51740408573` falhou porque ainda não existiam as operações explícitas de reabertura de laudo e de vínculo rejeitado.
- Serviços implementados no commit `677f851b952999baab4dbf690a1a3b5f96c87eda`: reabertura de laudo encerrado exige nome do responsável e motivo; vínculo rejeitado só pode voltar a pendente quando o laudo está em conferência; ambas as operações geram evento de auditoria com responsável e justificativa.
- Interface atualizada no commit `0e1649fbc4285afc10bb0198273641faec6b4484`: ação para reabrir laudo aceito/rejeitado, ação para corrigir vínculo rejeitado e possibilidade de revisar novamente resultados ativos após reabertura.
- CI run `51740533574` no commit de interface: suíte completa **success**.
- **A-08 permanece parcial**: reabertura de laudos e correção de vínculos rejeitados estão cobertas; edição e arquivamento dos cadastros de propriedades, talhões, amostras e laboratórios ainda não foram implementados. Não declarar A-08 totalmente concluído.
- Próximo item da sequência: M-01. A lacuna de edição/arquivamento deve permanecer registrada como pendência A-08, sem ser confundida com o fluxo de reabertura.


### Atualização de execução — M-01 concluído (25/12/2026)

- Testes primeiro: commit `9533a391080b715ecb4536449a0b0a2be72c3a53`; CI run `51740686997` falhou nos dois casos previstos: rótulo de amostra do laboratório repetido para duas amostras internas e laudo aceito sem resultado.
- Correção de serviço: commit `0420027649478adc63eae981943435baeaf9cb7b`. O serviço rejeita rótulos repetidos no mesmo laudo (comparação sem distinção de maiúsculas/minúsculas e ignorando espaços externos) e não aceita encerrar como aceito sem ao menos um resultado ativo conferido como `accepted` ou `accepted_with_warning`.
- Defesa no banco: migração v12 no commit `dee4085d84cc9cc39d66cdcdb1bf73cb7f7f6ea8`, com gatilhos de unicidade de rótulo em inserção e atualização.
- Testes de migração e integridade atualizados nos commits `dc2d175bcee6b97dfb88f4c5399f4c1846008c2e`, `7bc3089c0b61434d21fb33b33e42dde246461976`, `0946db8ca4772393bd7825e2d778bedbc89057a3` e `f86dbe85ccff6c0953ca8bc9521e71d221dab32f`.
- CI final no commit `f86dbe85ccff6c0953ca8bc9521e71d221dab32f`: run `51740849363`, suíte completa **success**.
- M-01 concluído. A-08 continua parcial conforme registro anterior.
- Próximo item da sequência: A-07.


### Atualização de execução — M-01 concluído (25/12/2026)

- Testes primeiro: commit `9533a391080b715ecb4536449a0b0a2be72c3a53`; CI run `51740686997` falhou nos dois casos previstos: rótulo de amostra do laboratório repetido para duas amostras internas e laudo aceito sem resultado.
- Correção de serviço: commit `0420027649478adc63eae981943435baeaf9cb7b`. O serviço rejeita rótulos repetidos no mesmo laudo (comparação sem distinção de maiúsculas/minúsculas e ignorando espaços externos) e não aceita encerrar como aceito sem ao menos um resultado ativo conferido como `accepted` ou `accepted_with_warning`.
- Defesa no banco: migração v12 no commit `dee4085d84cc9cc39d66cdcdb1bf73cb7f7f6ea8`, com gatilhos de unicidade de rótulo em inserção e atualização.
- Testes de migração e integridade atualizados nos commits `dc2d175bcee6b97dfb88f4c5399f4c1846008c2e`, `7bc3089c0b61434d21fb33b33e42dde246461976`, `0946db8ca4772393bd7825e2d778bedbc89057a3` e `f86dbe85ccff6c0953ca8bc9521e71d221dab32f`.
- CI final no commit `f86dbe85ccff6c0953ca8bc9521e71d221dab32f`: run `51740849363`, suíte completa **success**.
- M-01 concluído. A-08 continua parcial conforme registro anterior.
- Próximo item da sequência: A-07.


### Atualização de execução — A-07 concluído: imutabilidade e autoria auditável (25/12/2026)

- Teste primeiro: commit `49bdfe9cd549cb9c80ef4914ab3a1b53a9b27ff0`; CI run `51741020208` reproduziu as falhas: valor original podia ser alterado, resultado podia ser excluído e eventos de auditoria podiam ser atualizados/excluídos; também faltavam autoria e valores antes/depois.
- Migração de banco v13: adiciona `actor_label`, `before_json` e `after_json` a `audit_events`; cria gatilhos que impedem atualização/exclusão de eventos, alteração dos campos originais de resultados laboratoriais e exclusão de resultados.
- Serviços de conferência, encerramento e reabertura passaram a exigir identificação do responsável e registrar o estado anterior e posterior em JSON. A autoria também é registrada nas aprovações de vínculos de catálogo e normalizações. Não há bloqueio para a mesma pessoa propor e aprovar; os registros identificam quem realizou cada ação.
- A interface solicita o responsável nas conferências de vínculo, resultados e encerramento de laudos.
- O teste de ambiguidade numérica foi adaptado para criar o resultado com o texto original ambíguo, em vez de adulterar o campo original diretamente no banco.
- Correções adicionais restauraram as consultas de catálogo e listagem que haviam sido removidas durante a reorganização dos serviços.
- CI final no commit `524820aaae3ea4639adbb7eacb393371ee22d1c5`: run `51741882968`, suíte completa **success**.
- A-07 concluído. Próximo item da sequência: A-04.
- Observação: eventos antigos anteriores à migração v13 permanecem preservados, mas não podem receber autoria/antes/depois retroativamente; os novos eventos de revisão passam a registrar esses campos.


### Atualização de execução — A-04 concluído: revisão do catálogo pela interface (25/12/2026)

- Testes primeiro: commit `3b5e8606bc6d36c35900e99055828bac056ff3a6`; CI run `51742096477` reproduziu os dois bloqueios: a API não aceitava responsável/motivo na aprovação de itens e a rejeição de compatibilidade tentava gravar um estado proibido pelo CHECK do banco.
- Migração v14: adiciona `analytical_compatibilities.review_decision` para distinguir a decisão humana (`approved/rejected`) do estado operacional. Uma rejeição fica com `status='suspended'` e `review_decision='rejected'`, portanto não pode ser usada em associações ou normalizações.
- Serviço de catálogo: `set_catalog_item_status` exige revisor e justificativa e controla transições draft → under_review → approved/suspended → obsolete; métodos só podem ser aprovados com fonte verificada. A decisão fica em `audit_events` com responsável e antes/depois.
- Interface: matrizes, parâmetros, unidades e métodos agora têm controles de envio para revisão, aprovação, suspensão e obsolescência. A revisão de compatibilidade pela tela exige revisor e motivo e permite registrar aprovação ou rejeição; compatibilidades rejeitadas podem voltar à revisão.
- Testes de catálogo verificam aprovação auditável dos quatro tipos de item e rejeição válida de compatibilidade; os testes existentes continuam verificando aprovação e bloqueio por dimensão/fonte.
- CI final no commit `43428424ee77c5e3535c25a29bdbcadf6c2ca67c`: run `51742522077`, suíte completa **success**.
- A-04 concluído. Próximo item da sequência: A-03.


### Atualização de execução — A-03 concluído: revalidação de fontes e itens em cada etapa (25/12/2026)

- Testes primeiro: commit `3e621213fdc55fd7fe53ffa1e50325263b4a7e30`; CI run `51742730107` falhou nos cenários esperados: uma fonte revogada e um parâmetro suspenso ainda permitiam novas associações; a normalização não revalidava a fonte em todas as etapas.
- Criado validador central de compatibilidade: verifica estado aprovado da própria compatibilidade, matriz, parâmetro, método, unidades, fonte técnica verificada e vigência atual.
- A validação é executada ao propor e aprovar associação de resultado, ao criar normalização e ao aprovar normalização. Rejeição/suspensão posterior bloqueia novos usos e aprovações pendentes, mesmo quando a compatibilidade continua aprovada no histórico.
- A interface agora permite rever fontes já verificadas e rejeitá-las/revogá-las com responsável e motivo. Compatibilidades antigas que continuam marcadas como aprovadas, mas perderam fonte/item/vigência, são sinalizadas como bloqueadas para novos usos.
- Testes cobrem revogação de fonte, suspensão de parâmetro, associação pendente, criação de associação e criação/aprovação de normalização após revogação.
- CI final no commit `2bf3a8c7726a9f45ba7806398fdde50ef5013149`: run `51742992655`, suíte completa **success**.
- A-03 concluído. Próximo item da sequência: A-02.


### Atualização de execução — A-02 concluído: conversões vinculadas a parâmetro e dimensão (25/12/2026)

- Testes primeiro: commit `6092745e9fe49ad1123388bea75a127356bb6511`; CI run `51743155877` falhou porque regras de conversão não exigiam parâmetro, dimensões podiam faltar/ser arbitrárias e o serviço não vinculava regra ao parâmetro.
- Migração v15 adiciona `parameter_id` às regras de conversão e gatilhos no banco que exigem parâmetro e dimensões correspondentes. Parâmetros e unidades passam a exigir dimensões de uma lista controlada, também protegida por gatilhos.
- Serviço: criação e aprovação de regra exigem parâmetro aprovado, unidades aprovadas, fonte verificada, vigência válida e igualdade entre a dimensão do parâmetro e as dimensões das duas unidades. Regras antigas sem parâmetro permanecem preservadas, mas não podem ser usadas como conversões válidas.
- Normalização agora verifica se a regra pertence ao mesmo parâmetro da compatibilidade e revalida fonte, parâmetro, unidades e vigência tanto na criação quanto na aprovação.
- Interface de cadastro usa lista controlada de dimensões, em vez de texto livre.
- Testes cobrem conversão válida no mesmo parâmetro/dimensão, bloqueio entre dimensões diferentes, dimensão ausente/desconhecida e integridade no banco.
- CI final no commit `91132d291204bbc3bf15b33db4bedf1e2b32a20b`: run `51743690923`, suíte completa **success**.
- A-02 concluído. Próximo item da sequência: M-03.


### Atualização de execução — M-03 concluído: validação de datas e vigências (25/12/2026)

- Testes primeiro: commit `d7a72e825fcc5d4a899bcaad6baaa0010c106e53`; CI run `51743856160` falhou nos casos previstos: datas livres e datas calendáricas inválidas eram aceitas; não havia parser ISO nem comparação pelo calendário local.
- Criados `_parse_iso_date` e `_is_within_validity`: aceitam somente datas reais no formato `AAAA-MM-DD` (ou objetos date do seletor), validam a ordem inicial/final e comparam com `date.today()` do ambiente local, sem usar `date('now')` em UTC nem comparação lexical de texto.
- Aplicado a datas de coleta de amostra, emissão de laudo, vigência de compatibilidade e vigência de regra de conversão, inclusive na criação, revisão, associação e normalização.
- Interface substituiu texto livre por seletores de calendário para emissão e vigência, sem preencher datas automaticamente.
- Testes cobrem formato, datas impossíveis, objetos date, datas de emissão/coleta, vigências e comparação com uma data local explícita.
- CI final no commit `392bd142fab7400a401c4a2841ae084cb9a30302`: run `51744102902`, suíte completa **success**.
- M-03 concluído. Próximo item da sequência: M-04.
