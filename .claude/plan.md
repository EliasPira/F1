# Plano: Dashboard Streamlit — 5 voltas mais rápidas por circuito

## 1. Contexto

O projeto `f1` está só com o esqueleto (`src/f1/__init__.py`, `tests/__init__.py`, `pyproject.toml` sem dependências). O objetivo é um dashboard Streamlit interativo que, para cada circuito, mostra as **5 voltas mais rápidas** e **o piloto** que fez cada uma. Os dados vêm da API OpenF1 (`doc_api.md`), gratuita e sem autenticação para dados históricos (2023 em diante). O código segue o `skill.md`: Poetry, Ruff, pytest com cobertura ≥ 50%, MkDocs Material, módulos por responsabilidade e injeção de dependências.

## 2. Premissas (a confirmar na aprovação)

- **Período:** temporadas 2023 até o ano atual. A API só tem dados históricos a partir de 2023.
- **Tipo de sessão:** por padrão `Race`. O filtro lateral também permite `Qualifying`, `Sprint` e `Practice`.
- **Volta válida:** `lap_duration` não nulo e `is_pit_out_lap == False`.
- **Circuito:** identificado por `circuit_key`, com `circuit_short_name` como rótulo. O ranking junta todas as temporadas selecionadas.
- **Sem autenticação:** só REST histórico. Streaming e token ficam fora do escopo.
- **Sem Pydantic/Pandera:** o `skill.md` pede confirmação antes de adotar. A validação usa `dataclass` e checagens explícitas.

## 3. Estratégia de dados

Fluxo (hierarquia meeting → session → dados):

1. `GET /sessions?year=Y&session_name=Race` para cada ano. Traz `session_key`, `circuit_key`, `circuit_short_name`, `country_name`, `year`, `is_cancelled`. Descarte as sessões canceladas.
2. `GET /laps?session_key=K` (todos os pilotos, uma chamada por sessão). Campos usados: `driver_number`, `lap_number`, `lap_duration`, `is_pit_out_lap`, `duration_sector_1/2/3`, `st_speed`.
3. `GET /drivers?session_key=K`. Dá `driver_number` → `full_name`, `name_acronym`, `team_name`, `team_colour`, `headshot_url`.
4. **Transformação pura:** filtrar voltas válidas, juntar com pilotos e sessões, agrupar por `circuit_key` e pegar as 5 menores `lap_duration` (`nsmallest`).

Cuidados:

- A documentação **não publica limites de requisição**. Por isso o cliente faz pausa curta entre chamadas, repete com backoff exponencial em HTTP 429/5xx e tem timeout.
- **Cache em dois níveis:** (a) `st.cache_data` na camada da UI; (b) cache em disco em `data/cache/` (JSON por `session_key`), versionado no `.gitignore`. Sessões encerradas não mudam, então o cache vale para sempre.
- Volume: `laps` por sessão é pequeno (~1–2 mil linhas). Não usar `car_data` nem `location`.
- Dados de sessões passadas são imutáveis. Só a sessão em andamento muda, então ignore sessões com `date_end` no futuro.
- Carregamento incremental com barra de progresso (`st.progress`), porque a primeira carga faz dezenas de chamadas.

## 4. Estrutura de módulos (`src/f1/`)

| Módulo | Responsabilidade |
| --- | --- |
| `config/configuracao.py` | URL base, timeout, pausa entre chamadas, diretório de cache, ano inicial. Vem de variáveis de ambiente, com padrões. |
| `infra/cliente_openf1.py` | Cliente HTTP (`requests.Session`) com retry/backoff. Retorna `list[dict]`. Único módulo que faz rede. |
| `infra/cache_disco.py` | Leitura e escrita de JSON por chave. Faz o cache de respostas. |
| `modelos/tipos.py` | `dataclass(frozen=True)`: `Sessao`, `Piloto`, `Volta`, `VoltaRapida`. |
| `ingestao/sessoes.py` | Lista sessões por ano e tipo, converte para `Sessao`, descarta canceladas. |
| `ingestao/voltas.py` | Busca voltas e pilotos de uma sessão. Recebe o cliente por parâmetro (injeção). |
| `transformacao/ranking.py` | Funções puras: `filtrar_voltas_validas`, `top_n_por_circuito`, `formatar_tempo` (`93.456` → `1:33.456`). |
| `app/dashboard.py` | Entrada Streamlit. Só UI e orquestração. |
| `app/componentes.py` | Tabela, gráfico de barras (Plotly) e cartões de métricas. |
| `__main__.py` | Atalho opcional que dispara `streamlit run`. |

