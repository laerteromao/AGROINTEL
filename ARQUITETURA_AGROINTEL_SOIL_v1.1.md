# AGROINTEL
## AGROINTEL Soil — Arquitetura de Dados e Requisitos do Sistema

**Versão:** 1.1  
**Status:** Consolidação arquitetural para desenvolvimento e validação  
**Projeto:** AGROINTEL — Inteligência Agronômica Aplicada  
**Módulo:** AGROINTEL Soil  
**Região inicial:** Vale do Araguaia — Mato Grosso  
**Sistema agrícola prioritário:** milho (*Zea mays* L.) de segunda safra, em sequeiro e plantio direto, com soja como antecessora prioritária, a confirmar por talhão.

---

# Nota de versão e limites deste documento

Esta versão consolida as decisões arquiteturais aprovadas durante a auditoria conceitual do AGROINTEL Soil. Ela reorganiza os requisitos em uma estrutura orientada a módulos, dados, fluxos, responsabilidades, integridade e validação.

A versão 1.1 é uma **consolidação arquitetural**, não uma reprodução literal, linha a linha, de todas as 49 seções do documento anterior. Os requisitos e decisões recuperados foram incorporados; conteúdos cuja redação integral ou detalhe não esteja confirmado devem ser conferidos na auditoria posterior do repositório. Não se declara preservação textual de trechos que não foram integralmente recuperados.

Este documento não constitui validação agronômica de tabelas, fórmulas, doses ou recomendações. Regras agronômicas só poderão ser ativadas no sistema depois de documentadas, verificadas e aprovadas por profissional habilitado, dentro das condições de aplicação da referência.

## Convenções de status

- **Aprovado conceitualmente:** decisão confirmada para orientar a arquitetura.
- **Requisito de implementação:** comportamento que o software deverá cumprir.
- **Pendente de especificação:** exige detalhamento técnico antes da implementação correspondente.
- **Pendente de validação agronômica:** depende de referência, avaliação regional e aprovação profissional.
- **Futuro:** previsto para expansão, mas fora do primeiro escopo operacional.

---

# PARTE I — VISÃO GERAL E PRINCÍPIOS

## 1. Identificação do projeto

AGROINTEL significa Inteligência Agronômica Aplicada. O projeto tem como propósito organizar informações agronômicas e apoiar o trabalho de consultoria, assistência técnica e tomada de decisão profissional.

O AGROINTEL Soil é o primeiro módulo da plataforma. Seu foco é receber, organizar, conferir e contextualizar análises de solo, disponibilizar cálculos e referências rastreáveis e apoiar o profissional no planejamento de correção e adubação.

## 2. Objetivo geral

Desenvolver uma plataforma digital para cadastro e gestão de informações de propriedades e talhões, armazenamento de amostras e laudos, padronização de resultados, processamento de indicadores, consulta a referências técnicas e documentação de avaliações, diagnósticos, recomendações e operações agronômicas.

O sistema deverá:
1. preservar a origem e o conteúdo dos dados;
2. explicitar limitações e incertezas;
3. evitar equivalências metodológicas não demonstradas;
4. manter cálculos reproduzíveis;
5. registrar as decisões profissionais;
6. permitir acompanhamento histórico;
7. evoluir de forma modular.

## 3. Princípios fundamentais

1. O AGROINTEL apoia o agrônomo; não substitui sua autoridade técnica.
2. O sistema não deverá apresentar conclusão mais forte do que os dados permitem.
3. Resultados originais de laboratório devem ser preservados.
4. Ausência de informação não significa zero, ausência de manejo ou resultado negativo.
5. Parâmetro, método analítico, unidade, matriz e profundidade são informações distintas.
6. Conversão de unidade não significa equivalência entre métodos.
7. Cálculos devem ser determinísticos, reproduzíveis e auditáveis.
8. Referências científicas são bases para avaliação, não ordens automáticas de aplicação.
9. A prática de campo pode exigir adaptação; a adaptação deve ser documentada sem ser apresentada como validação científica.
10. Recomendações, diagnósticos, avaliações e operações são registros independentes.
11. Dados históricos não devem ser sobrescritos silenciosamente.
12. A arquitetura deverá permitir expansão sem antecipar complexidade desnecessária.

## 4. Escopo inicial

O primeiro módulo operacional será dedicado a análises de solo e apoio ao planejamento de correção e adubação no Vale do Araguaia, Mato Grosso.

Sistema prioritário:
- cultura: milho (*Zea mays* L.) de segunda safra;
- sistema: plantio direto;
- condição hídrica: sequeiro;
- antecessora prioritária: soja, sempre confirmada para o talhão;
- produtividade: cenários de 60–80, 80–100, 100–120 e 120–140 sacas/ha, além de cenário personalizado;
- unidade comercial de referência: saca de 60 kg.

A plataforma não deverá assumir uma produtividade única. A meta selecionada será um dado do planejamento, não uma previsão garantida.

Sistemas irrigados, outras culturas, regiões e matrizes poderão ser adicionados futuramente, com critérios próprios.

## 5. Limites profissionais e responsabilidade técnica

O sistema poderá organizar dados, calcular indicadores, apresentar referências, apontar inconsistências e preparar relatórios de apoio. A avaliação da representatividade da amostragem, escolha da referência, interpretação contextual, definição de alternativas, aprovação da recomendação e responsabilidade pela execução cabem ao profissional habilitado.

A prestação de serviços, emissão de documentos técnicos e responsabilidade técnica deverão observar habilitação, registro profissional no CREA e exigências de ART quando aplicáveis. O software não confere habilitação profissional nem transfere responsabilidade técnica.

---

# PARTE II — ORGANIZAÇÃO, CLIENTES E PROPRIEDADES

## 6. Arquitetura organizacional

A estrutura lógica será preparada para múltiplas organizações, embora inicialmente exista uma organização ativa durante desenvolvimento e testes.

Hierarquia lógica:
- Plataforma;
- Organização;
- Usuários e profissionais vinculados;
- Clientes;
- Propriedades;
- Talhões;
- Atendimentos e registros técnicos.

Cada organização deverá possuir identificador próprio. Usuários poderão participar de uma ou mais organizações, conforme autorização. Os dados deverão ser isolados por organização e acessados segundo perfil e escopo.

Não faz parte do primeiro estágio implementar nuvem, múltiplas contas simultâneas, pagamentos, infraestrutura distribuída ou sincronização. A separação organizacional será considerada no modelo lógico desde o início.

