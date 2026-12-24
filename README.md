# AGROINTEL Soil

**AGROINTEL — Inteligência Agronômica Aplicada**  
Primeiro produto: **AGROINTEL Soil**.

O AGROINTEL Soil é um projeto em desenvolvimento para apoiar a organização de informações de propriedades, talhões e amostragens de solo, com evolução planejada para interpretação técnica e apoio à decisão agronômica.

## Situação atual

O repositório contém protótipos iniciais em Python e Streamlit. Eles demonstram cadastros básicos e não representam uma versão pronta para uso profissional ou para armazenamento de dados reais.

A auditoria independente identificou requisitos importantes ainda pendentes, incluindo controles de integridade, versionamento de laudos e resultados, rastreabilidade, segurança, testes e validação agronômica.

**Não utilize os protótipos para emitir recomendações agronômicas nem como banco de dados de produção.**

## Tecnologias do protótipo

- Python
- Streamlit
- SQLite
- pandas

## Preparação do ambiente

Recomenda-se utilizar uma versão recente do Python 3.

Crie e ative um ambiente virtual na pasta do projeto.

No Windows (PowerShell):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Instale as dependências:

```powershell
python -m pip install -r requirements.txt
```

## Executar o protótipo

A versão de interface mais recente entre os arquivos iniciais é `app.py`.

```powershell
streamlit run app.py
```

O protótipo utiliza SQLite e pode criar um arquivo de banco de dados local ao ser executado. Arquivos de banco de dados são ignorados pelo Git e não devem ser enviados ao repositório.

## Estrutura atual

- `app.py`: protótipo de interface e cadastros.
- `app_v02.py`: versão anterior do protótipo.
- `app_inicial.py`: primeira versão demonstrativa.
- `ARQUITETURA_AGROINTEL_SOIL_v1.md` e `ARQUITETURA_AGROINTEL_SOIL_v1.1.md`: documentos de arquitetura.
- `AGROINTEL_SOIL_ESPECIFICACAO_TECNICA_v0.1.md`: minuta inicial da especificação técnica.
- `documentacao/`: documentação e protocolo de auditoria.

## Princípios do projeto

- Apoio à decisão, sem substituir a avaliação do profissional habilitado.
- Preservação dos dados originais e rastreabilidade das alterações.
- Separação entre cálculos determinísticos e recursos opcionais de IA.
- Validação das referências agronômicas antes de qualquer uso operacional.
- Desenvolvimento incremental, com testes e auditoria.

## Dados e segurança

Não inclua neste repositório dados pessoais, dados de clientes, laudos identificáveis, credenciais ou bancos de dados operacionais. O arquivo SQLite utilizado localmente deve permanecer fora do controle de versão.

O arquivo `.gitignore` contém regras para evitar o envio acidental desses arquivos, mas não remove arquivos que já estejam rastreados pelo Git.

## Aviso

Este software está em fase de prototipagem e pesquisa. Não é um sistema validado para uso comercial, emissão de laudos ou prescrição de manejo.
