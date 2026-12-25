# AGROINTEL Soil — Especificação Técnica Consolidada v2.0

**Status:** especificação de domínio e arquitetura, atualizada para refletir o estado real do hardening.  
**Data:** 25/12/2026  
**Base:** Arquitetura v1.1, especificação inicial v0.1, auditoria independente Claude e implementação validada na branch `hardening-auditoria-20261225`.

> Esta especificação não valida tabelas de fertilidade, fórmulas, doses ou recomendações. Ela define como tais conhecimentos deverão ser representados, verificados e executados com rastreabilidade. Não utilizar a versão atual do software com dados reais.

---

## 1. Decisão de prevalência e escopo

Este documento passa a ser a referência consolidada para decisões futuras de arquitetura e domínio. Não apaga nem substitui historicamente os documentos v1.1 e v0.1: ambos permanecem como fontes de requisitos e decisões anteriores. Divergências devem ser registradas e resolvidas explicitamente.

O MVP será construído em camadas incrementais. A primeira entrega agronômica será um **catálogo técnico controlado e um fluxo de revisão de resultados laboratoriais**, não um recomendador de adubação.

### Dentro do primeiro núcleo agronômico
- Identificação controlada de matrizes, parâmetros e unidades.
- Registro de métodos analíticos e de suas aplicações conhecidas.
- Preservação literal do laudo.
- Normalização explícita e reversível, somente quando houver regra de conversão válida.
- Compatibilidade entre matriz, parâmetro, método e unidade.
- Registro da origem, evidência, estado de validação e vigência dos itens do catálogo.
- Revisão humana antes de tornar um resultado elegível para processamento.

### Fora desta etapa
- Doses automáticas de corretivos ou fertilizantes.
- Diagnósticos automáticos de fertilidade.
- Equivalência automática entre métodos laboratoriais.
- Conversão de profundidades por média ou extrapolação.
- Interpretação regional sem referência validada.
- IA tomando decisões ou preenchendo lacunas como fatos.

## 2. Arquitetura e limites operacionais

Tecnologias aprovadas: Python, Streamlit e SQLite; aplicação local em monólito modular. A separação pretendida é interface, serviços, persistência e domínio; a implementação atual ainda concentra regras em `services.py` e a interface em `app_novo.py`, sem camada de repositórios completa.

O estado validado nesta branch inclui cadastro, amostras, laudos, vínculos, transcrição literal, revisão, armazenamento documental, backup/restauração, versionamento de laudos, catálogo técnico, compatibilidades, fontes técnicas, normalização e regras de conversão vinculadas a parâmetro. O schema está na versão 15. A branch ativa é `hardening-auditoria-20261225`; o último commit de código validado nesta atualização é `392bd142fab7400a401c4a2841ae084cb9a30302`, com CI run `51744102902` em sucesso.

O banco desta branch usa `data/agrointel_mvp.db` por padrão, salvo configuração de `AGROINTEL_DATA_DIR`. O banco legado `agrointel.db` pertence à branch `main` e não deve ser confundido com este arquivo.

O isolamento por organização possui verificações em alguns relacionamentos, mas não equivale a autenticação, autorização ou isolamento completo. A autoria é um rótulo declarado pelo operador, não identidade autenticada. A aplicação permanece inadequada para dados reais e exposição em rede.

## 3. Modelo conceitual de dados laboratoriais

As entidades abaixo são conceitos de domínio. A implementação deverá ser incremental, com FKs reais, restrições, migrações e testes. Não criar tabelas apenas para antecipar funcionalidades sem fluxo de uso.

### 3.1 Resultado original
Representa exatamente o que foi transcrito do laudo:
- texto original do parâmetro;
- texto original do valor;
- texto original da unidade;
- identificação literal da amostra no laudo;
- laudo e versão documental de origem;
- amostra interna associada após conferência;
- documento, página ou localização de origem, quando disponível;
- responsável e data da transcrição.

O original é imutável após a revisão/fechamento. Correção deve gerar evento ou nova transcrição versionada, nunca sobrescrita silenciosa.

