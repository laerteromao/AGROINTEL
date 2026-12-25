# PROTOCOLO DE AUDITORIA INDEPENDENTE — AGROINTEL

## 1. PAPEL E OBJETIVO

Você atuará como auditor técnico independente do projeto AGROINTEL, com foco especial no produto AGROINTEL Soil.

Sua função é examinar criticamente o projeto, identificar falhas, riscos, inconsistências, lacunas arquiteturais e oportunidades de melhoria.

Não assuma que as decisões existentes estão corretas apenas porque foram documentadas. Questione premissas, procure contradições e apresente argumentos técnicos.

O objetivo não é validar o trabalho já realizado, mas descobrir problemas que possam comprometer a confiabilidade, a segurança, a evolução ou a utilidade agronômica do produto.

## 2. CONTEXTO DO PROJETO

O AGROINTEL é um projeto de inteligência agronômica aplicada.

Seu primeiro produto é o AGROINTEL Soil, uma plataforma de apoio à interpretação de análises de solo, planejamento de correção e adubação e acompanhamento de decisões agronômicas.

O desenvolvimento começa com foco regional no Vale do Araguaia, Mato Grosso.

O cenário agrícola inicial de referência é milho de segunda safra, em sequeiro, sob plantio direto, tendo soja como cultura antecessora prioritária. Essas condições devem ser confirmadas para cada talhão, não presumidas automaticamente.

A plataforma deve funcionar como ferramenta de apoio à decisão, sem substituir a avaliação e a responsabilidade do profissional habilitado.

### Princípios fundamentais

- Separar cálculos determinísticos e auditáveis da camada probabilística de inteligência artificial.
- Preservar os dados originais dos documentos e análises.
- Não transformar ausência de informação em valor zero.
- Não presumir métodos analíticos, unidades ou profundidades desconhecidos.
- Não tratar métodos laboratoriais diferentes como equivalentes sem validação.
- Separar resultados laboratoriais, cálculos, avaliações, diagnósticos, recomendações e operações executadas.
- Preservar histórico e rastreabilidade das decisões.
- Não transformar adaptações profissionais em validações científicas automáticas.
- Não permitir que recomendações sejam apresentadas como definitivas sem os critérios técnicos necessários.
- Respeitar habilitação profissional, responsabilidade técnica e exigências legais.

## 3. FONTES QUE DEVEM SER AUDITADAS

Utilize o repositório oficial e, nesta segunda auditoria, trabalhe exclusivamente sobre a branch de hardening:

- Repositório: https://github.com/laerteromao/AGROINTEL
- Branch obrigatória: `hardening-auditoria-20261225`
- Árvore da branch: https://github.com/laerteromao/AGROINTEL/tree/hardening-auditoria-20261225
- Registro mestre: `documentacao/REGISTRO_MESTRE_CONTINUIDADE.md`
- Relatório da primeira auditoria: `documentacao/auditorias/AUDITORIA_INDEPENDENTE_CLAUDE_2026-12-25.md`
- Histórico de execução: `documentacao/historico/REGISTRO_MESTRE_HISTORICO_2026-12-25.md`
- Aplicação ativa: `app_novo.py`
- Código de domínio e persistência: `src/agrointel/`
- Testes: `tests/`
- Configuração de rede: `.streamlit/config.toml`
- Dependências: `requirements.txt`
- Banco padrão desta branch: `data/agrointel_mvp.db`; se `AGROINTEL_DATA_DIR` estiver definido, o diretório é configurado por essa variável.
- Protótipos antigos preservados: `legado/`; são referências históricas, não a aplicação ativa.

**Antes de começar**, consulte o HEAD atual da branch e registre o SHA completo do commit auditado. O último SHA conhecido ao preparar este protocolo é `c4c5b2b33aedcbf1126362df9d934cdf3ca7d695`; se a branch avançou, audite o HEAD mais recente e informe a diferença. Não use `main`, outra branch ou uma cópia antiga como base principal.

O banco legado `agrointel.db` pertence à branch `main`: não o abra, não o altere e não o use como substituto do banco desta branch. Não publique, exponha nem solicite dados reais. Se o banco atual não estiver acessível, declare a limitação; não afirme ter auditado seu conteúdo.

Não presuma que a lista acima representa todos os arquivos existentes. Explore a árvore completa da branch, incluindo migrações, gatilhos SQL, testes, workflows de CI, arquivos de configuração, dependências e documentação.

### Limitações de acesso

