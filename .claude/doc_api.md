# OpenF1 API — Resumo

> Fonte: <https://openf1.org/docs/#api-endpoints> e <https://openf1.org/auth.html>.
> A OpenF1 é uma API **não oficial**, sem vínculo com a Fórmula 1.

## 1. Visão geral

- **Base URL:** `https://api.openf1.org/v1/<endpoint>`
- **Dados históricos:** da temporada **2023** em diante, de graça e sem autenticação.
- **Dados em tempo real:** exigem assinatura paga e token.
- **Formatos:** JSON é o padrão. Para receber CSV, adicione `csv=true`.

```
https://api.openf1.org/v1/sessions?year=2023&csv=true
```

## 2. Autenticação

Só é necessária para dados em tempo real e streaming. Com ela, os limites de requisição também ficam maiores.

1. Obtenha o token (OAuth2, form-urlencoded):

   ```http
   POST https://api.openf1.org/token
   Content-Type: application/x-www-form-urlencoded

   username=<usuario>&password=<senha>
   ```

   A resposta traz `access_token`, `expires_in` (`3600`) e `token_type` (`bearer`).

2. Envie o token nas requisições: `Authorization: Bearer <access_token>`
3. O token **expira em 1 hora**. Depois disso, peça um novo.
4. Faça essa troca **no backend** e nunca exponha o token no código do cliente.

## 3. Filtros

Qualquer atributo pode virar filtro na query string, **exceto campos que são arrays**.

| Recurso | Exemplo |
|---|---|
| Igualdade | `driver_number=1` |
| Comparação | `speed>=315`, `position<=3`, `interval<0.005` |
| Intervalo de datas | `date>2023-09-16T13:03:35.200&date<2023-09-16T13:03:35.800` |
| Vários valores | `driver_number=4&driver_number=81` |
| Último evento ou sessão | `session_key=latest`, `meeting_key=latest` |

- **Datas:** a API aceita qualquer formato que o `dateutil.parser.parse` entenda, por exemplo `2021-09-10`, `2021-09-10T14:30:20+00:00` ou `10 September 2021`. As datas são em UTC (ISO 8601).
- **Codificação da URL:** espaços e os sinais `<`, `>` e `=` devem ser codificados na URL. Por exemplo, `>=` vira `%3E%3D` e um espaço vira `%20`.

## 4. Chaves comuns

| Chave | Significado |
|---|---|
| `meeting_key` | Fim de semana de GP ou de testes |
| `session_key` | Uma sessão dentro do meeting (TL1, Quali, Sprint, Corrida…) |
| `driver_number` | Número do carro do piloto na temporada |

A hierarquia é: **meeting → sessions → dados** (voltas, telemetria, posições…). O fluxo típico é:

1. Use `/meetings` ou `/sessions` para descobrir a `session_key`.
2. Consulte os outros endpoints filtrando por essa `session_key`.

## 5. Endpoints: tabela resumo

| Endpoint | Retorna | Frequência / observação |
|---|---|---|
| `car_data` | Telemetria: velocidade, RPM, marcha, acelerador, freio, DRS | ~3,7 Hz |
| `championship_drivers` *(beta)* | Classificação de pilotos | Só sessões de corrida |
| `championship_teams` *(beta)* | Classificação de equipes | Só sessões de corrida |
| `drivers` | Dados dos pilotos na sessão | — |
| `intervals` | Gap para o líder e para o carro da frente | ~4 s, só corridas |
| `laps` | Dados de cada volta: setores, velocidades | Mini-setores indisponíveis durante corridas |
| `location` | Posição x/y/z do carro na pista | ~3,7 Hz |
| `meetings` | Fins de semana de GP ou testes | Atualização diária, 00:00 UTC |
| `overtakes` | Ultrapassagens / trocas de posição | Só corridas, pode estar incompleto |
| `pit` | Passagens pelo pit lane | — |
| `position` | Posição dos pilotos ao longo da sessão | — |
| `race_control` | Bandeiras, safety car, incidentes, status | — |
| `sessions` | Sessões de cada fim de semana | Atualização diária, 00:00 UTC |
| `session_result` | Resultado final da sessão | Minutos após o resultado oficial |
| `starting_grid` | Grid de largada | Minutos após a publicação oficial |
| `stints` | Stints de pneus | — |
| `team_radio` | Áudios de rádio (seleção parcial) | Cobertura limitada, bem menor a partir de 2026 |
| `weather` | Clima e temperatura da pista | A cada 1 min |

## 6. Endpoints em detalhe

Todos os endpoints abaixo têm `meeting_key` e `session_key`, que não são repetidos nas listas.

