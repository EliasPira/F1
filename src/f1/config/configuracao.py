"""Configuração lida de variáveis de ambiente, com padrões."""

import os
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path


@dataclass(frozen=True)
class Configuracao:
    url_base: str = "https://api.openf1.org/v1"
    timeout: float = 30.0
    pausa_entre_chamadas: float = 0.3
    tentativas: int = 5
    diretorio_cache: Path = Path("data/cache")
    ano_inicial: int = 2023

    @property
    def ano_atual(self) -> int:
        return datetime.now(UTC).year

    @classmethod
    def do_ambiente(cls) -> "Configuracao":
        padrao = cls()
        return cls(
            url_base=os.getenv("F1_URL_BASE", padrao.url_base),
            timeout=float(os.getenv("F1_TIMEOUT", padrao.timeout)),
            pausa_entre_chamadas=float(
                os.getenv("F1_PAUSA", padrao.pausa_entre_chamadas)
            ),
            tentativas=int(os.getenv("F1_TENTATIVAS", padrao.tentativas)),
            diretorio_cache=Path(
                os.getenv("F1_DIRETORIO_CACHE", str(padrao.diretorio_cache))
            ),
            ano_inicial=int(os.getenv("F1_ANO_INICIAL", padrao.ano_inicial)),
        )