### 3.2 Catálogo de parâmetros
Cada parâmetro terá identidade estável e código interno, nome preferencial, sinônimos controlados, descrição, dimensão física e estado (rascunho, em revisão, aprovado, suspenso ou obsoleto). Sinônimos servem para sugerir correspondências, não para converter automaticamente rótulos ambíguos.

### 3.3 Matrizes
A matriz identifica o material analisado (por exemplo, solo). A matriz deve ser independente do parâmetro e do método. O primeiro escopo restringe-se a solo; outras matrizes só entram com requisitos próprios.

### 3.4 Métodos analíticos
Cada método deve possuir identificação, descrição, referência documental, versão/edição, laboratório ou entidade de origem quando aplicável, matriz, parâmetros aplicáveis, limitações e estado de validação. Método desconhecido deve permanecer explicitamente desconhecido. Métodos não são equivalentes por semelhança de nome.

### 3.5 Unidades
Unidade é entidade própria com símbolo, nome, dimensão, escala e convenções. Conversões só podem ocorrer dentro da mesma dimensão e quando a base química e a forma de expressão forem compatíveis. Por exemplo, converter mg/dm³ em cmolc/dm³ não é uma simples conversão dimensional universal; depende da espécie química e da regra explicitamente documentada.

### 3.6 Compatibilidade analítica
Uma associação aprovada deverá especificar, no mínimo:
- matriz;
- parâmetro;
- método;
- unidade de origem aceita;
- unidade normalizada, se houver;
- condições e restrições;
- referência técnica;
- responsável pela revisão;
- estado, versão e vigência.

Uma combinação não cadastrada não deve ser considerada inválida automaticamente: fica **não classificada / requer revisão**. O sistema não deve inferir compatibilidade por aproximação textual.

## 4. Normalização e qualidade

O valor original permanece preservado. Uma normalização será um registro separado com:
- resultado de origem;
- valor numérico normalizado, se interpretável;
- unidade normalizada;
- regra de conversão e versão;
- entradas utilizadas;
- data e responsável;
- estado da revisão;
- justificativa e avisos.

Não usar `eval`, execução dinâmica de expressões ou fórmulas arbitrárias armazenadas em texto. Regras devem ser implementadas em funções tipadas e testadas ou em uma linguagem declarativa restrita, validada e versionada.

Estados sugeridos para resultado:
- transcrito;
- pendente de identificação;
- pendente de revisão;
- aceito para processamento;
- aceito com ressalva;
- restrito;
- rejeitado para uso.

O estado de qualidade laboratorial não é aprovação agronômica. Um resultado aceito para processamento ainda pode não ser suficiente para uma interpretação.

## 5. Profundidade, amostragem e safra

A profundidade coletada deve ser preservada exatamente, incluindo unidade e condição desconhecida. A faixa de profundidade exigida por uma referência será registrada separadamente.

Não converter automaticamente 0–10 cm em 0–20 cm, nem combinar camadas sem protocolo e dados que sustentem a operação. A compatibilidade entre profundidade amostrada e referência deverá ser explícita e revisada.

A amostra deve manter vínculo com safra/ciclo quando conhecido, sem assumir que a data da análise define a safra. Abrangência de vários talhões ou área independente não autoriza distribuir resultados automaticamente.

## 6. Referências técnicas e regras de interpretação

Referência e regra são entidades distintas.

### Referência
Deve registrar autoria/instituição, título, edição/versão, ano, identificador ou URL, páginas/seções relevantes, arquivo ou evidência de consulta, data de acesso, direitos de uso e estado de verificação.

### Regra
Deve registrar:
- objetivo agronômico e variável interpretada;
- cultura, região e sistema de produção;
- matriz, parâmetro, método e profundidade aplicáveis;
- unidade e transformação permitida;
- classes, limites e convenção de fronteiras;
- fonte exata de cada limite;
- versão da regra e vigência;
- entradas e saídas;
- pressupostos, limitações e condições de não aplicação;
- autor técnico, revisor e aprovação;
- testes com casos de fronteira.

