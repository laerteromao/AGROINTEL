# REGISTRO MESTRE DE CONTINUIDADE — AGROINTEL Soil

**Estado vigente em:** 25/12/2026 · após execução das etapas 1–3 da segunda auditoria  
**Branch de trabalho:** `hardening-auditoria-20261225`  
**Repositório:** `laerteromao/AGROINTEL`  
**Base da auditoria:** `a07f7a5307ac30d0c0081db84c6f5380e767b805`  
**Última validação automatizada:** CI run 51790307170 — sucesso, 107 testes.  
**Último commit de código validado:** 776e4c712bfee5e01e9f9f0a42a2fdbffd2876f8 (etapas 1–3 da segunda auditoria).  
**Último commit documental validado:** atualização deste registro após CI run 51789931732.  
**Versão do schema:** 18.

> Este é o documento de estado atual. O histórico de decisões e marcos anteriores foi preservado em [REGISTRO_MESTRE_HISTORICO_2026-12-25.md](historico/REGISTRO_MESTRE_HISTORICO_2026-12-25.md). O relatório integral da auditoria independente está em [AUDITORIA_INDEPENDENTE_CLAUDE_2026-12-25.md](auditorias/AUDITORIA_INDEPENDENTE_CLAUDE_2026-12-25.md).

## 1. Diretriz de trabalho

- Continuar nesta branch isolada. Não fazer merge nem alterar `main`.
- Não usar dados reais.
- Não excluir nem modificar o banco legado da branch `main`.
- Não habilitar OCR, IA, cálculos agronômicos, interpretação de fertilidade, doses ou recomendações.
- Para falhas funcionais: teste que falha, correção, suíte completa verde e commit separado.
- Para documentação: preservar histórico, registrar estado atual e confirmar CI.
- Em dúvidas, escolher a opção mais segura, registrar a decisão e continuar. Não solicitar aprovação rotineira; o usuário autorizou execução autônoma.

## 2. Produto e ambiente

AGROINTEL Soil é um protótipo local em Python, Streamlit e SQLite. O aplicativo principal é `app_novo.py`; serviços em `src/agrointel/services.py`; persistência e migrações em `src/agrointel/database.py`.

O banco atual é `data/agrointel_mvp.db`, salvo se `AGROINTEL_DATA_DIR` definir outro diretório. O banco legado `agrointel.db` não pertence a esta branch de hardening.

O schema está na versão **18**. Há cadastro de propriedades/talhões/amostras, fluxo de laudos, versões e documentos, catálogo técnico, compatibilidades, fontes, conversões dimensionais vinculadas a parâmetros, normalizações e trilha de auditoria.

## 3. Estado dos achados da auditoria

| Item | Estado | Resultado verificado |
|---|---|---|
| C-01 | Concluído | Restauração valida nomes, manifesto, hash, tamanho e destino; arquivos de sistema conhecidos não bloqueiam backup e anomalias podem ser colocadas em quarentena com confirmação. |
| C-02 | Parcial | Retificação oficial, correção administrativa, reabertura e vínculo da versão vigente possuem cobertura automatizada; falta execução operacional completa da tela. |
| C-03 | Concluído | Talhões são identificados por propriedade + código + ID; opções não colidem entre propriedades. |
| A-01 | Concluído, não testado em rede | Streamlit configurado para localhost; verificação de acesso a partir de outra máquina permanece pendente. |
| A-02 | Concluído | Conversão exige parâmetro e dimensões controladas e correspondentes; regra não pode ser aplicada a outro parâmetro. |
| A-03 | Concluído no backend | Revogar ou retirar uma fonte verificada invalida associações e normalizações dependentes; histórico é preservado. |
| A-04 | Parcial | Fluxos de catálogo estão implementados; execução completa da tela ainda não foi validada. |
| A-05 | Parcial | Parser bloqueia números ambíguos e valores censurados; convenção decimal por laudo (N-06) continua pendente. |
| A-06 | Concluído | Backup e restauração cruzam arquivos/documentos e hashes; ausência ou adulteração é detectada. |
| A-07 | Parcial | REPLACE não contorna mais gatilhos de imutabilidade; ainda faltam autoria obrigatória para transcrições, vínculos, propostas e criação de itens do catálogo. |
| A-08 | Parcial | Serviços e tela de manutenção permitem editar/arquivar propriedades, talhões, amostras e laboratórios com justificativa e trilha; falta execução manual da tela e validação dos fluxos operacionais. |
| M-01 | Concluído no backend | Laudo aceito exige resultado ativo aceito para cada amostra confirmada. |
| M-02 | Parcial | As três decisões da interface começam sem escolha e exigem ação explícita; falta validação manual da tela. |
| M-03 | Concluído | Datas ISO estritas e vigências comparadas com calendário local. |
| M-04 | Concluído | Estado atual curto; histórico separado; documentação alinhada. |
| M-05 | Pendente de validação agronômica | Lacunas da tabela de fósforo não devem ser preenchidas por inferência. Exige fonte original e validação profissional. |
| M-06 | Pendente de decisão do usuário | Banco legado permanece intocado; nenhuma limpeza de histórico ou alteração em main. |
| B-01 | Concluído | Protótipos antigos preservados em legado/; não são a aplicação ativa. |
| B-02 | Concluído nos testes automatizados | Dependências fixadas, documentos sob demanda e restauração em streaming; suíte atual com 107 testes. |