## 7. Cadastro de clientes

O cadastro deverá aceitar informações suficientes para identificar o cliente e estabelecer vínculo com a organização. Dados pessoais deverão ser limitados ao necessário para a prestação do serviço.

Campos possíveis, conforme necessidade:
- identificador interno;
- nome ou razão social;
- contatos;
- endereço ou município;
- observações administrativas;
- situação do vínculo;
- origem e data do cadastro.

Não exigir dados pessoais que não sejam necessários ao atendimento.

## 8. Cadastro de propriedades

A propriedade poderá conter:
- identificador único;
- nome;
- cliente relacionado;
- organização responsável;
- município e UF;
- área total informada;
- localização e limites geográficos, quando disponíveis;
- atividade produtiva;
- responsável ou contato;
- situação cadastral;
- documentos e observações.

A ausência de limites geográficos não deverá impedir o cadastro inicial.

## 9. Anamnese da propriedade e do sistema produtivo

A anamnese é um processo contínuo e versionado, não um formulário único e imutável. Deve ser vinculada à propriedade e, quando pertinente, aos talhões.

Poderá incluir:
- sistemas de produção;
- culturas e sucessões;
- histórico de uso e ocupação;
- sistema de preparo e plantio;
- manejo de fertilidade;
- calagem e gessagem;
- adubações e fontes utilizadas;
- plantas de cobertura;
- produtividade;
- irrigação ou condição de sequeiro;
- limitações operacionais;
- relevo, drenagem e características ambientais;
- histórico de amostragem;
- informações fornecidas pelo produtor e observações profissionais.

Cada informação deverá preservar, quando aplicável, origem, data de referência, responsável pelo registro, grau de confirmação e histórico de alteração.

### 9.1 Estados de informação

O sistema deverá distinguir:
- não solicitada;
- solicitada, mas não fornecida;
- desconhecida pelo cliente;
- tecnicamente dispensável naquele atendimento;
- indispensável para determinada operação ou conclusão.

Não converter ausência de informação em valor zero ou em afirmação de que determinada prática não ocorreu.

### 9.2 Classificação por necessidade

- **Essencial:** necessária para executar determinada operação ou sustentar uma conclusão específica.
- **Complementar:** melhora a contextualização e a qualidade da avaliação.
- **Avançada:** permite análises mais completas e acompanhamento longitudinal.

O sistema deverá solicitar informações conforme a finalidade do atendimento, evitando formulários extensos sem necessidade.

## 10. Atendimento pontual e acompanhamento contínuo

O AGROINTEL deverá oferecer dois caminhos operacionais:

**Atendimento pontual:** permite registrar uma solicitação específica sem exigir previamente o cadastro completo da propriedade ou do sistema produtivo. O atendimento poderá começar como registro independente. Vínculos com cliente, propriedade e talhão poderão ser acrescentados posteriormente, quando confirmados.

**Acompanhamento contínuo:** utiliza cadastro e anamnese mais completos, histórico de talhões, safras, análises, recomendações, operações e resultados.

A migração de um atendimento pontual para acompanhamento contínuo deverá preservar os registros originais e registrar os vínculos adicionados. O sistema não deverá inventar vínculos para preencher campos obrigatórios.

## 11. Atendimento orientado pela finalidade

O usuário deverá poder iniciar um atendimento pela finalidade, por exemplo:
- avaliação de fertilidade;
- calagem;
- gessagem;
- correção de fósforo;
- correção de potássio;
- adubação de manutenção;
- avaliação de um nutriente específico;
- revisão de recomendação anterior.

Cada finalidade terá requisitos técnicos próprios. A seleção da finalidade não significa que o sistema já dispõe dos dados necessários. O profissional determina quais informações são indispensáveis conforme metodologia e contexto.

---

# PARTE III — TALHÕES, AMOSTRAS E CARACTERIZAÇÃO

## 12. Cadastro de talhões

Cada talhão deverá possuir identificador próprio e vínculo com propriedade e organização.

Informações possíveis:
- código e nome;
- área;
- geometria ou localização;
- situação;
- uso atual;
- cultura atual e antecessora;
- sistema de cultivo;
- histórico de manejo;
- observações;
- datas de validade da identificação e dos limites.

## 13. Identidade e linhagem histórica dos talhões

**Decisão aprovada: preservar a linhagem histórica.**

Quando um talhão for dividido ou quando unidades forem unificadas, os novos talhões receberão novos identificadores. Os talhões anteriores permanecerão registrados, com relações de origem e datas de validade.

Regras:
1. mudança de nome pode preservar o identificador;
2. ajuste de limite deverá gerar versão espacial e justificativa;
3. divisão ou unificação deverá criar novas unidades e relações de origem;
4. correções cadastrais deverão ser justificadas;
5. registros antigos continuarão vinculados às unidades territoriais originais;
6. resultados de análises não serão transferidos automaticamente aos talhões descendentes;
7. representatividade de uma análise em nova unidade será avaliada pelo agrônomo.

Nenhuma informação histórica deverá perder sua origem territorial, temporal ou documental.

## 14. Cadastro de amostras

A amostra deverá ser uma entidade própria, independente do laudo e dos resultados.

Campos previstos:
- identificador;
- data e hora de coleta, quando disponível;
- responsável pela coleta;
- profundidade inicial e final;
- unidade de profundidade;
- finalidade da amostragem;
- localização ou geometria;
- abrangência territorial;
- talhão ou talhões relacionados;
- área independente, quando aplicável;
- número de subamostras, quando informado;
- estratégia de amostragem, quando conhecida;
- observações;
- documentos associados;
- estado de confirmação.

## 15. Abrangência territorial das amostras

**Decisão aprovada: permitir todos os formatos.**

Uma amostra poderá estar vinculada:
- a um talhão;
- a vários talhões;
- a uma área independente;
- a uma localização ou abrangência parcialmente conhecida.

Uma amostra vinculada a vários talhões não terá seus resultados distribuídos automaticamente entre eles. A localização registrada não comprova representatividade.

A relação entre amostra e unidade territorial deverá ser corrigível com histórico, preservando os vínculos anteriores, a justificativa e o responsável pela alteração.

## 16. Profundidade de amostragem

O sistema deverá preservar a profundidade original e identificar a profundidade adotada pela referência de interpretação.

Exemplo: amostra de 0–10 cm e referência estabelecida para 0–20 cm.