Faixas não documentadas, lacunas entre classes, sobreposições ou conflitos entre fontes bloqueiam a ativação da regra. Não preencher lacunas por interpolação ou palpite. Uma regra em rascunho pode ser estudada, mas não alimentar recomendações operacionais.

### Aplicabilidade regional
A referência inicial de estudo é *Cerrado: correção do solo e adubação*, Sousa e Lobato, 2ª edição, 8ª impressão, 2017. É uma fonte de partida, não autorização automática de uso. A aplicação ao milho segunda safra no Vale do Araguaia requer verificação de cultura, sistema, textura, profundidade, método, produtividade, época, fonte atualizada e condições locais.

## 7. Motor determinístico e trilha de cálculo

Cada cálculo deverá ser reproduzível sem depender de IA. Registrar:
- identificador e versão da função/regra;
- entradas exatas e suas origens;
- unidades e transformações;
- parâmetros de configuração;
- resultado e unidade;
- avisos e condições de bloqueio;
- data, versão do software e responsável;
- hash ou identificação do conjunto de entradas, quando adequado.

O cálculo não altera os resultados originais. Alterar fórmula ou regra gera nova versão e novo cálculo; o cálculo histórico permanece reproduzível. A camada de IA, se adicionada, poderá explicar ou ajudar a localizar informação, mas não poderá alterar silenciosamente valores, aprovar regras ou emitir doses sem revisão profissional.

## 8. Avaliação, diagnóstico e recomendação

São registros separados:
1. **Avaliação:** interpretação técnica de dados específicos, sob referência e contexto definidos.
2. **Diagnóstico:** conclusão profissional sobre condição, limitação ou oportunidade, com evidências e incertezas.
3. **Alternativa:** cenário considerado, inclusive quando não escolhido.
4. **Recomendação:** decisão técnica aprovada por profissional, com itens, quantidades, unidades, área, época, condições, justificativa, referência e responsável.
5. **Operação:** registro do que foi efetivamente executado, incluindo execução parcial, fonte comercial, dose real, data, equipamento e observações.

Cada avaliação/recomendação deve apontar propriedade, talhão ou abrangência independente, amostra, safra, resultados, regras e referências utilizados. Não permitir que recomendação sem contexto técnico suficiente seja marcada como pronta.

A recomendação deve possuir estados próprios de elaboração, revisão, aprovação, substituição e cancelamento. A execução possui estados independentes: planejada, iniciada, parcial, concluída, não executada ou cancelada. Execução parcial nunca conclui automaticamente todos os itens.

## 9. Segurança, governança e responsabilidade

Antes de dados reais:
- autenticação e autorização;
- isolamento de organização em serviços e banco;
- proteção de segredos e arquivos;
- política de backup externo e teste de restauração;
- trilha de auditoria protegida;
- gestão de retenção e direitos LGPD;
- controle de acesso a documentos;
- prevenção de exposição por rede;
- procedimento de incidentes e recuperação.

Conta de usuário, vínculo profissional e habilitação são conceitos diferentes. A plataforma não verifica por si só atribuições profissionais, CREA/CFTA ou ART. Aprovação técnica deve identificar o responsável e não ser confundida com permissão de acesso.

## 10. Plano de implementação em fatias

**Fatia A — catálogo e revisão analítica**
- Definir dicionário de parâmetros, matrizes, métodos e unidades.
- Criar tabelas mínimas e constraints.
- Cadastrar somente itens com fonte e estado claros.
- Associar resultado transcrito ao catálogo por revisão explícita.
- Testar desconhecidos, ambiguidades, duplicidades e isolamento organizacional.

**Fatia B — normalização segura**
- Implementar conversões dimensionais comprovadas.
- Registrar regra, versão, entradas e resultado.
- Bloquear combinações incompatíveis ou insuficientes.
- Testar precisão, arredondamento e casos extremos.

