# Auditoria técnica do catálogo — auditoria inicial v10 e evoluções v11–v13

**Data:** 24/12/2026  
**Branch de trabalho:** `catalogo-auditoria-mvp`, criada a partir de `laboratorio-mvp`  
**Base auditada:** commit `a07f7a5307ac30d0c0081db84c6f5380e767b805`  
**Escopo:** leitura estática do schema v7–v10, serviços de catálogo e interface Streamlit. Nenhuma alteração no banco ou dado de usuário.

## 1. Estado confirmado

- A branch `laboratorio-mvp` está em `a07f7a5307ac30d0c0081db84c6f5380e767b805`.
- O CI do commit está concluído com sucesso: [run 51653263450](https://github.com/laerteromao/AGROINTEL/actions/runs/51653263450).
- O PR #3 continua draft, aberto, com base `hardening-mvp`, head `laboratorio-mvp`; não foi mesclado.
- Schema atual: v10.
- A migração v10 cria histórico append-only somente para verificações de fontes técnicas (`technical_source_reviews`).

## 2. Achados confirmados

### A1 — Estados de matrizes, parâmetros, unidades e métodos sem trilha própria

O serviço `set_catalog_item_status(table, item_id, status)` altera diretamente o estado de matrizes, parâmetros, unidades e métodos. A aprovação de métodos verifica se a fonte está verificada, mas o serviço não exige revisor nem justificativa e não registra histórico específico.

A interface atual bloqueia a aprovação desses itens, mas essa proteção está somente na UI. Chamadas diretas ao serviço podem alterar o estado sem a revisão que a interface tenta exigir.

**Risco:** estado aprovado sem autoria/justificativa auditável; inconsistência entre regras da interface e camada de serviço.

### A2 — Compatibilidades sem histórico append-only

`review_analytical_compatibility` recebe revisor, mas não exige justificativa. A função atualiza `status`, `reviewer_label` e `reviewed_at` diretamente em `analytical_compatibilities`; não cria evento de revisão imutável. Uma revisão posterior pode substituir os dados da revisão anterior.

**Risco:** perda da sequência decisória e impossibilidade de reconstruir por que uma compatibilidade foi aprovada, rejeitada ou suspensa.

### A3 — Registros técnicos sem proteção de imutabilidade/versionamento suficiente

As tabelas de matrizes, parâmetros, unidades, métodos e compatibilidades não possuem, no schema v10, uma trilha geral de versões e revisão equivalente à de fontes técnicas. O campo `version_number` de compatibilidade existe, mas sua presença não garante, por si só, uma cadeia de versões imutável nem impede alterações diretas do registro.

**Risco:** alteração de metadados ou regras já referenciadas por vínculos laboratoriais, sem uma cópia histórica completa e auditável.

### A4 — Justificativa da revisão de compatibilidade não é obrigatória

Embora a proposta de vínculo resultado-catálogo exija justificativa, a revisão da compatibilidade em si não tem esse requisito. São eventos diferentes e precisam manter justificativas próprias.

### A5 — Testes atuais não cobrem os controles ausentes

A suíte cobre condições de aprovação, fonte verificada, compatibilidade dimensional, vínculo resultado-catálogo e imutabilidade de revisões de fontes. Não foram encontrados testes específicos para:
- rejeitar transição de estado de item sem revisor e justificativa;
- impedir UPDATE/DELETE do histórico de revisão dos itens;
- impedir alteração de metadados de item aprovado;
- preservar histórico de múltiplas revisões de compatibilidade;
- exigir justificativa em revisão de compatibilidade;
- impedir alterações diretas de estado que contornem os serviços.

## 3. Plano técnico recomendado

A próxima evolução deve ser uma migração v11, isolada e retrocompatível, com:

1. Tabela append-only de revisões de matrizes, parâmetros, unidades e métodos, registrando tipo de item, ID, estado anterior/novo, versão, revisor, justificativa e data.
2. Triggers SQLite que impeçam UPDATE/DELETE do histórico e impeçam mudanças de estado sem evento de revisão correspondente.
3. Política explícita para metadados: itens em rascunho podem ser corrigidos sob regras controladas; itens aprovados não devem ser sobrescritos. Correção técnica deve criar nova versão/novo registro com relação de substituição, preservando referências anteriores.
4. Tabela append-only de revisões de compatibilidade, com justificativa obrigatória e snapshot dos campos relevantes da compatibilidade no momento da revisão.
5. Triggers de imutabilidade e validação de transições; revisão não pode reescrever evento anterior.
6. Serviços de domínio como único caminho normal de transição, com revalidação de fonte, itens relacionados, dimensões e vigência dentro da mesma transação.
7. Interface que exiba histórico e solicite revisor/justificativa, sem tratar rótulo de revisor como autenticação.
8. Testes negativos diretos no SQLite, além dos testes de serviço/UI: UPDATE/DELETE, bypass de serviço, concorrência, transição inválida, revisão duplicada, escopo e migração v10→v11.
9. Testar backup/restauração com schema v11 e banco migrado de v10.
10. Atualizar o Registro Mestre apenas após execução real dos testes e CI.

## 4. Limites desta auditoria

- Auditoria estática baseada nos arquivos da branch e não execução local da aplicação.
- Não foram alterados dados, banco, configurações, branches existentes ou PRs.
- Não foi feita validação agronômica de conteúdo, método, parâmetro, unidade ou compatibilidade.
- Não há aprovação de itens técnicos reais nem autorização para dados reais.
- O rótulo textual de revisor continua sem equivaler a identidade autenticada.

## 5. Critério de conclusão da próxima etapa

A migração v11 só deverá ser considerada concluída quando:
- banco v10 migrar para v11 sem perda;
- banco novo chegar a v11;
- histórico resistir a UPDATE/DELETE por SQL direto;
- estado não puder mudar sem revisão auditada;
- metadados aprovados não puderem ser sobrescritos;
- versões e snapshots permitirem reconstruir a decisão anterior;
- justificativas forem obrigatórias;
- testes de backup/restauração e CI estiverem verdes no commit exato;
- nenhuma interpretação ou recomendação agronômica for habilitada.


## 6. Implementação da migração v11 — validada no CI

**Commit validado:** `fce4f1f34c566a1196ced20727814a38725ad065`  
**CI:** [run 51655853435](https://github.com/laerteromao/AGROINTEL/actions/runs/51655853435) — sucesso.  
**Validações:** `py_compile` de `app_novo.py` e módulos `src/agrointel`; 55 testes automatizados aprovados.

### Implementado
- Schema v11 com histórico append-only `catalog_item_reviews` para matrizes, parâmetros, unidades e métodos.
- Histórico append-only `analytical_compatibility_reviews`, com estado anterior/novo, versão, revisor, justificativa e snapshot JSON dos dados relevantes.
- Triggers exigem revisor e justificativa em cada mudança de estado.
- Triggers bloqueiam UPDATE/DELETE dos históricos.
- Triggers bloqueiam alteração de metadados de itens e compatibilidades em estados aprovados/suspensos/obsoletos.
- Triggers de banco impedem aprovação de método sem fonte verificada e aprovação de compatibilidade sem itens aprovados/fonte verificada; também verificam dimensões e unidade normalizada aprovada.
- Serviços exigem revisor e justificativa; funções de consulta recuperam os históricos.
- Interface permite registrar revisões e consultar históricos de matrizes, parâmetros, unidades, métodos e compatibilidades.
- CI da branch isolada inclui compilação sintática Python antes dos testes.

### Migração segura de estados legados
Registros que estavam `approved`, `suspended` ou `obsolete` no schema v10 foram reabertos como `under_review` durante a migração v11. A migração grava evento com rótulo explícito `migração schema v11` e justificativa informando que a trilha anterior não comprovava revisão completa. Não se atribuiu aprovação retroativa a uma pessoa. Teste dedicado cobre upgrade v10→v11 e preservação desse histórico.

### Limitações remanescentes
- `reviewer_label` é declaração textual, não autenticação ou assinatura digital.
- `version_number` foi introduzido nos itens, mas ainda não existe fluxo completo de criação/encadeamento de novas versões de matrizes, parâmetros, unidades e métodos. Após aprovação, os metadados ficam bloqueados; correções exigem novo registro, ainda sem relação formal `supersedes`.
- Não há trilha de revisão para cada edição de metadados enquanto o item permanece em rascunho.
- O CI executa testes automatizados e compilação; não substitui smoke test manual da interface Streamlit nem teste operacional de backup/restauração em ambiente real.
- Nenhum conteúdo agronômico foi validado ou aprovado; recomendações continuam bloqueadas.

### Resultado
A migração v11 e o código associado passaram pelo CI no commit informado. A branch permanece isolada; nenhuma alteração foi feita em `main`, nenhuma PR foi mesclada e nenhum dado real foi inserido.


## 7. Schema v12 — linhagem formal de versões

**Data:** 24/12/2026  
**Branch:** `catalogo-auditoria-mvp`

### Implementado
- Adicionado `supersedes_id` às matrizes, parâmetros, unidades, métodos e compatibilidades analíticas.
- Relações são autorreferenciadas por chave estrangeira e não podem ser alteradas depois da criação.
- Índices únicos impedem que uma versão tenha mais de uma sucessora direta.
- Triggers exigem que o predecessor esteja obsoleto e que a versão sucessora seja exatamente a anterior + 1.
- Novas raízes começam em v1; inserções com versão maior precisam declarar predecessor.
- Triggers impedem que registros aprovados, suspensos ou obsoletos retornem a rascunho para contornar a regra de versionamento.
- A consulta de linhagem parte de qualquer versão e reconstrói predecessores e sucessores, sem limitar a visualização ao trecho posterior ao item selecionado.
- Serviços criam sucessora em rascunho e aposentam o predecessor na mesma transação, com revisor e justificativa.
- Compatibilidades recebem o mesmo fluxo; resultados laboratoriais antigos continuam ligados ao ID e à versão original.
- Interface Streamlit oferece criação e consulta da linhagem de matrizes, parâmetros, unidades, métodos e compatibilidades.
- Na sucessão de compatibilidades, a interface permite escolher matriz, parâmetro, método, unidade de entrada, unidade normalizada e fonte verificada aprovados para a nova versão.
- Sucessoras de matrizes, parâmetros e unidades aceitam metadados/dimensões atualizados; sucessoras de métodos permitem trocar a fonte verificada e atualizar edição/limitações.

### Salvaguardas
- Metadados de versões aprovadas não são sobrescritos; a correção cria um novo registro.
- A sucessão exige novo código para itens com código globalmente único.
- Transições concorrentes usam atualização condicional e verificam `rowcount`; as restrições de unicidade e os triggers do banco permanecem como última barreira.
- A criação inicial de compatibilidade passa a exigir v1; sucessoras usam o serviço específico.

### Limitações
- Registros históricos de compatibilidade com `version_number` maior que 1, criados antes do schema v12, não recebem predecessor presumido. A migração não inventa uma cadeia sem evidência.
- Compatibilidades suspensas podem ser sucedidas por nova versão em rascunho; a decisão anterior é preservada e não pode ser regravada.
- O estado obsoleto é terminal; versões históricas não podem ser reativadas pelo serviço nem por SQL direto.
- O rótulo de revisor ainda é textual e não equivale a autenticação.
- A interface não foi submetida a teste visual/manual completo; o smoke test automatizado verifica inicialização e resposta HTTP.

## 8. Schema v13 — auditoria de edições de metadados em rascunho

### Implementado
- Criada tabela append-only `catalog_item_metadata_reviews` para edições de matrizes, parâmetros, unidades, métodos e compatibilidades.
- Cada evento registra tipo/ID, versão, estado, revisor declarado, justificativa, snapshot anterior e posterior e data.
- Triggers exigem revisor e justificativa no próprio UPDATE, inclusive quando a alteração é feita diretamente no SQLite.
- Edição de metadados fica restrita a registros em `draft`; itens sob revisão, aprovados, suspensos ou obsoletos não podem ser editados.
- Triggers bloqueiam UPDATE/DELETE do histórico.
- Após cada edição, o contexto de autoria é limpo no registro corrente, obrigando uma nova justificativa para a próxima edição.
- Serviços de domínio validam campos permitidos e estado do registro.
- Interface Streamlit oferece edição de rascunhos e consulta dos históricos de metadados para itens e compatibilidades.
- Serviço e interface exportam em JSON consolidado os históricos de fontes, estados, compatibilidades e metadados, sem modificar registros.
- Verificações de fontes técnicas exigem revisor/justificativa no banco, registram snapshot da referência e bloqueiam alterações de metadados após o início da revisão.
- Downgrade de fonte, matriz, parâmetro, unidade ou método é bloqueado enquanto houver compatibilidade ou regra de conversão aprovada dependente; a dependência deve ser suspensa primeiro.

### Testes
- Migração v11→v12 e v12→v13.
- Bloqueio de raízes com versão maior que 1 sem predecessor.
- Preservação de predecessor, sucessor e vínculo laboratorial antigo.
- Bloqueio de alteração de linhagem.
- Edição de metadados com snapshots anterior/posterior.
- Rejeição de edição direta sem contexto de autoria e de alterações fora de rascunho.
- Imutabilidade de histórico por UPDATE/DELETE.
- Backup/restauração com schema v13 e integridade referencial.

### Limites e interpretação
- `reviewer_label` é autodeclarado; sem autenticação, não prova a identidade da pessoa.
- A trilha registra a declaração e o conteúdo antes/depois; não é assinatura digital nem log externo inviolável contra administrador com acesso ao arquivo do banco.
- Dados agronômicos reais e recomendações continuam bloqueados.
- O CI exato do HEAD final desta sequência deve concluir com sucesso antes de considerar v12/v13 validados.


---

## 9. Autenticação local e autorização inicial — schema v14

### Implementado
- Migração incremental v13→v14 cria `users` e `auth_events`; não reescreve registros do catálogo nem dados laboratoriais.
- Primeira execução exige criação explícita da conta administradora, sem credencial padrão.
- Senhas armazenadas com PBKDF2-HMAC-SHA256, salt aleatório de 16 bytes e 600.000 iterações.
- Política mínima: 12 caracteres, ao menos uma letra e um número; limite máximo de 256 caracteres.
- Login genérico para conta inexistente, senha incorreta ou conta desativada; hash fictício reduz diferença temporal.
- Cinco falhas recentes por nome de usuário em 15 minutos bloqueiam novas tentativas por esse período.
- Sessão da interface expira após 30 minutos sem atividade observada.
- Administrador pode criar perfis não administradores, desativar e reativar contas e consultar eventos recentes.
- O banco impede desativar/rebaixar o último administrador ativo e limita a uma única conta administradora ativa.
- Histórico append-only de criação, login bem-sucedido, falhas, logout, criação de contas e troca de senha.
- Perfis e navegação por papel: administrador, responsável técnico, consultor, auxiliar de campo e operador de dados.
- Aprovação/revisão de laudos, resultados, associações ao catálogo e retificações documentais fica restrita ao administrador/responsável técnico na interface.
- Configuração Streamlit em `.streamlit/config.toml` limita escuta a `127.0.0.1`, mantém CORS/XSRF habilitados e desativa arquivos estáticos.
- Auditoria automatizada de dependências via `pip-audit` adicionada em workflow separado.

### Limitações
- A autorização está na camada da interface; os serviços de domínio ainda não recebem principal autenticado em cada chamada.
- Eventos operacionais e rótulos de revisor não estão vinculados criptograficamente ao ID da conta. O nome de revisor continua autodeclarado.
- Sem MFA, SSO, recuperação automatizada do administrador, criptografia em repouso ou isolamento multi-organização completo.
- Um usuário com acesso ao computador e aos arquivos SQLite/documentos pode contornar a interface. O uso permanece estritamente local.
- A conta administradora inicial é única; não há fluxo de promoção ou recuperação de outro administrador pela interface.
- O bloqueio por nome de usuário pode ser abusado para provocar indisponibilidade temporária da conta.

### Testes adicionados
- Hash PBKDF2, autenticação correta/incorreta, bloqueio após cinco falhas, criação e desativação de contas, restrição ao administrador, proteção do último administrador, troca de senha, log append-only e migração v13→v14.
- AppTest valida login e restrição de páginas para auxiliar de campo.
- O CI deve ser executado no HEAD após estas alterações antes de considerar a etapa aprovada.


---

## 10. Schema v15 — troca obrigatória de senha inicial

- Migração incremental v14→v15 adiciona `users.must_change_password`, sem alterar contas ou registros técnicos existentes.
- Contas novas criadas pelo administrador recebem sinalizador de troca obrigatória.
- O primeiro login de um novo perfil é limitado à troca de senha; a navegação só é liberada após a mudança.
- A senha nova precisa ser diferente da senha inicial e atender à política mínima.
- A conta administradora inicial escolhe sua própria senha durante a configuração e não é bloqueada por esse fluxo.
- Testes de migração cobrem bancos v13 e v14; AppTest cobre fluxo obrigatório dos perfis de campo e operador de dados.


---

## 11. Integridade de documentos e backups

- Leitura de documentos originais e revisões valida SHA-256 contra o valor armazenado no banco.
- Restauração de ZIP rejeita nomes duplicados, traversal, caminhos aninhados, nomes internos inválidos, manifesto acima de 1 MB, arquivos/backup acima do limite, excesso de entradas e compressões não suportadas.
- Arquivos são extraídos em blocos de 1 MiB e o hash é verificado durante a escrita no diretório temporário.
- A substituição de banco e documentos continua ocorrendo apenas após validação e com rollback em falha.
- UI oferece caminho local para backups acima do limite de upload de 20 MB.


---

## 12. Schema v16 — autoria autenticada da auditoria operacional

- Adiciona `audit_events.actor_user_id` com FK para a tabela de usuários.
- A conexão SQLite expõe a função `current_actor_id()`, que lê o contexto autenticado da sessão.
- Todos os serviços de negócio e armazenamento documental incluem esse ator ao inserir eventos.
- Trigger impede evento associado a usuário inativo/inexistente.
- Triggers tornam a auditoria operacional append-only, protegendo UPDATE e DELETE.
- Histórico anterior permanece com ator nulo; não se atribui autoria retrospectiva.
- A identidade do ator é registrada por FK, mas não há assinatura digital nem proteção contra administrador local com acesso direto ao banco.
