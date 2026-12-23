
# AGROINTEL
## AGROINTEL Soil — Arquitetura de Dados v1.0

**Projeto:** AGROINTEL — Inteligência Agronômica Aplicada  
**Módulo:** AGROINTEL Soil  
**Versão:** 1.0  
**Status:** Em elaboração  
**Região inicial:** Vale do Araguaia — Mato Grosso  
**Sistema de produção inicial:** Soja–milho safrinha

---

## 1. Objetivo

Desenvolver uma plataforma digital para cadastro, organização, validação e interpretação de análises de solo, oferecendo suporte técnico ao planejamento de correção e adubação.

O sistema deverá preservar a rastreabilidade dos dados e fundamentar suas interpretações em referências técnicas verificáveis.

## 2. Princípios fundamentais

1. Preservar os resultados originais dos laboratórios.
2. Aceitar diferentes laboratórios e formatos de laudos.
3. Permitir análises químicas, físicas e futuramente biológicas.
4. Registrar métodos analíticos e unidades.
5. Diferenciar resultados determinados e calculados.
6. Não substituir dados originais por valores convertidos ou calculados.
7. Identificar dados ausentes e inconsistências.
8. Fundamentar interpretações em referências técnicas rastreáveis.
9. Manter histórico das alterações realizadas.
10. Não gerar recomendações sem dados e critérios técnicos suficientes.

## 3. Estrutura geral dos dados

Propriedade rural
  └── Talhão
       ├── Histórico de manejo
       └── Amostras de solo
            ├── Identificação e localização
            ├── Profundidade
            ├── Laboratório
            ├── Laudo original
            └── Resultados laboratoriais
                 ├── Parâmetros químicos
                 ├── Parâmetros físicos
                 ├── Parâmetros biológicos
                 └── Indicadores calculados

## 4. Cadastro de propriedades

Informações previstas:
- Nome da propriedade.
- Produtor ou responsável.
- Município.
- Área total.
- Identificação cadastral, quando necessária.

## 5. Cadastro de talhões

Informações previstas:
- Propriedade vinculada.
- Identificação do talhão.
- Área.
- Cultura atual.
- Cultura anterior.
- Sistema de cultivo.
- Histórico de manejo.
- Informações geográficas.

## 6. Cadastro de amostras

Informações previstas:
- Identificação da amostra.
- Talhão vinculado.
- Data da coleta.
- Data de recebimento pelo laboratório.
- Data de emissão do laudo.
- Laboratório responsável.
- Profundidade inicial e final.
- Responsável pela coleta.
- Localização geográfica.
- Observações.

## 7. Catálogo de parâmetros laboratoriais

O sistema deverá possuir um catálogo flexível de parâmetros.

Grupos iniciais:
- Acidez do solo.
- Bases trocáveis.
- Fósforo e enxofre.
- Micronutrientes.
- Matéria orgânica e carbono.
- Caracterização física.
- Indicadores de fertilidade.
- Parâmetros adicionais.

Cada parâmetro deverá possuir:
- Nome.
- Sigla.
- Descrição.
- Grupo.
- Unidade padrão, quando aplicável.
- Unidades aceitas.
- Métodos analíticos compatíveis.
- Tipo de dado.

O usuário poderá cadastrar novos parâmetros sem precisar alterar toda a estrutura do sistema.

## 8. Resultados laboratoriais

Cada resultado deverá registrar:
- Amostra vinculada.
- Parâmetro.
- Valor original.
- Unidade original.
- Método analítico.
- Profundidade correspondente, quando aplicável.
- Laboratório de origem.
- Data de registro.
- Observações.

## 9. Origem dos resultados

O sistema deverá diferenciar:
- Determinado pelo laboratório.
- Calculado pelo laboratório.
- Calculado pelo AGROINTEL.
- Inserido manualmente.

Resultados calculados deverão registrar fórmula, dados de origem e versão do cálculo.

## 10. Indicadores calculados

Exemplos iniciais:
- Soma de bases (SB).
- Capacidade de troca de cátions (CTC).
- Saturação por bases (V%).
- Saturação por alumínio (m%).

As fórmulas e condições de aplicação serão documentadas e validadas antes da implementação.

## 11. Métodos e unidades

O sistema deverá preservar a unidade e o método informados pelo laboratório.

Conversões somente poderão ocorrer quando tecnicamente justificadas e documentadas.

Resultados obtidos por métodos diferentes não deverão ser considerados equivalentes automaticamente.

## 12. Controle de qualidade

O sistema deverá identificar:
- Valores ausentes.
- Unidades incompatíveis.
- Métodos não identificados.
- Profundidades inconsistentes.
- Resultados duplicados.
- Divergências entre valores informados e calculados.

Ausência de resultado não deverá ser interpretada como valor zero.

## 13. Documentos e rastreabilidade

O sistema deverá permitir anexar laudos originais em PDF ou imagem.

Também deverá manter histórico de alterações, preservando os valores originalmente importados ou digitados.

## 14. Histórico de manejo

O cadastro deverá permitir registrar:
- Calagem.
- Gessagem.
- Adubação.
- Culturas anteriores.
- Produtividade.
- Plantas de cobertura.
- Sistema de cultivo.
- Outras práticas de manejo.

## 15. Motor de interpretação agronômica

O motor deverá utilizar:
- Resultados laboratoriais validados.
- Métodos analíticos compatíveis.
- Profundidade da amostra.
- Características do solo.
- Histórico de manejo.
- Cultura e sistema de produção.
- Meta de produtividade.
- Referências técnicas regionais.

As recomendações deverão apresentar justificativas e referências utilizadas.

## 16. Separação entre cálculos e inteligência artificial

Os cálculos agronômicos deverão ser determinísticos, reproduzíveis e auditáveis.

Uma camada de inteligência artificial poderá auxiliar na interpretação e explicação dos resultados, sem substituir as regras técnicas validadas.

## 17. Escopo inicial

O primeiro desenvolvimento será direcionado ao Vale do Araguaia, Mato Grosso, considerando inicialmente o sistema soja–milho safrinha.

A arquitetura deverá permitir expansão para outras culturas, regiões e sistemas de produção.

## 18. Pendências para validação

- Dicionário definitivo de parâmetros.
- Métodos laboratoriais aceitos.
- Unidades e conversões.
- Profundidades e critérios de amostragem.
- Fórmulas dos indicadores.
- Referências técnicas regionais.
- Regras de interpretação.
- Estrutura definitiva do banco de dados.

---

**Documento em elaboração. Nenhuma regra agronômica ou recomendação de manejo está validada apenas por constar neste documento.**


## 19. Importação e integração de dados laboratoriais

### 19.1 Objetivo

Permitir a entrada de resultados laboratoriais por arquivos digitais, reduzindo o trabalho manual e mantendo a confiabilidade e rastreabilidade das informações.

### 19.2 Formatos de entrada

O sistema deverá contemplar:

- Arquivos PDF com texto selecionável.
- PDFs digitalizados, utilizando OCR.
- Planilhas Excel.
- Cadastro manual de resultados.
- Outros formatos que possam ser incorporados futuramente.

### 19.3 Modalidades de importação

O AGROINTEL deverá possuir duas modalidades:

**A. Importação automática**

O sistema deverá identificar e extrair os dados, reconhecer parâmetros, unidades, métodos e profundidades, aplicar verificações de consistência e permitir o registro automático somente quando os critérios de confiança e validação forem atendidos.

**B. Importação assistida**

O sistema deverá apresentar os dados extraídos em uma interface de conferência, permitindo corrigir, completar e aprovar as informações antes do registro.

### 19.4 Regras de segurança

- Preservar o arquivo original.
- Registrar a origem de cada importação.
- Não substituir resultados originais silenciosamente.
- Identificar possíveis duplicidades.
- Sinalizar campos ausentes e inconsistências.
- Não presumir unidades ou métodos desconhecidos.
- Encaminhar resultados duvidosos para conferência humana.
- Registrar correções e alterações realizadas.

### 19.5 Reconhecimento de laboratórios

O sistema deverá permitir criar modelos de importação específicos para diferentes laboratórios.

Esses modelos poderão reconhecer:
- Organização dos laudos.
- Nomes e siglas dos parâmetros.
- Unidades utilizadas.
- Identificação das amostras.
- Profundidades.
- Métodos analíticos.

Os modelos deverão ser configuráveis e passíveis de atualização.

### 19.6 Fluxo de importação

1. Seleção do arquivo.
2. Identificação do formato e laboratório.
3. Extração dos dados.
4. Mapeamento dos parâmetros.
5. Verificação de unidades, métodos e profundidades.
6. Avaliação de confiança e consistência.
7. Importação automática ou encaminhamento para conferência.
8. Confirmação do registro.
9. Armazenamento dos resultados e preservação do documento original.

### 19.7 Rastreabilidade

Cada importação deverá registrar:
- Arquivo de origem.
- Data e hora da importação.
- Modalidade utilizada.
- Laboratório identificado.
- Resultados extraídos.
- Correções realizadas.
- Responsável pela aprovação, quando aplicável.
- Situação da importação.

### 19.8 Evolução futura

A arquitetura deverá permitir incorporar novos formatos, modelos de reconhecimento e recursos de inteligência artificial, sem comprometer a integridade dos dados já armazenados.


## 20. Integração de dados agronômicos e ambientais

### 20.1 Objetivo

Permitir que o AGROINTEL integre informações laboratoriais, meteorológicas, ambientais, geográficas e de manejo, relacionando-as às propriedades e aos talhões.

### 20.2 Matrizes e materiais

A arquitetura deverá permitir o registro de análises de:

- Solo.
- Tecido vegetal.
- Água de irrigação.
- Fertilizantes.
- Corretivos.
- Substratos.
- Outros materiais de interesse agronômico.

Cada matriz deverá possuir seus próprios parâmetros, métodos, unidades e critérios de interpretação.

### 20.3 Dados meteorológicos

O sistema deverá permitir registrar e importar:

- Precipitação.
- Temperatura máxima, mínima e média.
- Umidade relativa do ar.
- Radiação solar.
- Velocidade e direção do vento.
- Evapotranspiração.

### 20.4 Séries históricas

Os dados meteorológicos deverão permitir registros em diferentes intervalos temporais, incluindo horários, diários e mensais.

Cada registro deverá preservar:
- Variável meteorológica.
- Valor.
- Unidade.
- Data e horário ou período de referência.
- Fonte dos dados.
- Estação ou localização de origem.
- Método de obtenção.
- Qualidade e situação de validação.

### 20.5 Dados derivados

O sistema poderá calcular indicadores como:
- Precipitação acumulada.
- Períodos sem precipitação.
- Graus-dia.
- Balanço hídrico.
- Déficit e excedente hídrico.

Cada indicador deverá possuir metodologia documentada, período de referência e dados de origem.

### 20.6 Histórico de manejo

Permitir o registro cronológico de:
- Culturas e sucessões.
- Datas de semeadura e colheita.
- Calagem e gessagem.
- Adubações.
- Irrigação.
- Plantas de cobertura.
- Operações agrícolas.
- Produtividade.

### 20.7 Informações geográficas

Permitir armazenar:
- Coordenadas geográficas.
- Limites de propriedades e talhões.
- Altitude e relevo.
- Localização das amostras.
- Estações meteorológicas associadas.
- Informações espaciais e imagens de sensoriamento remoto.

### 20.8 Integração contextual

As informações laboratoriais, meteorológicas, geográficas e de manejo deverão poder ser relacionadas por propriedade, talhão, localização e período.

A integração deverá respeitar a origem, a qualidade, a escala espacial e a resolução temporal de cada informação.

### 20.9 Expansão da plataforma

A arquitetura deverá permitir a criação de módulos especializados sem misturar matrizes, metodologias ou critérios de interpretação distintos.

O módulo inicial continuará priorizando análises de solo e o sistema de produção soja–milho safrinha no Vale do Araguaia.

## 21. Histórico agronômico longitudinal por talhão

### 21.1 Objetivo

Manter um registro contínuo e organizado das atividades agrícolas, condições ambientais, análises laboratoriais e resultados produtivos de cada talhão ao longo das safras.

O histórico deverá permitir recuperar informações de períodos anteriores, comparar diferentes safras e utilizar os dados registrados como referência para o planejamento agronômico futuro.

### 21.2 Organização por safra

As informações deverão ser organizadas por propriedade, talhão, cultura e safra agrícola.

Cada ciclo produtivo poderá registrar:
- Cultura implantada e cultivar, quando disponível.
- Datas de semeadura e colheita.
- Sistema de cultivo.
- Operações agrícolas realizadas.
- Aplicações de corretivos e fertilizantes.
- Produtos utilizados, doses, datas e formas de aplicação.
- Plantas de cobertura e culturas antecessoras.
- Ocorrências fitossanitárias.
- Produtividade obtida.
- Condições meteorológicas durante o ciclo.
- Análises de solo e demais avaliações realizadas.

### 21.3 Comparação entre safras

O sistema deverá permitir comparar informações de diferentes safras, incluindo:
- Evolução dos atributos químicos e físicos do solo.
- Histórico de calagem e gessagem.
- Histórico de adubação.
- Alterações no sistema de cultivo.
- Produtividade alcançada.
- Condições meteorológicas.
- Relações entre manejo, ambiente e desempenho produtivo.

### 21.4 Utilização no planejamento futuro

Os registros históricos poderão servir como referência para:
- Planejamento de correção e adubação.
- Avaliação de estratégias de manejo.
- Identificação de limitações recorrentes.
- Comparação de resultados produtivos.
- Planejamento de novas safras.

O sistema não deverá reproduzir automaticamente recomendações anteriores. Toda nova interpretação deverá considerar os resultados atuais, as condições ambientais, o sistema de produção e os objetivos produtivos.

### 21.5 Integridade e rastreabilidade

Os registros históricos deverão ser preservados, sem substituição silenciosa de informações anteriores.

Alterações deverão manter registro de data, origem, responsável e justificativa, quando aplicável.

Dados ausentes não deverão ser interpretados como valores iguais a zero.

### 21.6 Princípio de continuidade

O histórico agronômico deverá acompanhar o talhão ao longo dos anos, mesmo quando houver mudança de cultura, sistema de cultivo, produtor ou estratégia de manejo.

## 22. Identificação da origem dos resultados

### 22.1 Objetivo

Identificar claramente a origem de cada resultado armazenado no AGROINTEL Soil, diferenciando informações fornecidas pelo laboratório de indicadores calculados internamente pela plataforma.

### 22.2 Classificação da origem

Cada resultado deverá apresentar uma das seguintes classificações:

- **Fornecido pelo laboratório:** resultado informado diretamente no laudo laboratorial.
- **Calculado pelo AGROINTEL:** resultado obtido pelo motor de cálculos da plataforma a partir de outros parâmetros disponíveis.

### 22.3 Apresentação dos resultados

A interface deverá identificar visualmente a origem de cada informação, permitindo ao usuário reconhecer facilmente quais valores foram fornecidos pelo laboratório e quais foram calculados pelo sistema.

### 22.4 Preservação e rastreabilidade

Quando um mesmo indicador possuir resultado fornecido pelo laboratório e resultado calculado pelo AGROINTEL, ambos deverão ser preservados.

O sistema não deverá substituir automaticamente um resultado pelo outro.

Os cálculos deverão manter registro da fórmula utilizada, dos dados de origem e da versão do método de cálculo.

### 22.5 Ausência de informações

A ausência de um parâmetro necessário não deverá ser interpretada como valor zero.

Quando não houver dados suficientes para realizar um cálculo, o sistema deverá informar que o resultado não está disponível.

## 23. Tratamento de métodos analíticos não identificados

### 23.1 Identificação de métodos ausentes

Quando um laudo laboratorial não apresentar a identificação do método analítico utilizado, o AGROINTEL deverá sinalizar essa ausência ao usuário.

### 23.2 Decisão do usuário

O sistema deverá permitir que o usuário decida como proceder, oferecendo alternativas:

- Manter o resultado importado com método desconhecido.
- Informar manualmente o método, caso tenha conhecimento confirmado.
- Consultar o laboratório para obter a informação.
- Excluir o resultado da interpretação agronômica, mantendo o registro original.

### 23.3 Restrições de interpretação

Resultados com métodos desconhecidos poderão ser armazenados e visualizados, mas não deverão ser tratados como plenamente comparáveis a resultados obtidos por métodos identificados e compatíveis.

O sistema deverá informar as limitações e evitar classificações ou recomendações que dependam de critérios específicos do método não identificado.

### 23.4 Integridade dos dados

O AGROINTEL não deverá presumir, atribuir ou substituir automaticamente métodos analíticos ausentes.

Toda identificação manual deverá registrar sua origem e responsável.

## 24. Tabela central de conversões de unidades

### 24.1 Objetivo

Manter uma tabela centralizada de conversões de unidades, permitindo padronizar resultados laboratoriais e facilitar a comparação de dados provenientes de diferentes laboratórios.

### 24.2 Estrutura da tabela

Cada regra de conversão deverá conter:

- Parâmetro associado.
- Unidade de origem.
- Unidade de destino.
- Fórmula matemática.
- Fator de conversão, quando aplicável.
- Condições e restrições de utilização.
- Referência técnica.
- Status de validação.
- Versão da regra.

### 24.3 Cadastro de novas conversões

O sistema deverá permitir cadastrar novas regras de conversão sem necessidade de modificar o código principal da plataforma.

O cadastro poderá ser realizado por usuários autorizados, mantendo identificação do responsável e registro das alterações.

### 24.4 Validação técnica

Toda nova regra deverá passar por validação técnica antes de ser utilizada automaticamente.

As regras poderão apresentar os seguintes estados:

- Em elaboração.
- Aguardando validação.
- Validada.
- Rejeitada.
- Descontinuada.

### 24.5 Aplicação das conversões

Somente regras validadas e compatíveis com o parâmetro, método e condições de aplicação poderão ser utilizadas automaticamente.

Conversões não cadastradas ou não validadas deverão ser sinalizadas ao usuário.

### 24.6 Rastreabilidade

Toda conversão deverá preservar o resultado original e registrar:

- Resultado original e unidade.
- Resultado convertido e unidade.
- Regra aplicada.
- Fórmula utilizada.
- Versão da regra.
- Data da conversão.
- Responsável ou processo que realizou a operação.

### 24.7 Distinção entre conversão e equivalência analítica

A conversão de unidades não deverá ser confundida com equivalência entre métodos analíticos.

Resultados obtidos por métodos diferentes não deverão ser considerados equivalentes apenas porque possuem a mesma unidade de medida.

## 25. Cadastro e reutilização de características granulométricas do solo

### 25.1. Objetivo

Permitir o registro, armazenamento e reutilização de informações granulométricas do solo, especialmente os teores de argila, silte e areia, mesmo quando não houver uma análise granulométrica recente.

Essa funcionalidade busca evitar a repetição desnecessária de análises laboratoriais de características relativamente estáveis, sem comprometer a confiabilidade e a rastreabilidade das informações utilizadas pelo sistema.

### 25.2. Formas de obtenção dos dados

O sistema deverá permitir três formas principais de obtenção dessas informações:

- **Análise laboratorial atual:** resultados provenientes de laudo recente.
- **Análise anterior:** reutilização de resultados granulométricos já cadastrados.
- **Cadastro manual:** inserção de valores pelo usuário, com identificação da origem da informação.

### 25.3. Informações armazenadas

Cada registro deverá contemplar, sempre que disponíveis:

- Propriedade e talhão relacionados.
- Identificação da amostra ou unidade de referência.
- Teor de argila (%).
- Teor de silte (%).
- Teor de areia (%).
- Profundidade de amostragem.
- Data da determinação.
- Laboratório responsável.
- Método utilizado, quando conhecido.
- Origem da informação.
- Responsável pelo cadastro.
- Observações e situação de validação.

### 25.4. Validação e consistência

O sistema deverá verificar se os valores das frações granulométricas são coerentes.

A soma dos teores de argila, silte e areia deverá corresponder a aproximadamente 100%, considerando possíveis diferenças de arredondamento.

Valores incompletos, inconsistentes ou sem identificação de origem deverão gerar alertas para conferência.

### 25.5. Reutilização dos resultados

O usuário poderá selecionar resultados granulométricos de análises anteriores para utilizá-los como referência em novas amostras.

A reutilização deverá exigir confirmação do usuário, considerando:

- Correspondência entre talhão e local de amostragem.
- Profundidade de referência.
- Data da determinação.
- Histórico de alterações relevantes no solo.
- Representatividade espacial da informação.

O sistema não deverá presumir que uma análise representa automaticamente todos os talhões de uma propriedade.

### 25.6. Rastreabilidade e confiabilidade

Os valores originais deverão ser preservados, sem substituição silenciosa.

Informações provenientes de laboratório deverão ser diferenciadas daquelas inseridas manualmente ou recuperadas de análises anteriores.

Dados cadastrados manualmente não deverão ser apresentados como resultados laboratoriais validados.

### 25.7. Aplicação na interpretação agronômica

Os dados granulométricos poderão ser utilizados pelo motor de interpretação para:

- Classificação textural do solo, conforme critérios técnicos adotados.
- Interpretação de fósforo por métodos cuja recomendação considere o teor de argila.
- Contextualização da capacidade de retenção de nutrientes e água.
- Apoio à interpretação de características físicas e químicas do solo.

A utilização desses dados deverá respeitar a compatibilidade entre método analítico, profundidade de amostragem e critério de interpretação.

A ausência de análise granulométrica atual não deverá impedir automaticamente a utilização de um resultado anterior, desde que sua origem, representatividade e limitações estejam identificadas.

## 26. Definição do escopo agronômico inicial — interpretação de fósforo

### 26.1. Sistema de produção prioritário

A primeira versão operacional do AGROINTEL Soil terá como referência o cultivo de milho (*Zea mays* L.) de segunda safra (safrinha), na região do Vale do Araguaia, Mato Grosso.

O sistema de produção considerado inicialmente será:

- Cultura: milho.
- Época: segunda safra.
- Sistema de cultivo: plantio direto.
- Condição hídrica: sequeiro.
- Cultura antecessora prioritária: soja, com confirmação do histórico de cada talhão.

### 26.2. Delimitação inicial

Os critérios de interpretação e diagnóstico serão inicialmente desenvolvidos para esse sistema de produção.

Sistemas irrigados e outras culturas não integrarão a primeira versão operacional, podendo ser incorporados em futuras atualizações.

### 26.3. Fundamentação técnica

As tabelas e recomendações da publicação *Cerrado: correção do solo e adubação* serão utilizadas como referência técnica inicial, respeitando suas condições de aplicação, métodos analíticos e limitações.

A aplicação dos critérios ao milho safrinha do Vale do Araguaia deverá passar por avaliação de compatibilidade e validação regional.

### 26.4. Expansão futura

A arquitetura deverá permitir a inclusão posterior de:

- Sistemas irrigados.
- Outras culturas agrícolas.
- Diferentes épocas de cultivo.
- Outros sistemas de manejo.
- Novas referências e critérios regionais de interpretação.

## 27. BASE TÉCNICA PARA INTERPRETAÇÃO DE FÓSFORO

### 27.1 Objetivo

Estabelecer a base técnica e metodológica para interpretação dos resultados de fósforo (P) em análises de solo, inicialmente destinada ao sistema de produção de milho de segunda safra em condições de sequeiro, na região do Vale do Araguaia, Mato Grosso.

A interpretação deverá considerar o método analítico utilizado, o teor de argila ou outro indicador tecnicamente validado, a profundidade de amostragem e as características do sistema de produção.

### 27.2 Método analítico inicial

O primeiro método contemplado será o Mehlich-1.

A interpretação dos resultados deverá considerar a relação entre o teor de fósforo extraído e a capacidade de retenção de P do solo, utilizando inicialmente as classes de teor de argila apresentadas na literatura técnica de referência.

Resultados obtidos por outros métodos, como resina trocadora de íons, não deverão utilizar automaticamente os mesmos critérios de interpretação.

### 27.3 Referência técnica inicial

Será utilizado como referência inicial o livro *Cerrado: correção do solo e adubação*, organizado por Djalma Martinhão Gomes de Sousa e Edson Lobato.

As tabelas de interpretação serão utilizadas como referência para estruturar a matriz de classificação, especialmente aquelas destinadas a culturas anuais em sistemas de sequeiro.

A utilização dessas informações no AGROINTEL deverá considerar a necessidade de validação e atualização para as condições regionais e para o sistema específico de milho de segunda safra.

### 27.4 Separação entre classificação e recomendação

A classificação do fósforo no solo não deverá gerar automaticamente uma recomendação de adubação.

O sistema deverá manter etapas independentes para:

- Classificação da disponibilidade de fósforo.
- Diagnóstico agronômico contextualizado.
- Avaliação da necessidade de correção ou manutenção.
- Cálculo de recomendação, quando houver critérios técnicos suficientemente validados.

### 27.5 Limitações e validação

Os critérios inicialmente extraídos da literatura deverão ser identificados como referências técnicas em processo de validação.

Não deverão ser tratados como recomendações regionais definitivas sem avaliação de sua aplicabilidade ao Vale do Araguaia, considerando o milho safrinha, o plantio direto, o sistema de sequeiro e o histórico de manejo dos talhões.

## 28. MATRIZ INICIAL DE CLASSIFICAÇÃO DO FÓSFORO POR TEOR DE ARGILA

### 28.1 Objetivo

Estabelecer os critérios iniciais para classificação da disponibilidade de fósforo (P) no solo, utilizando o teor de argila como variável de estratificação e o método Mehlich-1 como método de extração de referência.

A matriz será utilizada inicialmente no diagnóstico de solos destinados ao cultivo de milho de segunda safra, em sistema de sequeiro, na região do Vale do Araguaia-MT.

### 28.2 Referência técnica

A matriz inicial será baseada na Tabela 3 do capítulo 6 do livro *Cerrado: correção do solo e adubação*, de Sousa e Lobato.

A tabela apresenta critérios de interpretação para culturas anuais em sistema de sequeiro, considerando amostras coletadas na camada de 0 a 20 cm.

Os critérios são uma referência técnica inicial e deverão passar por avaliação de aplicabilidade regional antes de serem utilizados para gerar recomendações agronômicas.

### 28.3 Matriz de classificação inicial

**Método de extração:** Mehlich-1  
**Sistema:** Sequeiro  
**Camada de referência:** 0–20 cm  
**Unidade:** mg/dm³ de P

| Teor de argila (%) | Muito baixo | Baixo | Médio | Adequado | Alto |
|---|---:|---:|---:|---:|---:|
| ≤ 15 | 0–6,0 | 6,1–12,0 | 12,1–18,0 | 18,1–25,0 | >25,0 |
| 16–35 | 0–5,0 | 5,1–10,0 | 10,1–15,0 | 15,1–20,0 | >20,0 |
| 36–60 | 0–3,0 | 3,1–5,0 | 5,1–8,0 | 8,1–12,0 | >12,0 |
| > 60 | 0–2,0 | 2,1–3,0 | 3,1–4,0 | 4,1–6,0 | >6,0 |

*Fonte: adaptado da Tabela 3 de Sousa e Lobato, em Cerrado: correção do solo e adubação.*

### 28.4 Regras de aplicação pelo sistema