**Fatia C — referências e interpretação**
- Curar fontes e regras para um escopo agronômico estreito.
- Validar limites e aplicabilidade regional.
- Implementar classes e regras versionadas sem lacunas.
- Testar fronteiras e não aplicabilidade.

**Fatia D — cálculos e cenários**
- Implementar funções determinísticas individualmente.
- Criar casos de teste a partir de exemplos calculados independentemente.
- Registrar entradas, saídas, versões e avisos.

**Fatia E — avaliação e decisão profissional**
- Registrar avaliações, diagnósticos, alternativas e aprovações.
- Vincular decisões às evidências e referências.
- Não permitir aprovação sem responsável identificado.

**Fatia F — recomendação, operação e histórico**
- Separar plano de execução.
- Registrar operações reais e execução parcial.
- Comparar planejado e realizado.
- Disponibilizar histórico longitudinal por propriedade/talhão/safra.

**Fatia G — segurança e validação operacional**
- Autenticação, autorização, proteção de dados, backup externo, recuperação e auditoria.
- Teste de restauração e revisão independente.
- Só então avaliar uso com dados reais.

## 11. Critérios de aceite do primeiro catálogo

O catálogo inicial só será aceito quando:
1. Cada parâmetro tiver identidade e dimensão definidas ou estado explicitamente pendente.
2. Cada método possuir fonte e aplicabilidade descritas ou permanecer desconhecido.
3. Cada unidade possuir dimensão e convenção documentadas.
4. A compatibilidade matriz–parâmetro–método–unidade for explícita e versionada.
5. Rótulos desconhecidos não forem associados automaticamente.
6. Original e normalizado forem consultáveis lado a lado.
7. Alterações gerarem histórico.
8. Dados de organizações distintas não puderem ser associados.
9. A suíte de testes cobrir restrições e casos negativos.
10. Nenhuma regra de interpretação ou dose não validada for ativada.

---

**Decisão final:** construir primeiro a integridade semântica dos dados laboratoriais. A inteligência agronômica será confiável somente se souber exatamente o que foi medido, por qual método, em qual matriz, com qual unidade e sob quais condições.


## 12. Associação revisada de resultados ao catálogo — implementação v8

A migração v8 introduz `lab_result_catalog_links`, separando o texto transcrito no laudo da identidade técnica atribuída posteriormente. A associação:

- só pode ser proposta para resultado com qualidade laboratorial aceita (ou aceita com ressalva) e laudo aceito;
- referencia uma compatibilidade analítica aprovada, guardando seu identificador e número de versão;
- inicia em `pending_review` e exige revisor identificado para aprovação ou rejeição;
- verifica vigência e versão da compatibilidade na proposta e novamente na revisão;
- é vinculada à organização do resultado, com proteção adicional no banco;
- mantém o texto, valor e unidade originais intactos.

Esta etapa **não converte unidades, não preenche valores normalizados, não interpreta fertilidade e não gera recomendação**. A normalização fica para uma etapa posterior, com regras dimensionais explícitas e testes próprios. Uma associação aprovada identifica o parâmetro/método/unidade por meio da compatibilidade versionada; não prova que a referência seja regionalmente aplicável.


## 13. Normalização controlada — implementação inicial v9

A migração v9 acrescenta `unit_conversion_rules` e `lab_result_normalizations`.

### Regras de conversão
- Representação declarativa decimal: fator multiplicativo e deslocamento aditivo; não há execução de expressão arbitrária.
- Cada regra é vinculada a um `parameter_id`; não é uma relação genérica entre duas unidades.
- Parâmetro e unidades precisam estar aprovados e possuir dimensão obrigatória da lista controlada.
- Unidade de origem e destino precisam ter a mesma dimensão do parâmetro vinculado. Conversões entre dimensões distintas, como concentração mássica e concentração de carga, são bloqueadas.
- Fonte técnica verificada, vigência e revisor com justificativa são necessários para aprovação.
- Regra guarda versão, parâmetro, fonte, justificativa, fator, deslocamento e período de validade.
- A criação e a aprovação da normalização revalidam parâmetro, unidades, fonte e vigência; regra de outro parâmetro não pode ser reutilizada.