### `car_data`
Telemetria do carro a ~3,7 Hz.
- `date`, `driver_number`
- `speed`: km/h
- `rpm`
- `n_gear`: 0 a 8, onde 0 é neutro
- `throttle`: %
- `brake`: 0 ou 100
- `drs`: código de status

```
/v1/car_data?driver_number=55&session_key=9159&speed>=315
```

### `championship_drivers` *(beta)*
Classificação do campeonato de pilotos. Só funciona em sessões de corrida.
- `driver_number`
- `points_start`, `points_current`
- `position_start`, `position_current`

```
/v1/championship_drivers?session_key=9839&driver_number=4&driver_number=81
```

### `championship_teams` *(beta)*
Classificação do campeonato de construtores.
- `team_name`
- `points_start`, `points_current`
- `position_start`, `position_current`

```
/v1/championship_teams?session_key=9839&team_name=McLaren
```

### `drivers`
Informações dos pilotos na sessão.
- `driver_number`
- `first_name`, `last_name`, `full_name`, `broadcast_name`
- `name_acronym`: 3 letras
- `team_name`
- `team_colour`: hex, formato RRGGBB
- `headshot_url`
- `country_code`: ⚠️ obsoleto

```
/v1/drivers?driver_number=1&session_key=9158
```

### `intervals`
Gaps durante a corrida, atualizados a cada ~4 s.
- `date`, `driver_number`
- `gap_to_leader`: em segundos. Vale `+1 LAP` para retardatários e `null` para o líder.
- `interval`: gap para o carro da frente

```
/v1/intervals?session_key=9165&interval<0.005
```

### `laps`
Dados de cada volta.
- `driver_number`
- `lap_number`: começa em 1
- `date_start`
- `lap_duration`
- `duration_sector_1/2/3`
- `i1_speed`, `i2_speed`: velocidade em dois pontos intermediários
- `st_speed`: velocidade no speed trap
- `is_pit_out_lap`
- `segments_sector_1/2/3`: lista de cores dos mini-setores

Códigos de cor dos mini-setores:

| Código | Cor |
|---|---|
| 2048 | amarelo |
| 2049 | verde |
| 2051 | roxo |
| 2064 | pitlane |
| 0 | indisponível |

```
/v1/laps?session_key=9161&driver_number=63&lap_number=8
```

### `location`
Posição aproximada do carro a ~3,7 Hz.
- `date`, `driver_number`
- `x`, `y`, `z`

A origem é arbitrária. O dado mostra o progresso do carro na pista, não a posição lateral.

```
/v1/location?session_key=9161&driver_number=81&date>2023-09-16T13:03:35.200&date<2023-09-16T13:03:35.800
```

### `meetings`
Fins de semana de GP ou testes.
- `meeting_name`, `meeting_official_name`, `year`
- `date_start`, `date_end`, `gmt_offset`
- `location`
- `country_name`, `country_code`, `country_key`, `country_flag`
- `circuit_key`, `circuit_short_name`, `circuit_image`, `circuit_info_url`
- `circuit_type`: Permanent, Temporary - Street ou Temporary - Road
- `is_cancelled`

```
/v1/meetings?year=2026&country_name=Singapore
```

### `overtakes`
Trocas de posição. Inclui as que acontecem por pit stop ou por punição pós-corrida.
- `date`
- `overtaking_driver_number`, `overtaken_driver_number`
- `position`: posição de quem ultrapassou, depois da ultrapassagem

```
/v1/overtakes?session_key=9636&overtaking_driver_number=63&overtaken_driver_number=4&position=1
```

### `pit`
Passagens pelo pit lane.
- `date`, `driver_number`, `lap_number`
- `lane_duration`: tempo total no pit lane
- `stop_duration`: tempo parado. Existe desde o GP dos EUA de 2024. Em 2026 pode faltar ao vivo e costuma ser preenchido algumas horas depois.
- `pit_duration`: ⚠️ obsoleto, igual a `lane_duration`

```
/v1/pit?session_key=9877&stop_duration<2.3
```

### `position`
Posição dos pilotos ao longo da sessão.
- `date`, `driver_number`
- `position`: começa em 1

```
/v1/position?meeting_key=1217&driver_number=40&position<=3
```

### `race_control`
Mensagens da direção de prova.
- `date`, `lap_number`, `driver_number`
- `category`: `SessionStatus`, `CarEvent`, `Drs`, `Flag`, `SafetyCar`…
- `flag`: `GREEN`, `YELLOW`, `DOUBLE YELLOW`, `CHEQUERED`, `BLACK AND WHITE`…
- `scope`: `Track`, `Driver`, `Sector`…
- `sector`
- `qualifying_phase`: 1, 2 ou 3
- `message`

