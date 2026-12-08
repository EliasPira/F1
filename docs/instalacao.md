# Instalação

Requer Python 3.13 e [Poetry](https://python-poetry.org).

```bash
poetry install
```

## Configuração (variáveis de ambiente, todas opcionais)

| Variável | Padrão | Descrição |
| --- | --- | --- |
| `F1_URL_BASE` | `https://api.openf1.org/v1` | URL da API |
| `F1_TIMEOUT` | `30` | Timeout por chamada (s) |
| `F1_PAUSA` | `0.3` | Pausa entre chamadas (s) |
| `F1_TENTATIVAS` | `5` | Tentativas por chamada |
| `F1_DIRETORIO_CACHE` | `data/cache` | Cache de respostas em disco |
| `F1_ANO_INICIAL` | `2023` | Primeira temporada |