### Registro de normalização
- Exige resultado de laudo aceito, qualidade laboratorial aceita e associação de catálogo aprovada.
- Guarda cópia literal do valor e unidade originais, valor decimal calculado, unidade de destino, vínculo de catálogo e eventual regra/versão utilizada.
- Formato numérico ambíguo é rejeitado para revisão manual; não se presume separador de milhar.
- Normalização começa pendente e exige revisão humana; aprovação revalida o estado da evidência laboratorial.
- Uma normalização pendente/aprovada por resultado; registros rejeitados permanecem no histórico.
- Valor original em `lab_results` não é alterado.

### Limites atuais
- Serviços de backend e schema estão implementados; a interface Streamlit ainda não oferece fluxo para cadastrar/aprovar regras de conversão nem propor/revisar normalizações.
- Não há validação científica de fatores de conversão cadastrados; fonte e dimensão são controles necessários, mas não suficientes.
- Não preencher automaticamente campos legados `normalized_value` e `normalized_unit`.
- Não ativar interpretação de fertilidade, cálculo de corretivos/adubação ou recomendações.


## 14. Auditoria de verificação de fontes técnicas — implementação v10

A migração v10 cria `technical_source_reviews`, histórico separado e append-only para decisões de verificação de fontes.

- Cada alteração de estado (`under_review`, `verified`, `rejected`) exige revisor declarado e justificativa não vazia.
- O estado corrente permanece em `technical_sources`; cada decisão fica registrada com identificador, estado, revisor, justificativa e data.
- Registros de revisão não podem ser atualizados nem excluídos por comandos SQL comuns, protegidos por triggers.
- O rótulo de revisor é declaração textual; não equivale a autenticação ou identidade verificada.
- A interface permite enviar matrizes, parâmetros, unidades e métodos para revisão, aprovar, suspender ou tornar obsoletos com responsável e motivo; compatibilidades podem ser aprovadas ou rejeitadas com justificativa.
- Fontes já verificadas podem ser reabertas para revisão ou rejeitadas/revogadas pela tela. Compatibilidades aprovadas que perdem fonte, item ou vigência são sinalizadas como bloqueadas para novos usos.
- A verificação documental de uma fonte não comprova, sozinha, validade agronômica regional ou adequação de uma regra de conversão.


## 15. Hardening de integridade, auditoria e datas — schema v13–v15

### Imutabilidade e autoria (v13)
- Eventos de auditoria não podem ser atualizados ou excluídos por SQL comum.
- Campos originais dos resultados laboratoriais não podem ser alterados e resultados não podem ser excluídos.
- Revisões, encerramentos e reaberturas registram responsável, motivo e estados antes/depois.
- Eventos anteriores à migração permanecem preservados; autoria e antes/depois não são inventados retroativamente.

### Decisão de compatibilidade (v14)
- A decisão humana é armazenada em `review_decision` (`approved` ou `rejected`), separada do estado operacional.
- Rejeição usa estado operacional suspenso, mantendo o motivo e impedindo uso como compatibilidade aprovada.

### Dimensões e conversões (v15)
- Parâmetros e unidades exigem dimensão controlada no serviço e no banco.
- Regras de conversão incluem parâmetro vinculado e são bloqueadas quando dimensão, fonte, aprovação ou vigência não correspondem.
- Datas de emissão, coleta e vigência aceitam somente datas ISO válidas (`AAAA-MM-DD`) e são comparadas pelo calendário local do sistema.

### Limites que permanecem
- Não há autenticação de usuários nem autoria criptograficamente confiável.
- O fluxo de cadastro/revisão de regra de conversão e o fluxo de normalização ainda não estão completos na interface.
- Nenhuma regra de fertilidade, dose, recomendação ou interpretação regional está habilitada.
- Não usar dados reais até concluir as etapas de segurança, validação profissional e nova auditoria independente.
