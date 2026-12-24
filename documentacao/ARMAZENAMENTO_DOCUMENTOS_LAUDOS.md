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

O backup operacional precisa incluir o banco e toda a pasta documents/ no mesmo conjunto de cópia. A função existente backup_database copia apenas SQLite; portanto, ainda não é backup completo do AGROINTEL. Restauração conjunta e verificação de hash ainda precisam ser implementadas e testadas.

## Limitações e cautelas

- O reconhecimento por assinatura inicial reduz erros simples, mas não substitui análise antivírus, parser robusto ou validação completa do formato.
- Não há criptografia em repouso, autenticação, autorização por perfil ou controle multiusuário.
- A interface permite baixar o documento original pelo laudo, respeitando o escopo da organização local.
- Não há exclusão/retificação de documento; substituição deve aguardar fluxo versionado.
- Não usar documentos reais ou dados de produtores nesta fase.
- Não colocar data/, banco local ou documentos em GitHub.

## Testes adicionados

Cobertura automatizada para PDF fictício, hash calculado no backend, leitura, nome com tentativa de path traversal, assinatura inválida, tamanho excedido, prevenção de sobrescrita e escopo por organização. Testes ainda precisam ser confirmados em execução CI após esta alteração.
