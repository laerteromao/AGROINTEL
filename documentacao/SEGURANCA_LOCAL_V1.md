# Segurança local — AGROINTEL Soil

**Estado:** controles iniciais de desenvolvimento; não é uma certificação de segurança nem autorização para dados reais.

## Modelo de uso permitido nesta etapa

- Aplicativo local em um único computador.
- Streamlit vinculado a `127.0.0.1` por `.streamlit/config.toml`.
- Um banco SQLite local e diretório local de documentos.
- Acesso por contas individuais, mas sem sincronização nem uso simultâneo em rede.
- Nenhum dado real de produtor, propriedade, laudo ou análise deve ser inserido nesta versão.

## Controles implementados

1. Primeira execução exige criação de uma conta administradora; não existe senha padrão.
2. Senhas são armazenadas com PBKDF2-HMAC-SHA256, salt aleatório de 16 bytes e 600.000 iterações.
3. Senha mínima de 12 caracteres, com letras e números.
4. Login genérico para usuário inexistente, senha incorreta ou conta desativada; hash fictício é usado para reduzir diferença temporal.
5. Cinco falhas recentes por nome de usuário em 15 minutos provocam bloqueio temporário de novas tentativas.
6. Sessão da interface expira após 30 minutos sem atividade observada em um rerun.
7. Administrador pode criar perfis não administradores, desativar e reativar contas; não pode desativar a si próprio. Novas contas são obrigadas a trocar a senha inicial antes de acessar qualquer página.
8. O último administrador ativo não pode ser desativado ou rebaixado por atualização direta no banco.
9. Eventos de criação de conta, login, falha, logout e alteração de senha ficam em tabela append-only.
10. Revisões e retificações de laudos, aprovação de resultados, associações ao catálogo e aprovação de catálogo ficam restritas ao administrador e responsável técnico na interface.
11. CORS e proteção XSRF estão habilitados; serviço de arquivos estáticos está desabilitado.

A OWASP recomenda Argon2id como opção preferencial e 600.000 iterações para PBKDF2-HMAC-SHA256 como parâmetro recomendado quando PBKDF2 é utilizado. O custo deve ser medido no computador de execução. Referência: https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html.

## Perfis e acesso na interface

| Perfil | Acesso |
|---|---|
| Administrador | Todas as páginas, gestão de contas, backup/restauração e catálogo |
| Responsável técnico | Operação completa, catálogo, revisões e backup/restauração; sem gestão de contas |
| Consultor | Painel, propriedades, talhões, amostras e laudos; sem aprovações/revisões técnicas |
| Auxiliar de campo | Painel, propriedades, talhões e amostras |
| Operador de dados | Painel, amostras e registro/transcrição de laudos; sem aprovação ou retificação |

A permissão de navegação é aplicada na camada da interface Streamlit. Os eventos operacionais agora registram a chave estrangeira da conta autenticada no momento da transação e são append-only; registros anteriores à migração v16 permanecem sem autoria inferida. Isso melhora a rastreabilidade, mas não é assinatura digital nem prova criptográfica contra alguém com acesso ao SQLite. Os rótulos de revisor continuam sendo campos descritivos, não assinaturas digitais.

## Limitações importantes

- Não há MFA, SSO, autenticação remota, recuperação automatizada da conta administradora ou rotação obrigatória de senha.
- Não há isolamento multi-organização completo; os perfis não devem ser tratados como fronteiras de segurança entre organizações.
- Não há criptografia em repouso do SQLite nem dos documentos. A proteção depende das permissões e da criptografia do sistema operacional/disco.
- Um usuário com acesso ao computador, arquivos do projeto e banco SQLite pode contornar controles da interface. O banco local não deve ser compartilhado.
- O timeout é verificado quando a aplicação recebe uma nova execução; não é um mecanismo de bloqueio do sistema operacional.
- O bloqueio por usuário pode permitir negação de serviço contra uma conta conhecida.
- Nenhuma validação de invasão, teste de penetração ou revisão externa de código foi realizada.

## Operação segura

