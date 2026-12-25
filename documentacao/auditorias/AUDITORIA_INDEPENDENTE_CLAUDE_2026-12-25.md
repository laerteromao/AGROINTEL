# Auditoria independente AGROINTEL Soil

25 de dez. de 2026 · branch laboratorio-mvp · auditor: Claude

## A. Resumo executivo

**O AGROINTEL Soil é um protótipo com boa base, mas não está pronto para dados reais.** Há 3 falhas críticas, 8 altas, 6 médias e 2 baixas. Os 54 testes automatizados passam, porém não cobrem essas falhas.

As três que devem ser corrigidas primeiro:

1. Um arquivo de backup adulterado consegue gravar arquivos em qualquer pasta permitida do computador (C-01).
2. Depois de retificar um laudo aceito, o valor antigo continua aceito e o corrigido não pode ser digitado (C-02).
3. Talhões com o mesmo código em fazendas diferentes se confundem no cadastro da amostra (C-03).

Pontos fortes: valores originais separados da normalização, chaves estrangeiras ativas, migrações versionadas, histórico de versões de laudo e nenhuma dose ou interpretação ativada.

Maturidade: serve para demonstração e aprendizado com dados fictícios.

## B. Escopo efetivamente auditado

Branch laboratorio-mvp, commit a07f7a5. Nada foi alterado no GitHub. Os testes e as reproduções rodaram em uma cópia, com dados fictícios, em Python 3.13 (o CI usa 3.11).

| Situação | Itens |
|---|---|
| Lidos por completo | protocolo, registro mestre, especificação v2, plano do MVP, documento de armazenamento, README, database.py, services.py, backup_service.py, document_storage.py, app_novo.py, CI, requirements.txt, .gitignore |
| Lidos só em trechos | arquitetura v1 (tabela de fósforo), arquitetura v1.1, especificação v0.1, app.py |
| Executados, sem leitura linha a linha | arquivos em tests/ |
| Apenas identificados | app_inicial.py, app_v02.py |
| Banco legado (da branch main) | consultado em modo somente leitura |
| Não verificados | resultado do CI no GitHub, interface em navegador, instalação no Windows, fontes agronômicas originais, relatório da auditoria anterior (não localizado entre os arquivos da branch) |

Os 34 achados da auditoria anterior não foram reconferidos um a um.

## C. Achados técnicos

“Reproduzido” significa que executei o caso. “Código” significa que concluí pela leitura. Prioridade: P0 = antes de qualquer outra coisa; P1 = antes de ativar função agronômica; P2 = antes de dados reais ou outros usuários; P3 = pode esperar.

### Críticos

**C-01 · Segurança · Restauração grava fora da pasta do sistema** (P0)

- Evidência (reproduzido): um ZIP com a entrada documents//caminho/absoluto passou na validação e criou um arquivo fora da pasta de dados. Os hashes vêm do próprio ZIP, então não protegem contra adulteração.
- Consequência: quem entregar um backup adulterado pode sobrescrever arquivos do computador.
- Recomendação: aceitar somente database.sqlite3 e documents/<32 hex>.(pdf|png|jpg); conferir o destino resolvido; adicionar teste.
- Dependências: nenhuma.

**C-02 · Integridade · Retificação deixa o laudo incoerente** (P0)

- Evidência (reproduzido): após nova versão, o laudo continuou accepted, o resultado antigo também, e digitar o valor corrigido foi recusado. O código do laudo é único, então não dá para recadastrá-lo.
- Consequência: o sistema segue usando o número errado, sem alerta.
- Recomendação: a retificação reabre o laudo, marca resultados, vínculos e normalizações como substituídos e permite nova transcrição ligada à versão vigente.
- Dependências: regra de estados do laudo (seção I).

**C-03 · Dados · Amostra pode ir para o talhão da fazenda errada** (P0)

