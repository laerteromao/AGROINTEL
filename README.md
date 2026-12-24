# AGROINTEL Soil — núcleo MVP

**Estado:** MVP técnico em desenvolvimento. Não utilizar com dados reais nem emitir recomendações agronômicas.

## Implementado

- Interface Streamlit modular em `app_novo.py`.
- SQLite separado em `data/agrointel_mvp.db`, configurável por `AGROINTEL_DATA_DIR`.
- Migrações versionadas do schema v1 a v16, chaves estrangeiras, restrições e índices.
- Cadastros de propriedades, talhões e amostras; amostras multi-talhão.
- Fluxo laboratorial manual: laboratórios, laudos, vínculo de amostras, transcrição literal e revisão humana.
- Upload local de documentos PDF/PNG/JPEG, hash SHA-256, armazenamento privado e download.
- Histórico de versões de laudos, preservação documental e vínculo dos resultados à versão correspondente.
- Backup/restauração ZIP de banco e documentos com manifesto, verificação de integridade e hashes.
- Catálogo técnico controlado: fontes, matrizes, parâmetros, unidades, métodos e compatibilidades.
- Histórico append-only de revisões de fontes, itens do catálogo e compatibilidades, com snapshots, revisor declarado e justificativa.
- Eventos operacionais registram a conta autenticada por chave estrangeira e são imutáveis; registros históricos permanecem sem autoria inferida.
- Versionamento formal de matrizes, parâmetros, unidades, métodos e compatibilidades por relação de sucessão; versões antigas permanecem referenciáveis.
- Edição de metadados restrita a rascunhos, com snapshots antes/depois e bloqueio de alterações diretas sem justificativa.
- Exportação JSON consolidada das trilhas de auditoria do catálogo para conferência externa.
- Revisões de fontes técnicas são registradas por triggers com snapshot; metadados ficam bloqueados após o início da revisão.
- Dependências aprovadas impedem que fontes, matrizes, parâmetros, unidades ou métodos sejam invalidados silenciosamente.
- Compatibilidades aprovadas podem ser suspensas com justificativa; sua reativação exige uma nova versão, preservando a decisão anterior.
- Associação revisada de resultados laboratoriais a compatibilidades aprovadas, preservando os dados originais.
- Normalização decimal separada e sujeita a revisão humana.
- Verificação de integridade, testes automatizados, smoke test headless do Streamlit e ensaio ponta a ponta de backup/restauração no CI.
- Autenticação local com hashes de senha PBKDF2-HMAC-SHA256, sal aleatório e 600 mil iterações.
- Configuração inicial sem senha padrão, contas por perfil, troca obrigatória da senha inicial, alteração de senha, desativação de contas e histórico append-only de eventos de autenticação.
- Bloqueio temporário após cinco tentativas inválidas em 15 minutos e expiração da sessão após 30 minutos sem atividade.
- Navegação e ações de revisão condicionadas ao perfil; aprovação de laudos, catálogo e retificações reservadas ao administrador/responsável técnico.
- Streamlit configurado para escutar apenas em 127.0.0.1, com CORS e proteção XSRF habilitados e serviço de arquivos estáticos desabilitado.

## Ainda não implementado ou não validado

- Assinatura digital/criptográfica dos eventos de auditoria; a autoria operacional é vinculada por ID de conta, não por assinatura digital.
- MFA, recuperação segura de conta administradora e revisão independente do modelo de permissões.
- Isolamento multi-organização completo e proteção operacional de dados pessoais.
- Criptografia em repouso, antivírus e controles operacionais de segurança.
- Importação automatizada de laudos (PDF/OCR/Excel).
- Validação científica independente das fontes, matrizes, parâmetros, unidades, métodos e compatibilidades para o Vale do Araguaia/MT.
- Motor de cálculo agronômico, interpretação de fertilidade, diagnósticos e recomendações.
- Validação visual/manual completa da interface e ensaio operacional de backup/restauração em ambiente de usuário.

**Nenhuma fórmula, dose, interpretação ou recomendação agronômica está habilitada.** A existência de registros no catálogo não significa validação científica ou adequação regional.

## Inicialização simplificada (Windows)

1. Instale Python 3.11 com o Python Launcher.
2. Execute `iniciar_agrointel.bat`.
3. Na primeira abertura, crie a conta administradora.
4. O banco, documentos e backups serão gravados em `%LOCALAPPDATA%\\AGROINTEL\\data`, fora da pasta do repositório.

O inicializador cria o ambiente virtual e instala as dependências na primeira execução. A aplicação permanece vinculada a `127.0.0.1`.

## Instalação (Windows)

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app_novo.py
```

## Testes

```powershell
python -m py_compile app_novo.py src/agrointel/*.py
python -m unittest discover -s tests -v
python tests/smoke_streamlit.py
python tests/smoke_backup_restore.py
```

O banco legado `agrointel.db` não é aberto nem alterado por este aplicativo. Para escolher outro diretório de dados, defina `AGROINTEL_DATA_DIR` antes de executar.

## Segurança local

A auditoria de dependências é executada por workflow separado. Há uma exceção temporária e monitorada para um advisory do Pillow sem correção PyPI disponível na data desta revisão; consulte [SEGURANCA_LOCAL_V1.md](documentacao/SEGURANCA_LOCAL_V1.md).

Consulte [SEGURANCA_LOCAL_V1.md](documentacao/SEGURANCA_LOCAL_V1.md) para o modelo de ameaça, perfis, limites e procedimentos. A configuração de rede local fica em `.streamlit/config.toml`.

## Arquitetura

`app_novo.py` (interface) → `src/agrointel/services.py` (regras de aplicação) → `src/agrointel/database.py` (persistência) → SQLite.

O aplicativo está configurado para uso local em `127.0.0.1`; não altere essa configuração nem disponibilize a aplicação na rede. Na primeira execução, crie a conta administradora com senha forte. O administrador cria contas de outros perfis. A autenticação local não equivale a isolamento multiusuário em rede, MFA ou assinatura digital. Não insira dados reais nesta versão. Antes de uso operacional, ainda são necessários controles adicionais de acesso, proteção de dados, backups externos/restauração e validação independente de conteúdo agronômico.

## Catálogo técnico e rastreabilidade

- O catálogo começa sem itens aprovados; aprovação depende de revisão humana, fonte verificada e controles dimensionais.
- Resultados laboratoriais podem receber proposta explícita de associação a uma compatibilidade aprovada e vigente.
- A proposta exige revisão humana e não altera o texto, valor ou unidade originais.
- Regras de conversão declarativas usam fator e deslocamento decimais; nenhum `eval` ou código executável é armazenado.
- A normalização só parte de resultado aceito, laudo aceito e associação de catálogo aprovada; permanece sujeita a revisão humana.
- O histórico de revisões é append-only. A relação de sucessão identifica versões substitutas sem reescrever registros antigos.
- O rótulo de revisor é descritivo e não é assinatura digital; a autoria do evento operacional é registrada separadamente pelo ID da conta autenticada.
- Não interpretar fertilidade nem gerar recomendação agronômica.