```
/v1/race_control?flag=BLACK%20AND%20WHITE&driver_number=1&date>=2023-01-01&date<2023-09-01
```

### `sessions`
Sessões de cada fim de semana.
- `session_name`: ex. `Practice 1`, `Sprint Qualifying`, `Race`
- `session_type`: `Practice`, `Qualifying` ou `Race`
- `date_start`, `date_end`, `gmt_offset`, `year`
- `location`
- `country_*`, `circuit_*`
- `is_cancelled`

```
/v1/sessions?country_name=Belgium&session_name=Sprint%20Qualifying&year=2023
```

### `session_result`
Resultado final da sessão.
- `position`, `driver_number`
- `number_of_laps`
- `duration`: melhor volta em treinos, tempo total em corridas, e array [Q1, Q2, Q3] na classificação
- `gap_to_leader`: também vira array na classificação
- `dnf`, `dns`, `dsq`

```
/v1/session_result?session_key=7782&position<=3
```

### `starting_grid`
Grid de largada.
- `position`, `driver_number`
- `lap_duration`: volta de classificação

```
/v1/starting_grid?session_key=7783&position<=3
```

### `stints`
Períodos contínuos com o mesmo jogo de pneus.
- `driver_number`
- `stint_number`
- `lap_start`, `lap_end`
- `compound`: `SOFT`, `MEDIUM`, `HARD`…
- `tyre_age_at_start`: idade do pneu, em voltas

```
/v1/stints?session_key=9165&tyre_age_at_start>=3
```

### `team_radio`
Seleção parcial dos áudios de rádio entre piloto e equipe.
- `date`, `driver_number`
- `recording_url`: arquivo MP3

```
/v1/team_radio?session_key=9158&driver_number=11
```

### `weather`
Condições da pista, atualizadas a cada minuto.
- `date`
- `air_temperature`, `track_temperature`: °C
- `humidity`: %
- `pressure`: mbar
- `rainfall`
- `wind_speed`: m/s
- `wind_direction`: 0 a 359°

```
/v1/weather?meeting_key=1208&wind_direction>=130&track_temperature>=52
```

## 7. Streaming em tempo real (MQTT / WebSocket)

O streaming é recomendado no lugar de polling para dados ao vivo. Exige autenticação.

| Protocolo | Endereço |
|---|---|
| MQTT (TLS) | `mqtt.openf1.org:8883` |
| WebSocket | `wss://mqtt.openf1.org:8084/mqtt` |

- **Login:** o usuário pode ser qualquer string não vazia, e a senha é o `access_token`.
- **Tópicos:** seguem o caminho REST, como `v1/laps`, `v1/location` e `v1/sessions`. O curinga `#` assina todos.
- **Mensagens:** usam o mesmo JSON do REST, com dois campos a mais:
  - `_id`: inteiro crescente, serve para ordenar as mensagens
  - `_key`: identifica o objeto. Mensagens com a mesma `_key` são atualizações do mesmo objeto, como uma volta sendo completada setor a setor.

Quando usar cada opção:

| Opção | Caso de uso |
|---|---|
| REST | Consultas sob demanda |
| MQTT | Backend ao vivo |
| WSS | Navegador ao vivo |

## 8. Observações importantes

- A documentação **não publica limites numéricos** de requisição.
- **Obsoletos:** `drivers.country_code` e `pit.pit_duration` serão removidos no fim da temporada 2026.
- **Volume de dados:** `car_data` e `location` são muito volumosos. Filtre sempre por `session_key` e `driver_number` e, se possível, por intervalo de `date`.
- **Rádio:** o `team_radio` não cobre todas as sessões.

## 9. Exemplo rápido (Python)

```python
import requests

BASE = "https://api.openf1.org/v1"

# Corridas de 2024
races = requests.get(
    f"{BASE}/sessions", params={"year": 2024, "session_name": "Race"}
).json()

# Voltas do piloto 1 na sessão mais recente
laps = requests.get(
    f"{BASE}/laps", params={"session_key": "latest", "driver_number": 1}
).json()

# Filtros com operador: monte a URL na mão
fast = requests.get(
    f"{BASE}/car_data?session_key=9159&driver_number=55&speed>=315"
).json()
```

## 10. Links

- Documentação: <https://openf1.org/docs/>
- Autenticação e streaming: <https://openf1.org/auth.html>
- GitHub (issues e discussões): <https://github.com/br-g/openf1>
