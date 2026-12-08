"""Cache em disco: um arquivo JSON por chave."""

import hashlib
import json
import logging
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)


class CacheDisco:
    def __init__(self, diretorio: Path) -> None:
        self._diretorio = diretorio

    def _caminho(self, chave: str) -> Path:
        digest = hashlib.sha256(chave.encode()).hexdigest()[:16]
        return self._diretorio / f"{digest}.json"

    def ler(self, chave: str) -> Any | None:
        caminho = self._caminho(chave)
        if not caminho.exists():
            return None
        try:
            return json.loads(caminho.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            logger.warning("Cache corrompido ignorado", extra={"arquivo": caminho.name})
            return None

    def gravar(self, chave: str, dados: Any) -> None:
        self._diretorio.mkdir(parents=True, exist_ok=True)
        self._caminho(chave).write_text(json.dumps(dados), encoding="utf-8")