Regras:
1. não converter automaticamente uma camada em outra;
2. não afirmar equivalência entre profundidades;
3. não bloquear automaticamente a avaliação apenas pela diferença;
4. sinalizar a divergência e suas implicações;
5. permitir que o profissional decida se utilizará o resultado;
6. registrar a referência, a decisão e a justificativa profissional.

## 17. Caracterização granulométrica

O sistema poderá armazenar argila, silte e areia provenientes de:
- análise laboratorial atual;
- análise anterior;
- cadastro manual com origem identificada.

Deverá preservar profundidade, data, método, laboratório, origem, responsável e unidade.

A soma das frações deverá ser conferida considerando arredondamentos e o método informado. Dados incompletos ou inconsistentes deverão ser sinalizados.

### 17.1 Reutilização da granulometria

A reutilização de análise anterior não será automática. Deverá considerar:
- localização e correspondência espacial;
- distribuição da amostragem;
- profundidade;
- variabilidade do solo;
- movimentação ou mistura de solo;
- origem e qualidade da informação;
- alterações relevantes desde a determinação.

Não basta pertencer ao mesmo talhão para presumir representatividade. A decisão de reutilização será profissional e deverá ser registrada.

---

# PARTE IV — CATÁLOGO TÉCNICO, PARÂMETROS, MÉTODOS E UNIDADES

## 18. Catálogo amplo de parâmetros

O catálogo deverá ser extensível e organizado por grupos:

1. química e fertilidade;
2. caracterização física;
3. biologia do solo;
4. salinidade e sodicidade;
5. mineralogia e propriedades específicas;
6. ciclagem de nutrientes;
7. contaminantes e qualidade ambiental;
8. análises especializadas e pesquisa.

A arquitetura poderá contemplar matrizes distintas:
- solo;
- tecido vegetal;
- água de irrigação;
- fertilizantes;
- corretivos;
- substratos;
- outros materiais agronômicos.

O primeiro módulo operacional será focado em solo. Matrizes diferentes não deverão compartilhar critérios de interpretação por conveniência.

## 19. Entidade parâmetro

Cada parâmetro deverá possuir:
- identificador;
- nome padronizado;
- sigla;
- descrição;
- grupo;
- matriz compatível;
- tipo de dado;
- unidade de referência, quando aplicável;
- unidades aceitas;
- métodos compatíveis;
- regras de validação;
- estado de utilização;
- referências e versão.

O catálogo deverá permitir expansão controlada, sem exigir alteração estrutural de todo o sistema para cada novo parâmetro.

## 20. Entidade método analítico

Parâmetro e método serão entidades separadas. Um mesmo parâmetro poderá possuir diferentes métodos.

Exemplo: fósforo poderá ser determinado por Mehlich-1, resina ou outros métodos. Esses resultados não deverão ser tratados como equivalentes sem demonstração e regra validada.

Cada método deverá conter:
- identificador;
- nome e descrição;
- matriz;
- parâmetro;
- princípio ou procedimento, quando documentado;
- unidade ou unidades usuais;
- laboratório ou referência de origem;
- condições e limitações;
- estado de validação;
- versão documental.

## 21. Unidades e conversões

O sistema deverá preservar a unidade original e poderá manter unidade padronizada derivada quando existir regra validada.

Cada conversão deverá registrar:
- parâmetro;
- matriz;
- unidade de origem;
- unidade de destino;
- fórmula ou fator;
- condições e restrições;
- referência;
- estado de validação;
- versão;
- data e responsável/processo.

Somente regras aprovadas e compatíveis poderão ser executadas automaticamente. Conversão de unidade não poderá ser confundida com equivalência de métodos.

## 22. Resultados laboratoriais

Cada resultado deverá registrar:
- amostra;
- laudo;
- parâmetro;
- método;
- valor original;
- unidade original;
- profundidade, quando aplicável;
- laboratório;
- origem;
- data de registro;
- observações;
- estado de qualidade;
- vínculo com documento e trecho de origem, quando disponível.

A origem deverá distinguir:
1. determinado pelo laboratório;
2. calculado pelo laboratório;
3. calculado pelo AGROINTEL;
4. inserido manualmente.

Resultados calculados deverão manter fórmula, entradas e versão. Se houver resultado laboratorial e cálculo independente para o mesmo indicador, ambos serão preservados e a divergência será sinalizada, nunca resolvida por substituição silenciosa.

## 23. Matrizes distintas

A arquitetura deverá manter separação entre matrizes. Um parâmetro com nome semelhante em solo, tecido vegetal, água ou fertilizante não será automaticamente o mesmo objeto analítico.

Métodos, unidades, critérios e referências deverão ser associados à matriz correspondente.

---

# PARTE V — LAUDOS, IMPORTAÇÃO E CONTROLE DE QUALIDADE

## 24. Documentos originais

O sistema deverá armazenar ou referenciar os documentos originais, incluindo PDF e imagens, com:
- nome e tipo de arquivo;
- data de recebimento;
- origem;
- laboratório;
- identificação do laudo;
- hash ou mecanismo equivalente de integridade, quando implementado;
- vínculo com amostra e atendimento;
- estado do documento;
- versões e relações de substituição.

O documento original deverá permanecer preservado conforme política de retenção e proteção de dados.

## 25. Importação automática e assistida

**Decisão aprovada: oferecer as duas modalidades.**

Formatos previstos:
- PDF com texto selecionável;
- PDF digitalizado com OCR;
- planilhas;
- cadastro manual;
- formatos futuros.

Fluxo:
1. selecionar arquivo;
2. identificar formato e laboratório;
3. extrair conteúdo;
4. mapear parâmetros;
5. conferir unidades, métodos, profundidades e identificação de amostra;
6. avaliar confiança e consistência;
7. importar automaticamente apenas se os critérios forem atendidos;
8. encaminhar casos duvidosos para conferência humana;
9. confirmar o registro;
10. armazenar resultados e preservar o original.

Importação automática não significa aceitação irrestrita. A confiança da extração e a consistência técnica deverão ser avaliadas separadamente.

## 26. Modelos por laboratório

O sistema poderá manter modelos configuráveis para reconhecer:
- layout do laudo;
- siglas e nomes;
- unidades;
- métodos;
- identificação das amostras;
- profundidades;
- campos específicos.

Modelos deverão possuir versão, histórico, estado de validação e possibilidade de revisão. Um modelo atualizado não deverá alterar silenciosamente importações anteriores.