### 3.1. Achados novos da segunda auditoria

| ID | Estado após correção | Evidência automatizada |
|---|---|---|
| N-01 | Corrigido | Correção administrativa troca o documento, carrega os vínculos para a nova revisão e registra a transição. |
| N-02 | Corrigido | Gatilho de vínculo considera somente resultados ativos ao impedir rejeição/alteração. |
| N-03 | Corrigido | Reabertura invalida associações e normalizações derivadas. |
| N-04 | Corrigido | Migração v17 reabre laudos encerrados com resultados/vínculos presos a revisão substituída e preserva histórico. |
| N-05 | Corrigido | Arquivos de sistema conhecidos são ignorados; anomalias podem ser listadas e movidas para quarentena somente com confirmação. |
| N-06 | Pendente | O parser ainda não registra convenção decimal por laudo; não flexibilizar a interpretação numérica por inferência. |

**Decisões funcionais aplicadas:** correção administrativa troca somente o documento e transporta os vínculos para a nova revisão; alteração de valores exige reabrir o laudo. Reabertura e revogação de fonte substituem os derivados, sem apagar o histórico.

**Commits de implementação:** N-01 644cea1c9e9d5547f52984b10efc6e5dbcda7d20 / afb87425862b6576620d1187ae53f9e2592f4282; N-02 e schema v16 053d8a0f9d108f7c66f81223148bd93f81850ea9; N-03/A-03 fe62156cacd05dcae3142ccc31d4b479ab769d0b / ae6cc9ab596f50c337f6ec0fe400b66c2a1ba492; A-07 imutabilidade 8e3240ffc39c84a99ecb7f9640b3e68c0e7810e7; M-01 1a0782d0e9df781b1515d93e95cff3d87a25fab2; M-02 9be2cbe5553b8e863531f743ffb16081e9d9bc16; N-04/schema v17 e90f91a70080f73dbc63a1bf1e4abb54960cdf17; N-05 2da0cd1f642837b9231d661804329d51e46bca22 / 85d9ba9bd6b3719afd24a9e93882cf541f1ab2b5; A-08/schema v18 e manutenção 0ac979fdf8e8e27ff3ebf82e8d799ee2e9de85a0 / 8912272d40ffcb0fd1cfcfa413092317641cbc09 / 776e4c712bfee5e01e9f9f0a42a2fdbffd2876f8.

## 4. Decisões confirmadas pelo usuário

1. Retificação oficial reabre o laudo inteiro; os resultados anteriores ficam preservados como substituídos.
2. Reabrir laudo exige nome do responsável e motivo.
3. A mesma pessoa pode propor e aprovar enquanto houver um único operador; o nome de quem executa cada ação deve ficar registrado.
4. Não alterar `main`, não fazer merge, não apagar o banco legado e não usar dados reais durante o hardening.
5. Correção administrativa altera somente o documento; os vínculos acompanham a nova revisão e a transição fica registrada. Alteração de valores exige reabertura do laudo.
6. Reabrir um laudo ou revogar uma fonte técnica substitui os derivados aprovados/pendentes, sem apagar o histórico.
7. Não marcar como concluído um achado que permaneça parcial ou sem validação suficiente.

## 5. Limitações e segurança

- O projeto continua sendo protótipo. Não está liberado para dados reais.
- Ainda faltam autenticação, autorização, isolamento multiusuário completo, criptografia do backup/em repouso, avaliação LGPD e validação operacional independente.
- A autoria é um rótulo declarado pelo operador; não é identidade autenticada.
- Eventos anteriores à migração v13 permanecem preservados, mas não podem receber autoria/antes/depois retroativamente.
- A-08 tem serviços e tela de edição/arquivamento auditáveis; a validação manual da interface permanece pendente.
- Regras de conversão e catálogo não equivalem a validação agronômica regional. Nenhuma interpretação, dose ou recomendação está habilitada.

## 6. Próxima sequência

1. Completar A-07: exigir autoria declarada também em transcrições, vínculos, propostas e criação de itens do catálogo; registrar antes/depois quando aplicável.
2. Executar validação manual da interface Streamlit no computador de desenvolvimento, cobrindo correção administrativa, retificação, reabertura, decisões de catálogo, manutenção de cadastros, backup e restauração.
3. Concluir A-01/A-04/B-02 com verificação operacional de rede e dos fluxos completos da tela; a suíte automatizada não substitui esse teste.
4. Avaliar N-06 separadamente: convenção decimal declarada por laudo, sem inferência automática.
5. Manter M-05 bloqueado até validação agronômica profissional e M-06 até decisão expressa do usuário.
6. Não liberar dados reais nem funções agronômicas antes de validação profissional, controles operacionais e auditoria de liberação.

## 7. Histórico e rastreabilidade

- Histórico completo de marcos e decisões: `documentacao/historico/REGISTRO_MESTRE_HISTORICO_2026-12-25.md`.
- Auditoria independente original: `documentacao/auditorias/AUDITORIA_INDEPENDENTE_CLAUDE_2026-12-25.md`.
- Os commits de implementação e os resultados de CI estão registrados no histórico. A última suíte completa passou no run 51790307170 (107 testes). O commit de código validado é 776e4c712bfee5e01e9f9f0a42a2fdbffd2876f8.