- Evidência (código): em app_novo.py, a lista de talhões usa como chave só “código — nome”. Dois “T1” sem nome viram uma única opção.
- Consequência: vínculo errado e silencioso, em uma situação muito comum.
- Recomendação: mostrar propriedade + código e usar o ID como valor; fazer o mesmo com laboratórios de nome repetido.
- Dependências: nenhuma.

### Altos

**A-01 · Segurança · App sem login e sem restrição de rede** (P0)

- Evidência (código): não há .streamlit/config.toml; por padrão o Streamlit aceita conexões de outras máquinas. A tela de restauração fica disponível a qualquer visitante.
- Consequência: na mesma rede, alguém pode ler documentos ou substituir o banco, e explorar C-01.
- Recomendação: fixar server.address = "localhost" agora; autenticação depois.
- Dependências: nenhuma.

**A-02 · Domínio · Conversão de unidade não depende do parâmetro** (P1)

- Evidência (reproduzido): foi aceita a criação de uma regra mg/dm³ → cmolc/dm³ entre unidades sem dimensão informada. A regra liga só unidades.
- Consequência: um fator de potássio poderia ser aplicado a cálcio ou magnésio.
- Recomendação: dimensão obrigatória e controlada; regra ligada ao parâmetro ou espécie química.
- Dependências: catálogo.

**A-03 · Integridade · Itens revogados continuam em uso** (P1)

- Evidência (reproduzido): com a fonte rejeitada e o parâmetro suspenso, ainda foi possível associar, normalizar e aprovar. A tela também não permite revogar fonte já verificada.
- Consequência: resultados “aprovados” apoiados em referência retirada.
- Recomendação: revalidar fonte, itens e vigência em cada etapa e sinalizar o que já foi aprovado.
- Dependências: histórico do catálogo.

**A-04 · Funcionalidade · Catálogo não funciona pela tela** (P1)

- Evidência (código e reproduzido): a tela não aprova matriz, parâmetro, unidade nem método, logo nenhuma compatibilidade pode ser criada. “Rejeitar” compatibilidade grava o estado rejected, que o banco proíbe.
- Consequência: associação e normalização são inalcançáveis para o usuário.
- Recomendação: trilha de revisão com aprovação na tela e correção do estado.
- Dependências: A-07.

**A-05 · Dados · “1.234” é lido como 1,234** (P0)

- Evidência (reproduzido): a normalização gravou 1.234 sem aviso. No Brasil esse texto pode significar 1234. Valores como “<0,1” não têm representação.
- Consequência: erro de até mil vezes.
- Recomendação: bloquear ponto seguido de três dígitos para revisão; modelar “menor que” como limite de detecção.
- Dependências: nenhuma.

**A-06 · Documentos · Adulteração ou perda passam despercebidas** (P0)

- Evidência (reproduzido): arquivo alterado foi entregue normalmente; o backup terminou com sucesso mesmo com documento apagado.
- Consequência: falsa sensação de backup completo.
- Recomendação: conferir SHA-256 na leitura e no backup; cruzar o banco com os arquivos no backup e na restauração.
- Dependências: nenhuma.

**A-07 · Auditoria · Originais e trilha podem ser apagados** (P2)

- Evidência (reproduzido): um comando SQL alterou o valor original e apagou os 25 eventos de auditoria. Os eventos não registram autor nem valor anterior.
- Consequência: não há como provar quem mudou o quê.
- Recomendação: gatilhos de imutabilidade em resultados revisados e eventos; registrar autor e antes/depois.
- Dependências: identificação de usuário para autoria confiável.

**A-08 · Operação · Erros comuns não têm correção** (P1)

- Evidência (reproduzido para o vínculo; código para o restante): vínculo rejeitado não pode ser refeito; laudo encerrado não reabre; cadastros não têm edição nem arquivamento.
- Consequência: um clique errado vira permanente e incentiva mexer direto no banco.
- Recomendação: reabertura e correção com motivo e histórico.
- Dependências: C-02.