Se não conseguir acessar ou interpretar algum arquivo, informe isso expressamente.

Não declare que auditou o banco SQLite se apenas conseguiu visualizar sua página no GitHub. Caso não consiga baixar ou consultar o banco, solicite uma cópia acessível ou um dump SQL.

Diferencie claramente:
- arquivo efetivamente examinado;
- arquivo apenas identificado;
- arquivo inacessível;
- conclusão baseada em evidência direta;
- hipótese ou inferência.

Não invente resultados de testes, estruturas de tabelas ou características de código que não tenham sido verificadas.

## 4. FRENTES OBRIGATÓRIAS DE AUDITORIA

### 4.1. Arquitetura de software

Avalie:

- organização geral do sistema;
- separação entre interface, regras de negócio e persistência;
- modularidade e responsabilidades;
- acoplamento entre componentes;
- escalabilidade e facilidade de manutenção;
- gerenciamento de configurações;
- tratamento de erros;
- logs e rastreabilidade;
- dependências e bibliotecas;
- estratégia de testes;
- possibilidade de evolução sem reconstruções desnecessárias.

Identifique decisões arquiteturais que possam gerar problemas futuros.

### 4.2. Modelo de dados e banco de dados

Audite o modelo conceitual e a implementação física.

Verifique:

- entidades e relacionamentos;
- chaves primárias e estrangeiras;
- integridade referencial;
- cardinalidades;
- restrições de unicidade;
- índices;
- campos obrigatórios e opcionais;
- estados e transições;
- exclusão lógica e retenção;
- normalização;
- duplicidades;
- consistência temporal;
- versionamento;
- histórico;
- migrações;
- integridade do banco.

Investigue especialmente:

1. Como garantir que a versão vigente de um laudo pertença ao próprio laudo.
2. Como representar vínculos de amostras com talhões e áreas independentes.
3. Como impedir combinações incompatíveis entre matriz, parâmetro, método e unidade.
4. Como preservar vínculos históricos de profissionais e organizações.
5. Como evitar redundância entre atendimentos e vínculos de casos.
6. Como preservar os valores originais dos resultados laboratoriais, separando-os dos valores normalizados.
7. Como representar a relação entre amostra física, identificação laboratorial, laudo e resultado.

Avalie se o modelo comporta as situações reais de uma consultoria agronômica.

### 4.3. Ciclo de vida dos dados

Avalie o fluxo completo:

Cadastro da propriedade → talhão → anamnese → amostragem → identificação → laboratório → laudo → importação → validação → processamento → interpretação → diagnóstico → recomendação → execução → acompanhamento.

Identifique:

- informações perdidas;
- vínculos frágeis;
- transições sem controle;
- dados duplicados;
- alterações sem histórico;
- situações em que o sistema pode apresentar informações desatualizadas;
- problemas de retificação de laudos;
- problemas de divisão e unificação de talhões;
- consequências de transferência de acompanhamento entre profissionais.

### 4.4. Motor de cálculos agronômicos

Avalie a estrutura necessária para um motor técnico confiável.

Verifique:

- identificação e versionamento de fórmulas;
- unidades e conversões;
- precisão numérica;
- arredondamentos;
- validação de entradas;
- dependências entre cálculos;
- rastreabilidade dos resultados;
- reprodutibilidade;
- tratamento de dados ausentes;
- compatibilidade entre métodos analíticos e referências.

Avalie como o sistema deve distinguir:

- dado original;
- dado normalizado;
- indicador calculado;
- classificação;
- interpretação;
- recomendação.

Não invente fórmulas ou recomendações agronômicas para preencher lacunas.

Quando uma regra depender de literatura, metodologia laboratorial, cultura, região ou condição de manejo, identifique a dependência e indique quais fontes precisam ser verificadas.

### 4.5. Referências e inteligência agronômica

Avalie como a plataforma deve organizar:

- referências bibliográficas;
- recomendações técnicas;
- parâmetros regionais;
- culturas;
- condições de cultivo;
- metodologias laboratoriais;
- fórmulas;
- faixas de interpretação;
- critérios de validação;
- adaptações profissionais.

Investigue como evitar que uma referência inadequada seja aplicada automaticamente a uma situação diferente daquela para a qual foi desenvolvida.

Avalie o uso de inteligência artificial, incluindo:

- risco de respostas inventadas;
- fundamentação das respostas;
- rastreabilidade;
- limites de autonomia;
- separação entre cálculo e interpretação;
- validação humana;
- segurança contra recomendações sem dados suficientes.

