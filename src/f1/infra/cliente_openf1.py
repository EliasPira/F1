"""Cliente HTTP da API OpenF1: único módulo que acessa a rede."""

import logging
import time
from collections.abc import Callable
from typing import Any

import requests

from f1.config.configuracao import Configuracao
from f1.infra.cache_disco import CacheDisco

logger = logging.getLogger(__name__)

_STATUS_REPETIVEIS = {429, 500, 502, 503, 504}


class ErroApiOpenF1(Exception):
    """Falha ao consultar a API OpenF1."""


class ClienteOpenF1:
    def __init__(
        self,
        config: Configuracao,
        sessao_http: requests.Session | None = None,
        cache: CacheDisco | None = None,
        dormir: Callable[[float], None] = time.sleep,
    ) -> None:
        self._config = config
        self._http = sessao_http or requests.Session()
        self._cache = cache
        self._dormir = dormir

    def get(
        self,
        endpoint: str,
        params: dict[str, Any],
        usar_cache: bool = False,
    ) -> list[dict]:
        """Consulta um endpoint. `usar_cache` só para dados imutáveis."""
        chave = f"{endpoint}?{sorted(params.items())}"
        if usar_cache and self._cache is not None:
            em_cache = self._cache.ler(chave)
            if em_cache is not None:
                return em_cache

        dados = self._requisitar(endpoint, params)
        if usar_cache and self._cache is not None:
            self._cache.gravar(chave, dados)
        self._dormir(self._config.pausa_entre_chamadas)
        return dados

    def _requisitar(self, endpoint: str, params: dict[str, Any]) -> list[dict]:
        url = f"{self._config.url_base}/{endpoint}"
        ultimo_erro = "desconhecido"
        for tentativa in range(self._config.tentativas):
            if tentativa:
                espera = 2**tentativa
                logger.warning(
                    "Repetindo chamada",
                    extra={"endpoint": endpoint, "tentativa": tentativa + 1},
                )
                self._dormir(espera)
            try:
                resposta = self._http.get(
                    url, params=params, timeout=self._config.timeout
                )
            except (requests.Timeout, requests.ConnectionError) as erro:
                ultimo_erro = str(erro)
                continue
            if resposta.status_code == 404:  # a API usa 404 para "sem resultados"
                return []
            if resposta.status_code in _STATUS_REPETIVEIS:
                ultimo_erro = f"HTTP {resposta.status_code}"
                continue
            if not resposta.ok:
                raise ErroApiOpenF1(f"{endpoint}: HTTP {resposta.status_code}")
            dados = resposta.json()
            if not isinstance(dados, list):
                raise ErroApiOpenF1(f"{endpoint}: resposta inesperada")
            return dados
        raise ErroApiOpenF1(
            f"{endpoint}: falhou após {self._config.tentativas} tentativas "
            f"({ultimo_erro})"
        )