### Médios

**M-01 · Regras · Laudo aceita incoerências** (P1)

- Evidência (reproduzido): o mesmo código de laboratório ligado a duas amostras; laudo aceito sem nenhum resultado.
- Consequência: troca de amostras sem aviso. Recomendação: unicidade do rótulo por laudo (com exceção justificada) e exigir resultado. Dependências: nenhuma.

**M-02 · Interface · Valores presumidos ou descartados** (P0)

- Evidência (código): profundidade final 0 descarta também a inicial digitada; fonte nasce com ano 2026; UF nasce “MT”; a conferência nasce em “accepted”.
- Consequência: contraria o princípio de não presumir dados. Recomendação: campos vazios, escolha explícita e erro para profundidade incompleta. Dependências: nenhuma.

**M-03 · Dados · Datas em texto livre** (P1)

- Evidência (código): vigências e emissão não são validadas e são comparadas como texto, em UTC.
- Consequência: regra válida tratada como vencida, ou o contrário. Recomendação: validar AAAA-MM-DD. Dependências: nenhuma.

**M-04 · Documentação · Registros se contradizem** (P1)

- Evidência: o registro mestre repete as seções 14 e 15; a especificação v2 diz não haver catálogo e depois descreve v8–v10; diz que telas existentes não existem. A arquitetura v1 está duplicada. O protocolo cita agrointel.db, ausente nesta branch. Não localizei o relatório da auditoria anterior.
- Consequência: outra IA retoma o trabalho com estado errado. Recomendação: um estado atual curto, histórico separado e relatórios de auditoria salvos no repositório. Dependências: nenhuma.

**M-05 · Agronomia · Lacunas na tabela de fósforo** (P1)

- Evidência: arquitetura v1, seções 28.3 e 31.4: P = 6,05 e argila = 15,5% ficam sem classe. A tabela não está no código.
- Consequência: classificação falha ou arbitrária quando for implementada. Recomendação: conferir a fonte original e definir limites contínuos. Dependências: validação agronômica.

**M-06 · Privacidade · Banco antigo segue público** (P2)

- Evidência: agrointel.db está na branch main, que é a padrão, e no histórico. O conteúdo que li parece fictício (um registro por tabela).
- Consequência: o hábito pode expor dados reais no futuro. Recomendação: decidir sobre remover de main e avaliar limpeza do histórico. Dependências: sua autorização.

### Baixos

**B-01 · Organização · Protótipos antigos na raiz** (P3)

- Evidência: app.py, app_inicial.py, app_v02.py ao lado de app_novo.py. Consequência: rodar o app errado. Recomendação: mover para legado/. Dependências: nenhuma.

**B-02 · Manutenção · Testes e desempenho** (P3)

- Evidência (código): não há teste da interface; dependências com faixas amplas; cada atualização da tela lê todas as versões de documentos; a restauração carrega cada arquivo na memória.
- Consequência: regressões e lentidão. Recomendação: teste de tela com streamlit.testing, versões fixas, leitura sob demanda. Dependências: nenhuma.

## D. Avaliação por frente

| Frente | Avaliação | Principal lacuna |
|---|---|---|
| Arquitetura de software | Razoável para protótipo | Não há camada de repositórios nem domínio, apesar de planejadas; services.py e a tela concentram tudo; sem logs |
| Modelo de dados | Parcial | Sem linhagem de talhões, safra ligada à amostra, usuários; clients e seasons sem uso |
| Ciclo de vida dos dados | Frágil após o laudo | Retificação e correções (C-02, A-08) |
| Motor de cálculo | Não existe | Correto não existir ainda |
| Referências e IA | Estrutura inicial | Revogação sem efeito (A-03); regras de interpretação não modeladas; sem IA |
| Importação de laudos | Só digitação e anexo | Sem staging, OCR ou planilhas |
| Segurança e responsabilidade | Insuficiente | C-01, A-01, A-07; sem criptografia e LGPD |
| Implementação atual | Funciona no caminho feliz | Testes negativos e de tela ausentes |

