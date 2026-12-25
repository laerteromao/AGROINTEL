# REGISTRO MESTRE DE CONTINUIDADE — AGROINTEL Soil

**Estado vigente em:** 25/12/2026  
**Branch de trabalho:** `hardening-auditoria-20261225`  
**Repositório:** `laerteromao/AGROINTEL`  
**Base da auditoria:** `a07f7a5307ac30d0c0081db84c6f5380e767b805`  
**Última validação automatizada:** CI run `51785482335` — sucesso, 94 testes.  
**Último commit de código validado:** `f8f02b8b841639bcbd9aa2678053e2e72fa7c053` (B-02; dependências fixadas).  
**Último commit documental validado:** `ebe8a114265457e206f879a5d261dd299dd21e6d` (sincronização do registro mestre; CI run `51785482335`).  
**Versão do schema:** 15.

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

O schema está na versão 15. Há cadastro de propriedades/talhões/amostras, fluxo de laudos, versões e documentos, catálogo técnico, compatibilidades, fontes, conversões dimensionais vinculadas a parâmetros, normalizações e trilha de auditoria.

## 3. Estado dos achados da auditoria

| Item | Estado | Resultado verificado |
|---|---|---|
| C-01 | Concluído | Restauração de backup valida nomes, manifesto, hash, tamanho e destino contido na área de dados. |
| C-02 | Concluído | Retificação oficial reabre o laudo inteiro, preserva resultados antigos como substituídos e permite nova transcrição na revisão vigente. |
| C-03 | Concluído | Talhões são identificados por propriedade + código + ID; opções não colidem entre propriedades. |
| A-01 | Concluído | Streamlit limitado a `localhost`. |
| A-02 | Concluído | Conversão exige parâmetro e dimensões controladas e correspondentes; regra não pode ser aplicada a outro parâmetro. |
| A-03 | Concluído | Fonte, itens, compatibilidade e vigência são revalidados em cada etapa; fontes verificadas podem ser revogadas e usos posteriores são bloqueados. |
| A-04 | Concluído | Tela permite revisar matriz, parâmetro, unidade, método e compatibilidade, com responsável, motivo e trilha antes/depois. |
| A-05 | Concluído | Parser bloqueia números ambíguos e valores censurados/limites não representáveis. |
| A-06 | Concluído | Backup e restauração cruzam arquivos/documentos e hashes; ausência ou adulteração é detectada. |
| A-07 | Concluído | Campos originais dos resultados e eventos de auditoria são protegidos contra alteração/exclusão; novas revisões registram autor e antes/depois. |
| A-08 | Parcial | Laudo encerrado e vínculo rejeitado podem ser reabertos com nome e motivo. Edição/arquivamento de propriedades, talhões, amostras e laboratórios ainda falta. |
| M-01 | Concluído | Rótulo laboratorial único por laudo; laudo não pode ser aceito sem resultado ativo aceito. |
| M-02 | Concluído | Campos presumidos removidos; profundidade incompleta gera erro; escolhas explícitas e vazias. |
| M-03 | Concluído | Datas ISO estritas e vigências comparadas com calendário local, não como texto nem em UTC. |
| M-04 | Concluído | Estado atual curto; histórico separado e renumerado; relatório de auditoria versionado; especificação/protocolo/README alinhados; cópia duplicada de arquitetura substituída por ponteiro. |
| M-05 | Pendente de validação agronômica | Lacunas da tabela de fósforo não devem ser preenchidas por inferência. Exige fonte original e validação profissional. |
| M-06 | Pendente de decisão do usuário | Banco legado permanece intocado; nenhuma limpeza de histórico ou alteração em `main`. |
| B-01 | Concluído | `app.py`, `app_inicial.py` e `app_v02.py` foram copiados, verificados e retirados da raiz; cópias preservadas em `legado/`. |
| B-02 | Concluído | Streamlit 1.69.0/Pandas 3.1.2 fixados; documentos carregados sob demanda; restauração de backup em streaming; testes de interface e memória adicionados (94 testes totais). |

## 4. Decisões confirmadas pelo usuário

1. Retificação oficial reabre o laudo inteiro; os resultados anteriores ficam preservados como substituídos.
2. Reabrir laudo exige nome do responsável e motivo.
3. A mesma pessoa pode propor e aprovar enquanto houver um único operador; o nome de quem executa cada ação deve ficar registrado.
4. Não alterar `main`, não fazer merge, não apagar o banco legado e não usar dados reais durante o hardening.

## 5. Limitações e segurança

- O projeto continua sendo protótipo. Não está liberado para dados reais.
- Ainda faltam autenticação, autorização, isolamento multiusuário completo, criptografia do backup/em repouso, avaliação LGPD e validação operacional independente.
- A autoria é um rótulo declarado pelo operador; não é identidade autenticada.
- Eventos anteriores à migração v13 permanecem preservados, mas não podem receber autoria/antes/depois retroativamente.
- A-08 ainda precisa de edição/arquivamento auditáveis para cadastros.
- Regras de conversão e catálogo não equivalem a validação agronômica regional. Nenhuma interpretação, dose ou recomendação está habilitada.

## 6. Próxima sequência

1. Preparar nova auditoria independente, usando esta branch e o commit atual como referência; solicitar que o auditor confirme também as limitações e os itens parciais/pendentes.
2. Após receber a auditoria, priorizar correções de segurança e integridade que forem confirmadas, mantendo o fluxo teste vermelho → correção → suíte verde → commit.
3. Concluir a parte pendente de A-08: edição/arquivamento auditáveis de propriedades, talhões, amostras e laboratórios, sem exclusão física.
4. Manter M-05 bloqueado até validação agronômica profissional e M-06 até decisão expressa do usuário.
5. Não liberar dados reais nem funções agronômicas antes de validação profissional, controles operacionais e auditoria de liberação.

## 7. Histórico e rastreabilidade

- Histórico completo de marcos e decisões: `documentacao/historico/REGISTRO_MESTRE_HISTORICO_2026-12-25.md`.
- Auditoria independente original: `documentacao/auditorias/AUDITORIA_INDEPENDENTE_CLAUDE_2026-12-25.md`.
- Os commits de implementação e os resultados de CI estão registrados no histórico. A última suíte completa passou no run `51785482335` (94 testes). O commit mais recente da branch é `ebe8a114265457e206f879a5d261dd299dd21e6d`.