## 27. Controle de qualidade

O sistema deverá sinalizar:
- campos ausentes;
- unidade incompatível;
- método não identificado;
- método incompatível com a referência;
- profundidade divergente;
- valor fora de faixa plausível definida e validada;
- duplicidade provável;
- divergência entre resultado informado e calculado;
- soma granulométrica inconsistente;
- vínculo territorial incerto;
- baixa confiança de extração.

A sinalização não deverá apagar nem corrigir automaticamente o valor original.

Resultados poderão ser avaliados individualmente. Um problema em um parâmetro não deverá necessariamente impedir o armazenamento dos demais, desde que a limitação seja explícita.

## 28. Método desconhecido

Quando o método não estiver informado:
- armazenar o resultado original;
- marcar método como desconhecido;
- permitir consulta ao laboratório;
- permitir identificação manual somente com origem e responsável;
- limitar comparações e interpretações que dependam do método;
- não presumir método com base apenas na unidade ou no nome do parâmetro.

## 29. Duplicidades

O sistema deverá diferenciar:
- o mesmo arquivo importado mais de uma vez;
- documentos diferentes com valores iguais;
- resultados repetidos legitimamente;
- retificações oficiais.

Duplicidades prováveis deverão ser sinalizadas e conferidas antes de qualquer exclusão. Não excluir automaticamente resultados apenas porque os valores coincidem.

## 30. Retificação oficial de laudo

Quando o laboratório emitir laudo retificado:
1. registrar o novo documento;
2. vincular a versão anterior à corrigida;
3. registrar motivo e data da retificação;
4. marcar o laudo anterior como “substituído — não utilizar” em novas avaliações;
5. manter o documento anterior arquivado;
6. impedir que resultados substituídos alimentem novos cálculos;
7. sinalizar diagnósticos e recomendações anteriores que possam exigir revisão.

Correção manual pelo usuário não equivale a retificação oficial. Deve registrar valor original, valor corrigido, responsável, data, justificativa e confirmação profissional conforme o contexto.

---

# PARTE VI — PROCESSAMENTO, CÁLCULOS E REFERÊNCIAS

## 31. Motor determinístico

Os cálculos deverão ser executados por regras explícitas e reproduzíveis. Cada cálculo deverá registrar:
- identificador;
- finalidade;
- fórmula;
- versão;
- entradas e identificadores dos resultados de origem;
- unidades;
- condições de aplicação;
- resultados;
- data;
- processo ou responsável;
- estado de validação.

A atualização de fórmula deverá gerar nova versão. Cálculos antigos permanecerão preservados. Diagnósticos e recomendações afetados deverão ser sinalizados para revisão.

## 32. Indicadores derivados

Exemplos de indicadores que poderão ser implementados após validação:
- soma de bases;
- capacidade de troca de cátions;
- saturação por bases;
- saturação por alumínio;
- relações entre bases;
- outros indicadores agronômicos compatíveis com os métodos e unidades de origem.

A lista não autoriza a implementação automática. Fórmulas, unidades, convenções e condições deverão ser documentadas e aprovadas antes de uso.

## 33. Referências técnicas

Cada referência deverá conter:
- identificador;
- título;
- autores ou instituição;
- edição e ano;
- publicação ou origem;
- páginas/tabelas/seções utilizadas;
- região e condições de aplicação;
- cultura e sistema;
- método analítico;
- profundidade;
- variáveis de entrada;
- limitações;
- versão ou data de consulta;
- responsável pela avaliação;
- estado de aprovação.

Estados possíveis:
- em levantamento;
- em elaboração;
- aguardando revisão;
- validada para uso definido;
- rejeitada;
- descontinuada.

Uma referência validada para determinada condição não será automaticamente válida para outra.

## 34. Ciência, avaliação profissional e decisão aplicada

A plataforma deverá separar três elementos:

1. **Referência técnica:** literatura, tabelas, métodos, fórmulas e condições experimentais.
2. **Avaliação profissional:** interpretação do agrônomo considerando solo, clima, histórico, amostragem, sistema produtivo, experiência e viabilidade.
3. **Decisão aplicada:** manejo que será efetivamente executado.

A prática de campo pode diferir da literatura por razões operacionais, econômicas, climáticas ou particulares da propriedade. O sistema deverá permitir registrar a adaptação, sem afirmar que ela foi validada cientificamente.

## 35. Registro de adaptação técnica

Quando houver adaptação, registrar:
- referência original;
- condições de aplicação da referência;
- avaliação profissional;
- adaptação adotada;
- justificativa técnica ou operacional;
- responsável;
- data;
- resultado observado posteriormente, quando disponível.

A adaptação profissional não se torna automaticamente evidência científica validada.

## 36. Camada de inteligência artificial

A inteligência artificial poderá ser incorporada como camada auxiliar para:
- explicar resultados;
- organizar informações;
- auxiliar extração de laudos;
- resumir referências;
- apontar possíveis inconsistências;
- apoiar a redação de relatórios.

A IA não deverá substituir o motor determinístico nem aprovar diagnósticos e recomendações. Conteúdo gerado por IA deverá ser identificado e submetido à revisão profissional quando tiver consequência técnica.

---

# PARTE VII — INTERPRETAÇÃO, DIAGNÓSTICO E RECOMENDAÇÃO

## 37. Separação das entidades técnicas

Devem existir registros independentes para:
- resultado laboratorial;
- cálculo;
- referência;
- avaliação profissional;
- diagnóstico;
- recomendação;
- operação executada;
- observação de acompanhamento.

Um resultado não é diagnóstico. Um diagnóstico não é recomendação. Uma recomendação não comprova execução.

## 38. Avaliação profissional

A avaliação deverá registrar:
- profissional responsável;
- atendimento;
- dados considerados;
- dados excluídos e motivo;
- referências consultadas;
- limitações identificadas;
- contexto da propriedade e talhão;
- observações;
- data;
- estado da avaliação.

O sistema poderá preparar informações e cálculos, mas a seleção e interpretação final cabem ao profissional.

## 39. Diagnóstico

O diagnóstico deverá manter:
- objeto avaliado;
- resultados e cálculos utilizados;
- referência;
- contexto;
- conclusão profissional;
- limitações;
- responsável;
- data;
- versão e estado.

Se os dados forem insuficientes, o diagnóstico deverá expressar essa limitação, solicitar complemento ou permanecer inconclusivo. Não deverá produzir falsa precisão.