Sobre as sete perguntas do protocolo para o modelo de dados:

- Versão vigente do próprio laudo: garantida por índice único; falta banco impedir resultado apontando para versão de outro laudo (código).
- Talhões e áreas independentes: o banco comporta, a tela só oferece talhões.
- Matriz/parâmetro/método/unidade: comporta, com as falhas A-02 a A-04.
- Vínculos históricos de profissionais: não modelados.
- Redundância entre atendimentos e casos: essas entidades não existem.
- Originais separados dos normalizados: sim, mas os originais não são imutáveis (A-07).
- Amostra física, identificação, laudo e resultado: modelado; um mesmo laudo não aceita a mesma amostra com dois rótulos.

## E. Simulações operacionais

### 1. Propriedade com vários talhões

- Fluxo e registros: criar propriedade, depois talhões, cada um com evento de auditoria.
- Validar: código único na fazenda; soma das áreas comparada com a área total, como alerta.
- Risco e hoje: a soma não é conferida, não há edição e os códigos se confundem (C-03).

### 2. Amostra de parte do talhão

- Fluxo e registros: amostra, vínculo com o talhão e descrição da área coberta.
- Validar: abrangência parcial ou desconhecida, profundidade e representatividade.
- Hoje: as colunas existem (coverage_description, representativeness_status), mas nada as preenche. O resultado pode parecer valer para o talhão todo.

### 3. Amostra composta em vários talhões

- Fluxo e registros: uma amostra com um vínculo por talhão; resultado nunca repartido.
- Validar: talhões compatíveis; avisar se forem de propriedades diferentes.
- Hoje: vários vínculos funcionam; propriedades ou produtores diferentes são aceitos sem aviso.

### 4. Unidade ou método não reconhecido

- Fluxo e registros: guardar o texto original, marcar “não classificado” e pedir revisão.
- Validar: nenhum mapeamento automático.
- Hoje: o texto é preservado. Não há campo para o método declarado no laudo, então ele se perde se não for anotado.

### 5. Retificação pelo laboratório

- Fluxo e registros: nova versão do documento, nova transcrição, antiga marcada como substituída.
- Validar: motivo, autor e revisão de tudo que dependia do valor antigo.
- Hoje: falha (C-02).

### 6. Divisão de talhão

- Fluxo e registros: encerrar o antigo, criar dois e gravar a linhagem com data.
- Validar: áreas somadas; resultados antigos permanecem no talhão antigo.
- Hoje: não implementado. Criar dois talhões novos perde a relação.

### 7. Unificação de talhões

- Fluxo e registros: novo talhão com vários antecessores.
- Validar: não fazer média de históricos.
- Hoje: não implementado.

### 8. Transferência para outro profissional

- Fluxo e registros: encerrar o vínculo com data, abrir outro, preservar autoria.
- Validar: habilitação, consentimento e escopo de acesso.
- Hoje: não há usuários nem profissionais; há só uma organização local.

### 9. Atualização de fórmula

- Fluxo e registros: nova versão; cálculo antigo guarda entradas, versão e resultado.
- Validar: reprodução do cálculo antigo com casos de teste.
- Hoje: não há motor. As normalizações guardam valor e versão da regra, mas não há como substituir uma normalização aprovada por outra.

### 10. Recomendação executada em parte

- Fluxo e registros: operação com dose, área e data reais; recomendação fica parcial.
- Validar: executado nunca conclui o restante automaticamente.
- Hoje: não implementado, só especificado (v2, seção 8).

### Extra: erro de digitação percebido depois do encerramento

- Correto: reabrir com motivo e preservar o valor anterior.
- Hoje: não há caminho (A-08).

