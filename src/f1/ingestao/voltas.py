"""Busca de voltas e pilotos por sessão."""

import logging
from collections.abc import Callable

from f1.ingestao.sessoes import ClienteDados
from f1.modelos.tipos import Piloto, Sessao, Volta

logger = logging.getLogger(__name__)


def buscar_voltas(cliente: ClienteDados, session_key: int) -> list[Volta]:
    registros = cliente.get("laps", {"session_key": session_key}, usar_cache=True)
    voltas = []
    for r in registros:
        try:
            voltas.append(
                Volta(
                    session_key=session_key,
                    numero_piloto=int(r["driver_number"]),
                    numero_volta=int(r["lap_number"]),
                    duracao=r.get("lap_duration"),
                    saida_dos_boxes=bool(r.get("is_pit_out_lap")),
                    velocidade_final=r.get("st_speed"),
                )
            )
        except (KeyError, TypeError, ValueError):
            logger.warning("Volta rejeitada", extra={"session_key": session_key})
    return voltas


def buscar_pilotos(cliente: ClienteDados, session_key: int) -> dict[int, Piloto]:
    registros = cliente.get("drivers", {"session_key": session_key}, usar_cache=True)
    pilotos = {}
    for r in registros:
        try:
            numero = int(r["driver_number"])
        except (KeyError, TypeError, ValueError):
            logger.warning("Piloto rejeitado", extra={"session_key": session_key})
            continue
        pilotos[numero] = Piloto(
            numero=numero,
            nome=r.get("full_name") or f"Piloto #{numero}",
            sigla=r.get("name_acronym") or str(numero),
            equipe=r.get("team_name") or "",
            cor_equipe=r.get("team_colour"),
        )
    return pilotos


def carregar_sessoes(
    cliente: ClienteDados,
    sessoes: list[Sessao],
    ao_progredir: Callable[[int, int], None] | None = None,
) -> tuple[list[Volta], dict[tuple[int, int], Piloto]]:
    """Voltas de todas as sessões e pilotos indexados por (sessão, número)."""
    voltas: list[Volta] = []
    pilotos: dict[tuple[int, int], Piloto] = {}
    for i, sessao in enumerate(sessoes, start=1):
        voltas.extend(buscar_voltas(cliente, sessao.session_key))
        for numero, piloto in buscar_pilotos(cliente, sessao.session_key).items():
            pilotos[(sessao.session_key, numero)] = piloto
        if ao_progredir:
            ao_progredir(i, len(sessoes))
    return voltas, pilotos