## 40. Recomendação

A recomendação deverá possuir:
- identificador;
- atendimento;
- propriedade e talhão, quando confirmados;
- diagnóstico relacionado;
- profissional responsável;
- cultura e sistema;
- objetivo;
- insumos ou práticas propostas;
- quantidades e unidades, quando tecnicamente validadas;
- área abrangida;
- método e época de aplicação, quando definidos;
- referências;
- justificativas;
- ressalvas;
- data;
- estado de aprovação.

Não emitir doses com base em tabelas ainda não validadas para a condição de aplicação.

## 41. Execução das recomendações

A execução deverá ser registrada separadamente. Uma recomendação poderá:
- não ser executada;
- ser executada parcialmente;
- ser executada integralmente;
- ser substituída;
- ser cancelada.

Cada operação deverá registrar área, quantidade efetiva, data, insumo, responsável, equipamento ou método quando disponível, documento comprobatório e observações.

A execução parcial de uma recomendação não poderá ser apresentada como execução integral.

## 42. Acompanhamento e revisão

Novas análises e observações poderão motivar revisão de diagnóstico ou recomendação. O sistema deverá preservar a versão anterior e registrar a relação entre os registros.

Não atribuir automaticamente mudanças nos resultados a uma única operação. Comparações deverão considerar profundidade, método, amostragem, tempo, manejo e outras condições relevantes.

---

# PARTE VIII — HISTÓRICO AGRONÔMICO, SAFRAS E OPERAÇÕES

## 43. Histórico básico e evolução longitudinal

O histórico básico de manejo será previsto nas fases iniciais. Recursos avançados de análise longitudinal poderão ser desenvolvidos posteriormente.

Registros poderão incluir:
- cultura e cultivar;
- semeadura e colheita;
- produtividade;
- calagem;
- gessagem;
- adubação;
- irrigação;
- plantas de cobertura;
- operações agrícolas;
- ocorrências fitossanitárias;
- observações de campo.

## 44. Safras e períodos

Os registros deverão ser relacionados a períodos ou safras quando isso for confirmado. O sistema não deverá associar automaticamente uma análise à safra temporalmente mais próxima sem considerar a data e o contexto.

Operações ocorridas entre a coleta e a safra seguinte deverão ser registradas para contextualizar a interpretação.

## 45. Linha do tempo

A linha do tempo poderá reunir:
- amostragens;
- laudos;
- cálculos;
- avaliações;
- diagnósticos;
- recomendações;
- operações;
- observações;
- produtividade;
- atendimentos;
- alterações cadastrais relevantes.

Cada item deverá apresentar origem, data, responsável e grau de confirmação.

---

# PARTE IX — DADOS AMBIENTAIS E GEOESPACIAIS

## 46. Dados meteorológicos

A arquitetura poderá armazenar:
- precipitação;
- temperaturas máxima, mínima e média;
- umidade relativa;
- radiação solar;
- velocidade e direção do vento;
- evapotranspiração.

Os registros poderão ser horários, diários ou mensais, conforme a fonte.

Cada dado deverá preservar variável, valor, unidade, período, fonte, estação ou localização, método de obtenção e qualidade.

## 47. Representatividade meteorológica

A associação de dados meteorológicos a uma propriedade ou talhão deverá considerar:
- distância da estação;
- localização;
- altitude e relevo;
- período coberto;
- resolução temporal;
- método de interpolação ou estimativa;
- qualidade e lacunas da série.

A estação mais próxima não será automaticamente considerada representativa.

## 48. Indicadores meteorológicos derivados

Poderão ser calculados:
- precipitação acumulada;
- dias sem chuva;
- graus-dia;
- balanço hídrico;
- déficit e excedente hídrico.

Cada indicador deverá registrar método, versão, período e dados de origem. Os resultados não deverão ser apresentados sem suas limitações.

## 49. Dados geoespaciais

A arquitetura deverá permitir armazenar:
- coordenadas;
- limites de propriedades e talhões;
- localização de amostras;
- altitude e relevo;
- estações meteorológicas;
- imagens e produtos de sensoriamento remoto.

A resolução e a origem espacial deverão ser preservadas. Não inferir precisão maior que a fonte permite.

---

# PARTE X — MODELO DE DADOS E ARQUITETURA DE SOFTWARE

## 50. Entidades principais

O modelo deverá considerar, no mínimo:

- Organização;
- Usuário;
- Profissional;
- Cliente;
- Propriedade;
- Talhão;
- Relação de linhagem territorial;
- Safra;
- Atendimento;
- Anamnese e suas versões;
- Amostra;
- Relação amostra–unidade territorial;
- Laboratório;
- Documento/laudo;
- Versão de laudo;
- Resultado;
- Matriz;
- Parâmetro;
- Método analítico;
- Unidade;
- Regra de conversão;
- Cálculo;
- Fórmula e versão;
- Referência técnica;
- Avaliação profissional;
- Diagnóstico;
- Recomendação;
- Operação;
- Insumo;
- Registro meteorológico;
- Estação;
- Dado geoespacial;
- Evento de histórico;
- Registro de auditoria.

## 51. Relações fundamentais

- Uma organização possui usuários, clientes e atendimentos.
- Um cliente poderá estar relacionado a várias propriedades.
- Uma propriedade possui talhões e histórico.
- Um talhão possui várias amostras ao longo do tempo.
- Uma amostra poderá se relacionar com um ou vários talhões ou área independente.
- Um laudo contém vários resultados.
- Um resultado pertence a um parâmetro, método e matriz, quando conhecidos.
- Um resultado poderá alimentar vários cálculos.
- Um cálculo poderá alimentar uma avaliação.
- Uma avaliação poderá fundamentar diagnóstico.
- Um diagnóstico poderá fundamentar uma ou mais recomendações.
- Uma recomendação poderá originar várias operações.
- Um atendimento poderá existir inicialmente sem propriedade ou talhão completos.

## 52. Identificadores e integridade referencial

Cada entidade deverá possuir identificador estável e único. O padrão final de geração de IDs é pendente de especificação técnica.

O sistema deverá manter integridade referencial, impedir vínculos inválidos e preservar referências históricas. A exclusão de uma entidade não poderá apagar silenciosamente registros técnicos dependentes.

## 53. Arquitetura modular