O AGROINTEL Soil deverá:

1. Identificar o método de extração informado no laudo.
2. Verificar se o método é compatível com a matriz de classificação.
3. Identificar o teor de argila correspondente à amostra.
4. Selecionar a faixa de classificação compatível com esse teor.
5. Comparar o resultado de fósforo com os limites da classe correspondente.
6. Apresentar a classificação obtida e identificar a referência técnica utilizada.

O sistema não deverá utilizar essa matriz quando o método de extração for desconhecido ou incompatível.

### 28.5 Tratamento de dados ausentes ou incompatíveis

- Sem resultado de fósforo: não realizar classificação.
- Sem teor de argila: solicitar informação complementar.
- Método diferente de Mehlich-1: não aplicar automaticamente os critérios desta matriz.
- Profundidade diferente de 0–20 cm: sinalizar que a amostra está fora da condição de referência.
- Valores próximos aos limites das classes: respeitar a precisão do resultado laboratorial e a política de limites definida pelo sistema.

A ausência de qualquer informação necessária não deverá ser interpretada como valor zero.

### 28.6 Limitações e validação

A matriz foi desenvolvida como referência inicial a partir de uma publicação voltada às condições do Cerrado. Entretanto, sua aplicação ao milho de segunda safra, em plantio direto e sequeiro, no Vale do Araguaia-MT, deverá ser avaliada considerando:

- Histórico de adubação fosfatada;
- Cultura antecessora;
- Produtividade e exportação de nutrientes;
- Teor de argila e características do solo;
- Profundidade e representatividade da amostragem;
- Condições climáticas e disponibilidade hídrica;
- Atualizações de recomendações técnicas regionais.

A classificação do fósforo não deverá gerar automaticamente uma dose de fertilizante. A etapa de recomendação será desenvolvida separadamente, considerando o diagnóstico, o histórico do talhão, a produtividade pretendida e os demais fatores agronômicos.

### 28.7 Expansão futura

O uso do P-rem poderá ser incorporado futuramente como alternativa independente de estratificação, desde que sejam definidos seus critérios, condições de utilização e validação técnica.

A primeira versão operacional permanecerá baseada exclusivamente no teor de argila.

## 29. POLÍTICA DE PRECISÃO NUMÉRICA E LIMITES DAS CLASSES DE INTERPRETAÇÃO

### 29.1 Objetivo

Estabelecer regras padronizadas para armazenamento, processamento, comparação e apresentação de valores numéricos utilizados pelo AGROINTEL Soil.

O objetivo é garantir consistência nos cálculos, evitar erros de classificação e preservar a precisão dos resultados laboratoriais.

### 29.2 Preservação dos resultados originais

O sistema deverá preservar o valor exatamente conforme recebido do laboratório, incluindo suas casas decimais.

Deverão ser armazenados separadamente:

- Valor original informado pelo laboratório;
- Unidade original;
- Precisão apresentada no laudo;
- Valor convertido, quando houver conversão justificada;
- Valor utilizado nos cálculos;
- Regras de processamento aplicadas.

O valor original nunca deverá ser substituído por um valor arredondado.

### 29.3 Precisão durante os cálculos

O AGROINTEL Soil deverá utilizar a precisão numérica disponível no resultado original durante os cálculos e comparações.

O arredondamento deverá ocorrer somente na apresentação dos resultados, quando necessário.

O sistema não deverá arredondar previamente um resultado para determinar sua classe de interpretação.

### 29.4 Definição dos limites das classes

As faixas de interpretação deverão ser cadastradas com limites numéricos explícitos.

Cada intervalo deverá possuir:

- Limite inferior;
- Limite superior;
- Inclusão ou exclusão de cada limite;
- Unidade;
- Método analítico;
- Variável de estratificação;
- Sistema de cultivo;
- Profundidade de referência;
- Fonte técnica;
- Versão da matriz.

Os intervalos deverão ser contínuos, sem lacunas ou sobreposições.

### 29.5 Tratamento de valores entre os limites

Os valores intermediários deverão ser classificados utilizando os limites numéricos efetivamente cadastrados, sem depender da quantidade de casas decimais exibidas na tabela original.

O sistema não deverá presumir que a ausência de uma casa decimal na publicação representa um limite arredondado para qualquer valor arbitrário.

Quando a referência não esclarecer suficientemente o limite entre duas classes, a regra deverá permanecer pendente de validação técnica antes da utilização operacional.

### 29.6 Arredondamento para apresentação

O sistema poderá apresentar resultados arredondados para facilitar a leitura, desde que:

- O valor original permaneça preservado;
- O arredondamento não altere a classificação;
- A precisão apresentada seja identificável;
- Os cálculos internos utilizem os valores não arredondados.

### 29.7 Controle de consistência

Antes de ativar uma matriz de interpretação, o sistema deverá verificar:

- Continuidade dos intervalos;
- Ausência de sobreposições;
- Compatibilidade das unidades;
- Coerência entre limites inferiores e superiores;
- Compatibilidade entre método e matriz;
- Existência de fonte técnica identificada;
- Definição de uma versão da matriz.

Matrizes com inconsistências deverão ser bloqueadas para utilização automática.

### 29.8 Rastreabilidade

Toda classificação deverá permitir identificar:

- Resultado laboratorial utilizado;
- Valor original;
- Precisão original;
- Método analítico;
- Teor de argila utilizado;
- Matriz de interpretação;
- Versão da matriz;
- Classe atribuída;
- Data do processamento.

### 29.9 Regra fundamental

O AGROINTEL Soil deverá priorizar a integridade dos dados e a fidelidade aos critérios técnicos de referência.

O sistema não deverá criar limites numéricos por conveniência computacional. Quando uma referência não oferecer precisão suficiente para definir uma transição entre classes, será necessária validação técnica antes da implementação.

## 30. ESTRUTURA DE ARMAZENAMENTO DAS MATRIZES DE INTERPRETAÇÃO

### 30.1 Objetivo

Definir a estrutura de armazenamento das matrizes de interpretação agronômica no banco de dados SQLite do AGROINTEL Soil.

A estrutura deverá permitir cadastrar, consultar, atualizar e versionar critérios técnicos de interpretação, preservando a rastreabilidade das fontes e das alterações realizadas.

### 30.2 Separação entre dados e regras de interpretação

As matrizes de interpretação deverão ser armazenadas separadamente dos resultados laboratoriais.

O resultado laboratorial representa uma informação obtida da amostra. A matriz representa um conjunto de critérios técnicos utilizado para interpretar essa informação.

Essa separação permitirá utilizar diferentes matrizes para um mesmo parâmetro, desde que sejam respeitadas as condições de compatibilidade.

### 30.3 Cadastro de matrizes

Cada matriz deverá possuir os seguintes campos:

- Identificador único;
- Nome da matriz;
- Parâmetro interpretado;
- Método analítico;
- Variável de estratificação;
- Sistema de cultivo;
- Cultura ou grupo de culturas;
- Profundidade de referência;
- Unidade de referência;
- Fonte bibliográfica;
- Ano da publicação;
- Versão da matriz;
- Situação: em elaboração, pendente de validação, validada, ativa ou inativa;
- Data de criação;
- Responsável pelo cadastro;
- Observações técnicas.

### 30.4 Cadastro das classes de interpretação

Cada matriz poderá possuir várias classes de interpretação.

Para cada classe deverão ser registrados:

- Identificador da classe;
- Nome da classe;
- Limite inferior;
- Limite superior;
- Inclusão ou exclusão dos limites;
- Unidade;
- Ordem de apresentação;
- Descrição técnica;
- Observações.

Os limites deverão permitir intervalos contínuos, sem sobreposição ou lacunas.

### 30.5 Cadastro das condições de aplicação

A matriz deverá possuir critérios que determinem quando poderá ser utilizada.

Entre essas condições estão:

- Método analítico compatível;
- Unidade compatível;
- Sistema de cultivo;
- Profundidade da amostra;
- Variável de estratificação;
- Faixa de valores da variável de estratificação;
- Matriz ou material analisado.

O sistema deverá verificar essas condições antes de realizar qualquer classificação.

### 30.6 Versionamento das matrizes

As matrizes deverão possuir controle de versões.

Uma atualização não deverá apagar ou modificar silenciosamente uma versão anteriormente utilizada.

Cada versão deverá preservar:

- Critérios originais;
- Data de criação;
- Alterações realizadas;
- Justificativa técnica;
- Fonte utilizada;
- Responsável pela alteração;
- Situação de validação.

Classificações anteriores deverão continuar vinculadas à versão da matriz utilizada no momento do processamento.

### 30.7 Controle de utilização

Somente matrizes aprovadas tecnicamente poderão ser utilizadas para classificações automáticas operacionais.

Matrizes em elaboração ou pendentes de validação poderão ser consultadas para desenvolvimento e testes, mas deverão permanecer identificadas como não validadas.

### 30.8 Aplicação inicial no AGROINTEL Soil

A primeira matriz cadastrada será destinada à interpretação de fósforo:

- Parâmetro: fósforo disponível no solo;
- Método: Mehlich-1;
- Variável de estratificação: teor de argila;
- Sistema: sequeiro;
- Cultura de referência: culturas anuais, com aplicação pretendida ao milho de segunda safra;
- Profundidade de referência: 0–20 cm;
- Unidade: mg/dm³;
- Fonte inicial: Sousa e Lobato, *Cerrado: correção do solo e adubação*, Tabela 3.

Essa matriz permanecerá identificada como referência inicial pendente de validação regional para o sistema produtivo definido pelo projeto.

### 30.9 Princípio de expansão

A estrutura deverá permitir o cadastro futuro de matrizes para outros nutrientes, parâmetros, métodos analíticos, culturas e sistemas de produção, sem exigir alterações na estrutura fundamental do banco de dados.

A inclusão de novos critérios deverá respeitar a rastreabilidade, a compatibilidade metodológica e a validação técnica.

## 31. FLUXO DE CLASSIFICAÇÃO AUTOMÁTICA DO FÓSFORO

### 31.1 Objetivo

Definir a sequência de operações que o AGROINTEL Soil deverá executar para classificar a disponibilidade de fósforo no solo, utilizando os resultados laboratoriais e a matriz de interpretação cadastrada.

### 31.2 Identificação dos dados necessários

Antes de iniciar a classificação, o sistema deverá identificar:

- Identificação da amostra;
- Propriedade e talhão associados;
- Resultado de fósforo;
- Unidade do resultado;
- Método de extração;
- Teor de argila;
- Profundidade da amostra;
- Sistema de cultivo considerado;
- Matriz de interpretação aplicável.

### 31.3 Verificação de compatibilidade

O sistema deverá verificar se os dados disponíveis atendem às condições da matriz selecionada.

Para a matriz inicial de fósforo, deverão ser verificados:

- Método Mehlich-1;
- Resultado expresso em mg/dm³;
- Teor de argila disponível;
- Amostra referente à camada de 0–20 cm;
- Sistema de sequeiro;
- Matriz de interpretação compatível com culturas anuais.

Se alguma condição obrigatória não for atendida, o sistema deverá interromper a classificação automática e informar o motivo.

### 31.4 Identificação da faixa de argila

Após verificar a compatibilidade, o sistema deverá identificar a faixa correspondente ao teor de argila da amostra:

- Até 15%;
- De 16% a 35%;
- De 36% a 60%;
- Acima de 60%.

Os limites deverão ser tratados numericamente, sem arredondamento prévio.

### 31.5 Comparação do resultado de fósforo

O sistema deverá selecionar a faixa de interpretação correspondente ao teor de argila e comparar o resultado de fósforo com os limites das classes cadastradas.

As classes possíveis serão:

- Muito baixo;
- Baixo;
- Médio;
- Adequado;
- Alto.

A classificação deverá utilizar exclusivamente os limites da versão da matriz selecionada.

### 31.6 Apresentação do diagnóstico

Após a classificação, o sistema deverá apresentar:

- Resultado original de fósforo;
- Método analítico;
- Teor de argila utilizado;
- Faixa de argila correspondente;
- Classe de disponibilidade de fósforo;
- Referência técnica;
- Versão da matriz;
- Condições de aplicação;
- Eventuais limitações identificadas.

### 31.7 Tratamento de inconsistências

O sistema deverá impedir classificações automáticas quando houver:

- Ausência do resultado de fósforo;
- Ausência do teor de argila;
- Método analítico desconhecido ou incompatível;
- Unidade incompatível;
- Profundidade diferente da referência;
- Resultado fora dos limites cadastrados;
- Ausência de matriz tecnicamente aprovada;
- Inconsistência nos dados da amostra.

Sempre que possível, deverá apresentar ao usuário uma orientação sobre como corrigir ou complementar os dados.

### 31.8 Registro do processamento

Cada classificação deverá gerar um registro contendo:

- Identificação da amostra;
- Resultado utilizado;
- Teor de argila utilizado;
- Matriz aplicada;
- Versão da matriz;
- Classe obtida;
- Data e hora do processamento;
- Situação da validação;
- Mensagens de alerta;
- Identificação do responsável, quando aplicável.

### 31.9 Separação entre diagnóstico e recomendação

A classificação do fósforo representa uma etapa de diagnóstico da disponibilidade do nutriente.

Ela não deverá gerar automaticamente uma dose de fertilizante.

A recomendação de adubação será desenvolvida em etapa posterior, considerando a classe de disponibilidade, histórico do talhão, sistema produtivo, produtividade pretendida, balanço de nutrientes e demais condições agronômicas.

### 31.10 Princípio de funcionamento

O fluxo deverá ser determinístico e auditável: para os mesmos dados de entrada e a mesma versão da matriz, o sistema deverá produzir a mesma classificação.

A inteligência artificial poderá auxiliar futuramente na explicação dos resultados, mas não deverá substituir os critérios técnicos cadastrados nem alterar a classificação calculada pelo motor agronômico.

## 32. APRESENTAÇÃO VISUAL DO DIAGNÓSTICO DE FÓSFORO

### 32.1 Objetivo

Definir o padrão de apresentação dos resultados da interpretação de fósforo no AGROINTEL Soil, priorizando clareza, organização, transparência técnica e facilidade de compreensão.

A interface deverá apresentar o diagnóstico de maneira objetiva, permitindo consultar os dados utilizados e identificar eventuais limitações da interpretação.

### 32.2 Identificação do diagnóstico

Cada resultado deverá apresentar:

- Nome ou identificação da propriedade;
- Talhão correspondente;
- Identificação da amostra;
- Data da coleta;
- Profundidade da amostragem;
- Laboratório responsável;
- Data do processamento.

### 32.3 Resultado principal

A classe de disponibilidade de fósforo deverá receber destaque visual na interface.

O sistema deverá apresentar:

- Classificação: muito baixo, baixo, médio, adequado ou alto;
- Teor de fósforo encontrado;
- Unidade de medida;
- Método de extração;
- Teor de argila utilizado na interpretação.

A classificação deverá ser acompanhada de uma identificação textual. A comunicação não deverá depender exclusivamente de cores ou símbolos.

### 32.4 Apresentação da matriz de interpretação

O sistema deverá permitir consultar a faixa utilizada para determinar a classificação.

Deverão ser apresentados:

- Faixa de teor de argila;
- Intervalo de fósforo correspondente;
- Classe atribuída;
- Fonte técnica;
- Versão da matriz.

A interface poderá utilizar uma tabela ou escala visual para facilitar a comparação entre o resultado da amostra e os limites das classes.

### 32.5 Explicação técnica do resultado

O diagnóstico deverá conter uma explicação objetiva sobre o significado da classe encontrada.

A explicação deverá considerar:

- Disponibilidade relativa de fósforo segundo a referência utilizada;
- Relação entre o teor de argila e os limites de interpretação;
- Condições de aplicação da matriz;
- Limitações conhecidas da análise e da amostragem.

As explicações deverão ser fundamentadas nas referências técnicas cadastradas.

### 32.6 Alertas e limitações

A interface deverá apresentar alertas quando houver condições que possam comprometer a interpretação.

Exemplos:

- Método analítico incompatível;
- Profundidade diferente da referência;
- Teor de argila ausente;
- Histórico de adubação fosfatada não informado;
- Amostragem em sistema de plantio direto com possível concentração de fósforo na linha;
- Matriz ainda pendente de validação regional.

Os alertas deverão ser apresentados de forma compreensível, indicando o motivo e, quando possível, a ação necessária.

### 32.7 Separação entre diagnóstico e recomendação

A interface deverá distinguir claramente a classificação do fósforo de uma recomendação de adubação.

Enquanto o módulo de recomendação não estiver desenvolvido e validado, o sistema deverá informar que o resultado representa exclusivamente o diagnóstico da disponibilidade de fósforo segundo a matriz selecionada.

Não deverão ser exibidas doses de fertilizantes sem que exista um procedimento de recomendação tecnicamente definido e validado.

### 32.8 Histórico e comparação

O usuário deverá poder consultar classificações anteriores da mesma amostra ou do mesmo talhão, quando disponíveis.

A comparação deverá identificar:

- Data de cada análise;
- Teor de fósforo;
- Teor de argila utilizado;
- Método analítico;
- Profundidade;
- Matriz e versão utilizadas.

Resultados obtidos por métodos diferentes ou condições de amostragem distintas deverão receber identificação específica, evitando comparações diretas indevidas.

### 32.9 Exportação do diagnóstico

O sistema deverá permitir futuramente gerar relatórios em PDF contendo:

- Identificação da propriedade e do talhão;
- Dados da amostra;
- Resultado laboratorial;
- Classificação obtida;
- Matriz de interpretação utilizada;
- Fonte técnica;
- Alertas e limitações;
- Data do processamento.

O documento deverá preservar a identificação da versão da matriz utilizada.

### 32.10 Princípio de apresentação

A interface do AGROINTEL Soil deverá transformar dados laboratoriais em informações agronômicas compreensíveis, sem ocultar as condições, os critérios e as limitações que fundamentam o diagnóstico.

A apresentação visual deverá transmitir clareza e confiabilidade, mantendo a possibilidade de auditoria técnica de cada resultado.

## 33. HISTÓRICO E COMPARAÇÃO TEMPORAL DA FERTILIDADE DO SOLO POR TALHÃO

### 33.1. Objetivo

O AGROINTEL Soil deverá permitir o acompanhamento histórico dos resultados de análises de solo vinculados a cada talhão, possibilitando observar tendências de evolução da fertilidade e relacioná-las ao histórico de manejo agrícola.

A análise temporal deverá transformar resultados laboratoriais isolados em informações úteis para o planejamento agronômico, preservando os dados originais e respeitando as limitações de comparação entre amostragens.

### 33.2. Organização do histórico

Cada resultado deverá permanecer vinculado à sua respectiva amostra, talhão, propriedade e data de coleta.

O sistema deverá permitir consultar:

- Resultados individuais de cada amostra.
- Histórico de análises por talhão.
- Evolução dos teores dos parâmetros avaliados.
- Histórico de características granulométricas.
- Classificações agronômicas atribuídas em cada processamento.
- Métodos analíticos e unidades utilizados.
- Versões das matrizes de interpretação aplicadas.
- Histórico de correções, adubações e demais operações agrícolas.

Os registros anteriores não poderão ser sobrescritos por análises mais recentes.

### 33.3. Comparabilidade entre análises

Antes de apresentar uma comparação temporal, o sistema deverá avaliar a compatibilidade entre os resultados.

Deverão ser considerados, no mínimo:

- Identificação do talhão e localização da amostragem.
- Profundidade de coleta.
- Parâmetro analisado.
- Método analítico.
- Unidade de medida.
- Procedimento de amostragem, quando conhecido.
- Representatividade da amostra em relação à área.
- Características do sistema de cultivo e histórico de manejo.

Resultados obtidos por métodos diferentes não deverão ser considerados diretamente equivalentes.

Da mesma forma, análises realizadas em profundidades distintas não deverão ser comparadas como se representassem a mesma camada de solo.

Quando houver incompatibilidade, o sistema deverá apresentar os resultados separadamente e informar o motivo pelo qual a comparação direta não é recomendada.

### 33.4. Acompanhamento temporal do fósforo

Na primeira etapa operacional, o acompanhamento temporal terá como parâmetro prioritário o fósforo disponível no solo.

O sistema deverá apresentar, quando houver dados compatíveis:

- Teor de fósforo em cada coleta.
- Data de cada amostragem.
- Teor de argila associado à amostra.
- Método analítico utilizado.
- Profundidade de coleta.
- Classe de interpretação atribuída.
- Matriz e versão utilizadas na classificação.

A visualização poderá apresentar gráficos de evolução do teor de fósforo ao longo do tempo.

A classificação de cada resultado deverá respeitar a matriz de interpretação correspondente àquele processamento, sem substituir classificações históricas por versões posteriores de forma silenciosa.

### 33.5. Relação com o histórico de manejo

A interpretação da evolução da fertilidade deverá considerar as operações agrícolas realizadas entre as datas de amostragem.

Sempre que disponíveis, deverão ser associados ao histórico:

- Aplicações de fertilizantes fosfatados.
- Adubações de manutenção.
- Correções de solo.
- Aplicações de calcário e gesso.
- Cultura implantada em cada safra.
- Cultura antecessora.
- Sistema de preparo e manejo do solo.
- Produtividade obtida.
- Outras operações relevantes.

O objetivo será permitir a análise conjunta dos resultados laboratoriais e do histórico de manejo, sem atribuir automaticamente uma alteração observada a uma operação específica.

### 33.6. Alertas de representatividade

O sistema deverá apresentar alertas quando houver condições que possam comprometer a comparação temporal.

Exemplos:

- Mudança na profundidade de amostragem.
- Alteração do método analítico.
- Mudança significativa na localização dos pontos de coleta.
- Ausência de informações sobre o procedimento de amostragem.
- Alteração no teor de argila entre amostras.
- Histórico de adubação localizada que possa gerar gradientes de fertilidade.
- Diferenças no número ou distribuição dos pontos amostrais.

No sistema plantio direto, deverá ser considerada especialmente a possibilidade de concentração de nutrientes na superfície e nas linhas de adubação, o que pode influenciar os resultados conforme o procedimento de coleta.

### 33.7. Visualização e relatórios

A plataforma deverá disponibilizar uma visualização cronológica dos resultados, permitindo selecionar parâmetros e períodos de interesse.

Os gráficos e relatórios deverão apresentar:

- Datas das coletas.
- Valores originais e respectivas unidades.
- Métodos analíticos.
- Profundidades.
- Classificações correspondentes.
- Alertas de compatibilidade.
- Referências e versões das matrizes utilizadas.

Quando a comparação direta não for tecnicamente adequada, essa condição deverá ser destacada na visualização.

### 33.8. Limites da interpretação temporal

Uma diferença entre dois resultados laboratoriais não representa necessariamente uma alteração real da fertilidade do talhão.

Variações podem decorrer de diferenças na amostragem, profundidade, localização, método analítico, laboratório, condições de coleta ou distribuição espacial dos nutrientes.

Portanto, o AGROINTEL Soil deverá distinguir:

1. **Variação observada:** diferença numérica entre resultados registrados.
2. **Tendência temporal:** comportamento observado em uma sequência de análises consideradas suficientemente comparáveis.
3. **Alteração agronômica confirmada:** interpretação que exige compatibilidade dos dados e avaliação técnica das condições de amostragem e manejo.

O sistema não deverá afirmar que houve melhoria ou redução da fertilidade sem evidências suficientes.

### 33.9. Expansão futura

A estrutura deverá permitir incorporar o acompanhamento temporal de outros parâmetros químicos, físicos e biológicos, conforme a ampliação do catálogo de análises e das matrizes de interpretação.

Também poderá ser desenvolvido um módulo de comparação entre talhões, desde que sejam respeitadas as diferenças de solo, ambiente, manejo e representatividade das amostras.

### 33.10. Princípio fundamental

O histórico de fertilidade deverá funcionar como uma ferramenta de acompanhamento agronômico, e não apenas como um conjunto de gráficos.

Toda comparação deverá preservar os resultados originais, identificar as condições de obtenção dos dados e apresentar claramente suas limitações.

O objetivo é permitir que decisões futuras sejam fundamentadas na evolução documentada do solo e no histórico de manejo da propriedade.

## 34. INTEGRAÇÃO ENTRE FERTILIDADE DO SOLO, PRODUTIVIDADE E HISTÓRICO DE MANEJO

### 34.1. Objetivo

O AGROINTEL Soil deverá integrar os resultados das análises de solo com o histórico de manejo e a produtividade obtida em cada safra.

O objetivo é construir uma base histórica que permita avaliar a relação entre as condições de fertilidade, as práticas agrícolas adotadas e o desempenho produtivo das culturas.

Essa integração deverá apoiar o diagnóstico agronômico e o planejamento das próximas safras, considerando as particularidades de cada propriedade e talhão.

### 34.2. Organização dos dados por safra

Cada registro produtivo deverá estar associado à respectiva propriedade, talhão e safra.

Sempre que disponíveis, deverão ser armazenadas as seguintes informações:

- Cultura implantada.
- Cultivar ou híbrido utilizado.
- Cultura antecessora.
- Data de semeadura.
- Data de colheita.
- Área efetivamente cultivada.
- Produtividade obtida.
- Unidade de produtividade.
- Umidade dos grãos, quando informada.
- Condições de colheita.
- Observações sobre o desenvolvimento da cultura.

A produtividade deverá ser armazenada com sua unidade original, permitindo conversões documentadas quando necessárias.

Para milho, a plataforma deverá permitir registrar produtividade em kg/ha, t/ha ou sacas de 60 kg/ha.

### 34.3. Integração com análises de solo

Os resultados das análises deverão ser relacionados às safras correspondentes, respeitando a data e a localização da amostragem.

O sistema deverá permitir consultar:

- Condições de fertilidade antes da implantação da cultura.
- Resultados laboratoriais posteriores à colheita.
- Evolução dos teores dos nutrientes.
- Classificações de fertilidade.
- Histórico de correção e adubação.
- Produtividade obtida na safra.

A plataforma deverá considerar que uma análise realizada após a colheita pode não representar exatamente as condições existentes no início da safra.

A associação entre análise e produtividade deverá considerar o intervalo entre coleta, manejo e desenvolvimento da cultura.

### 34.4. Integração com operações agrícolas

O histórico de manejo deverá ser relacionado aos resultados laboratoriais e produtivos.

Deverão ser considerados, quando disponíveis:

- Calagem e quantidade aplicada.
- Gessagem e quantidade aplicada.
- Fontes e doses de fertilizantes.
- Épocas e formas de aplicação.
- Adubação de base e cobertura.
- Aplicações de micronutrientes.
- Plantas de cobertura.
- Manejo de resíduos culturais.
- Operações de preparo e conservação do solo.
- Outras práticas relevantes.

Cada operação deverá possuir data, área de aplicação, produto ou insumo, quantidade, unidade e observações.

Quando houver informação disponível, também deverão ser registrados o responsável pela operação e sua finalidade agronômica.

### 34.5. Integração com produtividade e fatores ambientais

A produtividade não depende exclusivamente da fertilidade do solo.

Por isso, a plataforma deverá permitir associar os resultados produtivos a informações ambientais e operacionais, como:

- Precipitação acumulada durante o ciclo.
- Distribuição das chuvas.
- Períodos de estiagem.
- Temperaturas máximas, mínimas e médias.
- Umidade relativa do ar.
- Radiação solar, quando disponível.
- Ocorrência de pragas e doenças.
- Problemas de implantação e desenvolvimento da cultura.
- Eventos climáticos extremos.
- Condições de colheita.

Essas informações deverão ser utilizadas para contextualizar o desempenho produtivo, evitando atribuir à fertilidade do solo efeitos que podem estar relacionados a outros fatores limitantes.

### 34.6. Comparação entre safras

O sistema deverá permitir comparar diferentes safras de um mesmo talhão.

A comparação poderá considerar:

- Produtividade obtida.
- Teores de nutrientes.
- Classificações de fertilidade.
- Quantidades de corretivos e fertilizantes aplicados.
- Culturas antecessoras.
- Condições climáticas.
- Sistema de manejo.
- Histórico de operações agrícolas.

As comparações deverão considerar diferenças entre cultivares, épocas de semeadura, condições climáticas, população de plantas e demais fatores que possam influenciar a produtividade.

O sistema deverá identificar essas diferenças sempre que os dados estiverem disponíveis.

### 34.7. Indicadores e análises futuras

A partir da integração dos dados, poderão ser desenvolvidos indicadores para apoiar a avaliação agronômica.

Entre as possibilidades estão:

- Evolução da produtividade por talhão.
- Evolução dos teores de nutrientes.
- Relação entre aplicações de fertilizantes e produtividade.
- Histórico de consumo de corretivos e fertilizantes.
- Comparação de desempenho entre safras.
- Identificação de talhões com limitações recorrentes.
- Acompanhamento da evolução da fertilidade ao longo dos anos.

Esses indicadores deverão apresentar a metodologia de cálculo, os dados utilizados e suas limitações.

A plataforma não deverá transformar relações estatísticas ou coincidências temporais em recomendações agronômicas automáticas sem validação técnica.

### 34.8. Identificação de limitações e inconsistências

O sistema deverá sinalizar situações que possam comprometer a análise integrada, incluindo:

- Ausência de dados de produtividade.
- Falta de registro de operações agrícolas.
- Análises de solo sem correspondência espacial adequada.
- Diferenças entre áreas amostradas e áreas efetivamente cultivadas.
- Alterações na identificação dos talhões.
- Dados climáticos incompletos.
- Unidades incompatíveis.
- Informações produtivas sem identificação da safra.

A ausência de informação deverá ser identificada como dado não disponível, nunca interpretada como valor zero.

### 34.9. Aplicação no planejamento agronômico

A integração deverá fornecer subsídios para o planejamento das safras seguintes.

O sistema poderá utilizar o histórico para contextualizar:

- Diagnóstico da fertilidade.
- Definição de prioridades de correção.
- Planejamento de adubação.
- Escolha de estratégias de manejo.
- Avaliação de resultados de intervenções anteriores.
- Identificação de áreas que necessitam de investigação adicional.

As recomendações deverão continuar condicionadas à compatibilidade dos dados, às matrizes de interpretação validadas e às condições específicas da área.

### 34.10. Princípio fundamental

O AGROINTEL Soil deverá tratar fertilidade, manejo, ambiente e produtividade como componentes interdependentes do sistema de produção.

A integração dessas informações deverá ampliar a capacidade de diagnóstico e planejamento, sem reduzir a produtividade a uma consequência isolada dos resultados laboratoriais.

O objetivo é construir um histórico agronômico confiável, capaz de apoiar decisões mais consistentes e permitir a avaliação documentada dos resultados obtidos em cada safra.

## 35. CRITÉRIOS PARA ASSOCIAÇÃO ENTRE ANÁLISES DE SOLO E SAFRAS AGRÍCOLAS

### 35.1. Objetivo

Estabelecer critérios técnicos e operacionais para relacionar análises de solo às respectivas safras agrícolas, garantindo que os resultados laboratoriais sejam utilizados de maneira coerente no diagnóstico da fertilidade e na avaliação histórica dos talhões.

A associação deverá considerar a relação temporal entre a coleta da amostra, as operações de manejo e o desenvolvimento das culturas.

O sistema deverá distinguir a associação administrativa de uma análise a determinada safra da sua utilização como representação técnica das condições do solo durante aquele ciclo produtivo.

### 35.2. Identificação da safra

Cada safra deverá possuir um registro próprio, contendo:

- Propriedade e talhão.
- Cultura implantada.
- Identificação da safra agrícola.
- Data de semeadura.
- Data de colheita.
- Área cultivada.
- Sistema de cultivo.
- Cultura antecessora.
- Produtividade obtida, quando disponível.

A identificação da safra deverá ser independente do ano civil.

Exemplo: a safra de milho segunda safra poderá ser identificada como 2026/2026, enquanto a safra de soja poderá ser identificada como 2026/2027, conforme o padrão de identificação adotado pelo sistema.

### 35.3. Critério temporal de associação

A data de coleta deverá ser o principal critério para posicionar uma análise na linha do tempo agrícola.

O sistema deverá classificar a relação temporal da análise com a safra:

**A. Análise pré-implantação**

Coleta realizada antes da semeadura e antes das operações de manejo destinadas à implantação da cultura.

Aplicação:
- Diagnóstico inicial da fertilidade.
- Planejamento da correção do solo.
- Planejamento da adubação.
- Caracterização das condições anteriores à implantação da cultura.

**B. Análise durante o ciclo**

Coleta realizada após a implantação da cultura e antes da colheita.

Aplicação:
- Acompanhamento das condições do solo.
- Investigação de possíveis limitações nutricionais.
- Avaliação de situações específicas de manejo.

A interpretação deverá considerar que a coleta ocorreu durante o ciclo e que os resultados podem refletir operações já realizadas.

**C. Análise pós-colheita**

Coleta realizada após a colheita e antes da implantação da cultura seguinte.

Aplicação:
- Avaliação das condições do solo após o ciclo produtivo.
- Acompanhamento da evolução da fertilidade.
- Planejamento da próxima safra.
- Avaliação histórica das operações realizadas.

**D. Análise sem vínculo temporal definido**

Coleta cuja relação com o calendário agrícola não possa ser estabelecida com segurança.

Aplicação:
- Manutenção no histórico do talhão.
- Consulta individual dos resultados.
- Associação posterior, caso novas informações sejam disponibilizadas.

A classificação temporal deverá ser determinada pelas datas efetivas dos eventos, e não apenas pelo ano de realização da análise.

### 35.4. Relação entre análise e operações de manejo

Além da data de coleta, o sistema deverá verificar a ocorrência de operações agrícolas próximas à amostragem.

Deverão ser considerados especialmente:

- Aplicação de calcário.
- Aplicação de gesso.
- Aplicação de fertilizantes.
- Adubação localizada na linha de semeadura.
- Adubação de cobertura.
- Incorporação de corretivos.
- Operações de preparo do solo.
- Implantação de plantas de cobertura.

Uma análise coletada antes de determinada operação poderá representar as condições anteriores à intervenção.

Uma análise coletada após a operação deverá ser identificada como posterior ao manejo, sem presumir que a alteração observada tenha sido causada exclusivamente por ele.

O sistema deverá registrar a sequência cronológica entre coleta e operação.

### 35.5. Critério de representatividade espacial

A associação entre análise e safra também dependerá da correspondência espacial entre a amostra e a área cultivada.

Deverão ser avaliados:

- Identificação do talhão.
- Localização dos pontos de coleta, quando disponível.
- Área representada pela amostra.
- Delimitação da área cultivada na safra.
- Alterações nos limites do talhão.
- Existência de zonas de manejo ou ambientes distintos.

Quando uma amostra representar apenas parte do talhão, o sistema deverá restringir sua associação à área correspondente.

Caso a área amostrada não possa ser identificada com segurança, a associação deverá receber um alerta de representatividade espacial.

### 35.6. Critério de compatibilidade analítica

Para utilizar análises em comparações temporais, o sistema deverá verificar:

- Correspondência do parâmetro analisado.
- Compatibilidade do método analítico.
- Compatibilidade das unidades.
- Compatibilidade da profundidade de coleta.
- Identificação do laboratório e do procedimento analítico, quando disponíveis.
- Compatibilidade das condições de amostragem.

Resultados obtidos por métodos diferentes não deverão ser comparados diretamente sem uma relação de equivalência tecnicamente validada.

Da mesma forma, análises de camadas distintas deverão permanecer identificadas separadamente.

### 35.7. Classificação do vínculo entre análise e safra

O sistema deverá utilizar quatro categorias de associação:

**1. Associação direta**

Quando a análise representar espacial e temporalmente as condições do solo antes ou durante a safra, com informações suficientes para estabelecer o vínculo.

**2. Associação contextual**

Quando a análise estiver relacionada ao período agrícola, mas houver limitações de representatividade, informações incompletas ou operações intermediárias que precisem ser consideradas.

**3. Associação histórica**

Quando a análise pertencer ao histórico do talhão, mas não representar diretamente as condições do solo durante a safra avaliada.

**4. Associação não determinada**

Quando não houver informações suficientes para estabelecer um vínculo confiável.

A categoria deverá ser acompanhada da justificativa e das informações que fundamentaram sua atribuição.

### 35.8. Regras para análises utilizadas em mais de uma safra

Uma análise poderá ser utilizada como referência histórica em diferentes safras, desde que o sistema identifique que se trata do mesmo resultado laboratorial.

Entretanto, a reutilização não deverá significar que a análise representa automaticamente as condições do solo em todos os ciclos posteriores.

O sistema deverá distinguir:

- Safra de referência da análise.
- Safras em que o resultado foi consultado.
- Data da coleta original.
- Operações realizadas após a coleta.
- Condições que limitam sua representatividade ao longo do tempo.

A reutilização deverá ser identificada como referência histórica, e não como uma nova análise.

### 35.9. Regras para comparação com produtividade

Para relacionar uma análise à produtividade de determinada safra, o sistema deverá verificar se a coleta ocorreu antes ou durante o período produtivo e se representa adequadamente a área cultivada.

Análises pós-colheita deverão ser utilizadas prioritariamente para avaliar o histórico do solo e subsidiar o planejamento de ciclos posteriores.

Uma análise pós-colheita não deverá ser apresentada automaticamente como diagnóstico inicial da safra que terminou.

A associação com produtividade deverá considerar também o histórico de manejo, as condições climáticas e outros fatores que possam influenciar o desempenho da cultura.

### 35.10. Registro da decisão de associação

Cada vínculo entre análise e safra deverá armazenar:

- Identificação da análise.
- Identificação da safra.
- Categoria de associação.
- Data da coleta.
- Data de semeadura e colheita, quando disponíveis.
- Operações agrícolas relevantes.
- Correspondência espacial.
- Compatibilidade analítica.
- Justificativa da associação.
- Alertas e limitações.
- Responsável pela associação, quando definida manualmente.

Associações automáticas deverão registrar os critérios utilizados. Alterações manuais deverão preservar o histórico da decisão.

### 35.11. Princípio fundamental

A associação entre análises de solo e safras deverá representar uma relação temporal e espacial tecnicamente justificável.

O AGROINTEL Soil não deverá considerar que uma análise representa determinada safra apenas pela proximidade das datas ou pela coincidência do ano civil.

A plataforma deverá preservar a diferença entre diagnóstico pré-implantação, acompanhamento durante o ciclo, avaliação pós-colheita e referência histórica.

O objetivo é garantir que as análises laboratoriais sejam utilizadas no contexto agrícola correto, evitando conclusões equivocadas sobre fertilidade, manejo e produtividade.

## 36. REGRAS AUTOMÁTICAS DE ASSOCIAÇÃO ENTRE ANÁLISES DE SOLO E SAFRAS

### 36.1. Objetivo

Definir as regras utilizadas pelo AGROINTEL Soil para identificar e sugerir automaticamente a qual safra agrícola uma análise de solo poderá ser associada.

O processo deverá utilizar informações temporais, espaciais, analíticas e de manejo, respeitando os critérios estabelecidos na Seção 35.

A automação deverá reduzir o trabalho de cadastro e organização dos dados, sem comprometer a rastreabilidade ou a confiabilidade das associações.

### 36.2. Dados necessários para a associação automática

O sistema deverá consultar as seguintes informações:

**Dados da análise:**
- Identificação da amostra.
- Propriedade e talhão.
- Data de coleta.
- Profundidade.
- Localização ou área representada.
- Parâmetros analisados.
- Métodos e unidades.
- Laboratório responsável.

**Dados da safra:**
- Identificação da safra.
- Cultura implantada.
- Data de semeadura.
- Data de colheita.
- Área cultivada.
- Identificação do talhão.
- Histórico de operações agrícolas.

A ausência de informações deverá ser identificada e considerada no processo de associação.

### 36.3. Regras de identificação do talhão

A primeira etapa deverá verificar a correspondência entre a amostra e o talhão.

Regras:

1. Se a amostra possuir vínculo válido com um talhão cadastrado, o sistema poderá utilizar esse vínculo como referência principal.
2. Se houver identificação espacial, deverá verificar a correspondência entre a localização da amostra e os limites do talhão.
3. Se os limites do talhão tiverem sido alterados, deverá verificar a correspondência histórica entre a área amostrada e a área cultivada.
4. Se houver divergência entre a identificação cadastrada e a localização geográfica, a associação deverá ser encaminhada para conferência.
5. Se não for possível identificar o talhão, nenhuma associação automática definitiva deverá ser realizada.

### 36.4. Regras de identificação temporal

Após identificar o talhão, o sistema deverá consultar o calendário agrícola e comparar a data de coleta com os períodos das safras cadastradas.

A associação deverá seguir esta lógica:

- Coleta anterior à semeadura: candidata a análise pré-implantação.
- Coleta entre semeadura e colheita: candidata a análise durante o ciclo.
- Coleta posterior à colheita e anterior à próxima semeadura: candidata a análise pós-colheita.
- Coleta fora de períodos suficientemente identificados: análise sem vínculo temporal definido.

O sistema deverá utilizar as datas efetivas cadastradas para cada safra, sem depender exclusivamente do ano civil.

Quando houver mais de uma safra candidata, a plataforma deverá avaliar a sequência dos ciclos e apresentar as possibilidades para conferência.

### 36.5. Regras relacionadas ao manejo

O sistema deverá consultar as operações agrícolas registradas entre a coleta e os eventos da safra.

Deverá identificar especialmente:

- Correções realizadas antes da coleta.
- Correções realizadas após a coleta.
- Adubações anteriores e posteriores à amostragem.
- Aplicações localizadas.
- Operações de incorporação.
- Mudanças no sistema de cultivo.

Essas informações deverão ajudar a determinar se a análise representa as condições anteriores ou posteriores a determinada intervenção.

A existência de uma operação entre duas análises não será suficiente para atribuir a ela, isoladamente, a causa de uma alteração nos resultados.

### 36.6. Sistema de confiança da associação

Cada sugestão automática deverá receber uma classificação de confiança.

A classificação deverá considerar cinco dimensões:

1. **Identificação espacial:** correspondência entre amostra, talhão e área cultivada.
2. **Identificação temporal:** disponibilidade e coerência das datas de coleta, semeadura e colheita.
3. **Histórico de manejo:** disponibilidade das operações agrícolas relevantes.
4. **Compatibilidade analítica:** correspondência entre métodos, unidades, parâmetros e profundidades, conforme a finalidade da associação.
5. **Completude dos registros:** disponibilidade das informações necessárias para justificar o vínculo.

A classificação será apresentada em três níveis:

**Alta confiança**

Quando a identificação do talhão e a sequência temporal estiverem bem estabelecidas, sem divergências relevantes para a finalidade da associação.

A associação poderá ser sugerida automaticamente e, quando os critérios obrigatórios forem atendidos, registrada conforme as regras de aprovação automática.

**Confiança intermediária**

Quando a associação for plausível, mas houver informações incompletas ou limitações que exijam conferência.

A sugestão deverá permanecer pendente de aprovação humana.

**Baixa confiança**

Quando houver ausência de informações essenciais, divergências espaciais, sobreposição de safras candidatas ou inconsistências temporais relevantes.

O sistema não deverá efetivar a associação automaticamente.

A classificação de confiança deverá possuir justificativa registrada. Não deverá ser apresentada como probabilidade estatística se não existir modelo estatístico validado que sustente esse significado.

### 36.7. Critérios impeditivos

Independentemente do nível de confiança calculado, determinadas condições deverão impedir a associação automática definitiva:

- Talhão não identificado.
- Data de coleta ausente ou inválida, quando necessária para determinar a posição temporal.
- Safras candidatas com períodos sobrepostos e sem possibilidade de distinção.
- Divergência espacial relevante não resolvida.
- Identificação de amostra duplicada ou inconsistente.
- Incompatibilidade que comprometa a finalidade pretendida da associação.

A plataforma poderá manter uma sugestão provisória, desde que apresente claramente a pendência e não utilize o vínculo como informação confirmada.

### 36.8. Separação entre associação e comparabilidade

O sistema deverá distinguir duas decisões independentes:

**Associação à safra:** determina a relação administrativa e temporal entre a análise e o ciclo agrícola.

**Comparabilidade técnica:** determina se os resultados podem ser utilizados em uma comparação direta com outras análises.

Uma análise poderá estar corretamente associada a uma safra, mas não ser tecnicamente comparável a outra análise.

Exemplo: duas análises podem pertencer ao mesmo talhão e estar associadas a safras consecutivas, mas apresentar profundidades ou métodos analíticos diferentes.

Nesse caso, o vínculo com as safras poderá ser mantido, enquanto a comparação direta deverá ser restringida ou acompanhada de alerta.

### 36.9. Fluxo operacional

O processo automático deverá seguir as seguintes etapas:

1. Receber ou cadastrar a análise.
2. Identificar propriedade e talhão.
3. Consultar o calendário das safras.
4. Comparar a data de coleta com os períodos agrícolas.
5. Consultar o histórico de manejo.
6. Verificar a correspondência espacial.
7. Avaliar a compatibilidade dos dados.
8. Identificar possíveis conflitos.
9. Classificar a confiança da associação.
10. Efetivar o vínculo quando os critérios permitirem ou encaminhar para conferência humana.
11. Registrar a decisão e sua justificativa.

### 36.10. Registro e rastreabilidade

O sistema deverá armazenar:

- Identificação da análise.
- Identificação da safra sugerida.
- Categoria de associação.
- Resultado da avaliação de confiança.
- Informações utilizadas na decisão.
- Critérios atendidos e não atendidos.
- Alertas identificados.
- Data e hora do processamento.
- Versão das regras utilizadas.
- Situação da associação.
- Responsável pela aprovação, quando aplicável.

Alterações posteriores deverão preservar o registro anterior e a justificativa da mudança.

### 36.11. Estados da associação

Cada vínculo deverá possuir um estado operacional:

- **Pendente:** sugestão ainda não confirmada.
- **Confirmada automaticamente:** vínculo efetivado conforme critérios previamente aprovados.
- **Confirmada manualmente:** vínculo aprovado por usuário autorizado.
- **Rejeitada:** sugestão considerada incorreta.
- **Revisão necessária:** vínculo anteriormente estabelecido que precisa ser reavaliado diante de novas informações.

### 36.12. Princípio fundamental

A automação deverá facilitar a organização dos dados, mas não substituir a avaliação da qualidade das informações.

O AGROINTEL Soil deverá permitir associações automáticas somente quando existirem elementos suficientes para justificar a decisão.

A confiança da associação, a comparabilidade dos resultados e a qualidade da interpretação agronômica deverão permanecer como dimensões distintas do sistema.

## 37. ESTRUTURA DO BANCO DE DADOS PARA RELACIONAMENTO ENTRE ANÁLISES, SAFRAS E OPERAÇÕES AGRÍCOLAS

### 37.1. Objetivo

Definir a estrutura de armazenamento necessária para relacionar análises de solo, safras agrícolas, resultados laboratoriais e operações de manejo.

A estrutura deverá permitir consultas históricas, comparações temporais e integração entre informações agronômicas, preservando a integridade dos registros e a rastreabilidade das decisões.

O banco de dados deverá ser organizado de maneira relacional, utilizando identificadores únicos e relacionamentos entre as entidades.

### 37.2. Estruturas existentes

A implementação deverá aproveitar as seguintes tabelas já existentes no AGROINTEL Soil:

- **propriedades:** cadastro das propriedades rurais.
- **talhoes:** cadastro das áreas de cultivo vinculadas às propriedades.
- **amostras:** cadastro das amostras de solo vinculadas aos talhões.

Essas estruturas deverão ser preservadas.

Novas funcionalidades deverão ser incorporadas por meio de novas tabelas e alterações controladas, evitando perda de dados e incompatibilidade com as versões anteriores da aplicação.

### 37.3. Cadastro de safras

Deverá ser criada uma tabela denominada `safras`.

Campos previstos:

| Campo | Finalidade |
|---|---|
| id | Identificador único da safra |
| talhao_id | Identificação do talhão |
| identificacao | Nome ou código da safra |
| cultura | Cultura implantada |
| cultivar_hibrido | Cultivar ou híbrido utilizado |
| data_semeadura | Data de implantação |
| data_colheita | Data de colheita |
| area_cultivada | Área efetivamente cultivada |
| sistema_cultivo | Sistema de cultivo |
| cultura_antecessora | Cultura anterior |
| produtividade | Produtividade obtida |
| unidade_produtividade | Unidade de medida |
| observacoes | Informações complementares |

Cada safra deverá estar vinculada a um talhão.

O cadastro deverá permitir mais de uma safra ao longo do histórico de um mesmo talhão.

### 37.4. Relacionamento entre análises e safras

Deverá ser criada uma tabela intermediária denominada `analise_safra`.

Essa tabela será responsável por registrar os vínculos entre amostras e safras.

Campos previstos:

| Campo | Finalidade |
|---|---|
| id | Identificador do vínculo |
| amostra_id | Identificação da amostra |
| safra_id | Identificação da safra |
| categoria_associacao | Pré-implantação, durante o ciclo, pós-colheita ou não determinada |
| tipo_vinculo | Direto, contextual, histórico ou não determinado |
| confianca | Alta, intermediária ou baixa |
| situacao | Pendente, confirmada automaticamente, confirmada manualmente, rejeitada ou revisão necessária |
| justificativa | Motivo da associação |
| data_processamento | Data do processamento |
| versao_regras | Versão das regras utilizadas |
| responsavel_aprovacao | Usuário responsável pela aprovação, quando aplicável |

O relacionamento deverá permitir que uma análise seja utilizada como referência histórica em mais de uma safra, sem duplicar o registro original.

A tabela também deverá preservar a distinção entre associação administrativa e comparabilidade técnica.

### 37.5. Cadastro de operações agrícolas

Deverá ser criada uma tabela denominada `operacoes_agricolas`.

Campos previstos:

| Campo | Finalidade |
|---|---|
| id | Identificador da operação |
| talhao_id | Talhão relacionado |
| safra_id | Safra relacionada, quando aplicável |
| tipo_operacao | Categoria da operação |
| descricao | Descrição da atividade |
| data_operacao | Data de realização |
| produto_insumo | Produto ou insumo utilizado |
| dose_quantidade | Quantidade aplicada ou utilizada |
| unidade | Unidade de medida |
| area_aplicada | Área efetivamente abrangida |
| forma_aplicacao | Forma de aplicação |
| observacoes | Informações complementares |

A tabela deverá contemplar operações como:

- Calagem.
- Gessagem.
- Adubação de base.
- Adubação de cobertura.
- Aplicação de micronutrientes.
- Semeadura.
- Colheita.
- Implantação de plantas de cobertura.
- Operações de preparo e conservação do solo.

O cadastro deverá permitir registrar operações que não estejam vinculadas diretamente a uma safra, quando necessário.

### 37.6. Cadastro de resultados de produtividade

A produtividade deverá ser registrada de forma estruturada, evitando depender exclusivamente de campos textuais dentro do cadastro da safra.

Poderá ser criada uma tabela denominada `resultados_produtividade`.

Campos previstos:

| Campo | Finalidade |
|---|---|
| id | Identificador do registro |
| safra_id | Safra relacionada |
| data_registro | Data do registro |
| produtividade | Valor obtido |
| unidade | Unidade de medida |
| umidade_graos | Umidade informada, quando disponível |
| area_colhida | Área efetivamente colhida |
| origem_dado | Origem da informação |
| observacoes | Informações complementares |

A estrutura deverá permitir registrar resultados de produtividade de diferentes origens, como pesagem, relatório de colheita ou informação fornecida pelo produtor.

Quando houver mais de um registro para a mesma safra, o sistema deverá identificar sua finalidade e evitar duplicidade na consolidação dos resultados.

### 37.7. Histórico e rastreabilidade dos vínculos

As associações entre análises e safras deverão possuir histórico próprio.

Deverá ser prevista uma estrutura denominada `historico_associacoes`, contendo:

- Identificação do vínculo.
- Situação anterior.
- Nova situação.
- Data e hora da alteração.
- Responsável pela alteração.
- Justificativa.
- Versão das regras aplicadas.

A alteração ou rejeição de uma associação não deverá apagar seu histórico.

### 37.8. Integridade e relacionamentos

A estrutura deverá utilizar chaves primárias e estrangeiras para garantir a consistência dos registros.

Relacionamentos principais:

- Uma propriedade poderá possuir vários talhões.
- Um talhão poderá possuir várias amostras.
- Um talhão poderá possuir várias safras.
- Uma amostra poderá possuir vários vínculos históricos com safras.
- Uma safra poderá estar relacionada a várias amostras.
- Um talhão poderá possuir várias operações agrícolas.
- Uma safra poderá possuir várias operações agrícolas.
- Uma safra poderá possuir um ou mais registros de produtividade, conforme a origem e a finalidade dos dados.

O sistema deverá impedir referências a propriedades, talhões, amostras ou safras inexistentes.

### 37.9. Regras de armazenamento

Deverão ser observadas as seguintes regras:

1. Não duplicar análises para associá-las a diferentes safras.
2. Não sobrescrever resultados laboratoriais originais.
3. Preservar valores e unidades originais.
4. Registrar a origem das informações.
5. Identificar campos não informados como ausentes, e não como zero.
6. Registrar alterações relevantes.
7. Preservar vínculos históricos rejeitados ou substituídos.
8. Utilizar datas em formato padronizado.
9. Registrar unidades de medida explicitamente.
10. Permitir expansão futura sem comprometer os registros existentes.

### 37.10. Implementação no SQLite

A primeira implementação deverá utilizar o SQLite já adotado pelo AGROINTEL Soil.

As novas tabelas deverão ser criadas por meio de comandos de criação controlados, com verificação de existência, evitando recriar estruturas já cadastradas.

As alterações deverão ser realizadas preferencialmente por migrações de banco de dados versionadas.

Antes de cada alteração estrutural, deverá ser realizada uma cópia de segurança do banco de dados.

A implementação deverá preservar a compatibilidade com as funcionalidades já existentes de cadastro de propriedades, talhões e amostras.

### 37.11. Expansão futura

A estrutura deverá permitir incorporar posteriormente:

- Resultados laboratoriais individuais.
- Histórico de fertilidade por parâmetro.
- Dados meteorológicos associados às safras.
- Informações geográficas.
- Produtividade por zona de manejo.
- Custos de produção.
- Indicadores de eficiência de uso de nutrientes.
- Comparações entre propriedades e talhões.

A inclusão dessas funcionalidades deverá respeitar os princípios de rastreabilidade, integridade e separação entre dados originais e informações calculadas.

### 37.12. Princípio fundamental

O banco de dados deverá representar corretamente as relações entre propriedade, talhão, amostra, safra, operação agrícola e produtividade.

A estrutura deverá permitir que o AGROINTEL Soil evolua de um sistema de armazenamento de análises laboratoriais para uma plataforma de acompanhamento agronômico longitudinal.

A integridade dos dados existentes deverá ser preservada durante todas as etapas de expansão.

## 38. MODELO DE DADOS E REGRAS DE INTEGRIDADE PARA RESULTADOS LABORATORIAIS

### 38.1. Objetivo

Definir a estrutura de armazenamento dos resultados individuais obtidos em análises laboratoriais, permitindo que o AGROINTEL Soil registre, consulte, valide e interprete os dados sem perder suas características originais.

Cada resultado deverá estar vinculado à respectiva amostra e ao parâmetro analisado, preservando informações sobre método analítico, unidade, laboratório, origem e condições de obtenção.

### 38.2. Separação entre amostra, parâmetro e resultado

O sistema deverá tratar três entidades de forma independente:

**Amostra:** representa o material coletado em campo e encaminhado para análise.

**Parâmetro:** representa a característica que será determinada, como fósforo, potássio, cálcio, magnésio, pH ou teor de argila.

**Resultado:** representa o valor efetivamente informado pelo laboratório ou obtido por processamento documentado do sistema.

Essa separação permitirá que uma mesma amostra contenha diversos resultados e que um mesmo parâmetro seja analisado por diferentes métodos.

### 38.3. Cadastro de parâmetros laboratoriais

Deverá ser criada uma tabela denominada `parametros`.

Campos previstos:

| Campo | Finalidade |
|---|---|
| id | Identificador único |
| nome | Nome padronizado do parâmetro |
| sigla | Sigla utilizada |
| grupo | Grupo de classificação |
| matriz | Material ao qual o parâmetro se aplica |
| descricao | Descrição técnica |
| unidade_referencia | Unidade de referência, quando definida |
| ativo | Indica disponibilidade no sistema |

Exemplos de parâmetros:

- Fósforo disponível.
- Potássio.
- Cálcio.
- Magnésio.
- Alumínio.
- pH.
- Matéria orgânica.
- Argila.
- Silte.
- Areia.

Parâmetros com significados ou métodos distintos não deverão ser tratados como equivalentes apenas por possuírem nomes semelhantes.

### 38.4. Cadastro de métodos analíticos

Deverá ser criada uma tabela denominada `metodos_analiticos`.

Campos previstos:

| Campo | Finalidade |
|---|---|
| id | Identificador único |
| parametro_id | Parâmetro relacionado |
| nome_metodo | Nome do método analítico |
| sigla_metodo | Sigla ou identificação |
| matriz | Matriz de aplicação |
| descricao | Descrição técnica |
| referencia_metodologica | Norma ou publicação de referência |
| observacoes | Informações complementares |
| ativo | Situação do método |

O relacionamento entre parâmetro e método deverá permitir múltiplos métodos para um mesmo parâmetro.

Exemplo: o fósforo poderá possuir métodos de determinação distintos, como Mehlich-1 e resina.

Os critérios de interpretação deverão permanecer vinculados ao método correspondente.

### 38.5. Cadastro de unidades

Deverá ser criada uma tabela denominada `unidades_medida`.

Campos previstos:

| Campo | Finalidade |
|---|---|
| id | Identificador único |
| simbolo | Símbolo da unidade |
| nome | Nome completo |
| dimensao | Grandeza ou natureza da unidade |
| descricao | Descrição |
| ativo | Situação da unidade |

Exemplos:

- mg/dm³.
- cmolc/dm³.
- g/kg.
- %.
- mmolc/dm³.

O sistema deverá preservar a unidade original informada pelo laboratório.

Conversões deverão utilizar exclusivamente regras cadastradas e tecnicamente validadas, conforme a política definida na Seção 24.

### 38.6. Cadastro de resultados laboratoriais

Deverá ser criada uma tabela denominada `resultados_laboratoriais`.

Campos previstos:

| Campo | Finalidade |
|---|---|
| id | Identificador único |
| amostra_id | Amostra relacionada |
| parametro_id | Parâmetro analisado |
| metodo_id | Método utilizado, quando identificado |
| unidade_id | Unidade do resultado |
| valor_original | Valor informado na origem |
| valor_numerico | Valor numérico interpretado pelo sistema, quando aplicável |
| origem_resultado | Laboratório, AGROINTEL ou outra origem identificada |
| laboratorio | Laboratório responsável, quando disponível |
| data_resultado | Data de emissão ou disponibilização |
| observacoes | Informações complementares |

O valor original deverá ser preservado exatamente conforme o registro de origem, incluindo sua representação e precisão.

Quando o resultado não puder ser convertido com segurança para um valor numérico, o sistema deverá manter o conteúdo original e impedir sua utilização em cálculos incompatíveis.

### 38.7. Resultados calculados pelo AGROINTEL

Resultados calculados deverão ser armazenados de maneira distinta dos resultados laboratoriais.

Cada resultado calculado deverá registrar:

- Parâmetro calculado.
- Valor obtido.
- Unidade.
- Fórmula utilizada.
- Resultados de origem.
- Data e hora do cálculo.
- Versão do algoritmo.
- Situação de validação.
- Observações.

O sistema deverá permitir rastrear cada cálculo até os dados originais utilizados.

Resultados calculados não deverão substituir os valores informados pelo laboratório.

### 38.8. Regras de integridade

O sistema deverá aplicar as seguintes regras:

1. Todo resultado laboratorial deverá estar associado a uma amostra existente.
2. Todo resultado deverá identificar o parâmetro correspondente.
3. Método e unidade deverão ser registrados sempre que conhecidos.
4. A ausência de método deverá ser identificada explicitamente.
5. A ausência de resultado não poderá ser interpretada como zero.
6. Valores negativos ou fora de faixas esperadas deverão gerar alertas de controle de qualidade, sem exclusão automática.
7. Resultados duplicados deverão ser identificados para conferência.
8. Resultados de matrizes diferentes não deverão compartilhar critérios de interpretação sem validação específica.
9. Resultados originais deverão permanecer preservados.
10. Alterações deverão manter histórico e identificação de sua origem.

### 38.9. Controle de compatibilidade analítica

Antes de utilizar um resultado em qualquer interpretação, o sistema deverá verificar:

- Compatibilidade entre parâmetro e método.
- Compatibilidade entre método e matriz.
- Unidade de medida.
- Profundidade da amostra, quando aplicável.
- Condições exigidas pela matriz de interpretação.
- Integridade do valor numérico.

Quando algum requisito não for atendido, o resultado poderá permanecer armazenado, mas sua utilização no processamento deverá ser restringida ou sinalizada.

### 38.10. Relacionamento com o motor de interpretação

O motor de interpretação deverá consultar os resultados laboratoriais por meio dos identificadores padronizados de parâmetros, métodos e unidades.

A classificação agronômica deverá utilizar somente resultados compatíveis com os critérios da matriz de interpretação selecionada.

No caso do fósforo definido no escopo inicial, deverão ser verificados:

- Parâmetro: fósforo disponível.
- Método: Mehlich-1.
- Unidade: mg/dm³.
- Matriz: solo.
- Profundidade: 0–20 cm.
- Teor de argila associado.
- Sistema hídrico: sequeiro.
- Matriz de interpretação e respectiva versão.

Resultados incompatíveis não deverão receber classificação automática baseada nessa matriz.

### 38.11. Expansão futura

A estrutura deverá permitir incorporar:

- Novos parâmetros laboratoriais.
- Novos métodos analíticos.
- Novas unidades.
- Outras matrizes de análise.
- Resultados de análises físicas e biológicas.
- Análises de tecido vegetal.
- Análises de água.
- Análises de fertilizantes e corretivos.
- Resultados especializados e de pesquisa.

A expansão não deverá alterar retroativamente o significado dos registros anteriores.

### 38.12. Princípio fundamental

Os resultados laboratoriais constituem a base documental do diagnóstico agronômico.

O AGROINTEL Soil deverá preservar sua integridade, identificar suas condições de obtenção e separar claramente os dados originais dos resultados calculados e das interpretações produzidas pelo sistema.

A confiabilidade das recomendações futuras dependerá da qualidade e da rastreabilidade dessas informações.

## 39. VALIDAÇÃO, CONTROLE DE QUALIDADE E TRATAMENTO DE INCONSISTÊNCIAS NOS RESULTADOS LABORATORIAIS

### 39.1. Objetivo

Estabelecer procedimentos para verificar a integridade, consistência e compatibilidade dos resultados laboratoriais cadastrados ou importados pelo AGROINTEL Soil.

O sistema deverá identificar informações ausentes, possíveis erros de transcrição, incompatibilidades analíticas, valores suspeitos e divergências entre registros.

O controle de qualidade deverá ocorrer antes da utilização dos resultados pelo motor de interpretação agronômica.

### 39.2. Etapas de validação

A validação deverá ser dividida em etapas:

1. Verificação da identificação da amostra.
2. Verificação da identificação do parâmetro.
3. Verificação do método analítico.
4. Verificação da unidade de medida.
5. Verificação do formato e da consistência do valor.
6. Verificação da profundidade de coleta.
7. Verificação da compatibilidade com a matriz de interpretação.
8. Identificação de duplicidades e divergências.
9. Definição da situação do resultado.

Cada etapa deverá registrar os problemas encontrados e as verificações realizadas.

### 39.3. Validação de campos obrigatórios

O sistema deverá verificar a presença das informações necessárias para identificar corretamente cada resultado.

Deverão ser considerados:

- Amostra relacionada.
- Parâmetro analisado.
- Valor original.
- Unidade, quando informada.
- Método, quando identificado.
- Matriz analisada.
- Profundidade, quando aplicável.
- Origem do resultado.

A ausência de informações não deverá provocar exclusão automática do registro.

O sistema deverá identificar quais campos estão ausentes e restringir somente as operações que dependam dessas informações.

### 39.4. Validação de valores numéricos

Os resultados deverão passar por verificações de formato e consistência numérica.

O sistema deverá identificar:

- Valores não numéricos em parâmetros quantitativos.
- Separadores decimais inconsistentes.
- Valores vazios.
- Valores negativos.
- Valores extremamente elevados ou reduzidos.
- Precisão numérica incompatível com o formato recebido.
- Possíveis erros de transcrição.

Valores suspeitos não deverão ser corrigidos ou excluídos automaticamente.

A validação deverá considerar o parâmetro, método, unidade e contexto analítico antes de classificar um resultado como inconsistente.

### 39.5. Faixas de verificação

O sistema poderá utilizar faixas de verificação para identificar valores que mereçam atenção.

Essas faixas deverão ser cadastradas separadamente dos limites das classes agronômicas.

Deverá existir distinção entre:

**Limite de validação:** utilizado para identificar valores que podem estar incorretos ou exigir conferência.

**Limite de interpretação:** utilizado para classificar agronomicamente um resultado conforme uma referência técnica.

Um valor fora da faixa de verificação não deverá ser considerado automaticamente inválido.

Os limites de validação deverão possuir referência, justificativa, parâmetro, método, unidade e versão.

### 39.6. Verificação de unidades

O sistema deverá verificar se a unidade informada corresponde ao parâmetro e ao método analítico.

Deverá identificar:

- Unidade ausente.
- Unidade desconhecida.
- Unidade incompatível com o parâmetro.
- Unidade diferente da exigida pela matriz de interpretação.
- Possibilidade de conversão por regra validada.

Conversões somente poderão ocorrer quando houver regra técnica cadastrada e aprovada.

O valor e a unidade originais deverão permanecer preservados.

### 39.7. Verificação de métodos analíticos

O sistema deverá verificar se o método informado é compatível com o parâmetro e a matriz analisada.

Quando o método não estiver identificado, o resultado deverá receber um alerta específico.

O usuário poderá:

- Manter o resultado com método desconhecido.
- Informar manualmente o método, quando possuir documentação.
- Consultar o laboratório responsável.
- Restringir o resultado para interpretação.
- Excluir o registro da utilização operacional, preservando seu histórico.

O sistema não deverá presumir métodos com base apenas no nome do parâmetro ou na unidade.

### 39.8. Verificação de profundidade

Para resultados relacionados ao solo, a profundidade deverá ser registrada conforme a informação original da amostra.

O sistema deverá identificar:

- Profundidade inicial e final ausentes.
- Profundidade final inferior ou igual à inicial.
- Camadas com identificação inconsistente.
- Diferenças de profundidade em comparações temporais.
- Incompatibilidade entre a profundidade da amostra e a exigida pela matriz de interpretação.

Resultados obtidos em camadas diferentes não deverão ser tratados como diretamente equivalentes.

### 39.9. Identificação de duplicidades

O sistema deverá procurar possíveis duplicidades considerando:

- Identificação da amostra.
- Parâmetro.
- Método.
- Unidade.
- Valor.
- Laboratório.
- Data do resultado.

A identificação de registros semelhantes deverá gerar um alerta para conferência.

Resultados duplicados não deverão ser excluídos automaticamente, pois podem representar repetições analíticas, determinações distintas ou reemissões de laudos.

O sistema deverá permitir identificar a origem e a finalidade de cada registro.

### 39.10. Verificação de consistência entre parâmetros

Quando houver relações técnicas entre diferentes resultados, o sistema poderá realizar verificações complementares.

Exemplos:

- Soma das frações granulométricas de argila, silte e areia.
- Relações entre indicadores de fertilidade.
- Compatibilidade entre resultados e respectivas unidades.
- Consistência entre valores originais e indicadores calculados.

Essas verificações deverão utilizar critérios específicos para cada conjunto de parâmetros.

No caso da análise granulométrica, a soma das frações deverá ser avaliada considerando a precisão dos resultados e a metodologia utilizada.

Divergências deverão gerar alertas, sem modificar automaticamente os valores originais.

### 39.11. Classificação das inconsistências

As ocorrências identificadas deverão ser classificadas conforme sua gravidade.

**Informativa:** ausência de informação complementar que não impede necessariamente a utilização do resultado.

**Atenção:** condição que exige conferência, mas não invalida automaticamente o registro.

**Restritiva:** incompatibilidade que impede a utilização do resultado em determinado cálculo ou interpretação.

**Crítica:** inconsistência que compromete a identificação ou a integridade do registro e exige intervenção antes de sua utilização.

Cada ocorrência deverá apresentar uma descrição objetiva e indicar qual procedimento é necessário.

### 39.12. Situação operacional dos resultados

Cada resultado deverá possuir uma situação de controle de qualidade:

- **Pendente de validação:** ainda não passou pelas verificações necessárias.
- **Validado:** atende aos critérios exigidos para a finalidade avaliada.
- **Validado com ressalvas:** pode ser utilizado em determinadas operações, desde que os alertas sejam respeitados.
- **Restrito:** não pode ser utilizado em determinadas interpretações ou cálculos.
- **Em revisão:** aguarda conferência ou correção documentada.

A situação deverá ser independente da classificação agronômica.

Um resultado poderá estar validado quanto à integridade do registro, mas ainda não possuir uma matriz de interpretação aplicável.

### 39.13. Correção de inconsistências

Quando uma inconsistência for identificada, o sistema deverá permitir sua análise e correção por usuário autorizado.

Toda correção deverá registrar:

- Valor ou informação original.
- Informação corrigida.
- Justificativa.
- Responsável pela alteração.
- Data e hora.
- Origem da correção.
- Documento comprobatório, quando disponível.

A correção deverá preservar o registro original e permitir a recuperação do histórico.

Nenhum resultado laboratorial deverá ser modificado silenciosamente.

### 39.14. Integração com a importação de laudos

O controle de qualidade deverá ser aplicado aos resultados obtidos por importação automática, importação assistida ou cadastro manual.

A importação automática somente poderá ser concluída quando os critérios mínimos de confiança e consistência forem atendidos.

Resultados com dúvidas, campos essenciais ausentes ou incompatibilidades deverão ser encaminhados para conferência humana.

O sistema deverá registrar os alertas identificados durante a extração e a validação.

### 39.15. Integração com o motor de interpretação

Antes de classificar um resultado agronomicamente, o motor deverá verificar sua situação de controle de qualidade e sua compatibilidade com a matriz selecionada.

Resultados restritos ou incompatíveis não deverão ser utilizados em classificações automáticas.

Resultados validados com ressalvas poderão ser utilizados somente quando as condições específicas da interpretação permitirem.

O sistema deverá apresentar os alertas relevantes junto ao diagnóstico.

### 39.16. Histórico das validações

Cada processamento deverá registrar:

- Resultado avaliado.
- Verificações realizadas.
- Inconsistências identificadas.
- Classificação das ocorrências.
- Situação atribuída.
- Data e hora.
- Versão das regras de validação.
- Responsável pela revisão, quando aplicável.

A reavaliação de um resultado após atualização das regras deverá gerar um novo registro de processamento, preservando o histórico anterior.

### 39.17. Princípio fundamental

O controle de qualidade deverá proteger a integridade dos dados sem descartar informações potencialmente úteis.

O AGROINTEL Soil deverá distinguir erros confirmados, valores suspeitos, informações ausentes e limitações de interpretação.

Nenhuma correção ou exclusão deverá ocorrer sem rastreabilidade.

A utilização dos resultados deverá depender de sua compatibilidade com a finalidade agronômica pretendida, e não apenas da existência de um valor numérico.

## 40. FLUXO COMPLETO DE PROCESSAMENTO DE UM LAUDO DE ANÁLISE DE SOLO

### 40.1. Objetivo

Definir o fluxo operacional completo para processamento de laudos de análise de solo no AGROINTEL Soil, integrando importação, identificação, validação, armazenamento, interpretação e apresentação dos resultados.

O processo deverá garantir que os dados sejam tratados de maneira organizada, rastreável e tecnicamente compatível com as finalidades de cada análise.

### 40.2. Visão geral do processamento

O processamento de um laudo deverá seguir uma sequência estruturada:

1. Recebimento do documento.
2. Identificação do formato do arquivo.
3. Extração das informações.
4. Identificação da propriedade, talhão e amostra.
5. Identificação dos parâmetros laboratoriais.
6. Identificação de métodos e unidades.
7. Verificação da profundidade e da matriz analisada.
8. Validação e controle de qualidade.
9. Conferência humana, quando necessária.
10. Armazenamento dos resultados.
11. Associação com o histórico agronômico e a safra.
12. Seleção da matriz de interpretação.
13. Processamento do diagnóstico.
14. Apresentação dos resultados e alertas.
15. Registro do processamento e disponibilização do relatório.

### 40.3. Recebimento do documento

O usuário deverá poder inserir um laudo por meio das modalidades de importação definidas na Seção 19:

- PDF com texto selecionável.
- PDF digitalizado.
- Arquivo Excel.
- Cadastro manual.
- Outros formatos incorporados futuramente.

O arquivo original deverá ser preservado.

No momento do recebimento, o sistema deverá registrar:

- Nome original do arquivo.
- Formato.
- Data e hora da importação.
- Usuário responsável.
- Modalidade de importação.
- Laboratório identificado, quando disponível.
- Identificação da propriedade e do talhão, quando disponíveis.

### 40.4. Identificação do formato e extração

Após o recebimento, o sistema deverá identificar o tipo de arquivo e selecionar o procedimento de extração adequado.

Para documentos PDF com texto, deverá ser priorizada a extração direta do conteúdo.

Para documentos digitalizados, poderá ser utilizado reconhecimento óptico de caracteres (OCR).

Para planilhas, o sistema deverá identificar abas, cabeçalhos, colunas e estruturas de dados.

O cadastro manual deverá disponibilizar campos padronizados para inserção das informações.

A extração deverá preservar a estrutura original sempre que possível, evitando interpretar isoladamente valores que dependam de cabeçalhos, notas ou identificação de amostras.

### 40.5. Identificação e mapeamento dos parâmetros

Após a extração, o sistema deverá identificar os parâmetros presentes no documento e relacioná-los ao catálogo padronizado do AGROINTEL Soil.

O mapeamento deverá considerar:

- Nome apresentado pelo laboratório.
- Sigla utilizada.
- Descrição do parâmetro.
- Matriz analisada.
- Método analítico.
- Unidade de medida.

O sistema poderá utilizar modelos específicos de importação por laboratório, permitindo reconhecer layouts e nomenclaturas recorrentes.

Quando não houver correspondência segura, o parâmetro deverá permanecer pendente de identificação.

Não deverá ocorrer associação automática baseada exclusivamente em semelhança textual.

### 40.6. Verificação da identificação da amostra

O sistema deverá identificar a qual amostra pertence cada conjunto de resultados.

Deverão ser verificados:

- Código da amostra.
- Propriedade.
- Talhão.
- Identificação do ponto ou área amostrada.
- Data de coleta.
- Profundidade.
- Laboratório responsável.

Caso o documento contenha várias amostras, cada conjunto de resultados deverá ser separado e vinculado corretamente.

Se houver dúvida sobre a identificação, o sistema deverá encaminhar o documento para conferência humana.

### 40.7. Validação e controle de qualidade

Os dados extraídos deverão passar pelos procedimentos estabelecidos na Seção 39.

O sistema deverá verificar:

- Campos obrigatórios.
- Valores numéricos.
- Unidades.
- Métodos analíticos.
- Profundidades.
- Duplicidades.
- Consistência entre parâmetros.
- Compatibilidade com a matriz analisada.

As inconsistências deverão ser classificadas conforme sua gravidade.

Resultados com problemas deverão permanecer identificados, sem correção ou exclusão automática.

### 40.8. Conferência humana e aprovação

Quando a extração apresentar dúvidas ou inconsistências, o sistema deverá disponibilizar uma tela de conferência.

Essa tela deverá apresentar:

- Documento original.
- Informações extraídas.
- Parâmetros identificados.
- Valores e unidades.
- Métodos reconhecidos.
- Alertas de validação.
- Campos que necessitam de confirmação.

O usuário deverá poder corrigir o mapeamento, informar dados ausentes ou rejeitar uma interpretação incorreta do documento.

As correções deverão ser registradas com identificação do responsável e justificativa.

A importação automática deverá ser permitida somente quando os critérios mínimos de confiança, identificação e consistência forem atendidos.

### 40.9. Armazenamento dos resultados

Após a aprovação, os resultados deverão ser armazenados nas estruturas definidas na Seção 38.

O armazenamento deverá preservar:

- Arquivo original.
- Dados extraídos.
- Valores originais.
- Unidades.
- Métodos.
- Parâmetros.
- Laboratório.
- Amostra relacionada.
- Origem dos dados.
- Situação de validação.
- Histórico de correções.

Resultados calculados pelo AGROINTEL deverão permanecer separados dos resultados fornecidos pelo laboratório.

A gravação dos dados deverá ocorrer de maneira transacional, evitando que uma falha deixe o laudo parcialmente importado sem registro da situação.

### 40.10. Associação ao histórico agronômico

Após o armazenamento, o sistema poderá sugerir a associação da análise ao histórico do talhão e às safras correspondentes.

Deverão ser aplicados os critérios das Seções 35 e 36.

A associação deverá considerar:

- Identificação do talhão.
- Data de coleta.
- Período das safras.
- Profundidade.
- Representatividade espacial.
- Operações agrícolas.
- Histórico de manejo.

A associação poderá ser automática, pendente de aprovação ou não determinada.

A análise deverá permanecer armazenada mesmo quando não for possível estabelecer uma associação com determinada safra.

### 40.11. Seleção da matriz de interpretação

O motor de interpretação deverá identificar quais matrizes técnicas podem ser aplicadas aos resultados.

A seleção deverá considerar:

- Parâmetro.
- Método analítico.
- Unidade.
- Matriz.
- Profundidade.
- Sistema de cultivo.
- Condição hídrica.
- Teor de argila ou outro indicador exigido.
- Situação de validação da matriz.

Somente matrizes tecnicamente aprovadas para utilização operacional poderão produzir classificações automáticas definitivas.

Matrizes em elaboração ou pendentes de validação poderão ser utilizadas em ambiente de pesquisa ou simulação, desde que identificadas claramente como não validadas.

### 40.12. Processamento do diagnóstico

Após verificar a compatibilidade dos dados, o motor determinístico deverá executar os cálculos e classificações previstos na matriz selecionada.

Na primeira versão operacional, o processamento prioritário será a interpretação do fósforo extraído por Mehlich-1, conforme o escopo definido anteriormente.

O processamento deverá registrar:

- Dados de entrada.
- Matriz utilizada.
- Versão da matriz.
- Critérios aplicados.
- Fórmulas utilizadas, quando existentes.
- Resultado obtido.
- Alertas e limitações.
- Data e hora do processamento.

O sistema deverá manter separadas a classificação do parâmetro, o diagnóstico agronômico e a recomendação de manejo.

### 40.13. Apresentação dos resultados

O resultado deverá ser apresentado em uma interface organizada, contendo:

**Identificação:**
- Propriedade.
- Talhão.
- Amostra.
- Laboratório.
- Data de coleta.
- Profundidade.

**Resultado laboratorial:**
- Parâmetro.
- Valor original.
- Unidade.
- Método.
- Situação de validação.

**Diagnóstico:**
- Classe de interpretação.
- Matriz utilizada.
- Versão da matriz.
- Critérios aplicados.
- Explicação técnica.

**Alertas:**
- Dados ausentes.
- Incompatibilidades.
- Limitações da interpretação.
- Necessidade de conferência.

**Histórico:**
- Análises anteriores.
- Comparações temporais compatíveis.
- Operações agrícolas relacionadas.
- Safras associadas.

### 40.14. Geração e armazenamento de relatórios

O sistema deverá permitir gerar relatórios técnicos contendo as informações processadas.

Os relatórios deverão identificar:

- Propriedade e talhão.
- Amostra analisada.
- Laboratório.
- Resultados originais.
- Métodos e unidades.
- Situação da validação.
- Diagnóstico produzido.
- Referências técnicas.
- Versões das matrizes.
- Alertas e limitações.
- Data de geração.

Os relatórios deverão preservar a distinção entre dados laboratoriais, cálculos do sistema e interpretações agronômicas.

A emissão de documentos com recomendações profissionais deverá respeitar as exigências legais e de responsabilidade técnica aplicáveis.

### 40.15. Tratamento de falhas

O sistema deverá prever falhas em todas as etapas do processamento.

Exemplos:

- Arquivo corrompido.
- Documento ilegível.
- Falha de OCR.
- Parâmetro não identificado.
- Unidade desconhecida.
- Amostra não localizada.
- Inconsistência numérica.
- Ausência de matriz compatível.
- Falha durante o armazenamento.
- Erro durante o processamento do diagnóstico.

As falhas deverão ser registradas com descrição e indicação da etapa em que ocorreram.

O sistema deverá permitir retomar o processamento após a resolução do problema, evitando duplicação de registros.