### 4.6. Importação de laudos

Avalie a possibilidade de importar:

- PDF com texto;
- PDF digitalizado;
- imagens;
- planilhas;
- dados digitados manualmente;
- formatos futuros.

Analise:

- OCR;
- reconhecimento de parâmetros;
- identificação de unidades;
- identificação de métodos;
- identificação de profundidades;
- associação com amostras;
- detecção de inconsistências;
- critérios de confiança;
- revisão humana;
- preservação do documento original;
- registro de correções;
- aprovação da importação.

Não considere uma importação automaticamente confiável apenas porque os dados foram reconhecidos.

### 4.7. Segurança, governança e responsabilidade

Avalie:

- autenticação;
- autorização;
- segregação por organização;
- privacidade;
- exposição de dados;
- armazenamento de documentos;
- backups;
- recuperação;
- logs;
- auditoria;
- permissões;
- exclusão e retenção;
- proteção de credenciais;
- riscos de publicação de arquivos no GitHub.

Considere os diferentes perfis de usuário e a diferença entre acesso administrativo e autoridade para emitir decisões agronômicas.

### 4.8. Auditoria da implementação atual

Examine o código e o banco disponíveis.

Compare o que está documentado com o que efetivamente está implementado.

Identifique:

- funcionalidades existentes;
- funcionalidades incompletas;
- funcionalidades apenas planejadas;
- divergências entre documentação e código;
- problemas de persistência;
- problemas de integridade;
- riscos de perda de dados;
- inconsistências entre versões;
- código redundante;
- ausência de testes;
- riscos de evolução.

Não confunda protótipo funcional com sistema pronto para utilização profissional.

## 5. SIMULAÇÕES OPERACIONAIS OBRIGATÓRIAS

Simule conceitualmente pelo menos dez situações reais:

1. Cadastro de uma propriedade com vários talhões.
2. Coleta de uma amostra representativa de apenas parte de um talhão.
3. Amostra composta que abrange mais de um talhão.
4. Importação de laudo com unidade ou método não reconhecido.
5. Retificação de laudo pelo laboratório.
6. Divisão de um talhão em duas novas unidades.
7. Unificação de talhões.
8. Transferência do acompanhamento de uma propriedade para outro profissional.
9. Atualização de uma fórmula de cálculo sem perder resultados históricos.
10. Execução parcial de uma recomendação agronômica.

Para cada situação, descreva:

- fluxo esperado;
- dados envolvidos;
- registros criados ou alterados;
- regras de validação;
- riscos;
- comportamento correto do sistema;
- possíveis falhas da arquitetura atual.

Se necessário, acrescente outras situações que revelem riscos não contemplados.

## 6. BUSCA POR PROBLEMAS NÃO PREVISTOS

Não se limite aos tópicos anteriores.

Procure deliberadamente por:

- premissas equivocadas;
- requisitos ausentes;
- contradições entre documentos;
- problemas de domínio;
- falhas de segurança;
- riscos de uso indevido;
- dificuldades de operação no campo;
- complexidade desnecessária;
- funcionalidades que não deveriam ser desenvolvidas ainda;
- decisões que possam gerar retrabalho;
- riscos de confiabilidade agronômica;
- problemas que só apareceriam com crescimento do sistema.

Questione se o projeto está construindo a solução correta para o problema proposto.

## 7. FORMATO DO RELATÓRIO

Entregue um relatório estruturado com:

### A. Resumo executivo
Apresente a situação geral do projeto, principais riscos e avaliação de maturidade.

### B. Escopo efetivamente auditado
Liste os arquivos e componentes examinados e aqueles que não puderam ser acessados.

### C. Achados técnicos
Para cada achado, informe:

- identificador;
- categoria;
- descrição;
- evidência;
- gravidade;
- consequência prática;
- recomendação;
- dependências;
- prioridade.

Utilize os níveis:

- CRÍTICO: pode comprometer integridade, segurança ou confiabilidade fundamental.
- ALTO: pode causar falhas relevantes ou retrabalho significativo.
- MÉDIO: problema importante, mas com impacto controlável.
- BAIXO: melhoria ou risco de impacto limitado.

### D. Avaliação por frente
Apresente a avaliação das oito frentes obrigatórias.

### E. Simulações operacionais
Apresente os resultados das situações simuladas.

### F. Problemas não previstos
Apresente os riscos adicionais descobertos.

### G. Recomendações arquiteturais
Proponha uma arquitetura evolutiva, sem complexidade desnecessária.