Módulos funcionais:
1. cadastro e gestão;
2. catálogo técnico;
3. análises laboratoriais;
4. processamento e cálculos;
5. referências e ferramentas de interpretação;
6. avaliação e decisão profissional;
7. recomendações e operações;
8. histórico e inteligência longitudinal;
9. importação e documentos;
10. dados ambientais e geoespaciais;
11. usuários, permissões e auditoria.

A ordem de dependência funcional não representa ordem rígida de desenvolvimento. Cadastro manual e atendimento pontual poderão funcionar antes da importação automatizada.

## 54. Separação entre dados originais e derivados

Dados originais, dados normalizados, cálculos, interpretações e decisões deverão ser armazenados de forma distinguível.

Atualização de catálogo, fórmula ou referência não deverá reescrever registros antigos. Novas versões deverão produzir novos cálculos ou avaliações e sinalizar dependências afetadas.

## 55. Banco de dados e desenvolvimento local

SQLite é adequado para o estágio inicial de desenvolvimento local e testes, desde que sejam respeitados seus limites e que o desenho de dados permita evolução.

A decisão sobre infraestrutura multiusuário, nuvem ou migração deverá ocorrer após testes funcionais, agronômicos, de robustez e segurança. Não estabelecer cronograma prematuro de migração.

## 56. Mapa funcional de dependências

Fluxo principal:
1. organização, cliente e propriedade;
2. talhões, anamnese e histórico;
3. amostras e documentos;
4. resultados e catálogo técnico;
5. controle de qualidade;
6. cálculos e referências;
7. avaliação profissional;
8. diagnóstico;
9. recomendação;
10. operação executada;
11. acompanhamento e nova avaliação.

Esse fluxo é lógico, não uma exigência para que todo atendimento percorra todas as etapas. Atendimentos pontuais poderão começar em etapas posteriores, desde que os requisitos técnicos específicos sejam satisfeitos.

---

# PARTE XI — USUÁRIOS, PERMISSÕES, SEGURANÇA E GOVERNANÇA

## 57. Perfis de usuários

Perfis previstos:

1. **Administrador:** configura usuários, permissões, organização, backups e auditoria. Não recebe autoridade agronômica automaticamente.
2. **Responsável técnico:** supervisiona e assume atribuições profissionais compatíveis com sua habilitação e vínculo.
3. **Consultor:** realiza atendimentos, avaliações, diagnósticos e recomendações dentro de sua habilitação e autorização.
4. **Auxiliar de campo:** registra amostras, localização, profundidade e operações autorizadas.
5. **Operador de importação:** importa e confere dados, sem aprovar decisões agronômicas.
6. **Produtor:** consulta informações autorizadas, informa manejo e declara operações.
7. **Usuário de consulta:** possui acesso somente de leitura dentro do escopo autorizado.

## 58. Matriz de permissões

A matriz detalhada é pendente de especificação. Deverá considerar:
- perfil;
- organização;
- propriedade;
- atendimento;
- tipo de registro;
- ação permitida;
- necessidade de aprovação;
- habilitação profissional;
- vínculo e período de autorização.

Acesso ao sistema não equivale a autoridade para aprovar decisão agronômica.

## 59. Autoria e responsabilidade

A autoria dos registros anteriores deverá permanecer identificada. A responsabilidade pelo acompanhamento poderá mudar mediante transferência formal.

O administrador só poderá exercer função técnica se também possuir habilitação e autorização profissional compatíveis.

## 60. Transferência formal de atendimentos

**Decisão aprovada: transferência formal e rastreável.**

A transferência deverá:
1. registrar profissional de origem e profissional destinatário;
2. registrar data, motivo e escopo;
3. preservar a autoria de todos os registros anteriores;
4. exigir confirmação do profissional destinatário;
5. permitir revisão das informações relevantes;
6. registrar a continuidade do acompanhamento;
7. diferenciar transferência administrativa, revisão técnica e substituição formal do responsável técnico.

A transferência não altera retroativamente autoria nem responsabilidade por atos anteriores.

## 61. Segurança da informação

Requisitos:
- contas individuais;
- senhas armazenadas com hash apropriado;
- controle de sessão;
- isolamento de dados por organização;
- autorização por perfil e escopo;
- documentos protegidos;
- registro de ações relevantes;
- controle de ações administrativas;
- backups protegidos;
- procedimento de recuperação.

Autenticação multifator para perfis sensíveis poderá ser incorporada em etapa futura.

## 62. Privacidade e LGPD

O sistema deverá observar os princípios e obrigações aplicáveis da Lei Geral de Proteção de Dados, incluindo finalidade, necessidade, transparência, segurança, controle de acesso, retenção e atendimento aos direitos dos titulares.

A política de retenção deverá distinguir dados pessoais, documentos técnicos e registros sujeitos a obrigações legais ou profissionais. Histórico completo não significa armazenamento indiscriminado de dados pessoais nem impedimento de exclusão quando legalmente exigida.

## 63. Saída de profissional, cliente ou organização

**Saída de profissional:**
- desativar ou revogar acesso;
- preservar autoria;
- impedir uso da identidade do profissional por terceiros;
- permitir continuidade por outro profissional;
- registrar transferência formal quando houver.

**Saída de cliente:**
- encerrar vínculo comercial e acessos correspondentes;
- tratar exportação de dados e documentos conforme direitos e obrigações;
- preservar registros técnicos sujeitos a retenção;
- não apagar automaticamente histórico técnico.

**Encerramento de organização:**
- bloquear novos acessos;
- permitir exportação autorizada;
- preservar registros sujeitos a retenção;
- registrar encerramento;
- tratar dados pessoais conforme a legislação e os contratos aplicáveis.

---

# PARTE XII — CICLO DE VIDA, AUDITORIA, BACKUPS E TESTES

## 64. Estados dos registros

Como padrão conceitual, os registros poderão estar:
- ativos;
- arquivados/inativos;
- excluídos sob procedimento controlado.

Os estados específicos e transições de cada entidade deverão ser definidos na especificação técnica. Exclusão lógica não deverá ser confundida com eliminação definitiva.

## 65. Política de alterações

**Decisão aprovada: histórico proporcional ao tipo de informação.**

Rastreabilidade completa para:
- amostras;
- laudos e resultados;
- cálculos e fórmulas;
- referências;
- avaliações;
- diagnósticos;
- recomendações;
- justificativas;
- operações.

Conforme aplicável, registrar valor anterior, valor novo, responsável, data, motivo e registros afetados.

Para dados cadastrais comuns, como telefone, e-mail, descrição ou nomenclatura, poderá ser utilizado histórico simplificado, sem versionamento técnico complexo.

