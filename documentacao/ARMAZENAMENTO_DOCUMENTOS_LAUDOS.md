# Armazenamento de documentos originais — AGROINTEL Soil

## Estado da implementação

A migração de banco v5 adiciona document_storage_key e document_size_bytes à entidade de laudo. O arquivo não é armazenado dentro do SQLite nem no repositório Git.

O serviço agrointel.document_storage:
- aceita PDF, PNG e JPEG mediante assinatura binária inicial;
- limita o tamanho a 20 MiB;
- calcula SHA-256 sobre os bytes recebidos pelo backend;
- gera chave UUID interna e extensão derivada do tipo detectado;
- grava primeiro em arquivo temporário exclusivo e então renomeia atomicamente;
- registra nome original saneado, hash, MIME detectado, chave e tamanho;
- remove o arquivo se a transação do banco falhar;
- não permite substituir silenciosamente documento já anexado;
- lê documentos somente por organização e ID de laudo, sem aceitar caminho do usuário.

## Diretório e backup

Por padrão, os documentos ficam em data/documents/reports/ ao lado do banco local. Se AGROINTEL_DATA_DIR estiver definido, banco e documentos ficam sob esse diretório.

O serviço agrointel.backup_service cria um pacote ZIP contendo snapshot SQLite via API de backup do próprio SQLite e todos os documentos originais. O manifesto registra versão do formato/schema, tamanho e SHA-256 de cada arquivo. A restauração valida caminhos, conteúdo, hashes, integrity_check, foreign_key_check e versão do schema antes de substituir o banco e a pasta documents/reports. Em caso de falha durante a troca, tenta restaurar os arquivos anteriores. A operação exige que outras instâncias do aplicativo estejam fechadas.

## Limitações e cautelas

- O reconhecimento por assinatura inicial reduz erros simples, mas não substitui análise antivírus, parser robusto ou validação completa do formato.
- Não há criptografia em repouso, autenticação, autorização por perfil ou controle multiusuário.
- O backup ZIP não é criptografado; deve ser guardado em local externo com acesso restrito.
- A restauração é uma operação destrutiva e deve ser precedida por backup do estado atual.
- A interface permite baixar o documento original pelo laudo, respeitando o escopo da organização local.
- Não há exclusão/retificação de documento; substituição deve aguardar fluxo versionado.
- Não usar documentos reais ou dados de produtores nesta fase.
- Não colocar data/, banco local ou documentos em GitHub.

## Testes adicionados

Cobertura automatizada para PDF fictício, hash calculado no backend, leitura, nome com tentativa de path traversal, assinatura inválida, tamanho excedido, prevenção de sobrescrita e escopo por organização. Testes de backup/restauração incluem criação do pacote, restauração do banco e do documento, rejeição de pacote corrompido e arquivo inexistente. A suíte completa do commit atual ainda aguarda conclusão do CI.


## Versionamento e retificação documental — schema v6

A migração v6 cria o histórico append-only `report_revisions`:
- cada laudo recebe uma versão inicial v1, inclusive laudos existentes na migração;
- cada nova versão registra número sequencial, tipo, motivo obrigatório, autor opcional, data, nome, MIME, tamanho, SHA-256 e chave de armazenamento;
- apenas uma versão pode estar vigente por laudo;
- versões substituídas e seus arquivos permanecem preservados;
- resultados laboratoriais guardam o ID da versão documental à qual foram transcritos;
- uma retificação não altera retroativamente os resultados anteriores;
- a interface permite consultar e baixar cada versão.

Tipos aceitos: `official_correction` (retificação oficial emitida pelo laboratório) e `administrative_correction` (correção administrativa/manual). O aplicativo não comprova a autenticidade da classificação: a natureza deve ser conferida pelo profissional. Correção administrativa nunca é apresentada como retificação oficial.

A anexação inicial do documento completa os metadados da versão v1 uma única vez. Depois disso, a versão não pode ser editada ou excluída; a única transição permitida é deixar de ser vigente quando uma nova versão é registrada.

**Limitação importante:** a aplicação ainda não possui módulo de avaliação agronômica dependente do laudo. Resultados antigos permanecem vinculados à versão em que foram transcritos; a revisão profissional de avaliações futuras deverá usar essa linhagem. O versionamento não valida o conteúdo técnico nem a legitimidade do documento.