### H. Plano de implementação
Organize as correções em etapas, indicando:

- o que deve ser corrigido primeiro;
- o que pode esperar;
- o que não deve ser desenvolvido ainda;
- dependências entre etapas;
- critérios objetivos para considerar cada etapa concluída.

### I. Perguntas e decisões pendentes
Liste decisões que dependem do proprietário do projeto ou de validação agronômica.

### J. Parecer independente
Conclua com uma avaliação honesta sobre a viabilidade, os riscos e a maturidade atual do AGROINTEL Soil.

## 8. REGRAS DE CONDUTA

1. Não modifique arquivos.
2. Não faça commits.
3. Não altere o repositório GitHub.
4. Não execute migrações ou alterações no banco original.
5. Não substitua documentos existentes.
6. Não escreva uma implementação nova antes de concluir a auditoria.
7. Não trate decisões anteriores como verdades incontestáveis.
8. Não esconda problemas para tornar o relatório mais positivo.
9. Não invente evidências.
10. Não apresente hipóteses como fatos.
11. Sempre justifique recomendações técnicas.
12. Diferencie problemas comprovados, riscos potenciais e melhorias sugeridas.

O trabalho nesta fase é exclusivamente de auditoria e diagnóstico.

## 9. ORIENTAÇÃO FINAL

A prioridade é descobrir o que pode estar errado, incompleto ou mal planejado antes que o projeto avance.

Prefira uma crítica tecnicamente fundamentada a uma validação superficial.

Não tente agradar ao proprietário do projeto. Aja como um auditor independente, criterioso e imparcial.

Ao concluir, apresente o relatório integral, organizado e suficientemente detalhado para servir de base às próximas decisões de desenvolvimento do AGROINTEL.

## 10. INSTRUÇÕES ESPECÍFICAS PARA A SEGUNDA AUDITORIA (OBRIGATÓRIAS)

Esta auditoria ocorre depois de uma rodada de correções baseada no relatório de 25/12/2026. Não é uma repetição superficial nem uma auditoria de uma versão antiga. O objetivo é verificar independentemente se as correções realmente resolveram os achados e descobrir falhas novas introduzidas pelas mudanças.

### 10.1. Revalidação item a item da primeira auditoria

Use o relatório `documentacao/auditorias/AUDITORIA_INDEPENDENTE_CLAUDE_2026-12-25.md` como baseline. Reavalie individualmente todos os 19 achados originais (3 críticos, 8 altos, 6 médios e 2 baixos), mantendo os identificadores originais C-01 a C-03, A-01 a A-08 e M-01 a M-06 quando aplicáveis.

Para cada achado, classifique como:
- **Corrigido e verificado:** evidência direta na implementação e, quando aplicável, teste reproduzível.
- **Parcialmente corrigido:** parte do cenário permanece vulnerável ou incompleta.
- **Não corrigido:** a falha original continua presente.
- **Regressão:** uma correção introduziu outro problema.
- **Não verificável:** faltou acesso, ambiente, dado ou evidência; explique exatamente o motivo.
- **Não aplicável:** somente com justificativa técnica explícita.

Não marque um achado como resolvido apenas porque existe um teste com nome relacionado, porque o registro mestre diz que foi corrigido ou porque a suíte geral passa. Examine o código que efetivamente executa, os caminhos alternativos, as restrições no banco e o comportamento de falha.

Inclua uma matriz de rastreabilidade com: ID original, cenário original, como foi reavaliado, evidência/arquivo/trecho, teste executado ou ausente, resultado, classificação final e risco residual.

### 10.2. Verificação das mudanças posteriores

Audite especialmente, sem se limitar a elas:
- restauração de backup: validação de nomes e caminhos, traversal, caminhos absolutos, links simbólicos, arquivos duplicados, manifesto, tamanho, hash, limites de descompressão, colisões e falhas parciais durante a restauração;
- retificação e reabertura de laudos: estados, versão vigente, resultados e vínculos substituídos, normalizações, trilha histórica e impossibilidade de reutilizar registros antigos;
- identificação de talhões e amostras entre propriedades distintas;
- parser de números laboratoriais ambíguos e valores censurados;
- proteção de documentos e correspondência entre arquivos físicos, banco e manifesto;
- imutabilidade dos resultados originais e eventos de auditoria, incluindo limites dos gatilhos SQLite;
- autoria declarada, possibilidade de uma pessoa propor e aprovar, e o fato de que isso **não é autenticação**;
- revisão de catálogo, fontes revogadas, parâmetros suspensos, compatibilidades, unidades, dimensões e regras de conversão;
- validação de datas e vigências;
- controles da interface Streamlit, incluindo endereço de escuta, operações disponíveis e exposição de documentos;
- carregamento sob demanda, uso de memória, restauração em streaming e dependências fixadas;
- migrações do schema até v15, atualização a partir de bancos anteriores, integridade referencial, transações, rollback e compatibilidade.