## 66. Auditoria de eventos

O sistema deverá registrar ações relevantes, incluindo:
- criação;
- alteração;
- aprovação;
- rejeição;
- arquivamento;
- retificação;
- transferência;
- exportação;
- exclusão controlada;
- mudança de permissão;
- restauração de backup.

O registro deverá identificar usuário ou processo, data, objeto, ação e resultado. Não armazenar segredos ou credenciais em logs.

## 67. Backups e restauração

Backups deverão existir desde o desenvolvimento local.

Requisitos:
- cópia automática em frequência definida;
- cópia externa protegida;
- controle de versões;
- proteção contra acesso indevido;
- documentação do procedimento;
- testes periódicos de restauração;
- verificação de integridade após restauração.

Não declarar backup confiável até que a restauração e a integridade tenham sido testadas.

## 68. Testes funcionais

Testar:
- cadastro;
- atendimento pontual;
- acompanhamento contínuo;
- criação e divisão de talhões;
- vínculos de amostras;
- importação;
- correção manual;
- retificação de laudo;
- cálculos;
- diagnósticos;
- recomendações;
- execução parcial;
- transferência de atendimento;
- exportação;
- permissões;
- backups e restauração.

## 69. Testes de integridade e cenários críticos

Cenários mínimos:
1. propriedade sem histórico;
2. talhão com duas ou mais análises;
3. método desconhecido;
4. profundidade diferente da referência;
5. laudo parcialmente inconsistente;
6. manejo realizado após a coleta;
7. recomendação não executada;
8. execução parcial;
9. nova análise após manejo;
10. divergência entre histórico declarado e documento;
11. laudo retificado;
12. fórmula atualizada;
13. talhão dividido;
14. amostra multi-talhão;
15. transferência de profissional;
16. saída de cliente ou organização.

Em todos os casos, preservar origem e evitar conclusões automáticas não sustentadas.

## 70. Testes agronômicos

O motor agronômico deverá ser testado com casos de referência conhecidos, cálculos independentes e revisão por profissional habilitado.

Cada teste deverá registrar:
- dados de entrada;
- método;
- profundidade;
- condições;
- fórmula ou referência;
- resultado esperado;
- resultado obtido;
- tolerância;
- responsável pela validação;
- versão testada.

Testes de software não substituem validação agronômica, e validação agronômica não substitui testes de segurança e integridade.

---

# PARTE XIII — REFERÊNCIA TÉCNICA INICIAL E PENDÊNCIAS AGRONÔMICAS

## 71. Referência bibliográfica inicial

Uma das referências iniciais consideradas para o desenvolvimento agronômico é:

SOUSA, Djalma Martinhão Gomes de; LOBATO, Edson (ed.). *Cerrado: correção do solo e adubação*. 2. ed. Brasília, DF: Embrapa Informação Tecnológica, 2004. Arquivo consultado: 8ª impressão, 2017.

A obra deverá ser tratada como referência técnica inicial, não como fonte única ou automaticamente atualizada para todas as condições do Vale do Araguaia.

## 72. Interpretação de fósforo

O fósforo foi definido como um dos primeiros temas técnicos a estruturar. O primeiro método considerado é Mehlich-1, com critérios de interpretação relacionados ao teor de argila ou, quando metodologicamente apropriado, ao P-rem.

Regras:
- não utilizar tabelas de um método para outro;
- não combinar P-rem e teor de argila como se fossem variáveis intercambiáveis na mesma matriz;
- preservar profundidade e condição hídrica da referência;
- separar classificação de P, diagnóstico e recomendação;
- não tratar tabelas extraídas da literatura como regras regionais validadas;
- validar a aplicabilidade ao milho safrinha em sequeiro e plantio direto no Vale do Araguaia.

## 73. Limites e classes

Os limites de classes deverão preservar a matriz bibliográfica original. Não inventar faixas operacionais para preencher lacunas ou resolver arredondamentos.

Antes de implementar:
- conferir visualmente as tabelas originais;
- definir precisão e comportamento nos limites;
- testar valores imediatamente abaixo, no limite e acima;
- registrar unidade;
- validar teor de argila ou P-rem;
- documentar condições de sequeiro/irrigado;
- obter aprovação técnica.

As tabelas para sistemas irrigados não integram o escopo operacional inicial.

## 74. Regras agronômicas ainda não validadas

Permanecem pendentes:
- critérios completos de interpretação de P;
- critérios de calagem e gessagem;
- interpretação de K, Ca, Mg, Al, acidez potencial e matéria orgânica;
- recomendações de N, P, K e S para milho safrinha;
- micronutrientes;
- compatibilidade de profundidades;
- critérios de amostragem;
- fatores regionais de produtividade e resposta;
- atualização de referências e recomendações.

Nenhuma dose ou regra de manejo deverá ser ativada apenas porque aparece em material de referência ou em rascunho do projeto.

## 75. Cenários de produtividade

A plataforma deverá aceitar faixas:
- 60–80 sacas/ha;
- 80–100 sacas/ha;
- 100–120 sacas/ha;
- 120–140 sacas/ha;
- cenário personalizado.

Conversões deverão considerar saca de 60 kg. A seleção de cenário não garante produtividade nem substitui avaliação do potencial produtivo, risco hídrico, fertilidade, cultivar, época e manejo.

---

# PARTE XIV — ROADMAP E CRITÉRIOS DE EVOLUÇÃO

## 76. Desenvolvimento incremental

A implementação deverá ocorrer por etapas verificáveis, sem antecipar funcionalidades complexas antes de validar a base.

Uma sequência possível:
1. estrutura do projeto, banco local e controle de versões;
2. organizações, usuários e permissões básicas;
3. clientes, propriedades, talhões e atendimentos;
4. amostras, documentos e cadastro manual de laudos;
5. catálogo de parâmetros, métodos e unidades;
6. controle de qualidade;
7. cálculos determinísticos validados;
8. referências e avaliação profissional;
9. diagnósticos e recomendações;
10. registro de operações e histórico;
11. importação assistida;
12. automação de importação;
13. recursos geoespaciais e meteorológicos;
14. inteligência artificial auxiliar;
15. avaliação de infraestrutura para disponibilização a outros usuários.

Essa sequência é orientativa. A ordem efetiva deverá considerar dependências, capacidade de teste e riscos.

## 77. Critérios para expansão de infraestrutura

