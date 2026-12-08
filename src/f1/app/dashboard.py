"""Entrada do dashboard Streamlit: apenas UI e orquestraÃ§Ã£o."""

import logging

import pandas as pd
import streamlit as st

from f1.app import componentes
from f1.config.configuracao import Configuracao
from f1.infra.cache_disco import CacheDisco
from f1.infra.cliente_openf1 import ClienteOpenF1, ErroApiOpenF1
from f1.ingestao.sessoes import listar_sessoes
from f1.ingestao.voltas import carregar_sessoes
from f1.modelos.tipos import Sessao
from f1.transformacao.ranking import formatar_tempo, top_n_por_circuito

logging.basicConfig(level=logging.INFO)

TIPOS_SESSAO = [
    "Race",
    "Qualifying",
    "Sprint",
    "Practice 1",
    "Practice 2",
    "Practice 3",
]


@st.cache_resource
def criar_cliente() -> ClienteOpenF1:
    config = Configuracao.do_ambiente()
    return ClienteOpenF1(config, cache=CacheDisco(config.diretorio_cache))


@st.cache_data(show_spinner="Listando sessÃµes...", ttl=3600)
def sessoes_disponiveis(anos: tuple[int, ...], tipo: str) -> list[Sessao]:
    return listar_sessoes(criar_cliente(), list(anos), tipo)


def calcular_ranking(sessoes: list[Sessao], n: int):
    """Carrega voltas das sessÃµes (com barra de progresso) e monta o ranking."""
    barra = st.progress(0.0, text="Carregando voltas...")
    voltas, pilotos = carregar_sessoes(
        criar_cliente(),
        sessoes,
        ao_progredir=lambda i, total: barra.progress(
            i / total, text=f"Carregando sessÃµes {i}/{total}"
        ),
    )
    barra.empty()
    return top_n_por_circuito(voltas, {s.session_key: s for s in sessoes}, pilotos, n)


def visao_geral(sessoes: list[Sessao], n: int) -> None:
    ranking = calcular_ranking(sessoes, n)
    linhas = []
    for lista in ranking.values():
        melhor = lista[0]
        linhas.append(
            {
                "Circuito": melhor.sessao.circuito,
                "PaÃ­s": melhor.sessao.pais,
                "Melhor volta": formatar_tempo(melhor.tempo),
                "Piloto": melhor.piloto.nome,
                "Ano": melhor.sessao.ano,
            }
        )
    if not linhas:
        st.warning("Nenhuma volta vÃ¡lida encontrada.")
        return
    df = pd.DataFrame(linhas).sort_values("Circuito")
    st.subheader("Melhor volta de cada circuito")
    st.dataframe(df, hide_index=True, width="stretch")
    st.download_button("Baixar CSV", df.to_csv(index=False), "visao_geral.csv")


def detalhe_circuito(sessoes: list[Sessao], n: int) -> None:
    ranking = calcular_ranking(sessoes, n)
    lista = next(iter(ranking.values()), [])
    if not lista:
        st.warning("Nenhuma volta vÃ¡lida encontrada para este circuito.")
        return
    primeira = sessoes[0]
    st.header(f"{primeira.circuito} â€” {primeira.pais}")
    df = componentes.para_dataframe(lista)
    componentes.metricas(df, len(sessoes))
    componentes.tabela(df)
    st.plotly_chart(componentes.grafico_barras(df), width="stretch")
    csv = df.drop(columns=["Segundos"]).to_csv(index=False)
    st.download_button("Baixar CSV", csv, f"top_{n}_{primeira.circuito}.csv")


def main() -> None:
    st.set_page_config(page_title="F1 â€” voltas mais rÃ¡pidas", layout="wide")
    st.title("Voltas mais rÃ¡pidas por circuito")
    config = Configuracao.do_ambiente()
    todos_anos = list(range(config.ano_inicial, config.ano_atual + 1))

    with st.sidebar:
        anos = st.multiselect("Temporadas", todos_anos, default=todos_anos)
        tipo = st.selectbox("Tipo de sessÃ£o", TIPOS_SESSAO)
        n = st.slider("Top N", 3, 10, 5)

    if not anos:
        st.info("Selecione ao menos uma temporada.")
        return
    try:
        sessoes = sessoes_disponiveis(tuple(sorted(anos)), tipo)
        circuitos = sorted({s.circuito for s in sessoes})
        if not circuitos:
            st.warning("Nenhuma sessÃ£o encontrada para os filtros.")
            return
        with st.sidebar:
            escolha = st.selectbox("Circuito", ["Todos", *circuitos])
        if escolha == "Todos":
            visao_geral(sessoes, 1)
        else:
            detalhe_circuito([s for s in sessoes if s.circuito == escolha], n)
    except ErroApiOpenF1 as erro:
        st.error(f"NÃ£o foi possÃ­vel consultar a API OpenF1: {erro}")


main()
