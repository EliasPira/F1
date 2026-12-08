# Arquitetura

| Módulo | Responsabilidade |
| --- | --- |
| `config` | Configuração a partir do ambiente |
| `infra` | Cliente HTTP (retry/backoff) e cache em disco; único código com I/O |
| `modelos` | Dataclasses imutáveis: `Sessao`, `Piloto`, `Volta`, `VoltaRapida` |
| `ingestao` | Sessões, voltas e pilotos; recebe o cliente por parâmetro |
| `transformacao` | Funções puras de ranking e formatação de tempo |
| `app` | UI Streamlit (fina, fora da cobertura de testes) |

Fluxo: `/sessions` → `/laps` + `/drivers` por sessão → filtro de voltas válidas → top N por `circuit_key`.