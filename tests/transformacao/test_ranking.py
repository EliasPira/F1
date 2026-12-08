import pytest

from f1.modelos.tipos import Piloto, Sessao, Volta
from f1.transformacao.ranking import (
    filtrar_voltas_validas,
    formatar_tempo,
    top_n_por_circuito,
)


def volta(sk=1, piloto=1, numero=1, duracao=90.0, pit=False) -> Volta:
    return Volta(sk, piloto, numero, duracao, pit, 300.0)


def sessao(sk=1, circuito=10, ano=2024) -> Sessao:
    return Sessao(sk, circuito, f"C{circuito}", "País", ano, "Race")


PILOTOS = {(1, 1): Piloto(1, "Max", "VER", "Red Bull")}


@pytest.mark.parametrize(
    "v", [volta(duracao=None), volta(pit=True), volta(duracao=0.0)]
)
def test_filtrar_voltas_validas_descarta_invalidas(v: Volta) -> None:
    assert filtrar_voltas_validas([v]) == []


def test_filtrar_voltas_validas_mantem_valida() -> None:
    v = volta()
    assert filtrar_voltas_validas([v]) == [v]


def test_top_n_ordena_e_limita() -> None:
    voltas = [volta(numero=i, duracao=100 - i) for i in range(1, 9)]
    r = top_n_por_circuito(voltas, {1: sessao()}, PILOTOS, n=5)[10]
    assert [x.tempo for x in r] == [92, 93, 94, 95, 96]
    assert [x.posicao for x in r] == [1, 2, 3, 4, 5]
    assert r[0].piloto.sigla == "VER"


def test_top_n_circuito_com_poucas_voltas() -> None:
    r = top_n_por_circuito([volta()], {1: sessao()}, PILOTOS, n=5)[10]
    assert len(r) == 1


def test_top_n_lista_vazia() -> None:
    assert top_n_por_circuito([], {1: sessao()}, PILOTOS) == {}


def test_top_n_empate_desempata_por_ano() -> None:
    sessoes = {1: sessao(1, ano=2024), 2: sessao(2, ano=2023)}
    voltas = [volta(sk=1, duracao=90.0), volta(sk=2, duracao=90.0)]
    r = top_n_por_circuito(voltas, sessoes, {}, n=2)[10]
    assert [x.sessao.ano for x in r] == [2023, 2024]


def test_top_n_separa_circuitos_e_piloto_desconhecido() -> None:
    sessoes = {1: sessao(1, circuito=10), 2: sessao(2, circuito=20)}
    r = top_n_por_circuito([volta(sk=1), volta(sk=2)], sessoes, {}, n=1)
    assert set(r) == {10, 20}
    assert r[20][0].piloto.nome == "Piloto #1"


def test_top_n_ignora_sessao_desconhecida() -> None:
    assert top_n_por_circuito([volta(sk=99)], {1: sessao()}, {}) == {}


def test_top_n_invalido() -> None:
    with pytest.raises(ValueError):
        top_n_por_circuito([], {}, {}, n=0)


@pytest.mark.parametrize(
    ("entrada", "esperado"),
    [(59.0, "0:59.000"), (93.456, "1:33.456"), (60.0, "1:00.000")],
)
def test_formatar_tempo_sucesso(entrada: float, esperado: str) -> None:
    assert formatar_tempo(entrada) == esperado


@pytest.mark.parametrize("entrada", [-1.0, float("nan"), float("inf")])
def test_formatar_tempo_invalido(entrada: float) -> None:
    with pytest.raises(ValueError):
        formatar_tempo(entrada)
