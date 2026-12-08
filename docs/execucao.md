# Execução

```bash
poetry run streamlit run src/f1/app/dashboard.py
# ou
poetry run python -m f1
```

Filtros na barra lateral: temporadas, tipo de sessão, circuito ("Todos" mostra a melhor volta de cada circuito) e Top N. A primeira carga faz várias chamadas à API; as seguintes usam o cache em disco.

Qualidade:

```bash
poetry run ruff check .
poetry run ruff format . --check
poetry run pytest
poetry run mkdocs build
```