## F. Problemas não previstos

- **Ritmo acima da verificação.** O schema foi da v5 à v10 em um dia, pelo registro mestre. Catálogo, conversões e auditoria de fontes foram criados antes de o fluxo básico permitir correções.
- **Autonomia da IA sem revisor.** Quem escreve o código também escreve os testes e o registro. Os testes confirmam o caminho esperado. Peça revisão independente a cada marco.
- **Revisor digitado não é revisor.** Qualquer nome aprova qualquer coisa, inclusive quem propôs.
- **Campo sem internet.** O app é para um computador; coleta no campo exigirá papel ou planilha e depois digitação.
- **Repositório público.** Código e estratégia do produto são visíveis. Confirme se é essa a intenção.
- **Hipótese não testada:** a restauração apaga os arquivos -wal antes de guardar o banco atual. Se a troca falhar, transações recentes podem se perder.
- **Pergunta de produto:** antes de ampliar o catálogo, teste o fluxo com um agrônomo e um laudo fictício realista. O gargalo provável é digitar laudos, não convertê-los.

## G. Recomendações arquiteturais

Mantenha Python, Streamlit e SQLite. Não é preciso reescrever.

- **Um lugar para os estados.** Definir as transições de laudo, resultado, associação e normalização em um único módulo, incluindo “substituído” e “reaberto”.
- **Dividir services.py** em cadastro, laboratório e catálogo, quando for mexer em cada parte. Camada de repositórios pode esperar.
- **Tela sem regra.** Listas sempre com ID como valor.
- **Banco como última defesa.** Imutabilidade de originais e auditoria por gatilhos.
- **Migração com cópia prévia** automática do banco.

## H. Plano de implementação

| Etapa | O que fazer | Depende de | Pronta quando |
|---|---|---|---|
| 1. Segurança e erros silenciosos | C-01, C-03, A-01, A-05, A-06, M-02 | nada | cada falha tem um teste que antes falhava e agora passa |
| 2. Ciclo do laudo | C-02, A-08, M-01 | decisões 1 e 2 | retificar e corrigir funcionam do início ao fim na tela |
| 3. Trilha e catálogo | A-07, A-04, A-03, A-02, M-03 | etapa 2 | catálogo utilizável pela tela; revogação bloqueia o uso |
| 4. Documentação e validação | M-04, M-05, B-01, B-02 | etapa 3 | um documento de estado atual; teste com agrônomo feito |
| 5. Antes de dados reais | login, permissões, criptografia do backup, LGPD, M-06 | etapas 1 a 3 | nova auditoria sem críticos ou altos abertos |

Pode esperar: OCR, importação automática, multiusuário.

Não desenvolver ainda: interpretação de fertilidade, doses, recomendações, IA, meteorologia e mapas.

## I. Perguntas e decisões pendentes

1. Após retificação, o laudo deve reabrir inteiro ou só os resultados alterados?
2. Quem pode reabrir um laudo encerrado?
3. A mesma pessoa pode propor e aprovar, enquanto você trabalha sozinho?
4. Qual agrônomo vai validar catálogo, tabela de fósforo e aplicabilidade ao milho safrinha no Vale do Araguaia?
5. Profundidade diferente de 0–20 cm: bloquear a interpretação ou apenas avisar?
6. O repositório deve continuar público?
7. O banco antigo pode ser removido da branch main?

## J. Parecer independente

**O projeto é viável e a direção é correta: registrar bem o que foi medido antes de recomendar.** O risco maior hoje é parecer mais pronto do que está. Há versionamento, catálogo e backup, mas retificar um laudo, restaurar um backup com segurança e aprovar o catálogo pela tela ainda falham.

Recomendo pausar funções novas, concluir as etapas 1 e 2 e só então retomar o catálogo. Não use dados reais até a etapa 5.

Este parecer é técnico, sobre software e dados. Ele não valida conteúdo agronômico.
