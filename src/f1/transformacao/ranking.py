"""Funções puras de ranking de voltas."""

import math
from collections import defaultdict
from collections.abc import Iterable, Mapping

from f1.modelos.tipos import Piloto, Sessao, Volta, VoltaRapida


def filtrar_voltas_validas(voltas: Iterable[Volta]) -> list[Volta]:
    """Volta válida: duração positiva e que não seja de saída dos boxes."""
    return [
        v
        for v in voltas
        if v.duracao is not None
        and math.isfinite(v.duracao)
        and v.duracao > 0
        and not v.saida_dos_boxes
    ]


def top_n_por_circuito(
    voltas: Iterable[Volta],
    sessoes: Mapping[int, Sessao],
    pilotos: Mapping[tuple[int, int], Piloto],
    n: int = 5,
) -> dict[int, list[VoltaRapida]]:
    """As `n` voltas mais rápidas de cada circuito (chave: circuit_key)."""
    if n < 1:
        raise ValueError("n deve ser >= 1")
    por_circuito: dict[int, list[Volta]] = defaultdict(list)
    for volta in filtrar_voltas_validas(voltas):
        sessao = sessoes.get(volta.session_key)
        if sessao is not None:
            por_circuito[sessao.circuit_key].append(volta)

    resultado: dict[int, list[VoltaRapida]] = {}
    for circuito, lista in por_circuito.items():
        # desempate determinístico: ano, sessão e número da volta
        lista.sort(
            key=lambda v: (
                v.duracao,
                sessoes[v.session_key].ano,
                v.session_key,
                v.numero_volta,
            )
        )
        resultado[circuito] = [
            VoltaRapida(
                posicao=pos,
                tempo=v.duracao,
                volta=v,
                sessao=sessoes[v.session_key],
                piloto=pilotos.get(
                    (v.session_key, v.numero_piloto),
                    Piloto(v.numero_piloto, f"Piloto #{v.numero_piloto}", "?", ""),
                ),
            )
            for pos, v in enumerate(lista[:n], start=1)
        ]
    return resultado


def formatar_tempo(segundos: float) -> str:
    """93.456 -> '1:33.456'; 59.0 -> '0:59.000'."""
    if not math.isfinite(segundos) or segundos < 0:
        raise ValueError(f"Tempo inválido: {segundos!r}")
    milis = round(segundos * 1000)
    minutos, resto = divmod(milis, 60_000)
    return f"{minutos}:{resto // 1000:02d}.{resto % 1000:03d}"