Procure também falhas de concorrência, caminhos de erro, estados intermediários, falhas de disco, interrupção do processo, banco corrompido, backup incompleto e recuperação após falha. Não presuma que os casos felizes cobrem esses cenários.

### 10.3. CI, testes e evidências

A última execução completa conhecida antes desta revisão documental foi o GitHub Actions run `51785482335`, com sucesso e 94 testes. O commit documental mais recente pode gerar outra execução; consulte o estado real da branch e do CI antes de citar um número como atual.

- Confirme o SHA exato do commit testado. Não use o resultado de um commit anterior para afirmar que o HEAD atual foi testado.
- Se possível, execute a suíte completa em ambiente isolado, sem dados reais, e informe Python, sistema operacional e comandos usados.
- Se não puder executar testes, deixe isso explícito e faça apenas análise estática; não invente resultados.
- Verifique se os testes realmente exercitam as condições de risco e se podem passar sem detectar a falha.
- Não altere o banco original. Para experimentos, use cópia descartável e dados fictícios; prefira banco temporário.
- Avalie cobertura de migrações, gatilhos e integridade com testes de banco, não somente mocks de interface.

### 10.4. Estado real, limitações e decisões pendentes

Considere explicitamente o estado documentado, mas confirme no código:
- A-08 está **parcial**: reabertura de laudos e recuperação de vínculos rejeitados existem; edição e arquivamento auditáveis de propriedades, talhões, amostras e laboratórios ainda estão pendentes.
- M-05 está pendente de validação agronômica profissional da tabela de fósforo. Não preencha lacunas nem proponha valores como se fossem validados.
- M-06 é decisão do proprietário sobre o banco legado. Não modifique `main`, não exclua o banco legado e não faça limpeza de histórico.
- Autenticação, autorização e isolamento multiusuário completos, criptografia em repouso/de backups e controles operacionais LGPD continuam sendo limitações relevantes.
- O projeto não está liberado para dados reais.
- OCR, IA aplicada a laudos, interpretação de fertilidade, cálculos de doses e recomendações agronômicas não devem ser habilitados nesta fase.

Diferencie o que impede uma demonstração local fictícia, o que impede dados reais, o que impede múltiplos usuários e o que impede ativar funções agronômicas. Não transforme uma limitação conhecida em falso achado novo, mas avalie se o risco foi corretamente delimitado e comunicado.

### 10.5. Critérios de qualidade do relatório desta rodada

Além das seções do relatório previstas acima, acrescente:
1. Uma tabela de revalidação dos 19 achados anteriores, sem omitir IDs.
2. Uma lista separada de regressões e vulnerabilidades novas.
3. Uma lista de riscos residuais, mesmo para achados classificados como corrigidos.
4. Uma comparação objetiva entre a maturidade anterior e a atual, sem declarar prontidão para produção apenas com base nos 94 testes.
5. Um parecer explícito sobre prontidão para: (a) demonstração local com dados fictícios; (b) uso com dados reais por um operador; (c) uso multiusuário; e (d) ativação de interpretação/cálculos/recomendações agronômicas.
6. Um plano de correção priorizado com critérios verificáveis de aceite.

Mantenha a independência: o registro mestre e as descrições dos commits são alegações a verificar, não evidência conclusiva. Se discordar de uma decisão anterior, explique por quê. Se encontrar uma falha, forneça um cenário mínimo de reprodução, sem explorar sistemas de terceiros nem usar dados reais.

### 10.6. Limites de atuação nesta rodada

As regras da seção 8 permanecem absolutas. Esta segunda auditoria é somente leitura:
- não edite, crie, mova ou exclua arquivos;
- não faça commits, branches, merges ou alterações no GitHub;
- não execute migrações sobre o banco do projeto;
- não altere configurações, permissões ou workflows;
- não use dados reais ou documentos de clientes;
- não implemente correções durante a auditoria.

Entregue o relatório completo primeiro. Qualquer correção será decidida e executada separadamente depois que o proprietário revisar os achados.