- Não altere `server.address = "127.0.0.1"` para `0.0.0.0` nem exponha o Streamlit em LAN/Internet.
- Proteja a conta do Windows com senha e bloqueio de tela.
- Mantenha banco, documentos e backups fora de pastas compartilhadas publicamente.
- Faça backups completos e guarde cópias externas protegidas; teste a restauração em ambiente separado.
- Não envie senha por mensagens ou inclua senhas, tokens, laudos ou dados pessoais no GitHub.
- Antes de dados reais, completar autenticação/autorização no serviço, identidade de revisor, isolamento organizacional, proteção de dados e revisão de segurança independente.

## Validação automatizada

- Testes unitários de hash, login, bloqueio, criação de contas, desativação, último administrador, troca de senha e imutabilidade do log.
- AppTest verifica login e que o perfil de auxiliar de campo não recebe acesso ao catálogo, backup ou gestão de contas.
- Smoke test headless e backup/restauração permanecem no CI.
- O workflow de auditoria de dependências executa `pip-audit` sobre `requirements.txt`.


## Exceção temporária de dependência — 24/12/2026

A auditoria identificou `CVE-2026-137940` em Pillow 13.0.0. O advisory público descreve uma condição de negação de serviço no ImageMath e a base de dados consultada não lista versão PyPI corrigida disponível no momento. A aplicação não utiliza ImageMath e o formulário atual não aceita TIFF, mas a dependência transitiva permanece instalada; isso não elimina o risco. Referências: https://github.com/advisories/GHSA-rr9w-vmjp-9cg9 e https://advisories.gitlab.com/pypi/pillow/CVE-2026-137940/.

O workflow aplica uma exceção estreita e temporária, não uma aprovação da vulnerabilidade. A exceção só passa se o único achado for esse CVE, no Pillow 13.0.0, sem versão corrigida listada. O script `scripts/check_dependency_audit.py` falha se o pacote/versão mudar, se surgir correção, se o advisory desaparecer ou se qualquer outro achado aparecer. Quando a correção for publicada, a exceção deve ser removida e o `pip-audit` estrito reativado.


## Migração v15 — troca obrigatória de senha inicial

- A migração v15 adiciona `must_change_password` com padrão seguro para contas existentes.
- Contas criadas pelo administrador recebem `must_change_password=1`.
- Após o primeiro login, o usuário vê apenas o formulário de troca e não acessa páginas até definir senha pessoal diferente da senha inicial.
- A troca exige senha atual, confirmação e política de senha; a conclusão limpa o sinalizador.
- A conta administradora inicial define a própria senha na configuração inicial e não recebe sinalizador de troca.


## Proteção adicional de backup e documentos

- Leitura de documentos originais e revisões verifica o SHA-256 armazenado no banco; divergência gera erro explícito em vez de devolver silenciosamente conteúdo alterado.
- Restauração ZIP valida estrutura, nomes, metadados, método de compressão, tamanho total, número de arquivos e hashes antes de substituir o banco/documentos.
- Extração de backup é feita em blocos de 1 MiB, sem carregar cada documento inteiro na memória; limite total permanece 2 GiB.
- Documentos no ZIP devem usar as chaves UUID internas e extensões PDF/PNG/JPEG esperadas; caminhos aninhados, traversal e compressões não permitidas são rejeitados.
- A interface aceita upload de backup até 20 MB e também caminho local completo para restaurar pacotes maiores até o limite do serviço.


## Migração v16 — autoria autenticada da auditoria operacional

- A tabela `audit_events` recebe `actor_user_id`, chave estrangeira para `users.id`.
- A interface define o ator autenticado no contexto da sessão; cada transação SQLite registra a função `current_actor_id()`.
- Os eventos de criação/alteração de propriedades, talhões, amostras, laboratórios, laudos, resultados, associações, normalizações e documentos passam a guardar o ID da conta.
- Trigger rejeita eventos atribuídos a contas inexistentes ou desativadas.
- Triggers impedem UPDATE e DELETE da auditoria operacional.
- Eventos anteriores à migração ficam com `actor_user_id=NULL`; nenhuma autoria retroativa é presumida.
- A rastreabilidade é por conta e chave estrangeira, não por assinatura digital; acesso direto ao computador/banco continua fora da fronteira de proteção local.
