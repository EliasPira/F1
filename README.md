# f1

Dashboard Streamlit que mostra, para cada circuito, as voltas mais rápidas (padrão: 5) e o piloto de cada uma. Os dados vêm da API pública [OpenF1](https://openf1.org), sem autenticação (histórico a partir de 2023).

## Início rápido

Requer Python 3.13 e [Poetry](https://python-poetry.org).

```bash
poetry install
poetry run streamlit run src/f1/app/dashboard.py   # ou: poetry run python -m f1
```

Na barra lateral: temporadas, tipo de sessão, circuito ("Todos" mostra a melhor volta de cada circuito) e Top N. A primeira carga faz várias chamadas à API; as seguintes usam o cache em disco (`data/cache/`).

## Tarefas do dia a dia

As tarefas usam o [poethepoet](https://poethepoet.natn.io) e ficam em `[tool.poe.tasks]` no `pyproject.toml`.

| Comando | O que faz |
| --- | --- |
| `poetry run poe test` | pytest com cobertura mínima de 50% |
| `poetry run poe cov-html` | pytest com relatório HTML de cobertura |
| `poetry run poe lint` | `ruff check .` |
| `poetry run poe format-check` | `ruff format . --check` |
| `poetry run poe docs` | `mkdocs build` |
| `poetry run poe docs-serve` | `mkdocs serve` em http://127.0.0.1:8000 |
| `poetry run poe check` | `lint` + `format-check` + `test` |

## Configuração

Variáveis de ambiente, todas opcionais (não há segredos: a API é aberta):

| Variável | Padrão | Descrição |
| --- | --- | --- |
| `F1_URL_BASE` | `https://api.openf1.org/v1` | URL da API |
| `F1_TIMEOUT` | `30` | Timeout por chamada (s) |
| `F1_PAUSA` | `0.3` | Pausa entre chamadas (s) |
| `F1_TENTATIVAS` | `5` | Tentativas por chamada |
| `F1_DIRETORIO_CACHE` | `data/cache` | Cache de respostas em disco |
| `F1_ANO_INICIAL` | `2023` | Primeira temporada |

## Como o projeto foi construído, passo a passo

Cada etapa segue a [skill do projeto](.claude/skills/skill.md): Poetry como único gerenciador, Ruff, pytest com cobertura mínima de 50%, MkDocs Material, módulos por responsabilidade e injeção de dependências.

### 1. Dependências e ferramentas (somente via Poetry)

```bash
poetry add streamlit pandas requests plotly
poetry add --group dev pytest pytest-cov ruff poethepoet
poetry add --group docs mkdocs-material
```

O `poetry.lock` é versionado. No `pyproject.toml` foram configurados:

- `[tool.ruff]`: linha de 88 colunas e regras `E, F, I, B, UP, SIM`.
- `[tool.pytest.ini_options]`: `--cov=f1 --cov-report=term-missing --cov-fail-under=50`.
- `[tool.poe.tasks]`: as tarefas da tabela acima.

O `.gitignore` exclui `.venv`, `__pycache__`, `.coverage`, `htmlcov`, `site/`, `data/cache/` e `.env`, para que nenhum arquivo gerado ou dado local seja commitado.

### 2. Estrutura de módulos (`src/f1/`)

Organização por responsabilidade, sem módulos genéricos como `utils.py`. Os testes em `tests/` espelham essa estrutura.

| Módulo | Responsabilidade |
| --- | --- |
| `config/configuracao.py` | Configuração a partir do ambiente, com padrões |
| `modelos/tipos.py` | Dataclasses imutáveis: `Sessao`, `Piloto`, `Volta`, `VoltaRapida` |
| `transformacao/ranking.py` | Funções puras: filtro de voltas válidas, top N por circuito, formatação de tempo |
| `infra/cliente_openf1.py` | Cliente HTTP com retry e backoff; único código que acessa a rede |
| `infra/cache_disco.py` | Cache de respostas em JSON, um arquivo por chave |
| `ingestao/sessoes.py` | Lista sessões por ano e tipo e descarta as inválidas |
| `ingestao/voltas.py` | Busca voltas e pilotos por sessão |
| `app/` | UI Streamlit (`dashboard.py`) e componentes (`componentes.py`) |

### 3. Lógica pura primeiro (modelos, configuração e ranking)

Começou-se pelo que não tem efeito colateral, o que facilita os testes:

- Uma **volta válida** tem `lap_duration` positivo e finito e não é volta de saída dos boxes.
- O **top N** agrupa por `circuit_key` e ordena por tempo. Empates desempatam, de forma determinística, por ano, sessão e número da volta.
- `formatar_tempo` converte `93.456` em `1:33.456` e levanta `ValueError` para valores negativos ou não finitos.

### 4. Infraestrutura (cliente e cache)

- O cliente repete a chamada com backoff exponencial em HTTP 429/5xx, timeout e erro de conexão, e levanta `ErroApiOpenF1` ao esgotar as tentativas. A API não documenta limites de requisição, por isso há uma pausa curta entre chamadas.
- HTTP 404 é tratado como "sem resultados", porque é assim que a OpenF1 responde a consultas vazias.
- O cache em disco só é usado para voltas e pilotos de sessões encerradas, que não mudam. A lista de sessões não é cacheada em disco.

### 5. Ingestão com injeção de dependências

As funções de `ingestao/` recebem o cliente por parâmetro (um `Protocol`), sem importar a infraestrutura. Fluxo:

1. `GET /sessions?year=Y&session_name=Race` para cada ano. Sessões canceladas, sem `date_end` ou ainda em andamento são ignoradas.
2. `GET /laps?session_key=K` e `GET /drivers?session_key=K` por sessão.
3. Registros inválidos são registrados com `logging` e descartados, sem interromper o carregamento. Não foi adotada biblioteca de validação (Pydantic/Pandera), pois a skill pede confirmação antes.

### 6. Dashboard Streamlit

`app/dashboard.py` só cuida de UI e orquestração. Para um circuito, mostra métricas, tabela, gráfico de barras horizontais e botão "Baixar CSV". A visão "Todos" mostra a melhor volta de cada circuito. Há barra de progresso na carga e mensagens claras quando a API falha ou não há voltas válidas. Ao escolher um circuito, só as sessões dele são carregadas.

### 7. Testes

```bash
poetry run poe test
```

Os testes usam fakes em memória e `tmp_path`, sem rede. Cobrem sucesso, erro e limites: lista vazia, tempos nulos, voltas de saída dos boxes, empates, sessão cancelada, campo ausente, retry em 429, timeout e cache corrompido. A camada Streamlit fica fora da cobertura. A cobertura atual é de cerca de 66%.

### 8. Documentação

`mkdocs.yml` e `docs/` (`index`, `instalacao`, `execucao`, `arquitetura`, `decisoes`, `exemplos`), seguindo a organização da skill. As premissas e a estratégia de cache e rate limit estão em `docs/decisoes.md`. A documentação deve ser atualizada junto com qualquer mudança de comportamento.

### 9. Verificação antes de um pull request

```bash
poetry run poe check   # ruff check + ruff format --check + pytest (cobertura >= 50%)
poetry run poe docs    # mkdocs build sem erros
```

Checklist completo na seção 8 da skill: `poetry.lock` atualizado, nenhum segredo e nenhum arquivo gerado no commit.

### 10. Pre-commit (verificação local)

Os hooks de `.pre-commit-config.yaml` pegam problemas antes do commit. Ative-os uma vez depois de clonar:

```bash
poetry run pre-commit install --hook-type pre-commit --hook-type pre-push
```

| Quando | Hooks |
| --- | --- |
| A cada commit | espaços no fim da linha, quebra de linha final, sintaxe YAML/TOML, arquivos grandes, chaves privadas, `ruff check --fix` e `ruff format` |
| A cada push | `pytest` (cobertura mínima de 50%) |

Para rodar em todos os arquivos: `poetry run pre-commit run --all-files`. Os hooks de Ruff e pytest rodam via `poetry run`, então usam as versões do `poetry.lock`.

### 11. Integração contínua (GitHub Actions)

O workflow `.github/workflows/ci.yml` roda em push e pull request para `main` e `dev`, com um único job em `ubuntu-latest`:

1. Instala o Python de `.python-version` e o Poetry (com cache pelo hash do `poetry.lock`).
2. `poetry install`.
3. `ruff check .` e `ruff format . --check`.
4. `pytest`, que falha se a cobertura ficar abaixo de 50%.
5. `mkdocs build --strict`, que falha também com avisos na documentação.

Execuções antigas da mesma branch são canceladas. O CI repete as verificações do pre-commit, então um commit com `--no-verify` ainda é barrado no pull request.

## Documentação

```bash
poetry run poe docs-serve
```