### 40.16. Rastreabilidade do processamento

Cada laudo deverá possuir um histórico de processamento.

Esse histórico deverá registrar:

- Identificação do documento.
- Etapas executadas.
- Dados extraídos.
- Alterações realizadas.
- Validações efetuadas.
- Aprovações humanas.
- Resultados armazenados.
- Diagnósticos produzidos.
- Versões das regras e matrizes.
- Falhas ocorridas.

O processamento de um mesmo documento em uma nova versão das regras deverá gerar um novo registro, preservando os resultados anteriores.

### 40.17. Princípio fundamental

O processamento de laudos deverá funcionar como uma sequência controlada de identificação, validação, armazenamento e interpretação.

Nenhum resultado deverá chegar ao diagnóstico agronômico sem que sua origem, unidade, método e compatibilidade tenham sido avaliados.

O AGROINTEL Soil deverá preservar o documento original e permitir rastrear cada informação até sua origem.

O objetivo é garantir que os diagnósticos produzidos sejam auditáveis, reproduzíveis e fundamentados em dados tecnicamente compatíveis.

## 41. ARQUITETURA DOS MÓDULOS FUNCIONAIS DO AGROINTEL SOIL

### 41.1. Objetivo

Definir a organização funcional do AGROINTEL Soil em módulos independentes e integrados, estabelecendo as responsabilidades de cada componente da plataforma.

A arquitetura deverá permitir o desenvolvimento progressivo do sistema, evitando que todas as funcionalidades dependam de uma única estrutura de código.

Cada módulo deverá possuir responsabilidades específicas, compartilhar informações por meio de estruturas padronizadas e respeitar as regras de integridade e rastreabilidade definidas neste documento.

### 41.2. Princípios da arquitetura modular

A organização deverá seguir os seguintes princípios:

1. Separação de responsabilidades: cada módulo deverá executar funções específicas.
2. Integração controlada: os módulos deverão compartilhar dados por meio de interfaces e relacionamentos definidos.
3. Independência funcional: alterações em um módulo deverão causar o mínimo possível de impacto nos demais.
4. Reutilização: funcionalidades comuns deverão poder ser utilizadas por diferentes módulos.
5. Rastreabilidade: operações relevantes deverão possuir registros de origem e processamento.
6. Expansibilidade: novos módulos poderão ser incorporados sem reconstruir toda a plataforma.
7. Integridade: os módulos deverão respeitar as regras de armazenamento e validação.
8. Segurança: o acesso às informações deverá respeitar as permissões de cada usuário.

### 41.3. Módulo de propriedades e talhões

**Responsabilidade:** administrar o cadastro e a identificação das unidades produtivas.

Funcionalidades:

- Cadastro de propriedades.
- Cadastro de produtores.
- Cadastro de talhões.
- Identificação de áreas cultivadas.
- Registro de características dos talhões.
- Histórico de alterações cadastrais.
- Associação com amostras, safras e operações agrícolas.

Esse módulo será a referência principal para a organização espacial e administrativa das informações.

### 41.4. Módulo de amostragem e análises de solo

**Responsabilidade:** administrar as amostras coletadas e os documentos laboratoriais relacionados.

Funcionalidades:

- Cadastro de amostras.
- Identificação de pontos e áreas amostradas.
- Registro de profundidades.
- Identificação de laboratórios.
- Armazenamento dos laudos originais.
- Histórico de coletas.
- Associação entre amostras e talhões.
- Consulta de análises anteriores.

Esse módulo deverá preservar a relação entre a amostra física, o documento laboratorial e os resultados registrados.

### 41.5. Módulo de importação de laudos

**Responsabilidade:** receber documentos e transformar suas informações em registros estruturados.

Funcionalidades:

- Importação de arquivos PDF.
- Importação de documentos digitalizados.
- Reconhecimento óptico de caracteres (OCR).
- Importação de planilhas.
- Cadastro manual.
- Identificação de laboratórios.
- Mapeamento de parâmetros.
- Reconhecimento de unidades e métodos.
- Conferência assistida.
- Registro das etapas de importação.

Esse módulo deverá funcionar de maneira independente do motor de interpretação, entregando dados estruturados para validação e armazenamento.

### 41.6. Módulo de catálogo laboratorial

**Responsabilidade:** manter a padronização dos parâmetros, métodos, unidades e matrizes analisadas.

Funcionalidades:

- Cadastro de parâmetros.
- Cadastro de métodos analíticos.
- Cadastro de unidades.
- Cadastro de matrizes.
- Associação entre parâmetros e métodos.
- Administração de regras de conversão.
- Controle de nomenclaturas e siglas.
- Versionamento das estruturas técnicas.

O catálogo deverá funcionar como referência central para os módulos de importação, validação e interpretação.

### 41.7. Módulo de controle de qualidade

**Responsabilidade:** avaliar a integridade e a compatibilidade dos dados antes de sua utilização.

Funcionalidades:

- Verificação de campos obrigatórios.
- Validação de valores numéricos.
- Verificação de unidades.
- Identificação de métodos desconhecidos.
- Verificação de profundidades.
- Identificação de duplicidades.
- Verificação de consistência entre parâmetros.
- Classificação de inconsistências.
- Registro de correções.
- Histórico das validações.

Esse módulo deverá disponibilizar os resultados das verificações aos demais componentes, sem modificar silenciosamente os dados originais.

### 41.8. Módulo de histórico agronômico

**Responsabilidade:** organizar as informações relacionadas à evolução das atividades agrícolas por propriedade e talhão.

Funcionalidades:

- Cadastro de safras.
- Registro de culturas.
- Registro de semeadura e colheita.
- Histórico de operações agrícolas.
- Registro de corretivos e fertilizantes.
- Registro de produtividade.
- Associação entre análises e safras.
- Comparação entre ciclos produtivos.

Esse módulo deverá integrar as informações laboratoriais ao histórico de manejo e produção.

### 41.9. Módulo de dados ambientais e geográficos

**Responsabilidade:** armazenar informações ambientais e espaciais que auxiliem na contextualização dos diagnósticos.

Funcionalidades:

- Cadastro de coordenadas.
- Delimitação de propriedades e talhões.
- Localização de pontos amostrais.
- Registro de altitude e relevo.
- Integração com dados meteorológicos.
- Histórico de precipitação e temperatura.
- Registro de outras variáveis ambientais.
- Integração futura com sensoriamento remoto e geoprocessamento.

Esse módulo deverá considerar a origem, a resolução espacial, o período e a qualidade dos dados utilizados.

### 41.10. Módulo de matrizes de interpretação

**Responsabilidade:** administrar as referências técnicas utilizadas para classificar os resultados laboratoriais.

Funcionalidades:

- Cadastro de matrizes de interpretação.
- Cadastro de classes e intervalos.
- Definição das condições de aplicação.
- Associação com métodos e unidades.
- Controle de profundidade.
- Identificação de sistemas de cultivo.
- Versionamento das matrizes.
- Controle de aprovação técnica.
- Ativação e desativação de matrizes.

O módulo deverá impedir que matrizes pendentes de validação sejam utilizadas como referências definitivas em operações automáticas.

### 41.11. Módulo de processamento agronômico

**Responsabilidade:** executar os cálculos e as interpretações determinísticas definidos pelas referências técnicas.

Funcionalidades:

- Identificação dos dados compatíveis.
- Seleção da matriz aplicável.
- Classificação dos resultados.
- Cálculo de indicadores.
- Aplicação de fórmulas validadas.
- Registro das variáveis utilizadas.
- Identificação de limitações.
- Geração de diagnósticos.
- Registro das versões dos algoritmos.

Esse módulo deverá operar independentemente de qualquer serviço de inteligência artificial.

As recomendações de correção e adubação deverão ser incorporadas progressivamente, somente após a definição e validação de seus critérios técnicos.

### 41.12. Módulo de inteligência artificial

**Responsabilidade:** oferecer recursos complementares de interpretação, comunicação e apoio à análise agronômica.

Possíveis funcionalidades futuras:

- Explicação de resultados laboratoriais.
- Elaboração de resumos técnicos.
- Identificação de informações relevantes no histórico.
- Apoio à interpretação de relatórios.
- Consulta em linguagem natural.
- Organização de informações agronômicas.
- Auxílio na elaboração de relatórios.

A inteligência artificial não deverá substituir os cálculos determinísticos nem alterar os dados originais.

Toda informação gerada deverá ser identificada como conteúdo produzido por IA, com possibilidade de conferência e rastreamento das fontes utilizadas.

### 41.13. Módulo de relatórios e visualização

**Responsabilidade:** apresentar os dados e resultados processados em formatos acessíveis ao usuário.

Funcionalidades:

- Painel geral da propriedade.
- Painel individual dos talhões.
- Visualização de análises laboratoriais.
- Apresentação de diagnósticos.
- Gráficos de evolução temporal.
- Comparação entre safras.
- Exibição de alertas.
- Geração de relatórios em PDF.
- Exportação de dados estruturados.

Os relatórios deverão preservar a identificação das fontes, dos métodos, das matrizes e das versões utilizadas.

### 41.14. Módulo de usuários e permissões

**Responsabilidade:** administrar o acesso à plataforma e as permissões de utilização.

Funcionalidades:

- Cadastro de usuários.
- Autenticação.
- Controle de acesso.
- Definição de permissões.
- Identificação dos responsáveis por operações.
- Histórico de atividades.
- Proteção de informações das propriedades.

A estrutura deverá permitir diferentes níveis de acesso, como administrador, técnico, colaborador e usuário de consulta.

A implementação deverá considerar a proteção de dados pessoais e comerciais, observando a legislação aplicável.

### 41.15. Integração entre os módulos

Os módulos deverão operar de maneira integrada, seguindo um fluxo lógico de informações:

1. O módulo de propriedades e talhões identifica a unidade produtiva.
2. O módulo de amostragem registra a coleta.
3. O módulo de importação recebe e extrai o laudo.
4. O catálogo laboratorial padroniza parâmetros, métodos e unidades.
5. O módulo de controle de qualidade verifica os dados.
6. O banco de dados armazena os resultados validados.
7. O histórico agronômico relaciona análises, safras e operações.
8. O módulo de matrizes identifica os critérios técnicos aplicáveis.
9. O processamento agronômico executa as classificações e cálculos.
10. Os módulos de visualização e relatórios apresentam os resultados.

A inteligência artificial poderá atuar como camada complementar, utilizando informações disponibilizadas pelos módulos autorizados.

### 41.16. Arquitetura de implementação inicial

A primeira versão deverá utilizar uma arquitetura modular dentro de uma única aplicação.

O objetivo será desenvolver os componentes de maneira organizada, sem introduzir prematuramente complexidade de infraestrutura.

A implementação inicial poderá utilizar:

- Python como linguagem principal.
- Streamlit como interface web.
- SQLite como banco de dados.
- Pandas para manipulação de dados.
- Bibliotecas específicas para leitura de PDFs, planilhas e OCR, conforme a necessidade.

A organização do código deverá separar interface, regras de negócio, acesso ao banco de dados e processamento agronômico.

A evolução para uma arquitetura com serviços independentes ou banco de dados centralizado poderá ocorrer quando o volume de dados, a quantidade de usuários ou as necessidades de integração justificarem essa mudança.

### 41.17. Ordem de desenvolvimento dos módulos

O desenvolvimento deverá ocorrer progressivamente, priorizando a construção de uma base funcional.

**Etapa 1 — Estrutura básica**
- Propriedades e talhões.
- Amostras de solo.
- Banco de dados.
- Catálogo laboratorial.
- Cadastro manual de resultados.

**Etapa 2 — Processamento de análises**
- Importação de laudos.
- Controle de qualidade.
- Armazenamento estruturado.
- Matrizes de interpretação.
- Classificação de fósforo.

**Etapa 3 — Histórico agronômico**
- Cadastro de safras.
- Operações agrícolas.
- Produtividade.
- Associação entre análises e safras.
- Histórico temporal.

**Etapa 4 — Diagnóstico e relatórios**
- Painéis de interpretação.
- Comparações históricas.
- Relatórios técnicos.
- Alertas e indicadores.

**Etapa 5 — Expansão**
- Dados meteorológicos.
- Geoprocessamento.
- Novas culturas.
- Novos parâmetros.
- Recomendações de manejo.
- Inteligência artificial.

A ordem poderá ser ajustada conforme a validação técnica e as necessidades identificadas durante o desenvolvimento.

### 41.18. Princípio fundamental

O AGROINTEL Soil deverá ser desenvolvido como uma plataforma modular, na qual cada componente possua responsabilidades definidas e possa evoluir sem comprometer a integridade do sistema.

A arquitetura inicial deverá privilegiar simplicidade, organização e confiabilidade, permitindo que funcionalidades mais avançadas sejam incorporadas conforme a maturidade do projeto.

O objetivo é construir uma plataforma tecnicamente consistente, expansível e adequada à evolução da inteligência agronômica aplicada.

# 42. ORGANIZAÇÃO DOS ARQUIVOS, PASTAS E COMPONENTES DO CÓDIGO-FONTE

## 42.1. Objetivo

Definir uma estrutura padronizada para organizar os arquivos, módulos, componentes e recursos do AGROINTEL Soil, permitindo que o sistema cresça de maneira organizada, modular e sustentável.

A organização deverá facilitar:

- A manutenção e evolução do código.
- A separação entre interface, banco de dados e regras agronômicas.
- A identificação de erros e inconsistências.
- A realização de testes independentes.
- A inclusão de novos módulos e funcionalidades.
- A preservação dos dados e das versões anteriores.
- A colaboração entre desenvolvedores e ferramentas de apoio.

A estrutura deverá acompanhar o crescimento do sistema, evitando a concentração de todas as funcionalidades em um único arquivo.

## 42.2. Princípio de organização modular

O AGROINTEL Soil será desenvolvido em módulos independentes, com responsabilidades bem definidas.

Cada módulo deverá executar uma função específica e comunicar-se com os demais por meio de interfaces e funções previamente estabelecidas.

A organização deverá respeitar as seguintes separações:

1. **Interface:** apresentação das telas e interação com o usuário.
2. **Banco de dados:** armazenamento, consulta e atualização dos registros.
3. **Modelos de dados:** definição das entidades e estruturas utilizadas pelo sistema.
4. **Serviços:** execução de operações e processos internos.
5. **Motor agronômico:** cálculos, classificações e interpretações determinísticas.
6. **Importação:** leitura e processamento de documentos laboratoriais.
7. **Validação:** verificação da integridade e consistência dos dados.
8. **Relatórios:** organização e apresentação dos resultados.
9. **Testes:** verificação do funcionamento dos componentes.

Essa separação deverá reduzir dependências desnecessárias e permitir que cada parte seja desenvolvida e testada individualmente.

## 42.3. Estrutura proposta de diretórios

A estrutura inicial de desenvolvimento deverá seguir o modelo abaixo:

```text
AGROINTEL_SOIL/
│
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── .venv/
│
├── config/
│   └── settings.py
│
├── database/
│   ├── connection.py
│   ├── initialization.py
│   ├── schema.sql
│   └── migrations/
│
├── models/
│   ├── propriedade.py
│   ├── talhao.py
│   ├── amostra.py
│   ├── resultado.py
│   └── safra.py
│
├── modules/
│   ├── propriedades/
│   ├── talhoes/
│   ├── amostras/
│   ├── analises_solo/
│   ├── importacao/
│   ├── historico_agronomico/
│   └── relatorios/
│
├── services/
│   ├── propriedade_service.py
│   ├── talhao_service.py
│   ├── amostra_service.py
│   └── resultado_service.py
│
├── agronomy/
│   ├── phosphorus/
│   ├── fertility/
│   ├── calculations/
│   └── interpretation/
│
├── validation/
│   ├── data_validation.py
│   ├── unit_validation.py
│   └── analytical_method_validation.py
│
├── imports/
│   ├── pdf_reader.py
│   ├── excel_reader.py
│   ├── ocr_reader.py
│   └── laboratory_templates/
│
├── reports/
│
├── tests/
│
├── data/
│   ├── uploads/
│   ├── processed/
│   └── backups/
│
├── documentation/
│
└── logs/
```

A estrutura representa uma organização planejada. Nem todos os diretórios e arquivos precisarão ser criados imediatamente. Sua implementação ocorrerá gradualmente, conforme os módulos forem desenvolvidos.

## 42.4. Arquivo principal da aplicação

O arquivo `app.py` será responsável por iniciar a aplicação Streamlit e organizar a navegação entre os módulos.

Suas responsabilidades deverão incluir:

- Configuração inicial da aplicação.
- Apresentação do painel principal.
- Organização do menu de navegação.
- Carregamento das páginas e módulos.
- Controle geral da navegação.

O arquivo principal não deverá concentrar cálculos agronômicos, consultas complexas ao banco de dados ou regras de interpretação.

Essas responsabilidades deverão ser transferidas para os módulos correspondentes à medida que o projeto evoluir.

## 42.5. Diretório de configuração

O diretório `config/` armazenará as configurações gerais do sistema.

O arquivo `settings.py` poderá reunir:

- Nome e versão da aplicação.
- Caminhos dos arquivos.
- Configurações do banco de dados.
- Parâmetros gerais de funcionamento.
- Preferências de apresentação.
- Configurações de processamento.

Informações sensíveis, como senhas e credenciais de serviços externos, não deverão ser inseridas diretamente no código-fonte.

## 42.6. Diretório do banco de dados

O diretório `database/` será responsável pela comunicação e organização do armazenamento persistente.

Seus componentes deverão contemplar:

- `connection.py`: abertura e gerenciamento das conexões com o SQLite.
- `initialization.py`: criação e verificação da estrutura inicial do banco.
- `schema.sql`: definição das tabelas e relacionamentos.
- `migrations/`: arquivos de atualização da estrutura do banco ao longo do desenvolvimento.

O banco de dados principal, inicialmente denominado `agrointel.db`, deverá permanecer preservado durante a evolução do projeto.

Alterações na estrutura das tabelas deverão ser realizadas por procedimentos controlados, evitando exclusões ou modificações que provoquem perda de informações.

## 42.7. Diretório de modelos de dados

O diretório `models/` reunirá as definições das principais entidades do sistema.

Exemplos:

- Propriedades.
- Talhões.
- Amostras de solo.
- Resultados laboratoriais.
- Safras agrícolas.

Os modelos deverão representar as estruturas de dados utilizadas pelo sistema e auxiliar na padronização das informações.

A definição dos modelos deverá acompanhar a evolução do banco de dados, mantendo coerência entre as entidades e seus relacionamentos.

## 42.8. Diretório de módulos funcionais

O diretório `modules/` concentrará as funcionalidades apresentadas ao usuário.

Cada módulo deverá possuir responsabilidade específica.

Exemplos:

- `propriedades/`: cadastro e consulta de propriedades.
- `talhoes/`: cadastro e gerenciamento de talhões.
- `amostras/`: identificação e gerenciamento das amostras.
- `analises_solo/`: apresentação e gerenciamento dos resultados laboratoriais.
- `importacao/`: importação e conferência de laudos.
- `historico_agronomico/`: acompanhamento das safras e operações agrícolas.
- `relatorios/`: apresentação dos diagnósticos e documentos gerados.

Cada módulo poderá conter seus próprios arquivos de interface, formulários e componentes auxiliares.

## 42.9. Diretório de serviços

O diretório `services/` concentrará operações utilizadas pelos módulos funcionais.

Exemplos:

- Cadastro de propriedades.
- Atualização de talhões.
- Registro de amostras.
- Consulta de resultados.
- Associação entre análises e safras.

Os serviços deverão intermediar as operações entre a interface e o banco de dados.

Essa organização evita que cada tela implemente diretamente suas próprias regras de armazenamento, reduzindo duplicações e facilitando a manutenção.

## 42.10. Diretório de inteligência agronômica

O diretório `agronomy/` será responsável por armazenar os mecanismos de cálculo e interpretação agronômica.

Sua organização deverá permitir a inclusão de diferentes áreas de conhecimento.

Exemplos:

- `phosphorus/`: interpretação e processamento de fósforo.
- `fertility/`: indicadores e avaliações de fertilidade.
- `calculations/`: cálculos agronômicos determinísticos.
- `interpretation/`: aplicação das matrizes e critérios técnicos aprovados.

As regras agronômicas deverão permanecer separadas da interface visual.

Cada cálculo deverá possuir identificação da fórmula, dados de entrada, unidades, condições de aplicação, referência técnica e versão da regra utilizada.

Nenhuma matriz ou recomendação pendente de validação deverá ser utilizada como regra operacional definitiva.

## 42.11. Diretório de validação

O diretório `validation/` reunirá procedimentos de verificação dos dados.

Deverá contemplar:

- Validação de campos obrigatórios.
- Verificação de unidades.
- Compatibilidade entre métodos analíticos e critérios de interpretação.
- Verificação de profundidades.
- Identificação de valores incompatíveis.
- Identificação de duplicidades.
- Verificação de consistência dos registros.

A validação deverá ser executada antes que os dados sejam utilizados pelo motor agronômico.

## 42.12. Diretório de importação

O diretório `imports/` reunirá os mecanismos responsáveis pela leitura e extração de informações de documentos externos.

Deverá contemplar:

- Leitura de PDF com texto.
- Leitura de planilhas Excel.
- Processamento de documentos digitalizados por OCR.
- Modelos de identificação de layouts laboratoriais.
- Mapeamento de parâmetros, unidades e métodos.
- Encaminhamento de informações para conferência e validação.

A importação deverá preservar o documento original e manter o histórico de processamento.

## 42.13. Diretórios de documentos e dados

Os diretórios destinados aos documentos deverão ser organizados de acordo com suas finalidades.

- `data/uploads/`: documentos originais recebidos, como laudos laboratoriais.
- `data/processed/`: arquivos processados e resultados intermediários.
- `data/backups/`: cópias de segurança dos dados.
- `reports/`: relatórios e documentos produzidos pelo sistema.
- `documentation/`: documentação técnica e registros de desenvolvimento.
- `logs/`: registros de execução, erros e eventos relevantes.

O armazenamento dos arquivos deverá manter relação identificável com os registros do banco de dados.

Os documentos originais não deverão ser substituídos por versões processadas.

## 42.14. Diretório de testes

O diretório `tests/` reunirá os testes de funcionamento do sistema.

Deverão ser desenvolvidos testes para:

- Cadastro e consulta de propriedades.
- Cadastro e consulta de talhões.
- Registro de amostras.
- Armazenamento de resultados laboratoriais.
- Validação de unidades e métodos.
- Cálculos agronômicos.
- Classificação de parâmetros.
- Importação de documentos.
- Integridade dos relacionamentos do banco de dados.

Os testes deverão utilizar dados controlados, preferencialmente separados dos registros reais de produção.

## 42.15. Controle de dependências e versões

O arquivo `requirements.txt` deverá registrar as bibliotecas Python utilizadas pelo projeto e suas respectivas versões.

Isso permitirá reproduzir o ambiente de desenvolvimento e facilitar futuras instalações em outros computadores.

O diretório `.venv/` deverá permanecer isolado e não deverá ser incluído no controle de versões.

O arquivo `.gitignore` deverá impedir que arquivos temporários, ambientes virtuais, bancos de dados locais, credenciais e outros arquivos não destinados ao repositório sejam incluídos indevidamente.

O controle de versões do código poderá ser realizado com Git, permitindo registrar alterações, recuperar versões anteriores e acompanhar a evolução do projeto.

## 42.16. Estratégia de implementação gradual

A estrutura proposta não deverá ser implementada integralmente de uma só vez.

A migração ocorrerá conforme a necessidade de cada funcionalidade.

A sequência planejada será:

1. Preservar o `app.py` e o banco de dados existentes.
2. Separar as configurações gerais.
3. Organizar a conexão e a inicialização do banco.
4. Transferir gradualmente os cadastros para módulos específicos.
5. Criar os serviços de comunicação com o banco.
6. Implementar os módulos de análises laboratoriais.
7. Desenvolver o diretório de validação.
8. Implementar o motor agronômico.
9. Integrar importação e geração de relatórios.
10. Ampliar os testes e o controle de versões.

Cada etapa deverá ser testada antes da continuidade.

## 42.17. Regras de preservação e segurança durante a reorganização

A reorganização do código não deverá comprometer os dados já cadastrados.

Deverão ser observadas as seguintes regras:

- Não excluir o banco de dados existente para recriá-lo sem necessidade.
- Não substituir arquivos funcionais sem manter uma cópia recuperável.
- Não alterar nomes ou estruturas de tabelas sem avaliar os relacionamentos existentes.
- Realizar cópias de segurança antes de mudanças estruturais.
- Testar cada alteração antes de substituir a versão funcional.
- Registrar mudanças relevantes na documentação.
- Manter separados os dados de teste e os dados reais.
- Evitar armazenar documentos ou arquivos desnecessários dentro do código-fonte.

## 42.18. Resultado esperado

A organização proposta deverá transformar o AGROINTEL Soil em uma aplicação modular, preparada para expansão e manutenção.

A estrutura permitirá desenvolver novas funcionalidades sem concentrar todas as operações em um único arquivo, mantendo a separação entre interface, armazenamento, validação e inteligência agronômica.

A implementação será progressiva, preservando o funcionamento já alcançado e permitindo que o sistema evolua de maneira controlada, documentada e tecnicamente rastreável.

# 43. ESTRATÉGIA DE VERSIONAMENTO, BACKUPS E RECUPERAÇÃO DO SISTEMA

## 43.1. Objetivo

Definir procedimentos para preservar o código-fonte, os bancos de dados, os documentos laboratoriais e os demais arquivos do AGROINTEL Soil durante o desenvolvimento e sua futura utilização operacional.

A estratégia deverá permitir:

- Recuperar versões anteriores do código.
- Evitar perda de informações armazenadas.
- Identificar alterações realizadas no sistema.
- Restaurar o funcionamento após falhas.
- Preservar documentos e registros originais.
- Testar atualizações sem comprometer a versão funcional.
- Manter histórico das alterações técnicas e agronômicas.

## 43.2. Separação entre código, dados e documentos

O sistema deverá tratar código-fonte, banco de dados e documentos como elementos distintos.

**Código-fonte:** arquivos Python, configurações, interfaces, serviços, testes e demais componentes de desenvolvimento.

**Banco de dados:** registros de propriedades, talhões, amostras, análises laboratoriais, safras e histórico agronômico.

**Documentos:** laudos originais, arquivos importados, relatórios, documentos técnicos e arquivos auxiliares.

Essa separação é fundamental porque cada elemento exige procedimentos específicos de versionamento, cópia de segurança e recuperação.

## 43.3. Versionamento do código-fonte

O controle de versões deverá ser realizado preferencialmente por meio do Git.

O Git permitirá registrar alterações no código, identificar versões anteriores e recuperar arquivos quando uma atualização apresentar problemas.

O repositório deverá acompanhar:

- Arquivos Python.
- Arquivos de configuração não sensíveis.
- Documentação técnica.
- Scripts de criação e atualização do banco.
- Testes automatizados.
- Arquivos necessários para reproduzir o ambiente.

O histórico de versões deverá registrar, sempre que possível:

- Identificação da alteração.
- Data da modificação.
- Responsável.
- Objetivo da mudança.
- Funcionalidades afetadas.
- Resultado dos testes.

