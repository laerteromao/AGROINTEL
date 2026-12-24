# AGROINTEL Soil — plano técnico e critérios de maturidade

**Versão:** 0.2 · **Estado:** fluxo laboratorial manual inicial, não produção.

## Decisões
1. Python, Streamlit e SQLite em monólito modular local.
2. Banco separado agrointel_mvp.db; o banco legado permanece intocado.
3. UUID textual, FK habilitada, exclusão restritiva e migração versionada.
4. Valores originais do laudo separados dos campos normalizados.
5. Ausência de informação não vira zero nem valor presumido.
6. Associação laudo-amostra explícita via report_samples.
7. Amostra pode abranger vários talhões sem distribuição automática dos resultados.
8. Motor de cálculo e recomendação permanecem desabilitados.

## Escopo implementado
Cadastros/listagens de propriedades, talhões e amostras; vínculo multi-talhão; validação de campos, áreas e profundidades; eventos básicos de auditoria; integridade SQLite; função de backup; migração v2; cadastro de laboratórios e laudos; associação explícita entre rótulo laboratorial e amostra interna; transcrição manual dos resultados preservando texto e unidade originais; revisão humana de vínculos/resultados e encerramento do laudo; testes iniciais.

## Lacunas conhecidas
- A interface não armazena o arquivo original; registra apenas nome, tipo informado e hash opcional. Armazenamento seguro do documento ainda precisa ser implementado.
- Importação PDF/OCR/planilhas não está implementada.
- A revisão manual não identifica profissional autenticado; autenticação e atribuição formal permanecem pendentes.
- O catálogo de parâmetros, matrizes, métodos e unidades ainda não existe; campos normalizados permanecem nulos.
- A consistência entre organização das FKs relacionadas precisa de reforço no banco/serviços.
- Migração inicial agora executa DDL e atualização de versão em transação explícita; ainda faltam testes de upgrade entre versões e recuperação de falhas em ambiente real.
- Auditoria não possui snapshots completos nem trilha inviolável.
- Não há autenticação, autorização, criptografia, retenção, cópia externa automatizada ou restauração validada.
- Testes de UI, concorrência e segurança ainda não foram executados.
- A validação de profundidade rejeita pares incompletos; amostras sem profundidade permanecem permitidas.
- A consistência organizacional das relações ainda precisa ser reforçada por chaves estrangeiras compostas ou mecanismo equivalente.

## Portões antes de dados reais
### P0 — segurança e integridade
Autenticação/autorização; isolamento organizacional; política LGPD/retenção; armazenamento seguro; backup externo e restauração testada; auditoria de alterações; migrações robustas; revisão de segurança.

### P1 — fluxo laboratorial
Armazenamento seguro do documento original e hash verificável; versões/retificação; staging de importação; revisão humana com autoria autenticada; vínculo rótulo laboratorial-amostra física; catálogo compatível de matriz/parâmetro/método/unidade.

### P2 — cálculo agronômico
Fórmulas versionadas e documentadas; fonte, escopo e condições; validação de método/unidade/profundidade/cultura/região; testes com valores conferidos; reprodução histórica; aprovação profissional; bloqueio por insuficiência de dados.

### P3 — decisão e acompanhamento
Avaliação, diagnóstico e recomendação separados; execução parcial; linhagem de talhões; histórico de safras; dependências e alertas de revisão; relatórios longitudinais.

## Critério de demonstração
Executar testes automatizados, revisão manual da interface, persistência após reinício, integridade SQLite e teste de restauração usando somente dados fictícios. Isso não equivale a prontidão operacional ou agronômica.
