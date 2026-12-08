from datetime import UTC, datetime

import pytest

from f1.ingestao.sessoes import converter_sessao, listar_sessoes
from f1.ingestao.voltas import buscar_pilotos, buscar_voltas, carregar_sessoes
from f1.modelos.tipos import Sessao

AGORA = datetime(2025, 1, 1, tzinfo=UTC)


class ClienteFake:
    def __init__(self, respostas: dict[str, list[dict]]) -> None:
        self.respostas = respostas
        self.chamadas: list[tuple] = []

    def get(self, endpoint, params, usar_cache=False):
        self.chamadas.append((endpoint, params, usar_cache))
        return self.respostas.get(endpoint, [])


def reg(sk=1, **extra) -> dict:
    base = {
        "session_key": sk,
        "circuit_key": 7,
        "circuit_short_name": "Monza",
        "country_name": "Italy",
        "year": 2024,
        "session_name": "Race",
        "date_end": "2024-09-01T15:00:00+00:00",
        "is_cancelled": False,
    }
    return base | extra


def test_listar_sessoes_filtra_canceladas_futuras_e_invalidas() -> None:
    cliente = ClienteFake(
        {
            "sessions": [
                reg(1),
                reg(2, is_cancelled=True),
                reg(3, date_end="2030-01-01T00:00:00+00:00"),
                reg(4, date_end=None),
                {"session_key": 5},
            ]
        }
    )
    sessoes = listar_sessoes(cliente, [2024], agora=AGORA)
    assert [s.session_key for s in sessoes] == [1]


def test_listar_sessoes_resposta_vazia() -> None:
    assert listar_sessoes(ClienteFake({}), [2024], agora=AGORA) == []


def test_converter_sessao_campo_faltando() -> None:
    with pytest.raises(ValueError):
        converter_sessao({"session_key": 1})


def test_buscar_voltas_rejeita_registro_invalido() -> None:
    cliente = ClienteFake(
        {
            "laps": [
                {"driver_number": 1, "lap_number": 2, "lap_duration": 90.1},
                {"lap_number": 3},
            ]
        }
    )
    voltas = buscar_voltas(cliente, 1)
    assert len(voltas) == 1
    assert voltas[0].duracao == 90.1
    assert cliente.chamadas[0][2] is True


def test_buscar_pilotos_com_campos_opcionais_ausentes() -> None:
    cliente = ClienteFake(
        {"drivers": [{"driver_number": 1, "full_name": "Max"}, {"x": 1}]}
    )
    pilotos = buscar_pilotos(cliente, 1)
    assert pilotos[1].nome == "Max"
    assert pilotos[1].sigla == "1"
    assert len(pilotos) == 1


def test_carregar_sessoes_reporta_progresso() -> None:
    cliente = ClienteFake(
        {
            "laps": [{"driver_number": 1, "lap_number": 1, "lap_duration": 90.0}],
            "drivers": [{"driver_number": 1, "full_name": "Max"}],
        }
    )
    sessoes = [Sessao(k, 7, "Monza", "Italy", 2024, "Race") for k in (1, 2)]
    progresso: list[tuple[int, int]] = []
    voltas, pilotos = carregar_sessoes(
        cliente, sessoes, lambda i, t: progresso.append((i, t))
    )
    assert len(voltas) == 2
    assert (2, 1) in pilotos
    assert progresso == [(1, 2), (2, 2)]