## 43.4. Política de identificação de versões

O AGROINTEL Soil deverá utilizar um padrão de identificação de versões.

Como referência, poderá ser adotado o formato:

`MAJOR.MINOR.PATCH`

Exemplo:

- `0.1.0`: primeira versão funcional de desenvolvimento.
- `0.2.0`: inclusão de novas funcionalidades.
- `0.2.1`: correção de erros sem alteração significativa das funcionalidades.
- `1.0.0`: primeira versão considerada estável para uso operacional.

A numeração deverá acompanhar a evolução real do sistema.

Alterações no motor agronômico também deverão possuir identificação própria, independente da versão geral da aplicação.

## 43.5. Preservação do banco de dados

O banco SQLite deverá receber tratamento específico, pois contém informações que não podem ser recuperadas simplesmente restaurando o código-fonte.

O arquivo `agrointel.db` deverá ser preservado durante atualizações da aplicação.

Antes de alterações estruturais, deverá ser realizada uma cópia de segurança.

As atualizações das tabelas deverão ocorrer por procedimentos controlados, com registro das alterações e possibilidade de recuperação.

O sistema não deverá apagar e recriar automaticamente o banco de dados durante sua inicialização.

## 43.6. Estratégia de backups

O AGROINTEL Soil deverá possuir uma rotina de cópias de segurança que contemple:

1. Banco de dados principal.
2. Documentos laboratoriais originais.
3. Arquivos importados e processados que precisem ser preservados.
4. Relatórios técnicos relevantes.
5. Documentação e configurações necessárias para recuperação.

Os backups deverão ser identificados por data e horário de criação.

Exemplo de identificação:

`backup_agrointel_2026-12-23_2200.db`

A frequência das cópias deverá acompanhar o volume de utilização e a importância dos dados.

Durante o desenvolvimento, recomenda-se realizar uma cópia antes de alterações estruturais e manter cópias periódicas adicionais.

## 43.7. Armazenamento e redundância

As cópias de segurança não deverão permanecer exclusivamente no mesmo dispositivo em que está armazenado o sistema principal.

A estratégia deverá prever:

- Cópia local em diretório separado.
- Cópia em dispositivo externo.
- Cópia remota ou armazenamento em nuvem, quando disponível.
- Verificação periódica da integridade dos arquivos.

A sincronização em nuvem, isoladamente, não deverá ser considerada substituta de um backup independente, pois alterações indevidas e exclusões podem ser sincronizadas.

O acesso aos backups deverá ser controlado para evitar exposição de informações de propriedades, produtores e documentos técnicos.

## 43.8. Recuperação do sistema

O procedimento de recuperação deverá considerar diferentes tipos de falha.

**Falha no código-fonte:**
- Identificar a versão funcional anterior.
- Recuperar os arquivos pelo controle de versões ou por cópia de segurança.
- Executar os testes necessários antes de retomar a utilização.

**Falha no banco de dados:**
- Interromper operações que possam agravar a inconsistência.
- Preservar uma cópia do arquivo danificado para investigação.
- Identificar o backup íntegro mais recente.
- Restaurar a cópia em ambiente controlado.
- Verificar registros, relacionamentos e integridade do banco.

**Perda de documentos:**
- Identificar os arquivos afetados.
- Recuperar os documentos a partir das cópias disponíveis.
- Conferir a associação entre documentos e registros do sistema.

**Falha após atualização:**
- Identificar a alteração responsável.
- Avaliar a compatibilidade entre código e banco de dados.
- Reverter a versão da aplicação quando necessário.
- Restaurar o banco somente quando a integridade dos dados exigir e houver uma cópia compatível.

## 43.9. Testes de recuperação

A existência de um backup não garante que ele poderá ser restaurado corretamente.

Por esse motivo, deverão ser realizados testes periódicos de recuperação.

Esses testes deverão verificar:

- Se os arquivos de backup estão íntegros.
- Se o banco pode ser aberto.
- Se os registros estão presentes.
- Se os relacionamentos continuam funcionando.
- Se os documentos preservam sua integridade.
- Se a aplicação consegue operar com os dados restaurados.

Sempre que possível, os testes deverão ocorrer em ambiente separado do sistema principal.

## 43.10. Proteção de dados durante o desenvolvimento

Durante o desenvolvimento, deverão ser adotadas medidas para evitar alterações acidentais nos dados.

Entre elas:

- Utilização de dados fictícios para testes.
- Separação entre ambiente de desenvolvimento e ambiente operacional.
- Cópias de segurança antes de mudanças estruturais.
- Controle de acesso aos arquivos.
- Proibição de exclusões automáticas sem confirmação.
- Registro de operações importantes.
- Preservação dos documentos originais.

Os dados reais de propriedades e produtores deverão receber proteção adequada, especialmente quando o sistema passar a armazenar informações comerciais e documentos particulares.

## 43.11. Histórico de alterações agronômicas

Além do versionamento do código, o AGROINTEL Soil deverá manter histórico específico das alterações realizadas nas regras agronômicas.

Cada matriz, fórmula ou critério de interpretação deverá possuir:

- Identificação.
- Número de versão.
- Data de criação.
- Data de aprovação.
- Referência técnica.
- Responsável pela revisão.
- Justificativa da alteração.
- Condições de aplicação.
- Situação de validação.

Uma atualização de matriz não deverá modificar silenciosamente diagnósticos históricos.

O sistema deverá permitir identificar qual versão da regra foi utilizada em cada processamento.

## 43.12. Registro de eventos e erros

O sistema deverá manter registros técnicos de eventos relevantes.

Os registros poderão incluir:

- Inicialização e encerramento da aplicação.
- Importações realizadas.
- Falhas de processamento.
- Erros de conexão com o banco.
- Alterações estruturais.
- Geração de relatórios.
- Operações de backup e recuperação.

Os registros não deverão armazenar senhas, credenciais ou informações sensíveis desnecessárias.

## 43.13. Estratégia de implementação

A implementação deverá ocorrer progressivamente:

1. Preservar o banco de dados atual.
2. Criar uma rotina inicial de backup.
3. Configurar o Git para versionamento do código.
4. Criar o arquivo `.gitignore`.
5. Registrar versões funcionais do sistema.
6. Implementar procedimentos controlados de atualização do banco.
7. Organizar os backups de documentos e relatórios.
8. Criar testes de recuperação.
9. Implementar registros de eventos e erros.
10. Estabelecer uma rotina periódica de verificação.

## 43.14. Resultado esperado

A estratégia deverá garantir maior segurança e confiabilidade durante o desenvolvimento e a utilização do AGROINTEL Soil.

O versionamento permitirá recuperar o código, enquanto os backups protegerão os dados e documentos armazenados.

O histórico independente das regras agronômicas garantirá rastreabilidade das interpretações realizadas, permitindo identificar quais critérios técnicos foram aplicados em cada diagnóstico.

A preservação das informações deverá ser considerada requisito permanente da arquitetura, e não uma funcionalidade secundária.

# 44. GESTÃO DE USUÁRIOS, RESPONSABILIDADES E PERMISSÕES

## 44.1. Objetivo

Definir a estrutura de usuários, responsabilidades e permissões do AGROINTEL Soil, estabelecendo regras para controlar o acesso às informações, às funcionalidades e às operações realizadas na plataforma.

O sistema deverá permitir que diferentes usuários trabalhem com os mesmos dados, respeitando suas atribuições e níveis de autorização.

A gestão de permissões deverá garantir:

- Proteção das informações cadastradas.
- Controle sobre operações de inclusão, alteração e exclusão.
- Separação entre atividades administrativas e técnicas.
- Rastreabilidade das ações realizadas.
- Proteção das regras e matrizes agronômicas.
- Restrição de acesso a informações de outras propriedades e clientes.
- Identificação dos responsáveis por alterações e aprovações.

## 44.2. Princípios de controle de acesso

A gestão de usuários deverá seguir os seguintes princípios:

**Princípio do menor privilégio:** cada usuário deverá receber somente as permissões necessárias para executar suas atividades.

**Responsabilidade individual:** cada pessoa deverá utilizar uma conta própria, sem compartilhamento de credenciais.

**Rastreabilidade:** operações relevantes deverão registrar o usuário responsável, a data, o horário e a natureza da alteração.

**Separação de responsabilidades:** atividades de administração, operação, análise e aprovação deverão possuir permissões distintas quando necessário.

**Proteção dos dados:** usuários não autorizados não poderão acessar informações restritas de propriedades, produtores ou clientes.

**Reversibilidade:** alterações importantes deverão possuir histórico e mecanismos de recuperação, quando tecnicamente aplicáveis.

## 44.3. Categorias de usuários

O AGROINTEL Soil deverá permitir diferentes categorias de usuários, com permissões configuráveis.

### 44.3.1. Administrador do sistema

Responsável pela administração geral da plataforma.

Atribuições:

- Criar, editar, bloquear e desativar contas.
- Definir perfis e permissões.
- Gerenciar configurações gerais.
- Administrar cadastros e estruturas do sistema.
- Gerenciar rotinas de backup e recuperação.
- Consultar registros de auditoria.
- Autorizar operações administrativas.
- Gerenciar integrações e configurações técnicas.

O administrador deverá possuir acesso às funcionalidades administrativas, mas alterações em regras agronômicas não deverão ser automaticamente consideradas tecnicamente aprovadas apenas por sua condição administrativa.

### 44.3.2. Responsável técnico agronômico

Responsável pela revisão e aprovação técnica das regras agronômicas utilizadas pelo sistema, conforme sua habilitação e atribuições profissionais.

Atribuições:

- Revisar referências técnicas.
- Avaliar matrizes de interpretação.
- Aprovar fórmulas e critérios agronômicos.
- Validar condições de aplicação das recomendações.
- Revisar diagnósticos e relatórios técnicos.
- Avaliar atualizações das regras agronômicas.
- Registrar justificativas e referências das decisões técnicas.

A aprovação técnica deverá ser registrada individualmente, com identificação do responsável e da versão aprovada.

O perfil não deverá ser confundido com uma autorização automática para emitir documentos profissionais ou assumir responsabilidade técnica sem atender às exigências legais aplicáveis.

### 44.3.3. Engenheiro agrônomo ou consultor

Responsável pela utilização das ferramentas de interpretação e acompanhamento agronômico.

Atribuições:

- Cadastrar e consultar propriedades e talhões autorizados.
- Registrar amostras de solo.
- Consultar resultados laboratoriais.
- Analisar diagnósticos.
- Registrar histórico de manejo.
- Acompanhar safras e produtividade.
- Elaborar planejamentos e relatórios.
- Registrar observações e decisões técnicas.

A possibilidade de aprovar recomendações e documentos deverá depender das permissões atribuídas e das responsabilidades profissionais correspondentes.

### 44.3.4. Técnico ou auxiliar de campo

Responsável pelo registro e atualização de informações operacionais.

Atribuições:

- Cadastrar informações de propriedades e talhões autorizados.
- Registrar coletas e identificações de amostras.
- Inserir informações de manejo.
- Registrar operações agrícolas.
- Anexar documentos e fotografias.
- Atualizar informações de campo.

Esse perfil não deverá alterar matrizes de interpretação, fórmulas ou critérios técnicos aprovados.

### 44.3.5. Laboratório ou operador de importação

Perfil destinado aos usuários responsáveis pela inserção ou conferência de resultados laboratoriais.

Atribuições:

- Importar laudos.
- Conferir resultados extraídos.
- Identificar parâmetros e unidades.
- Informar métodos analíticos.
- Corrigir mapeamentos de importação mediante autorização.
- Encaminhar registros para validação.

A importação de resultados não deverá permitir alterações silenciosas nos dados originais do laboratório.

### 44.3.6. Produtor rural ou cliente

Usuário destinado à consulta das informações de sua própria propriedade.

Atribuições:

- Consultar propriedades e talhões autorizados.
- Visualizar análises de solo.
- Consultar diagnósticos e relatórios disponibilizados.
- Acompanhar o histórico de fertilidade.
- Consultar recomendações aprovadas.
- Visualizar informações de manejo e produtividade autorizadas.

O produtor não deverá alterar diretamente regras técnicas ou resultados laboratoriais originais.

### 44.3.7. Usuário de consulta

Perfil destinado à visualização de informações autorizadas.

Atribuições:

- Consultar dados disponibilizados.
- Visualizar relatórios.
- Consultar históricos.
- Acessar documentos conforme autorização.

Não deverá possuir permissão para cadastrar, editar ou excluir registros.

## 44.4. Matriz geral de permissões

As permissões deverão ser definidas por funcionalidade e tipo de operação.

| Funcionalidade | Administrador | Responsável técnico | Consultor | Auxiliar de campo | Importação | Produtor | Consulta |
|---|---|---|---|---|---|---|---|
| Gerenciar usuários | Sim | Não | Não | Não | Não | Não | Não |
| Configurações gerais | Sim | Não | Não | Não | Não | Não | Não |
| Cadastrar propriedades | Sim | Sim* | Sim* | Sim* | Não | Não | Não |
| Cadastrar talhões | Sim | Sim* | Sim* | Sim* | Não | Não | Não |
| Cadastrar amostras | Sim | Sim | Sim | Sim | Não | Não | Não |
| Importar laudos | Sim | Sim | Sim* | Não | Sim | Não | Não |
| Conferir resultados importados | Sim | Sim | Sim* | Não | Sim | Não | Não |
| Alterar resultados originais | Não diretamente | Não diretamente | Não diretamente | Não | Não diretamente | Não | Não |
| Registrar histórico de manejo | Sim | Sim | Sim | Sim* | Não | Não | Não |
| Consultar diagnósticos | Sim | Sim | Sim | Não* | Não | Sim* | Sim* |
| Criar matrizes agronômicas | Sim* | Sim | Não* | Não | Não | Não | Não |
| Aprovar matrizes agronômicas | Não automaticamente | Sim | Não* | Não | Não | Não | Não |
| Gerar relatórios | Sim | Sim | Sim | Não* | Não | Não* | Não |
| Consultar auditoria | Sim | Sim* | Não* | Não | Não | Não | Não |
| Executar backups | Sim | Não | Não | Não | Não | Não | Não |

\* Permissão condicionada à autorização específica, ao escopo de acesso e às atribuições do usuário.

A matriz representa a política inicial proposta. A implementação deverá permitir personalizar permissões sem comprometer as restrições fundamentais de segurança e integridade.

## 44.5. Controle de acesso por propriedade e talhão

O acesso não deverá ser definido exclusivamente pelo perfil do usuário.

Também deverá considerar quais propriedades, talhões e documentos estão associados à sua conta.

Exemplos:

- Um produtor poderá visualizar somente suas propriedades.
- Um consultor poderá acessar as propriedades sob sua responsabilidade.
- Um auxiliar poderá registrar operações apenas nos talhões autorizados.
- Um laboratório poderá acessar os documentos necessários para executar suas atividades, sem visualizar informações comerciais ou agronômicas não relacionadas ao serviço.
- Um usuário de consulta poderá visualizar somente os relatórios disponibilizados.

O sistema deverá verificar as permissões tanto na interface quanto nas operações de consulta e alteração do banco de dados.

Ocultar um botão na interface não será considerado mecanismo suficiente de segurança.

## 44.6. Permissões para operações críticas

Algumas operações deverão exigir autorização adicional.

Entre elas:

- Exclusão ou desativação de usuários.
- Exclusão de propriedades ou talhões.
- Alterações em registros laboratoriais.
- Aprovação de matrizes agronômicas.
- Alteração de fórmulas e critérios de interpretação.
- Atualização estrutural do banco de dados.
- Restauração de backups.
- Exportação de conjuntos extensos de informações.
- Compartilhamento de documentos e relatórios.

Quando aplicável, essas operações deverão exigir confirmação, justificativa e registro de auditoria.

A exclusão definitiva de resultados laboratoriais deverá ser evitada. Sempre que possível, deverá ser utilizada desativação lógica ou correção rastreável, preservando o histórico original.

## 44.7. Fluxo de aprovação de regras agronômicas

As regras agronômicas deverão seguir um fluxo específico de revisão e aprovação.

1. Criação ou proposta de alteração.
2. Registro da referência técnica e justificativa.
3. Revisão dos critérios e condições de aplicação.
4. Testes com dados controlados.
5. Avaliação pelo responsável técnico autorizado.
6. Aprovação ou rejeição.
7. Registro da versão e da data de aprovação.
8. Disponibilização para utilização operacional, quando aplicável.

O usuário responsável pela criação de uma matriz não deverá ter sua proposta considerada automaticamente aprovada.

As versões anteriores deverão permanecer disponíveis para consulta e rastreabilidade.

## 44.8. Identificação e autenticação dos usuários

Cada usuário deverá possuir identificação individual.

A autenticação deverá considerar:

- Identificador de acesso único.
- Senha armazenada de forma segura, utilizando algoritmo apropriado de hash com salt.
- Procedimento de recuperação de acesso.
- Controle de sessões.
- Encerramento de sessões quando necessário.
- Bloqueio ou desativação de contas.
- Registro de tentativas de autenticação relevantes.

A plataforma poderá incorporar autenticação multifator em versões futuras, especialmente para contas administrativas e operações críticas.

## 44.9. Auditoria das operações

O sistema deverá manter um histórico das operações relevantes.

Os registros de auditoria deverão contemplar:

- Identificação do usuário.
- Data e horário.
- Tipo de operação.
- Registro afetado.
- Valores anteriores, quando aplicável.
- Valores posteriores, quando aplicável.
- Justificativa, quando exigida.
- Resultado da operação.

A auditoria deverá abranger especialmente:

- Alterações cadastrais.
- Inclusão e correção de resultados.
- Importações de laudos.
- Aprovações técnicas.
- Modificações nas matrizes.
- Geração e compartilhamento de relatórios.
- Alterações nas permissões.

Os registros de auditoria deverão possuir proteção contra alterações não autorizadas.

## 44.10. Gestão do ciclo de vida das contas

O sistema deverá permitir diferentes estados para as contas:

- Pendente de ativação.
- Ativa.
- Bloqueada temporariamente.
- Desativada.
- Suspensa.

A desativação de uma conta não deverá excluir os registros históricos associados ao usuário.

Quando um colaborador deixar de trabalhar com determinada propriedade, suas permissões poderão ser revogadas sem apagar os registros de atividades anteriormente realizados.

## 44.11. Evolução das permissões

A gestão de permissões deverá permitir expansão conforme o AGROINTEL Soil evoluir.

Futuramente poderão ser incorporados:

- Perfis personalizados.
- Equipes de consultoria.
- Gestão de carteiras de clientes.
- Compartilhamento controlado de relatórios.
- Permissões temporárias.
- Aprovação por mais de um responsável.
- Acesso de laboratórios integrados.
- Integração com serviços externos.

A ampliação deverá preservar a separação entre acesso administrativo, operação dos dados e aprovação técnica.

## 44.12. Resultado esperado

A estrutura de usuários e permissões deverá garantir que cada pessoa tenha acesso somente às informações e funcionalidades necessárias às suas atividades.

A separação entre administração do sistema, operação agronômica e aprovação técnica será fundamental para manter a integridade das informações e a confiabilidade dos diagnósticos.

A rastreabilidade das operações permitirá identificar quem realizou cada alteração, quando ela ocorreu e qual foi sua justificativa.

O controle de acesso deverá ser implementado desde as primeiras versões que permitirem utilização por múltiplos usuários, evitando que a segurança seja adicionada apenas depois da expansão da plataforma.

# 45. SEGURANÇA DA INFORMAÇÃO, PRIVACIDADE E PROTEÇÃO DE DADOS (LGPD)

## 45.1. Objetivo

Estabelecer diretrizes para proteger as informações armazenadas e processadas pelo AGROINTEL Soil, garantindo confidencialidade, integridade, disponibilidade e utilização adequada dos dados.

A estrutura deverá considerar a Lei Geral de Proteção de Dados Pessoais (Lei nº 13.709/2018 — LGPD), especialmente quando o sistema armazenar informações relacionadas a pessoas físicas, produtores rurais, colaboradores e clientes.

Os objetivos incluem:

- Proteger informações pessoais e comerciais.
- Evitar acessos não autorizados.
- Preservar documentos e registros técnicos.
- Controlar o compartilhamento de informações.
- Reduzir riscos de perda, alteração ou exposição de dados.
- Estabelecer procedimentos para incidentes de segurança.
- Garantir transparência quanto ao tratamento das informações.

## 45.2. Classificação das informações

As informações deverão ser classificadas conforme seu nível de sensibilidade e necessidade de proteção.

### 45.2.1. Informações públicas

Dados que podem ser disponibilizados sem restrições relevantes.

Exemplos:
- Informações institucionais do AGROINTEL.
- Conteúdos técnicos de acesso público.
- Referências bibliográficas públicas.
- Descrições gerais das funcionalidades.

### 45.2.2. Informações internas

Dados utilizados na administração e operação da plataforma.

Exemplos:
- Configurações internas.
- Registros operacionais.
- Documentação de desenvolvimento.
- Informações administrativas não destinadas à divulgação externa.

### 45.2.3. Informações confidenciais

Dados cujo acesso deverá ser limitado aos usuários autorizados.

Exemplos:
- Identificação de produtores e clientes.
- Dados cadastrais de propriedades.
- Análises laboratoriais.
- Histórico de manejo.
- Produtividade por talhão.
- Planejamentos agronômicos.
- Relatórios técnicos individualizados.
- Informações comerciais.

### 45.2.4. Informações de acesso restrito

Dados que exigem proteção reforçada em razão de seu impacto potencial em caso de exposição.

Exemplos:
- Credenciais de acesso.
- Chaves de integração.
- Dados de autenticação.
- Informações de recuperação de contas.
- Configurações de segurança.
- Registros técnicos que possam expor vulnerabilidades.

## 45.3. Proteção de dados pessoais

O AGROINTEL Soil deverá identificar quais informações constituem dados pessoais e estabelecer sua finalidade de utilização.

Exemplos de dados pessoais que poderão ser armazenados:

- Nome do produtor.
- CPF, quando necessário.
- Telefone.
- Endereço.
- E-mail.
- Identificação de colaboradores.
- Dados de usuários da plataforma.

O sistema deverá evitar a coleta de informações pessoais desnecessárias para suas finalidades.

Quando houver tratamento de dados pessoais, deverão ser definidos os fundamentos legais aplicáveis, observando a LGPD e as responsabilidades de cada agente envolvido.

A plataforma deverá permitir identificar a finalidade da coleta, o responsável pelo tratamento, as categorias de dados armazenados e os períodos de retenção aplicáveis.

## 45.4. Proteção das informações das propriedades rurais

As informações agronômicas e comerciais deverão receber proteção compatível com seu valor estratégico.

Deverão ser protegidos:

- Localização de propriedades e talhões.
- Coordenadas geográficas.
- Limites de áreas agrícolas.
- Resultados laboratoriais.
- Histórico de fertilidade.
- Produtividade.
- Histórico de aplicações e operações.
- Planejamentos de produção.
- Relatórios de consultoria.

A localização geográfica e os dados produtivos poderão representar informações estratégicas para produtores e empresas.

O acesso e o compartilhamento deverão respeitar as autorizações estabelecidas para cada propriedade.

## 45.5. Controle de acesso e autenticação

A proteção deverá utilizar os mecanismos definidos na Seção 44, incluindo:

- Contas individuais.
- Autenticação segura.
- Senhas armazenadas por meio de hash apropriado.
- Controle de sessões.
- Permissões por usuário e propriedade.
- Bloqueio de contas.
- Revogação de acessos.
- Registro de operações relevantes.

A aplicação deverá verificar as permissões no processamento das operações, e não apenas na apresentação dos elementos da interface.

## 45.6. Proteção dos dados armazenados

O armazenamento deverá considerar mecanismos de proteção contra acesso indevido e corrupção de informações.

Deverão ser adotadas medidas como:

- Controle de permissões sobre arquivos e diretórios.
- Proteção dos bancos de dados.
- Separação entre dados de teste e dados reais.
- Armazenamento seguro de credenciais.
- Backups protegidos.
- Verificação da integridade dos arquivos.
- Restrição de acesso aos documentos originais.

Em futuras versões com acesso pela internet, deverá ser avaliada a adoção de criptografia em repouso, especialmente para bancos de dados, documentos e backups que contenham informações confidenciais.

## 45.7. Proteção durante a transmissão

Quando o AGROINTEL Soil passar a permitir acesso remoto, a comunicação entre usuários e servidores deverá utilizar protocolos seguros, especialmente HTTPS com TLS atualizado.

Integrações com laboratórios, serviços meteorológicos, armazenamento externo e outras plataformas deverão utilizar mecanismos seguros de comunicação e autenticação.

Dados confidenciais não deverão ser transmitidos por canais sem proteção adequada.

## 45.8. Compartilhamento de informações

O compartilhamento de informações deverá ocorrer somente mediante autorização e conforme a finalidade estabelecida.

O sistema deverá permitir:

- Definir quais relatórios poderão ser compartilhados.
- Restringir o acesso por propriedade.
- Controlar a disponibilização de documentos.
- Registrar compartilhamentos relevantes.
- Revogar acessos concedidos.
- Evitar exposição de dados de outros clientes.

Relatórios destinados à divulgação pública deverão passar por avaliação para evitar a exposição involuntária de informações pessoais, comerciais ou geográficas.

## 45.9. Utilização de inteligência artificial e serviços externos

A utilização futura de inteligência artificial deverá observar critérios específicos de proteção de dados.

Antes de transmitir informações para serviços externos, o sistema deverá avaliar:

- Quais dados serão enviados.
- Qual a finalidade do processamento.
- Se os dados pessoais podem ser removidos ou minimizados.
- Quais condições de armazenamento e retenção são aplicadas pelo fornecedor.
- Se existe autorização e fundamento legal para o compartilhamento.
- Quais medidas de segurança são oferecidas pelo serviço.

Sempre que possível, a camada de inteligência artificial deverá receber apenas os dados necessários para executar sua função.

Credenciais, documentos completos e informações comerciais não deverão ser enviados automaticamente sem necessidade e avaliação prévia.

## 45.10. Retenção, correção e exclusão de dados

O sistema deverá possuir políticas para retenção e tratamento do ciclo de vida das informações.

Deverão ser considerados:

- Finalidade do armazenamento.
- Obrigações legais e regulatórias.
- Necessidades contratuais.
- Necessidades de rastreabilidade técnica.
- Solicitações dos titulares de dados.
- Prazos de retenção aplicáveis.

A plataforma deverá permitir procedimentos de consulta, correção, exportação e exclusão de dados pessoais quando cabíveis, observadas as hipóteses legais de conservação.

A exclusão de dados pessoais deverá ser avaliada em conjunto com a necessidade de preservar registros técnicos, históricos e obrigações legais.

Resultados laboratoriais e documentos originais não deverão ser eliminados indiscriminadamente, especialmente quando sua preservação for necessária para a integridade dos registros e a rastreabilidade dos diagnósticos.

## 45.11. Registro e tratamento de incidentes

O AGROINTEL Soil deverá possuir procedimentos para identificar, registrar e tratar incidentes de segurança.

Exemplos:

- Acesso não autorizado.
- Vazamento de informações.
- Perda de documentos.
- Alteração indevida de registros.
- Comprometimento de credenciais.
- Falhas de autenticação.
- Corrupção do banco de dados.
- Indisponibilidade da plataforma.

O procedimento deverá contemplar:

1. Identificação do incidente.
2. Registro da ocorrência.
3. Avaliação da extensão e dos dados afetados.
4. Contenção do problema.
5. Recuperação dos sistemas e informações.
6. Avaliação dos riscos aos titulares.
7. Comunicação aos responsáveis e, quando aplicável, à Autoridade Nacional de Proteção de Dados e aos titulares, conforme os requisitos legais.
8. Registro das medidas corretivas.

## 45.12. Segurança no ambiente de desenvolvimento

Durante o desenvolvimento, deverão ser adotadas práticas para reduzir riscos de exposição e perda de informações.

Entre elas:

- Não inserir senhas diretamente no código-fonte.
- Não publicar bancos de dados reais em repositórios públicos.
- Utilizar arquivos de configuração protegidos.
- Separar credenciais de desenvolvimento e produção.
- Evitar utilizar dados pessoais reais em testes.
- Atualizar bibliotecas e dependências.
- Revisar permissões de arquivos e diretórios.
- Manter cópias de segurança.
- Registrar alterações importantes.

O arquivo `.gitignore` deverá excluir credenciais, ambientes virtuais, bancos de dados locais e arquivos confidenciais do controle de versões, conforme a política de armazenamento definida.

## 45.13. Responsabilidades relacionadas à proteção de dados

A administração da plataforma deverá definir formalmente os papéis e responsabilidades relacionados ao tratamento de dados pessoais.

Conforme a operação efetiva do AGROINTEL Soil, deverão ser identificados:

- Controlador: pessoa ou organização que toma as decisões referentes ao tratamento dos dados pessoais.
- Operador: pessoa ou organização que realiza o tratamento em nome do controlador.
- Encarregado: pessoa indicada para atuar como canal de comunicação entre controlador, titulares e ANPD, quando aplicável.

Essas funções deverão ser definidas de acordo com a realidade jurídica e operacional do projeto, e não apenas com os cargos existentes na plataforma.

## 45.14. Implementação progressiva

A implantação dos mecanismos de segurança deverá acompanhar a evolução do sistema.

**Etapa inicial — desenvolvimento local:**
- Proteção dos arquivos e do banco de dados.
- Separação entre dados de teste e reais.
- Controle de acesso ao computador.
- Backups periódicos.
- Proteção das credenciais.

**Etapa intermediária — utilização por múltiplos usuários:**
- Autenticação individual.
- Controle de acesso por propriedade.
- Registro de auditoria.
- Proteção de documentos.
- Políticas de compartilhamento.
- Procedimentos de correção e exclusão.

**Etapa avançada — operação remota:**
- Comunicação criptografada.
- Gestão segura de sessões.
- Criptografia de dados armazenados.
- Monitoramento de incidentes.
- Avaliação de fornecedores e integrações.
- Políticas formais de privacidade e retenção.
- Revisões periódicas de segurança.

## 45.15. Resultado esperado

A implementação desta seção deverá estabelecer uma base de segurança e privacidade compatível com a evolução do AGROINTEL Soil.

A proteção das informações deverá ser considerada desde a concepção da plataforma, evitando que dados pessoais, comerciais e agronômicos sejam expostos ou utilizados fora das finalidades autorizadas.

O sistema deverá preservar a confiança dos produtores, clientes, consultores e demais usuários, mantendo controle sobre o acesso, o armazenamento, o compartilhamento e o tratamento das informações.

# 46. REQUISITOS NÃO FUNCIONAIS, DESEMPENHO, ESCALABILIDADE E DISPONIBILIDADE

## 46.1. Objetivo

Estabelecer os requisitos de qualidade e funcionamento do AGROINTEL Soil, definindo critérios para desempenho, estabilidade, escalabilidade, disponibilidade, compatibilidade e facilidade de manutenção.

Os requisitos não funcionais deverão orientar as decisões de desenvolvimento e infraestrutura, garantindo que a plataforma continue eficiente e confiável à medida que aumentar a quantidade de propriedades, talhões, amostras, resultados laboratoriais e usuários.

## 46.2. Princípios gerais

O desenvolvimento deverá observar os seguintes princípios:

- Desempenho adequado para as operações realizadas.
- Estabilidade durante o processamento e armazenamento de dados.
- Capacidade de expansão sem reconstrução integral do sistema.
- Preservação da integridade das informações.
- Facilidade de manutenção e atualização.
- Compatibilidade com diferentes ambientes de utilização.
- Disponibilidade proporcional à necessidade operacional.
- Uso eficiente dos recursos computacionais.

Os requisitos deverão ser avaliados continuamente durante o desenvolvimento.

## 46.3. Desempenho da aplicação

A plataforma deverá apresentar respostas compatíveis com a complexidade das operações realizadas.

As operações comuns deverão ser rápidas, especialmente:

- Abertura do painel principal.
- Consulta de propriedades e talhões.
- Cadastro de amostras.
- Consulta de resultados laboratoriais.
- Visualização do histórico agronômico.
- Aplicação de classificações já configuradas.
- Geração de diagnósticos.

Operações mais complexas, como importação de documentos, OCR, processamento de grandes conjuntos de resultados e geração de relatórios extensos, poderão exigir mais tempo.

Nesses casos, a aplicação deverá apresentar indicadores de processamento e mensagens de status, evitando que o usuário interprete a demora como falha do sistema.

## 46.4. Metas iniciais de desempenho

Como referência para os testes de desenvolvimento, poderão ser adotadas as seguintes metas:

| Operação | Meta inicial |
|---|---|
| Abertura de telas simples | Até 3 segundos |
| Consulta de registros comuns | Até 3 segundos |
| Salvamento de cadastros simples | Até 2 segundos |
| Classificação de um resultado individual | Até 1 segundo |
| Consulta de históricos extensos | Até 5 segundos |
| Importação de documentos | Variável conforme arquivo |
| OCR e processamento complexo | Variável conforme documento |

Os tempos deverão ser medidos em ambiente de referência e considerando condições normais de utilização.

Esses valores representam metas preliminares, não garantias de desempenho. Poderão ser ajustados conforme os resultados dos testes e a evolução da infraestrutura.

## 46.5. Escalabilidade

O sistema deverá permitir crescimento gradual sem exigir mudanças fundamentais em sua arquitetura.

A escalabilidade deverá considerar diferentes dimensões:

**Escalabilidade de dados:**
- Aumento do número de propriedades.
- Ampliação da quantidade de talhões.
- Armazenamento de milhares de amostras.
- Crescimento do histórico de resultados laboratoriais.
- Armazenamento de séries meteorológicas.
- Ampliação do histórico de safras e operações agrícolas.

**Escalabilidade de usuários:**
- Inclusão de novos consultores.
- Atendimento a múltiplos produtores.
- Formação de equipes de trabalho.
- Acesso simultâneo de diferentes usuários.

**Escalabilidade funcional:**
- Inclusão de novos parâmetros laboratoriais.
- Ampliação das matrizes de interpretação.
- Integração de novas culturas.
- Inclusão de módulos de análise foliar e água.
- Integração de dados geográficos e meteorológicos.
- Inclusão de ferramentas de inteligência artificial.

A expansão deverá ocorrer sem comprometer a rastreabilidade e a integridade dos registros existentes.

## 46.6. Capacidade de processamento

O sistema deverá separar operações simples de tarefas que exigem processamento mais intenso.

Exemplos de tarefas mais exigentes:

- Leitura de PDFs digitalizados.
- Reconhecimento óptico de caracteres (OCR).
- Importação de grandes planilhas.
- Comparação de históricos de fertilidade.
- Processamento de séries meteorológicas.
- Geração de relatórios extensos.
- Análises espaciais e geográficas.

Essas tarefas deverão ser implementadas de maneira que não comprometam desnecessariamente a utilização das demais funcionalidades.

Futuramente, poderá ser adotado processamento em segundo plano para tarefas demoradas.

## 46.7. Disponibilidade e continuidade operacional

A disponibilidade deverá acompanhar a etapa de evolução da plataforma.

**Fase inicial — aplicação local:**

A aplicação deverá funcionar no computador em que estiver instalada, sem depender obrigatoriamente de conexão com a internet para suas funcionalidades essenciais.

**Fase intermediária — utilização em rede:**

Poderá ser implementado acesso por rede local ou servidor remoto, permitindo utilização por diferentes usuários.

**Fase avançada — plataforma online:**

A infraestrutura deverá ser preparada para disponibilização remota, com mecanismos de monitoramento, recuperação, backups e controle de disponibilidade.

A indisponibilidade de serviços externos, como APIs meteorológicas ou ferramentas de IA, não deverá comprometer as funções essenciais de armazenamento e consulta dos dados já disponíveis.

## 46.8. Compatibilidade tecnológica

O AGROINTEL Soil deverá priorizar tecnologias amplamente utilizadas e com boa disponibilidade de documentação.

A base tecnológica inicial será:

- Linguagem Python.
- Interface Streamlit.
- Banco de dados SQLite.
- Pandas para manipulação de dados.
- NumPy para operações numéricas.
- Bibliotecas específicas para leitura de documentos.
- Bibliotecas de geração de relatórios.

O desenvolvimento deverá considerar compatibilidade com sistemas Windows, especialmente no ambiente inicial do projeto.

A arquitetura deverá permitir futura migração para ambientes Linux e servidores remotos, quando necessário.

A utilização de bibliotecas deverá considerar manutenção, segurança, documentação e compatibilidade entre versões.

## 46.9. Confiabilidade e integridade dos dados

O sistema deverá preservar a consistência das informações durante todas as operações.

Deverão ser observados:

- Integridade dos relacionamentos do banco de dados.
- Validação antes do armazenamento.
- Tratamento de erros durante operações.
- Proteção contra registros duplicados indevidos.
- Preservação dos valores laboratoriais originais.
- Registro de alterações.
- Controle de transações no banco de dados.
- Recuperação após falhas.

Operações incompletas não deverão deixar registros parcialmente gravados ou relacionamentos inconsistentes.

O sistema deverá utilizar mecanismos de transação e confirmação das operações de armazenamento sempre que aplicável.

## 46.10. Manutenibilidade

O código deverá permanecer organizado e compreensível para facilitar correções e ampliações.

Para isso, deverão ser adotadas as seguintes práticas:

- Separação por módulos.
- Padronização de nomes.
- Documentação de funções importantes.
- Reutilização de componentes.
- Redução de duplicação de código.
- Testes de funcionamento.
- Controle de versões.
- Registro de alterações.
- Separação entre interface e regras agronômicas.

As regras técnicas deverão ser implementadas de maneira independente da apresentação visual, permitindo atualizações sem necessidade de reconstruir toda a interface.

## 46.11. Usabilidade e acessibilidade

A interface deverá priorizar clareza e facilidade de utilização.

O sistema deverá apresentar:

- Menus organizados.
- Formulários objetivos.
- Campos com identificação clara.
- Unidades de medida visíveis.
- Mensagens de erro compreensíveis.
- Alertas para dados inconsistentes.
- Indicadores de processamento.
- Diagnósticos organizados visualmente.
- Navegação consistente entre módulos.

Os resultados deverão ser apresentados de maneira compreensível tanto para profissionais da área agronômica quanto para produtores rurais.

A plataforma deverá evitar excesso de informações simultâneas e distinguir visualmente dados laboratoriais, indicadores calculados, classificações e recomendações.

## 46.12. Portabilidade e independência tecnológica

A arquitetura deverá evitar dependência excessiva de uma única plataforma ou fornecedor.

Sempre que possível:

- Os dados deverão utilizar formatos documentados.
- Os bancos deverão permitir exportação.
- Os documentos originais deverão permanecer acessíveis.
- As regras agronômicas deverão ser armazenadas de forma estruturada.
- As bibliotecas deverão possuir alternativas tecnológicas viáveis.
- A migração para outro banco de dados deverá ser considerada no planejamento.

A independência tecnológica deverá facilitar a evolução do AGROINTEL Soil e reduzir dificuldades futuras de migração.

## 46.13. Monitoramento e diagnóstico

A plataforma deverá possuir mecanismos para identificar problemas de funcionamento.

Deverão ser monitorados:

- Erros de execução.
- Falhas de conexão com o banco.
- Problemas de importação.
- Tempo de processamento.
- Uso de memória em tarefas relevantes.
- Falhas de integração.
- Erros durante a geração de relatórios.

Os registros deverão permitir identificar a origem dos problemas e facilitar sua correção.

Informações sensíveis não deverão ser incluídas desnecessariamente nos registros técnicos.

## 46.14. Testes de desempenho e estabilidade

A evolução do sistema deverá incluir testes periódicos para avaliar:

- Tempo de resposta das operações.
- Comportamento com grandes quantidades de registros.
- Consumo de memória.
- Estabilidade durante importações.
- Integridade dos dados após operações simultâneas.
- Recuperação após interrupções.
- Compatibilidade entre versões.

Os testes deverão utilizar conjuntos de dados controlados e progressivamente maiores.

O desempenho deverá ser avaliado antes de ampliar significativamente a quantidade de usuários ou disponibilizar a plataforma remotamente.

## 46.15. Estratégia de evolução da infraestrutura

A infraestrutura deverá acompanhar a maturidade do projeto.

**Etapa 1 — desenvolvimento local:**

- Python.
- Streamlit.
- SQLite.
- Ambiente virtual.
- Armazenamento local.
- Backups manuais ou automatizados.

**Etapa 2 — aplicação estruturada:**

- Organização modular do código.
- Testes automatizados.
- Rotinas de backup.
- Melhorias no processamento de documentos.
- Otimização das consultas.
- Controle de usuários.

**Etapa 3 — utilização multiusuário:**

- Avaliação de banco de dados cliente-servidor.
- Controle de acesso simultâneo.
- Armazenamento centralizado.
- Gestão de sessões.
- Monitoramento da infraestrutura.

**Etapa 4 — plataforma online:**

- Servidor de aplicação.
- Banco de dados remoto.
- Comunicação segura.
- Armazenamento de documentos.
- Monitoramento de disponibilidade.
- Estratégias de recuperação e expansão.

A migração entre etapas deverá ocorrer somente quando houver necessidade técnica e operacional comprovada.

## 46.16. Resultado esperado

Os requisitos definidos deverão orientar a construção de uma plataforma estável, eficiente e preparada para expansão.

O AGROINTEL Soil deverá começar com uma estrutura simples, adequada ao desenvolvimento individual e aos recursos computacionais disponíveis, mas sem limitar sua evolução futura.

A arquitetura deverá permitir ampliar a quantidade de dados, usuários e funcionalidades de maneira progressiva, preservando a integridade das informações e a confiabilidade dos processos agronômicos.

O desempenho, a disponibilidade e a escalabilidade deverão ser tratados como características mensuráveis e continuamente avaliadas, e não apenas como objetivos abstratos do projeto.

# 47. INTEGRAÇÕES EXTERNAS E INTEROPERABILIDADE

## 47.1. Objetivo

Definir a arquitetura e os critérios para integração do AGROINTEL Soil com sistemas, serviços, bancos de dados e fontes externas de informações agronômicas e ambientais.

A interoperabilidade deverá permitir que a plataforma receba, processe, armazene e disponibilize informações provenientes de diferentes fontes, respeitando suas estruturas, unidades, métodos, formatos e condições de utilização.

Os objetivos incluem:

- Facilitar a importação de dados laboratoriais.
- Integrar informações meteorológicas.
- Incorporar dados geográficos e territoriais.
- Permitir comunicação com sistemas agrícolas externos.
- Reduzir a necessidade de inserção manual de informações.
- Evitar duplicidade e inconsistência de registros.
- Preservar a origem e a rastreabilidade dos dados.
- Preparar a plataforma para futuras integrações automatizadas.

## 47.2. Princípios gerais de integração

Toda integração deverá seguir princípios de segurança, padronização e rastreabilidade.

**Preservação da origem:** cada informação deverá manter identificação de sua fonte original.

**Compatibilidade:** os dados recebidos deverão ser avaliados quanto a formato, unidade, método, matriz e condições de utilização.

**Validação:** informações externas não deverão ser consideradas automaticamente corretas apenas por terem sido recebidas de uma fonte identificada.

**Rastreabilidade:** deverão ser registrados a origem, a data de obtenção, o processo de importação e eventuais transformações.

**Independência:** a indisponibilidade de um serviço externo não deverá comprometer as funcionalidades essenciais do sistema.

**Segurança:** integrações deverão utilizar mecanismos adequados de autenticação, autorização e proteção da comunicação.

**Modularidade:** cada integração deverá possuir componentes próprios, permitindo inclusão, atualização ou substituição sem reconstruir toda a aplicação.

## 47.3. Categorias de integrações externas

O AGROINTEL Soil deverá permitir integração com diferentes categorias de fontes.

### 47.3.1. Laboratórios de análises agrícolas

Constituem uma das principais fontes externas de dados da plataforma.

As integrações poderão contemplar:

- Laboratórios de análise de solo.
- Laboratórios de análise foliar.
- Laboratórios de análise de água.
- Laboratórios de fertilizantes e corretivos.
- Laboratórios especializados em análises físicas, químicas e biológicas.

Os dados poderão ser recebidos por:

- Arquivos PDF.
- Planilhas Excel.
- Arquivos CSV.
- Documentos digitalizados.
- APIs disponibilizadas pelos laboratórios.
- Integrações específicas mediante autorização.

Cada laboratório poderá possuir diferentes padrões de identificação de parâmetros, unidades, métodos e apresentação dos resultados.

O AGROINTEL deverá manter modelos de importação específicos quando necessário, sem presumir que layouts distintos utilizam os mesmos critérios analíticos.

### 47.3.2. Bases meteorológicas

A plataforma poderá incorporar dados de fontes meteorológicas públicas e privadas.

Exemplos de fontes a serem avaliadas:

- INMET — Instituto Nacional de Meteorologia.
- NASA POWER.
- CEMADEN — Centro Nacional de Monitoramento e Alertas de Desastres Naturais.
- Estações meteorológicas privadas.
- Estações instaladas nas propriedades rurais.

As variáveis de interesse incluem:

- Precipitação.
- Temperatura máxima.
- Temperatura mínima.
- Temperatura média.
- Umidade relativa.
- Radiação solar.
- Velocidade e direção do vento.
- Evapotranspiração, quando disponível.

A integração deverá registrar a identificação da estação, localização, período, unidade, frequência de observação e fonte dos dados.

Dados meteorológicos estimados, observados e derivados deverão ser identificados separadamente.

### 47.3.3. Sistemas geográficos e sensoriamento remoto

O AGROINTEL Soil poderá integrar dados provenientes de ferramentas de geoprocessamento e sensoriamento remoto.

Fontes e tecnologias a serem avaliadas:

- QGIS.
- Google Earth Engine.
- Sentinel-2.
- Landsat.
- Modelos digitais de elevação.
- Bases cartográficas oficiais.
- Dados de limites territoriais e imóveis rurais.

As informações poderão contemplar:

- Coordenadas geográficas.
- Limites de propriedades e talhões.
- Localização de amostras.
- Altitude.
- Declividade.
- Relevo.
- Índices de vegetação.
- Séries temporais de imagens.
- Informações de uso e cobertura da terra.

A integração deverá considerar resolução espacial, resolução temporal, sistema de referência de coordenadas e limitações de cada fonte.

### 47.3.4. Sistemas de gestão agrícola

Futuramente, o AGROINTEL Soil poderá receber informações de sistemas utilizados na administração das propriedades rurais.

Exemplos:

- Sistemas de gestão de fazendas.
- Plataformas de agricultura de precisão.
- Sistemas de monitoramento de máquinas.
- Plataformas de gestão de insumos.
- Sistemas de registro de operações agrícolas.
- Sistemas de controle de produtividade.

Essas integrações poderão fornecer informações sobre semeadura, fertilização, pulverização, colheita, produtividade e histórico de manejo.

A utilização dependerá da disponibilidade de interfaces de integração, autorização dos responsáveis e compatibilidade dos dados.

### 47.3.5. Bases técnicas e científicas

A plataforma poderá incorporar referências técnicas e científicas para apoiar a atualização do conhecimento agronômico.

Fontes a serem avaliadas:

- Publicações da Embrapa.
- Boletins técnicos.
- Manuais de recomendação de adubação e calagem.
- Artigos científicos.
- Instituições de pesquisa.
- Bases bibliográficas acadêmicas.

A integração deverá preservar a identificação bibliográfica, autoria, instituição, ano de publicação e versão do documento.

A existência de uma publicação em uma base externa não significa autorização automática para reproduzir integralmente seu conteúdo ou utilizar suas recomendações como regras operacionais.

## 47.4. Formatos e padrões de intercâmbio

A plataforma deverá suportar formatos amplamente utilizados para transferência de informações.

| Formato | Aplicação prevista |
|---|---|
| CSV | Dados tabulares e séries históricas |
| XLSX | Planilhas laboratoriais e agrícolas |
| PDF | Laudos e relatórios |
| JSON | APIs e intercâmbio estruturado |
| XML | Integrações com sistemas que utilizem esse padrão |
| GeoJSON | Dados geográficos vetoriais |
| GeoPackage | Camadas geográficas e informações espaciais |
| GeoTIFF | Imagens e dados raster |
| SHP | Dados vetoriais geográficos existentes |

A leitura dos formatos deverá considerar suas particularidades e limitações.

A conversão entre formatos não deverá provocar perda de informações relevantes, especialmente unidades, identificadores, coordenadas, profundidades e metadados.

## 47.5. Arquitetura de integração

As integrações deverão utilizar uma camada específica, separada das funcionalidades principais.

A estrutura conceitual poderá contemplar:

1. **Conectores externos:** comunicação com serviços, laboratórios e plataformas.
2. **Recebimento:** obtenção dos arquivos ou informações.
3. **Extração:** leitura dos dados recebidos.
4. **Padronização:** adequação da estrutura dos dados.
5. **Validação:** verificação de consistência e compatibilidade.
6. **Armazenamento:** registro das informações aprovadas.
7. **Disponibilização:** utilização dos dados pelos módulos internos.

O fluxo deverá preservar o conteúdo original recebido e registrar as transformações realizadas.

A camada de integração não deverá executar diretamente recomendações agronômicas sem passar pelos mecanismos de validação e processamento definidos pelo sistema.

## 47.6. APIs e comunicação entre sistemas

Quando houver disponibilidade de interfaces de programação de aplicações (APIs), elas poderão ser utilizadas para automatizar o intercâmbio de informações.

A implementação deverá considerar:

- Endereço e identificação do serviço.
- Métodos de autenticação.
- Estrutura das solicitações.
- Formato das respostas.
- Limites de requisições.
- Tratamento de erros.
- Tempo limite de comunicação.
- Política de atualização.
- Versionamento da API.

As credenciais deverão ser armazenadas de maneira protegida.

A plataforma deverá prever falhas de comunicação, indisponibilidade temporária e alterações nos serviços externos.

## 47.7. Padronização e compatibilidade dos dados

A integração deverá utilizar estruturas internas padronizadas para evitar inconsistências entre diferentes fontes.

Para resultados laboratoriais, deverão ser avaliados:

- Identificação do parâmetro.
- Matriz analisada.
- Unidade.
- Método analítico.
- Profundidade.
- Identificação da amostra.
- Laboratório.
- Data de análise.
- Origem do resultado.

Para dados meteorológicos:

- Variável.
- Unidade.
- Localização.
- Estação ou fonte.
- Data e horário.
- Frequência de observação.
- Método de obtenção.
- Qualidade e situação do dado.

Para dados geográficos:

- Tipo de geometria.
- Sistema de referência de coordenadas.
- Unidade espacial.
- Resolução.
- Data de referência.
- Fonte.
- Precisão e limitações.

A padronização deverá preservar os valores originais e registrar eventuais conversões.

## 47.8. Atualização e sincronização

As integrações poderão operar em diferentes modalidades:

**Importação manual:** o usuário seleciona e envia os arquivos.

**Importação assistida:** o sistema identifica os dados e solicita conferência quando necessário.

**Importação automática:** o sistema consulta uma fonte externa e processa as informações conforme regras estabelecidas.

**Sincronização periódica:** o sistema atualiza informações em intervalos definidos.

A frequência deverá considerar a natureza da informação.

Exemplos:

- Dados meteorológicos: atualizações diárias ou em intervalos menores, conforme disponibilidade.
- Dados laboratoriais: atualização após disponibilização de novos resultados.
- Dados geográficos: atualização conforme novas versões ou necessidade operacional.
- Referências técnicas: revisão periódica e sempre que houver atualização relevante.

O sistema deverá evitar a criação de registros duplicados durante importações e sincronizações.

## 47.9. Controle de qualidade das informações externas

Os dados recebidos deverão passar por avaliação antes de serem utilizados.

Deverão ser verificadas:

- Presença de campos obrigatórios.
- Identificação da fonte.
- Compatibilidade das unidades.
- Coerência temporal.
- Compatibilidade espacial.
- Duplicidades.
- Valores ausentes.
- Alterações inesperadas no formato.
- Integridade dos arquivos.
- Compatibilidade com os registros existentes.

Dados incompletos ou inconsistentes deverão ser sinalizados e encaminhados para conferência.

A ausência de informação não deverá ser interpretada como valor zero.

## 47.10. Segurança e autorização das integrações

Cada integração deverá respeitar as condições de utilização e os requisitos de segurança da fonte externa.

Deverão ser observados:

- Autorização para acesso aos dados.
- Termos de utilização.
- Licenças e condições de redistribuição.
- Proteção de credenciais.
- Segurança da comunicação.
- Controle de permissões.
- Registro das operações.
- Limitação do acesso aos dados necessários.

A utilização de informações externas não deverá presumir que todos os dados disponíveis na internet podem ser livremente armazenados, redistribuídos ou incorporados à plataforma.

## 47.11. Registro e rastreabilidade das integrações

Cada processo de integração deverá possuir registro próprio.

As informações mínimas incluem:

- Identificação da fonte.
- Tipo de integração.
- Data e horário de obtenção.
- Arquivo ou serviço utilizado.
- Usuário ou processo responsável.
- Versão do conector.
- Quantidade de registros recebidos.
- Quantidade de registros aprovados.
- Quantidade de registros rejeitados.
- Transformações realizadas.
- Situação do processamento.
- Mensagens de erro, quando existentes.

Esses registros deverão permitir reconstruir o caminho percorrido pelas informações desde sua origem até sua utilização no sistema.

## 47.12. Estratégia de implementação

A implementação deverá ocorrer gradualmente, priorizando as integrações de maior relevância para o escopo inicial.

**Etapa 1 — importação de arquivos:**
- PDF.
- Excel.
- CSV.
- Cadastro manual.
- Modelos de importação por laboratório.

**Etapa 2 — integração meteorológica:**
- Avaliação das fontes disponíveis.
- Consulta de dados históricos.
- Registro de estações e localização.
- Padronização de variáveis e unidades.

