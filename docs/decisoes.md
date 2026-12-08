# Decisões

- **Período:** 2023 até o ano atual (limite da API histórica).
- **Volta válida:** `lap_duration` positivo e `is_pit_out_lap` falso.
- **Circuito:** `circuit_key`; ranking agrega todas as temporadas selecionadas. Empates desempatam por ano, sessão e número da volta.
- **Sessões:** canceladas, sem `date_end` ou ainda em andamento são ignoradas, pois seus dados mudam.
- **Rate limit:** a API não documenta limites; o cliente pausa entre chamadas e repete com backoff exponencial em 429/5xx e erros de rede. HTTP 404 é tratado como "sem resultados".
- **Cache:** voltas e pilotos de sessões encerradas são imutáveis e ficam em `data/cache/` (JSON, ignorado pelo git). A lista de sessões não é cacheada em disco.
- **Validação:** `dataclass` e checagens explícitas; registros inválidos são registrados em log e descartados. Pydantic/Pandera não adotados (a confirmar com a equipe).