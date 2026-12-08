"""Listagem de sessões da API, convertidas para o modelo de domínio."""

import logging
from datetime import UTC, datetime
from typing import Any, Protocol

from f1.modelos.tipos import Sessao

logger = logging.getLogger(__name__)


class ClienteDados(Protocol):
    def get(
        self, endpoint: str, params: dict[str, Any], usar_cache: bool = False
    ) -> list[dict]: ...


def converter_sessao(registro: dict) -> Sessao:
    """Converte um registro da API. Levanta ValueError se faltar campo."""
    try:
        data_fim = registro.get("date_end")
        return Sessao(
            session_key=int(registro["session_key"]),
            circuit_key=int(registro["circuit_key"]),
            circuito=str(registro["circuit_short_name"]),
            pais=str(registro.get("country_name") or ""),
            ano=int(registro["year"]),
            tipo=str(registro["session_name"]),
            data_fim=datetime.fromisoformat(data_fim) if data_fim else None,
        )
    except (KeyError, TypeError) as erro:
        raise ValueError(f"Sessão inválida: campo ausente ou nulo {erro}") from erro


def listar_sessoes(
    cliente: ClienteDados,
    anos: list[int],
    tipo: str = "Race",
    agora: datetime | None = None,
) -> list[Sessao]:
    """Sessões encerradas e não canceladas. Registros inválidos são registrados."""
    agora = agora or datetime.now(UTC)
    sessoes: list[Sessao] = []
    for ano in anos:
        registros = cliente.get("sessions", {"year": ano, "session_name": tipo})
        for registro in registros:
            if registro.get("is_cancelled"):
                continue
            try:
                sessao = converter_sessao(registro)
            except ValueError as erro:
                logger.warning("Sessão rejeitada: %s", erro)
                continue
            if sessao.data_fim is None or sessao.data_fim > agora:
                continue  # em andamento ou futura: dados ainda mudam
            sessoes.append(sessao)
    return sessoes