**Etapa 3 — integração geográfica:**
- Importação de GeoJSON, GeoPackage e outros formatos.
- Cadastro de coordenadas.
- Associação de dados aos talhões.
- Integração com ferramentas de geoprocessamento.

**Etapa 4 — APIs externas:**
- Integração com laboratórios que disponibilizem APIs.
- Consulta automatizada de dados meteorológicos.
- Comunicação com plataformas agrícolas.

**Etapa 5 — interoperabilidade avançada:**
- Sincronização automática.
- Integração com sistemas de gestão agrícola.
- Processamento de séries históricas.
- Integração com serviços de sensoriamento remoto.
- Ampliação das fontes técnicas e científicas.

## 47.13. Resultado esperado

A arquitetura de integração deverá permitir que o AGROINTEL Soil evolua de uma aplicação baseada em registros manuais e arquivos locais para uma plataforma capaz de reunir informações de diferentes fontes.

A interoperabilidade deverá ampliar a capacidade de análise agronômica, relacionando fertilidade do solo, histórico de manejo, produtividade, clima e características geográficas.

Todas as informações externas deverão manter origem, qualidade, condições de utilização e rastreabilidade, garantindo que a ampliação das fontes de dados não comprometa a confiabilidade do sistema.

# 48. ESTRATÉGIA DE TESTES, VALIDAÇÃO TÉCNICA E HOMOLOGAÇÃO DO AGROINTEL SOIL

## 48.1. Objetivo

Estabelecer procedimentos para testar, verificar e validar os componentes do AGROINTEL Soil antes de sua disponibilização operacional.

A estratégia deverá contemplar tanto o funcionamento computacional quanto a confiabilidade agronômica dos resultados apresentados.

Os objetivos incluem:

- Identificar erros de programação.
- Verificar a integridade dos dados armazenados.
- Testar os cálculos e as classificações.
- Avaliar a consistência das interpretações agronômicas.
- Verificar a compatibilidade entre módulos.
- Identificar limitações operacionais.
- Evitar que funcionalidades incompletas sejam utilizadas como definitivas.
- Estabelecer critérios objetivos para aprovação de cada módulo.

## 48.2. Princípios de validação

O processo deverá seguir os seguintes princípios:

**Validação independente:** sempre que possível, os resultados deverão ser comparados com cálculos ou procedimentos independentes.

**Rastreabilidade:** cada teste deverá possuir identificação, dados de entrada, resultado esperado, resultado obtido e situação.

**Reprodutibilidade:** um teste deverá poder ser executado novamente nas mesmas condições.

**Separação entre validação técnica e agronômica:** o funcionamento correto de um cálculo não comprova, por si só, que a regra agronômica utilizada é adequada.

**Preservação dos dados:** os testes não deverão comprometer informações reais armazenadas no sistema.

**Aprovação controlada:** funcionalidades críticas deverão ser aprovadas antes de sua utilização operacional.

## 48.3. Categorias de testes

O AGROINTEL Soil deverá utilizar diferentes categorias de testes.

### 48.3.1. Testes unitários

Avaliam componentes individuais do sistema.

Exemplos:

- Conversão de unidades.
- Cálculo de indicadores.
- Aplicação de fórmulas.
- Comparação de valores com limites.
- Validação de campos.
- Identificação de unidades incompatíveis.
- Classificação de resultados laboratoriais.

Cada função deverá ser testada isoladamente, sempre que possível.

### 48.3.2. Testes de integração

Avaliam a comunicação entre diferentes componentes.

Exemplos:

- Cadastro de propriedade e associação de talhões.
- Cadastro de talhão e associação de amostras.
- Importação de laudo e armazenamento dos resultados.
- Consulta de resultados e aplicação de matrizes.
- Associação de análises com safras.
- Geração de relatórios a partir dos registros armazenados.

O objetivo é verificar se os módulos trabalham corretamente em conjunto.

### 48.3.3. Testes funcionais

Avaliam se as funcionalidades atendem aos requisitos definidos.

Exemplos:

- Cadastro de propriedades.
- Cadastro de talhões.
- Registro de amostras.
- Importação de documentos.
- Consulta de análises.
- Apresentação de diagnósticos.
- Geração de relatórios.
- Controle de usuários e permissões.

### 48.3.4. Testes de desempenho

Avaliam o comportamento da aplicação diante de diferentes volumes de dados e operações.

Deverão considerar:

- Tempo de resposta.
- Consumo de memória.
- Tempo de importação.
- Processamento de grandes planilhas.
- Consulta de históricos extensos.
- Geração de relatórios.
- Comportamento com múltiplos usuários, quando disponível.

### 48.3.5. Testes de segurança

Deverão avaliar:

- Controle de acesso.
- Proteção de credenciais.
- Restrição por propriedade.
- Permissões administrativas.
- Proteção dos documentos.
- Integridade dos registros.
- Acesso indevido a informações.
- Segurança das integrações externas.

### 48.3.6. Testes de recuperação

Deverão verificar se o sistema consegue recuperar suas informações após falhas.

Exemplos:

- Restauração de backups.
- Recuperação de arquivos.
- Recuperação após interrupção de operações.
- Verificação da integridade do banco.
- Recuperação após atualização malsucedida.

## 48.4. Validação do banco de dados

O banco de dados deverá ser submetido a testes específicos.

Deverão ser avaliados:

- Integridade dos relacionamentos.
- Restrições de chaves estrangeiras.
- Identificação de registros duplicados.
- Campos obrigatórios.
- Consistência das datas.
- Compatibilidade entre entidades.
- Preservação dos resultados originais.
- Persistência dos registros após reinicialização.

Também deverão ser testadas situações de erro, como tentativas de cadastrar uma amostra associada a um talhão inexistente.

A aplicação deverá impedir operações que comprometam a integridade dos registros.

## 48.5. Validação da importação de laudos

A importação deverá ser testada com documentos de diferentes laboratórios e formatos.

Os testes deverão contemplar:

- PDFs com texto selecionável.
- PDFs digitalizados.
- Planilhas Excel.
- Arquivos CSV.
- Documentos com diferentes organizações de tabelas.
- Resultados com diferentes unidades.
- Métodos analíticos distintos.
- Informações incompletas.
- Documentos com baixa qualidade de leitura.

A avaliação deverá verificar:

1. Identificação correta do documento.
2. Extração dos parâmetros.
3. Associação dos resultados às amostras.
4. Identificação das unidades.
5. Identificação dos métodos.
6. Reconhecimento das profundidades.
7. Identificação de campos ausentes.
8. Preservação do documento original.
9. Encaminhamento adequado para conferência humana.

A importação automática deverá ser aprovada somente quando atender aos critérios de confiança e consistência previamente estabelecidos.

## 48.6. Validação dos cálculos agronômicos

Os cálculos deverão ser testados com conjuntos de dados conhecidos e resultados de referência.

Cada cálculo deverá possuir:

- Identificação.
- Fórmula.
- Unidade de entrada.
- Unidade de saída.
- Condições de aplicação.
- Fonte técnica ou fundamentação.
- Resultado esperado.
- Tolerância numérica, quando aplicável.
- Versão da implementação.

Os resultados deverão ser comparados com cálculos independentes realizados por procedimentos confiáveis.

Deverão ser testados valores normais, extremos, ausentes e incompatíveis.

O sistema não deverá produzir resultados aparentemente válidos quando as condições necessárias para o cálculo não forem atendidas.

## 48.7. Validação das matrizes de interpretação

As matrizes agronômicas deverão passar por dois processos distintos:

**Validação documental e técnica:**

- Conferência da fonte.
- Verificação da tabela original.
- Identificação da cultura e do sistema de cultivo.
- Verificação do método analítico.
- Conferência das unidades.
- Identificação da profundidade.
- Verificação dos limites das classes.
- Registro das condições de aplicação.

**Validação computacional:**

- Verificação da estrutura da matriz.
- Teste dos limites inferiores e superiores.
- Teste dos valores exatamente iguais aos limites.
- Teste de valores intermediários.
- Identificação de intervalos sobrepostos.
- Identificação de lacunas.
- Verificação do comportamento para valores fora da faixa.

A aprovação computacional não substituirá a aprovação agronômica.

Uma matriz poderá estar corretamente implementada no código e ainda assim não ser adequada à realidade regional ou ao sistema de produção avaliado.

## 48.8. Validação regional das interpretações agronômicas

As interpretações utilizadas no AGROINTEL Soil deverão considerar as condições de aplicação das referências técnicas.

No escopo inicial, a avaliação deverá priorizar:

- Região do Vale do Araguaia, Mato Grosso.
- Cultura do milho de segunda safra.
- Sistema de plantio direto.
- Condição de sequeiro.
- Soja como cultura antecessora prioritária, mediante confirmação por talhão.
- Diferentes faixas de produtividade esperada.
- Características químicas e físicas dos solos.

As referências técnicas deverão ser avaliadas quanto à atualidade, representatividade e aplicabilidade regional.

Quando necessário, deverão ser consultados materiais complementares, instituições de pesquisa, profissionais habilitados e resultados experimentais.

As matrizes ainda não validadas regionalmente deverão permanecer identificadas como preliminares, sem serem apresentadas como recomendações definitivas.

## 48.9. Testes com dados de referência

O projeto deverá possuir conjuntos de dados utilizados exclusivamente para verificar os resultados do sistema.

Esses conjuntos poderão incluir:

- Análises laboratoriais fictícias.
- Laudos reais autorizados para utilização em testes.
- Dados de granulometria.
- Resultados de produtividade.
- Históricos de manejo.
- Dados meteorológicos.
- Exemplos de inconsistências.

Cada conjunto deverá possuir identificação e finalidade.

Os resultados esperados deverão ser documentados antes da execução dos testes, evitando ajustar o resultado esperado apenas para coincidir com o comportamento do programa.

## 48.10. Testes de situações excepcionais

O sistema deverá ser testado também em situações que possam provocar erros ou interpretações inadequadas.

Exemplos:

- Resultado laboratorial sem unidade.
- Método analítico desconhecido.
- Amostra sem profundidade identificada.
- Valor negativo em parâmetro que não admite essa condição.
- Ausência de teor de argila.
- Amostra associada a talhão inexistente.
- Duplicidade de identificação.
- Resultado fora dos limites da matriz.
- Arquivo corrompido.
- Documento sem dados legíveis.
- Falha durante a gravação.
- Interrupção da aplicação durante o processamento.

O comportamento esperado deverá ser impedir ou sinalizar operações incompatíveis, preservando as informações originais quando já recebidas.

## 48.11. Classificação das falhas encontradas

As falhas identificadas deverão ser classificadas conforme sua gravidade.

| Classificação | Descrição | Tratamento |
|---|---|---|
| Crítica | Compromete dados, segurança ou resultados agronômicos | Bloqueia a disponibilização |
| Alta | Compromete uma funcionalidade importante | Exige correção antes da aprovação do módulo |
| Moderada | Afeta parcialmente uma funcionalidade | Exige correção ou justificativa documentada |
| Baixa | Problema visual ou melhoria não essencial | Pode ser programada para atualização futura |

As falhas deverão possuir registro, responsável pelo tratamento, situação e evidência da correção.

## 48.12. Homologação dos módulos

A homologação deverá ocorrer após a conclusão dos testes técnicos e funcionais.

Cada módulo deverá passar por uma avaliação contendo:

- Requisitos atendidos.
- Testes executados.
- Resultados obtidos.
- Falhas identificadas.
- Correções realizadas.
- Limitações conhecidas.
- Aprovação responsável.

A homologação deverá ser registrada com identificação da versão do módulo e da aplicação.

A aprovação de um módulo não significará automaticamente que todos os demais componentes estejam homologados.

## 48.13. Estados de aprovação das funcionalidades

Cada funcionalidade poderá possuir os seguintes estados:

- Em desenvolvimento.
- Em testes.
- Em revisão técnica.
- Aprovada para uso interno.
- Homologada para uso operacional.
- Suspensa.
- Descontinuada.

A mudança de estado deverá ser registrada.

Funcionalidades incompletas, matrizes preliminares e regras ainda não aprovadas deverão permanecer identificadas de maneira clara.

## 48.14. Testes de regressão

Sempre que uma funcionalidade for modificada, deverão ser executados testes para verificar se componentes anteriormente aprovados continuam funcionando.

Esses testes deverão considerar:

- Cadastros existentes.
- Relacionamentos do banco de dados.
- Importação de documentos.
- Cálculos agronômicos.
- Classificações.
- Relatórios.
- Permissões.
- Histórico de dados.

Alterações no motor agronômico deverão incluir testes dos resultados anteriores, permitindo identificar mudanças inesperadas.

## 48.15. Registro e documentação dos testes

Os testes deverão possuir documentação própria.

Cada registro deverá conter:

| Campo | Descrição |
|---|---|
| Identificação | Código único do teste |
| Módulo | Componente avaliado |
| Objetivo | O que será verificado |
| Dados de entrada | Informações utilizadas |
| Resultado esperado | Resultado de referência |
| Resultado obtido | Resultado produzido |
| Situação | Aprovado, reprovado ou inconclusivo |
| Responsável | Pessoa que executou ou revisou |
| Data | Data da execução |
| Evidências | Arquivos, capturas ou registros |
| Observações | Limitações e comentários |

Os resultados deverão permanecer disponíveis para auditoria e comparação entre versões.

## 48.16. Estratégia de implementação

A estratégia de testes deverá ser incorporada desde as primeiras etapas do desenvolvimento.

A sequência proposta será:

1. Criar testes para as funcionalidades já implementadas.
2. Testar os cadastros e relacionamentos existentes.
3. Desenvolver testes para os resultados laboratoriais.
4. Criar conjuntos de dados de referência.
5. Validar os cálculos e conversões.
6. Testar as matrizes de interpretação.
7. Realizar validação agronômica das regras.
8. Testar importação e geração de relatórios.
9. Avaliar segurança e desempenho.
10. Homologar individualmente os módulos concluídos.

A validação deverá ser contínua, e não concentrada exclusivamente no final do projeto.

## 48.17. Resultado esperado

A estratégia deverá permitir demonstrar que cada componente do AGROINTEL Soil atende aos requisitos técnicos e agronômicos estabelecidos.

O sistema deverá apresentar resultados reproduzíveis, preservar a integridade dos dados e sinalizar situações em que não existam condições suficientes para realizar uma interpretação.

A homologação deverá representar uma etapa formal de aprovação, garantindo que funcionalidades incompletas ou regras agronômicas não validadas não sejam confundidas com recursos prontos para utilização profissional.

A confiabilidade do AGROINTEL Soil deverá ser construída por meio de testes documentados, validação independente e revisão técnica contínua.

# 49. GESTÃO DE REQUISITOS, PRIORIDADES E ROADMAP DE DESENVOLVIMENTO

## 49.1. Objetivo

Estabelecer uma metodologia para organizar, priorizar, acompanhar e controlar os requisitos e as etapas de desenvolvimento do AGROINTEL Soil.

O objetivo é transformar a arquitetura documentada em um plano executável, permitindo que o projeto evolua de maneira progressiva, organizada e compatível com os recursos disponíveis.

A gestão deverá permitir:

- Identificar as funcionalidades necessárias.
- Definir prioridades de desenvolvimento.
- Estabelecer dependências entre módulos.
- Organizar entregas por etapas.
- Acompanhar o progresso.
- Controlar alterações de escopo.
- Evitar desenvolvimento prematuro de funcionalidades.
- Garantir que os requisitos agronômicos sejam atendidos antes da implementação operacional.

## 49.2. Princípios de planejamento

O desenvolvimento deverá seguir os seguintes princípios:

**Desenvolvimento incremental:** implementar funcionalidades em etapas pequenas, testáveis e progressivas.

**Prioridade funcional:** desenvolver primeiro os componentes necessários para o funcionamento básico da plataforma.

**Dependência técnica:** funcionalidades que dependem de estruturas ainda não implementadas deverão aguardar sua conclusão.

**Validação antecipada:** testar cada módulo antes de ampliar suas funcionalidades.

**Controle de escopo:** novas ideias deverão ser registradas e avaliadas antes de alterar o planejamento.

**Viabilidade operacional:** priorizar funcionalidades compatíveis com os recursos computacionais, financeiros e humanos disponíveis.

**Rastreabilidade:** cada requisito deverá possuir identificação, situação e histórico de alterações.

## 49.3. Classificação dos requisitos

Os requisitos deverão ser organizados em categorias.

### 49.3.1. Requisitos funcionais

Descrevem o que o sistema deverá fazer.

Exemplos:

- Cadastrar propriedades.
- Cadastrar talhões.
- Registrar amostras.
- Importar laudos.
- Armazenar resultados laboratoriais.
- Interpretar parâmetros.
- Consultar históricos.
- Gerar relatórios.

### 49.3.2. Requisitos não funcionais

Descrevem as características de funcionamento da plataforma.

Exemplos:

- Segurança.
- Desempenho.
- Disponibilidade.
- Usabilidade.
- Escalabilidade.
- Integridade dos dados.
- Manutenibilidade.

### 49.3.3. Requisitos agronômicos

Descrevem os critérios técnicos necessários para interpretar e utilizar os dados.

Exemplos:

- Métodos analíticos compatíveis.
- Matrizes de interpretação.
- Critérios de classificação.
- Fórmulas de cálculo.
- Condições de aplicação.
- Referências técnicas.
- Validação regional.

### 49.3.4. Requisitos de infraestrutura

Descrevem os recursos necessários para executar e manter a plataforma.

Exemplos:

- Ambiente Python.
- Banco de dados.
- Armazenamento de documentos.
- Rotinas de backup.
- Servidor, quando necessário.
- Serviços externos e integrações.

## 49.4. Priorização das funcionalidades

As funcionalidades deverão ser classificadas conforme sua importância e dependência.

Será adotada inicialmente a seguinte classificação:

| Prioridade | Classificação | Significado |
|---|---|---|
| P0 | Essencial | Necessária para o funcionamento básico ou para a integridade do sistema |
| P1 | Alta | Necessária para completar o primeiro produto funcional |
| P2 | Média | Importante para ampliar a capacidade da plataforma |
| P3 | Futura | Funcionalidade avançada ou dependente de etapas posteriores |

A prioridade poderá ser revisada conforme o andamento do projeto.

Uma funcionalidade tecnicamente simples não deverá receber prioridade elevada apenas por ser fácil de implementar. Sua relevância para o produto deverá ser considerada.

## 49.5. Dependências entre funcionalidades

O desenvolvimento deverá respeitar as dependências existentes entre os módulos.

Exemplos:

- O cadastro de amostras depende da existência de propriedades e talhões.
- O armazenamento de resultados depende da estrutura de amostras e do catálogo de parâmetros.
- A interpretação depende de resultados validados, métodos identificados e matrizes aprovadas.
- A geração de diagnósticos depende do processamento agronômico.
- A elaboração de relatórios depende da disponibilidade de dados e diagnósticos.
- A importação automática depende dos mecanismos de extração, padronização e validação.

As dependências deverão ser documentadas para evitar a implementação de funcionalidades sem as estruturas necessárias.

## 49.6. Roadmap geral do AGROINTEL Soil

O desenvolvimento será dividido em fases progressivas.

### Fase 1 — Fundação da plataforma

**Objetivo:** estabelecer a estrutura básica de funcionamento.

Funcionalidades:

- Configuração do ambiente.
- Organização do código-fonte.
- Inicialização do banco de dados.
- Cadastro de propriedades.
- Cadastro de talhões.
- Cadastro de amostras.
- Navegação entre módulos.
- Preservação dos dados.
- Backups iniciais.

**Resultado esperado:** aplicação local funcional, com estrutura de dados organizada.

### Fase 2 — Gestão de análises laboratoriais

**Objetivo:** permitir o armazenamento e gerenciamento de resultados de análises de solo.

Funcionalidades:

- Catálogo de parâmetros.
- Cadastro de métodos analíticos.
- Cadastro de unidades.
- Registro de resultados laboratoriais.
- Identificação da origem dos resultados.
- Controle de profundidade.
- Validação de consistência.
- Preservação dos laudos originais.

**Resultado esperado:** plataforma capaz de armazenar análises de solo de maneira estruturada e rastreável.

### Fase 3 — Importação e processamento de laudos

**Objetivo:** reduzir o trabalho manual de inserção de resultados.

Funcionalidades:

- Importação de PDF.
- Importação de Excel.
- Importação de CSV.
- Extração de informações.
- Modelos de importação por laboratório.
- OCR para documentos digitalizados.
- Conferência assistida.
- Importação automática condicionada à validação.

**Resultado esperado:** fluxo de recebimento e processamento de laudos com controle de qualidade.

### Fase 4 — Inteligência agronômica inicial

**Objetivo:** desenvolver os primeiros mecanismos de interpretação de fertilidade do solo.

Funcionalidades:

- Matrizes de interpretação.
- Controle de versões das matrizes.
- Classificação de resultados.
- Cálculos determinísticos.
- Identificação de incompatibilidades.
- Diagnóstico de fósforo.
- Apresentação das referências técnicas.
- Registro das condições de aplicação.

**Resultado esperado:** primeiro módulo de diagnóstico agronômico funcional, com regras documentadas e tecnicamente aprovadas.

### Fase 5 — Histórico agronômico

**Objetivo:** relacionar fertilidade do solo com o histórico produtivo e de manejo.

Funcionalidades:

- Cadastro de safras.
- Histórico de culturas.
- Registro de operações agrícolas.
- Histórico de correção e adubação.
- Registro de produtividade.
- Associação entre análises e safras.
- Comparação temporal de resultados.

**Resultado esperado:** acompanhamento longitudinal da fertilidade e do histórico agronômico dos talhões.

### Fase 6 — Diagnósticos e relatórios

**Objetivo:** transformar os dados processados em informações úteis para o planejamento agronômico.

Funcionalidades:

- Painel de diagnósticos.
- Relatórios técnicos.
- Comparações entre amostras.
- Histórico de fertilidade.
- Identificação de limitações.
- Apresentação de referências e justificativas.
- Exportação de documentos.

**Resultado esperado:** ferramenta de apoio à decisão agronômica, com informações organizadas e rastreáveis.

### Fase 7 — Integrações ambientais e geográficas

**Objetivo:** ampliar a interpretação por meio da integração de informações espaciais e ambientais.

Funcionalidades:

- Dados meteorológicos.
- Localização geográfica.
- Limites de propriedades e talhões.
- Dados de relevo.
- Sensoriamento remoto.
- Séries históricas ambientais.
- Associação entre dados ambientais e agronômicos.

**Resultado esperado:** ampliação da capacidade de interpretação contextualizada.

### Fase 8 — Expansão da plataforma

**Objetivo:** preparar o AGROINTEL Soil para utilização ampliada e novos produtos.

Possibilidades:

- Acesso multiusuário.
- Plataforma online.
- Integração com laboratórios.
- Integração com sistemas agrícolas.
- Módulos de análise foliar.
- Análise de água.
- Inteligência artificial como camada auxiliar.
- Expansão para novas culturas e regiões.

**Resultado esperado:** plataforma ampliável, preparada para novas funcionalidades e modalidades de utilização.

## 49.7. Critérios de conclusão de cada fase

Uma fase não deverá ser considerada concluída apenas porque seus arquivos foram programados.

A conclusão deverá considerar:

1. Funcionalidades implementadas.
2. Requisitos atendidos.
3. Testes executados.
4. Falhas críticas corrigidas.
5. Integridade dos dados verificada.
6. Documentação atualizada.
7. Limitações registradas.
8. Aprovação correspondente à natureza da funcionalidade.

Nos módulos agronômicos, também será necessária a avaliação das referências, condições de aplicação e critérios técnicos.

## 49.8. Gestão de requisitos e alterações

Cada requisito deverá possuir identificação única.

Exemplo:

- `REQ-FUN-001`: cadastro de propriedades.
- `REQ-FUN-002`: cadastro de talhões.
- `REQ-AGR-001`: classificação de fósforo por matriz aprovada.
- `REQ-SEG-001`: controle de acesso por propriedade.
- `REQ-TEC-001`: preservação dos resultados originais.

O registro de cada requisito deverá contemplar:

- Identificação.
- Descrição.
- Categoria.
- Prioridade.
- Módulo relacionado.
- Dependências.
- Situação.
- Critério de aceitação.
- Histórico de alterações.

Novas funcionalidades deverão ser registradas antes de sua incorporação ao planejamento.

Alterações que afetem dados, regras agronômicas ou arquitetura deverão passar por avaliação específica.

## 49.9. Gestão do desenvolvimento

O acompanhamento deverá utilizar estados padronizados:

- Não iniciado.
- Planejado.
- Em desenvolvimento.
- Em testes.
- Em revisão.
- Aprovado.
- Homologado.
- Suspenso.
- Descontinuado.

O estado deverá refletir a situação real da funcionalidade.

Não deverão ser consideradas concluídas funcionalidades que ainda não passaram pelos testes necessários.

## 49.10. Estratégia de entregas

O desenvolvimento deverá produzir entregas funcionais progressivas.

Cada entrega deverá permitir avaliar o resultado alcançado e identificar os próximos obstáculos.

As entregas poderão incluir:

- Nova funcionalidade.
- Correção de erro.
- Atualização do banco de dados.
- Nova matriz agronômica.
- Melhoria de importação.
- Novo relatório.
- Atualização da documentação.

Sempre que possível, cada entrega deverá preservar o funcionamento dos componentes anteriormente aprovados.

## 49.11. Limites de escopo do primeiro produto

Para evitar expansão prematura, o primeiro produto deverá permanecer concentrado em seu objetivo principal.

O escopo inicial prioritário será:

- Cadastro de propriedades.
- Cadastro de talhões.
- Cadastro de amostras de solo.
- Importação e armazenamento de laudos.
- Catálogo de parâmetros e métodos.
- Controle de qualidade dos resultados.
- Interpretação inicial de fósforo.
- Histórico básico das análises.
- Diagnóstico e apresentação dos resultados.

O foco agronômico continuará sendo o milho de segunda safra em plantio direto e sequeiro no Vale do Araguaia-MT.

A ampliação para outras culturas, regiões, matrizes laboratoriais e sistemas de produção deverá ocorrer de maneira planejada.

## 49.12. Critério para inclusão de novas funcionalidades

Antes de iniciar uma nova funcionalidade, deverão ser avaliadas:

- Sua contribuição para o objetivo do produto.
- Sua necessidade operacional.
- Sua dependência de outros módulos.
- Sua complexidade técnica.
- Sua disponibilidade de referências e dados.
- Seu custo de implementação.
- Seu impacto sobre funcionalidades existentes.
- Sua necessidade de validação agronômica.

Funcionalidades interessantes, mas sem necessidade imediata, poderão ser registradas no planejamento futuro sem interromper as prioridades atuais.

## 49.13. Resultado esperado

O roadmap deverá transformar a arquitetura do AGROINTEL Soil em um plano progressivo de desenvolvimento.

A gestão de requisitos permitirá acompanhar o que já foi implementado, o que está em desenvolvimento e o que permanece planejado.

A priorização deverá evitar dispersão de esforços e garantir que a plataforma seja construída sobre uma base funcional, segura e tecnicamente confiável.

O desenvolvimento deverá avançar por entregas verificáveis, preservando a possibilidade de expansão sem comprometer as estruturas já estabelecidas.