Regras do `skill.md` aplicadas: nada de `utils.py`; módulos de domínio não conhecem a infraestrutura; o cliente é injetado, o que permite fakes nos testes; logs com `logging`, sem `print`.

## 5. Interface do dashboard

**Barra lateral**
- Seleção de temporadas (multiseleção, padrão: todas).
- Tipo de sessão (padrão `Race`).
- Seleção de circuito (selectbox, ordenado por nome). Opção "Todos" mostra a visão geral.
- Slider "Top N" (padrão 5, faixa 3–10).

**Área principal**
1. **Cabeçalho do circuito:** nome, país, número de sessões analisadas.
2. **Tabela Top 5:** posição, tempo formatado, piloto (nome completo e sigla), equipe, ano/GP, volta nº, velocidade no speed trap. Cor da equipe via `team_colour`.
3. **Gráfico de barras horizontais** com os 5 tempos (eixo a partir de um mínimo próximo para destacar a diferença). Tooltip com piloto e GP. Cores seguem a skill `dataviz` (paleta validada, acessível em tema claro e escuro).
4. **Visão geral ("Todos"):** grade de circuitos com a melhor volta de cada um e o piloto, que leva ao detalhe do circuito.
5. Botão "Baixar CSV" com o ranking exibido.
6. Estados de erro e vazio: mensagem clara quando a API falha ou não há voltas válidas. Nada é silenciado.

## 6. Dependências (somente via Poetry)

```bash
poetry add streamlit pandas requests plotly
poetry add --group dev pytest pytest-cov ruff
poetry add --group docs mkdocs-material
```

Configurar no `pyproject.toml`: `[tool.ruff]` (line-length 88, `select = ["E","F","I","B","UP","SIM"]`) e `[tool.pytest.ini_options]` com `--cov=f1 --cov-fail-under=50`, conforme o `skill.md`. O `requires-python = ">=3.13.17"` já está definido.

## 7. Testes (`tests/` espelha `src/f1/`)

- `transformacao/test_ranking.py`: `parametrize` com voltas válidas; filtra `lap_duration=None` e voltas de saída do pit; empate de tempos; circuito com menos de 5 voltas; lista vazia; `formatar_tempo` com `59.0`, `93.456` e entrada inválida (`ValueError`).
- `ingestao/test_sessoes.py` e `test_voltas.py`: cliente **fake** em memória (sem rede), sessão cancelada, resposta vazia, campo faltando.
- `infra/test_cliente_openf1.py`: retry em 429, timeout e erro final, com `requests` mockado. `test_cache_disco.py` usa `tmp_path`.
- Meta: cobertura ≥ 50%, priorizando a lógica de ranking e a ingestão. A camada Streamlit fica de fora (UI fina).

## 8. Documentação (MkDocs Material)

`mkdocs.yml` e `docs/` com `index`, `instalacao`, `execucao`, `arquitetura`, `decisoes` e `exemplos`. Em `decisoes.md`, registrar as premissas da seção 2 e a estratégia de cache/rate limit. Atualizar `README.md` com o comando de execução. Sem segredos nos exemplos.

## 9. Etapas de implementação

1. Dependências, configuração do Ruff/pytest e `.gitignore` (`data/cache/`, `.venv`, `.coverage`, `htmlcov`, `site/`).
2. `modelos` + `config` + `transformacao/ranking.py` com testes (lógica pura primeiro).
3. `infra` (cliente e cache) com testes.
4. `ingestao` com testes usando fakes.
5. `app/dashboard.py` e componentes. Primeiro um circuito, depois a visão geral.
6. Documentação MkDocs e README.
7. Verificação completa (seção 10) e checklist de PR do `skill.md`.

## 10. Verificação

```bash
poetry install
poetry run ruff check .
poetry run ruff format . --check
poetry run pytest                      # cobertura >= 50%
poetry run mkdocs build
poetry run streamlit run src/f1/app/dashboard.py
```

Conferência manual no navegador:
- A primeira carga mostra progresso e a segunda é rápida (cache).
- O ranking de um circuito bate com `GET /v1/laps?session_key=<K>` ordenado por `lap_duration` (consulta direta com `curl`).
- Trocar temporada, tipo de sessão e circuito atualiza tabela e gráfico.
- Desligar a rede com cache populado ainda renderiza; sem cache mostra erro claro.
- O CSV baixado tem as mesmas linhas da tabela.
