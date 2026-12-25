# AGROINTEL Soil — núcleo MVP

**Estado: protótipo local — não usar com dados reais.**

AGROINTEL Soil registra dados de propriedades, amostras e laudos laboratoriais, preservando o texto original e a trilha de revisão. O projeto ainda não interpreta fertilidade, calcula doses nem gera recomendações agronômicas.

**Branch de hardening:** `hardening-auditoria-20261225`  
**Schema:** v15  
**Aplicativo principal:** `app_novo.py`  
**Banco padrão desta branch:** `data/agrointel_mvp.db` (configurável por `AGROINTEL_DATA_DIR`).

Os protótipos antigos (`app.py`, `app_inicial.py` e `app_v02.py`) foram preservados em `legado/`; não os execute como aplicação atual.\n\n## Implementado

- Python + Streamlit + SQLite, com migrações versionadas, chaves estrangeiras e restrições no banco.
- Cadastros de propriedades, talhões e amostras; identificação de talhões por propriedade, código e ID.
- Fluxo manual de laboratórios e laudos, transcrição literal e revisão humana.
- Versionamento de laudos; retificação oficial reabre o laudo e preserva os resultados anteriores como substituídos.
- Upload e armazenamento privado de documentos PDF/PNG/JPEG, hash SHA-256 e download.
- Backup/restauração de banco e documentos com manifesto, verificação de hashes, limites e validação de destino.
- Catálogo técnico de matrizes, parâmetros, unidades, métodos, fontes e compatibilidades, com revisão, aprovação, rejeição/suspensão e justificativa.
- Revogação de fontes e revalidação de fonte, itens e vigência nas etapas de associação e normalização.
- Dimensões controladas para parâmetros e unidades; regras de conversão vinculadas a parâmetro.
- Datas de emissão, coleta e vigência validadas em ISO (`AAAA-MM-DD`) e comparadas pelo calendário local.
- Proteção de valores originais e eventos de auditoria contra alteração/exclusão; novos eventos de revisão registram responsável e antes/depois.

## Ainda não liberado ou não implementado

- Não usar dados reais até concluir segurança, validação profissional e nova auditoria independente.
- Autenticação, autorização e isolamento multiusuário completo.
- Criptografia em repouso e dos backups, controles LGPD operacionais e backup externo.
- Fluxos completos de interface para cadastro/aprovação de regras de conversão e criação/revisão de normalizações.
- OCR, importação automatizada de laudos, Excel e operação offline sincronizada.
- Tabelas agronômicas regionais validadas, diagnóstico, interpretação de fertilidade, cálculo de corretivos/adubação, doses e recomendações.
- A edição/arquivamento auditáveis de propriedades, talhões, amostras e laboratórios ainda está pendente.

A autoria registrada é um nome declarado pelo operador; não equivale a identidade autenticada. A verificação de uma fonte não prova, por si só, validade agronômica regional.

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
python -m unittest discover -s tests -v
```

## Documentação

- [Registro mestre atual](documentacao/REGISTRO_MESTRE_CONTINUIDADE.md)
- [Histórico do registro mestre](documentacao/historico/REGISTRO_MESTRE_HISTORICO_2026-12-25.md)
- [Especificação técnica v2](documentacao/AGROINTEL_SOIL_ESPECIFICACAO_TECNICA_v2.md)
- [Arquitetura v1 canônica](documentacao/ARQUITETURA_AGROINTEL_SOIL_v1.md)
- [Auditoria independente Claude — 25/12/2026](documentacao/auditorias/AUDITORIA_INDEPENDENTE_CLAUDE_2026-12-25.md)

O banco legado `agrointel.db` pertence à branch `main`; esta branch usa `data/agrointel_mvp.db` e não altera o banco legado. Não disponibilize o aplicativo em rede pública.
