import pytest
import requests

from f1.config.configuracao import Configuracao
from f1.infra.cache_disco import CacheDisco
from f1.infra.cliente_openf1 import ClienteOpenF1, ErroApiOpenF1


class RespostaFake:
    def __init__(self, status: int, corpo=None) -> None:
        self.status_code = status
        self.ok = status < 400
        self._corpo = corpo if corpo is not None else []

    def json(self):
        return self._corpo


class HttpFake:
    def __init__(self, respostas: list) -> None:
        self.respostas = list(respostas)
        self.chamadas = 0

    def get(self, url, params, timeout):
        self.chamadas += 1
        r = self.respostas.pop(0)
        if isinstance(r, Exception):
            raise r
        return r


def cliente(http, cache=None, tentativas=3) -> ClienteOpenF1:
    config = Configuracao(tentativas=tentativas)
    return ClienteOpenF1(config, http, cache, dormir=lambda _: None)


def test_get_repete_em_429_e_sucede() -> None:
    http = HttpFake([RespostaFake(429), RespostaFake(200, [{"a": 1}])])
    assert cliente(http).get("laps", {}) == [{"a": 1}]
    assert http.chamadas == 2


def test_get_falha_apos_esgotar_tentativas() -> None:
    http = HttpFake([RespostaFake(503)] * 3)
    with pytest.raises(ErroApiOpenF1, match="3 tentativas"):
        cliente(http).get("laps", {})


def test_get_repete_em_timeout() -> None:
    http = HttpFake([requests.Timeout("lento"), RespostaFake(200, [])])
    assert cliente(http).get("laps", {}) == []


def test_get_404_significa_vazio() -> None:
    assert cliente(HttpFake([RespostaFake(404)])).get("laps", {}) == []


def test_get_erro_cliente_nao_repete() -> None:
    http = HttpFake([RespostaFake(400)])
    with pytest.raises(ErroApiOpenF1):
        cliente(http).get("laps", {})
    assert http.chamadas == 1


def test_get_resposta_inesperada() -> None:
    with pytest.raises(ErroApiOpenF1):
        cliente(HttpFake([RespostaFake(200, {"detail": "x"})])).get("laps", {})


def test_get_usa_cache_na_segunda_chamada(tmp_path) -> None:
    http = HttpFake([RespostaFake(200, [{"a": 1}])])
    c = cliente(http, CacheDisco(tmp_path))
    assert c.get("laps", {"session_key": 1}, usar_cache=True) == [{"a": 1}]
    assert c.get("laps", {"session_key": 1}, usar_cache=True) == [{"a": 1}]
    assert http.chamadas == 1


def test_cache_ausente_e_corrompido(tmp_path) -> None:
    cache = CacheDisco(tmp_path)
    assert cache.ler("x") is None
    cache.gravar("x", [1])
    arquivo = next(tmp_path.glob("*.json"))
    arquivo.write_text("{ruim", encoding="utf-8")
    assert cache.ler("x") is None


def test_configuracao_do_ambiente(monkeypatch) -> None:
    monkeypatch.setenv("F1_TENTATIVAS", "9")
    monkeypatch.setenv("F1_ANO_INICIAL", "2024")
    config = Configuracao.do_ambiente()
    assert config.tentativas == 9
    assert config.ano_inicial == 2024
    assert config.ano_atual >= 2024
