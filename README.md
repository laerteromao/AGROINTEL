# AGROINTEL Soil — núcleo MVP

**Estado:** MVP técnico em desenvolvimento. Não utilizar com dados reais nem emitir recomendações agronômicas.

## Implementado
- Interface Streamlit modular em app_novo.py.
- SQLite separado em data/agrointel_mvp.db (configurável por AGROINTEL_DATA_DIR).
- Migração inicial por PRAGMA user_version; FK em todas as conexões; restrições e índices.
- Cadastros de propriedades, talhões e amostras; amostras multi-talhão.
- Fluxo laboratorial manual: laboratórios, laudos, vínculo de amostras, transcrição literal e revisão humana.
- Upload local de documentos originais PDF/PNG/JPEG, hash SHA-256, armazenamento privado e download.
- Backup/restauração ZIP de banco + documentos com manifesto, verificação de integridade e hashes.
- Histórico de versões de laudos (schema v6), preservação de documentos, classificação de retificação oficial/correção administrativa e vínculo dos resultados à versão.
- Interface inicial de gestão do catálogo técnico: cadastro de fontes, revisão imutável de fontes, cadastro de matrizes/parâmetros/unidades/métodos e proposta/revisão de compatibilidades. Aprovações de itens sem trilha auditável permanecem bloqueadas.\n- Migrações versionadas de esquema v1 a v10; preservação de valores/unidades originais e normalização decimal separada, versionada e sujeita a revisão humana.
- Preservação de valores ausentes; validações básicas; auditoria de criação.
- Verificação de integridade e backup por API SQLite.
- Testes automatizados iniciais.

## Ainda não implementado
Autenticação e autorização; isolamento multi-organização completo; importação automatizada de laudos (PDF/OCR/Excel); regras de conversão e referências regionais ainda não validadas em escopo agronômico; motor de cálculo; referências regionais aprovadas; diagnósticos; recomendações; operações; criptografia em repouso; LGPD operacional e validação de restauração em ambiente operacional. A retificação documental manual já está implementada, mas não equivale à validação da autenticidade do documento.

## Instalação (Windows)
```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app_novo.py
```

## Testes
```python -m unittest discover -s tests -v
```

O banco legado agrointel.db não é aberto nem alterado por este novo aplicativo. Para escolher outro diretório de dados, defina AGROINTEL_DATA_DIR antes de executar.

## Arquitetura
app_novo.py (interface) → src/agrointel/services.py (regras de aplicação) → src/agrointel/database.py (persistência) → SQLite.

Não disponibilize em rede pública. Não insira dados reais nesta versão. Antes de uso operacional, implementar e auditar controles de acesso, proteção de dados, backups externos/restauração e trilha de auditoria. Nenhuma fórmula ou dose está habilitada.


### Catálogo técnico e associação revisada (schema v8)
- O catálogo técnico é controlado e começa sem itens aprovados.
- Resultados laboratoriais podem receber proposta explícita de associação a uma compatibilidade aprovada, versionada e vigente.
- A proposta exige revisão humana e não altera o texto, valor ou unidade originais.
- Normalização, interpretação agronômica e recomendações permanecem desabilitadas.


### Normalização controlada (schema v9) e auditoria de fontes (schema v10)
- Regras de conversão declarativas usam fator e deslocamento decimais; nenhum `eval` ou código executável.
- Aprovação da regra exige fonte verificada, unidades existentes, mesma dimensão e vigência.
- Normalização só parte de resultado aceito, laudo aceito e associação de catálogo aprovada.
- Valor original é copiado para o registro de normalização e nunca sobrescrito.
- Normalização começa pendente e exige revisão humana; histórico e auditoria são preservados.
- A interface permite propor normalização sem conversão de unidade e revisar propostas. Cadastro/aprovação de regras de conversão ainda não está exposto na interface.
- Verificações de fontes técnicas exigem revisor e justificativa; o histórico é append-only e protegido contra edição/exclusão.
- Não interpretar fertilidade nem gerar recomendação agronômica.