A evolução de SQLite local para infraestrutura compartilhada deverá ser considerada somente após:
- testes funcionais;
- testes agronômicos;
- testes de integridade;
- avaliação de desempenho;
- avaliação de segurança;
- política de backup e recuperação;
- definição de operação e suporte;
- homologação do fluxo de trabalho.

Não há prazo de migração previamente estabelecido.

## 78. Critérios de liberação de funcionalidades agronômicas

Uma regra agronômica somente poderá ser disponibilizada para uso operacional quando possuir:
1. referência identificada;
2. condições de aplicação descritas;
3. método e unidade definidos;
4. fórmula ou critério documentado;
5. testes de valores e limites;
6. responsável pela revisão;
7. aprovação técnica;
8. versão e data;
9. limitações visíveis;
10. mecanismo de revisão ou descontinuação.

## 79. Indicadores de maturidade

A maturidade do sistema deverá ser avaliada por:
- consistência dos registros;
- rastreabilidade;
- taxa de importação corretamente conferida;
- reprodução de cálculos;
- ausência de alterações silenciosas;
- confiabilidade de backup;
- clareza das permissões;
- qualidade dos testes;
- validação profissional;
- capacidade de recuperar o histórico.

---

# PARTE XV — PENDÊNCIAS CONSOLIDADAS

## 80. Pendências de especificação técnica

- padrão de identificadores;
- dicionário definitivo de dados;
- esquema físico do banco;
- estados e transições por entidade;
- matriz detalhada de permissões;
- política de retenção;
- política de exportação;
- formato de auditoria;
- frequência e retenção de backups;
- critérios de segurança e recuperação;
- padrões de interoperabilidade.

## 81. Pendências de validação agronômica

- dicionário definitivo de parâmetros e métodos;
- conversões de unidades;
- fórmulas de indicadores;
- profundidades e critérios de amostragem;
- tabelas de interpretação;
- limites de classes;
- referências regionais;
- regras para milho safrinha;
- critérios de recomendação;
- validação de cenários de produtividade.

## 82. Pendências de produto e operação

- desenho das telas;
- fluxo de cadastro simplificado;
- fluxo de atendimento pontual;
- experiência de importação assistida;
- relatórios e exportação;
- gestão de documentos;
- notificações de revisão;
- treinamento e suporte.

## 83. Regras para tratar pendências

Pendência não deverá ser preenchida com suposição silenciosa. O sistema deverá permitir registrar “não definido”, “desconhecido”, “não aplicável” ou “aguardando validação”, conforme a natureza do campo.

A ausência de definição deverá impedir somente as operações que dependem daquela informação, não o armazenamento de dados independentes.

---

# PARTE XVI — CASO DE TESTE CONCEITUAL

## 84. Cenário ilustrativo

O seguinte cenário é fictício e serve apenas para testar a lógica do fluxo. Os valores não são recomendações nem base para decisões agronômicas.

**Propriedade:** Fazenda Horizonte — PROP-0001  
**Município:** Canarana-MT  
**Área informada:** 850 ha  
**Sistema:** agricultura de grãos, plantio direto, sequeiro.

**Talhões:**
- TH-001: 120 ha, soja como antecessora informada, histórico incompleto.
- TH-002: 85 ha, milho anterior informado, histórico incompleto.

**Amostra AM-001:** profundidade 0–10 cm; coleta em 10/12/2026; representatividade espacial, número de subamostras e distribuição não confirmados.

**Laudo LAB-001 ilustrativo:**
- pH CaCl₂: 5,0;
- P Mehlich-1: 8 mg/dm³;
- K: 45 mg/dm³, método não informado;
- Ca: 1,8 cmolc/dm³;
- Mg: 0,7 cmolc/dm³;
- Al: 0,2 cmolc/dm³;
- H+Al: 5,0 cmolc/dm³;
- MO: 25 g/dm³;
- argila: 42%;
- S: não informado.

Comportamento esperado:
1. preservar o laudo;
2. registrar método desconhecido para K;
3. registrar S como não informado, nunca zero;
4. sinalizar profundidade e representatividade;
5. calcular apenas indicadores cujos requisitos estejam satisfeitos;
6. permitir avaliação profissional com ressalvas;
7. não produzir dose automaticamente.

Uma recomendação fictícia REC-0001 poderá abranger 120 ha. Se apenas 80 ha forem executados, o sistema deverá registrar execução parcial, sem marcar os 120 ha como executados.

Uma nova amostra coletada em outra data e profundidade deverá permanecer como novo registro. Diferenças numéricas não provarão, por si só, efeito de adubação ou outra operação. A comparação deverá considerar método, profundidade, amostragem, manejo e intervalo temporal.

---

# PARTE XVII — PRINCÍPIOS FINAIS

## 85. Princípio de confiabilidade

O valor do AGROINTEL não está em aparentar inteligência, mas em oferecer organização, transparência, rastreabilidade e confiabilidade técnica.

## 86. Princípio de autoridade profissional

O sistema não substitui o agrônomo. Ele organiza informações, executa cálculos documentados, apresenta referências e registra decisões. A interpretação contextual e a responsabilidade técnica permanecem com o profissional habilitado.

## 87. Princípio de evidência

A ciência fornece referências, o campo apresenta condições reais e o agrônomo integra essas informações para tomar decisões.

## 88. Princípio de proporcionalidade

O sistema deverá solicitar somente as informações necessárias para cada finalidade, sem impedir atendimentos pontuais por ausência de dados que não sejam indispensáveis.

## 89. Princípio de integridade histórica

Nenhum dado técnico ou decisão deverá perder sua origem. Alterações, retificações, transferências e revisões deverão preservar a trilha histórica.

## 90. Princípio de evolução responsável

A arquitetura deverá crescer conforme as necessidades e a validação do produto, evitando antecipar infraestrutura ou automações que ainda não tenham sido justificadas.

---

# Controle de versão

| Versão | Descrição | Estado |
|---|---|---|
| 1.0 | Documento arquitetural inicial | Referência anterior |
| 1.1 | Consolidação de decisões, módulos, fluxos, integridade, responsabilidades e pendências | Preparada para revisão e publicação |

**Status deste documento:** consolidação arquitetural. A publicação não representa homologação técnica do software nem validação agronômica das regras de interpretação.

**Próxima revisão:** após publicação no repositório e auditoria do conteúdo publicado, seguida da especificação técnica do banco de dados e dos primeiros testes de implementação.
