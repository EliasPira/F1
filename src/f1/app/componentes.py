"""Componentes visuais do dashboard."""

import pandas as pd
import plotly.express as px
import streamlit as st
from plotly.graph_objects import Figure

from f1.modelos.tipos import VoltaRapida
from f1.transformacao.ranking import formatar_tempo


def para_dataframe(ranking: list[VoltaRapida]) -> pd.DataFrame:
    return pd.DataFrame(
        {
            "Pos": r.posicao,
            "Tempo": formatar_tempo(r.tempo),
            "Segundos": r.tempo,
            "Piloto": r.piloto.nome,
            "Sigla": r.piloto.sigla,
            "Equipe": r.piloto.equipe,
            "Ano": r.sessao.ano,
            "Circuito": r.sessao.circuito,
            "Volta": r.volta.numero_volta,
            "Speed trap (km/h)": r.volta.velocidade_final,
        }
        for r in ranking
    )


def tabela(df: pd.DataFrame) -> None:
    st.dataframe(
        df.drop(columns=["Segundos"]),
        hide_index=True,
        width="stretch",
    )


def grafico_barras(df: pd.DataFrame) -> Figure:
    df = df.assign(Rotulo=df["Sigla"] + " Â· " + df["Ano"].astype(str))
    minimo = df["Segundos"].min()
    figura = px.bar(
        df,
        x="Segundos",
        y="Rotulo",
        orientation="h",
        text="Tempo",
        hover_data={"Piloto": True, "Equipe": True, "Segundos": False},
        color_discrete_sequence=["#2a78d6"],
    )
    figura.update_yaxes(autorange="reversed", title=None)
    figura.update_xaxes(
        title="Tempo de volta (s)", range=[minimo - 1.5, df["Segundos"].max() + 0.3]
    )
    figura.update_layout(margin={"l": 0, "r": 0, "t": 10, "b": 0}, showlegend=False)
    return figura


def metricas(df: pd.DataFrame, total_sessoes: int) -> None:
    melhor = df.iloc[0]
    col1, col2, col3 = st.columns(3)
    col1.metric("Melhor volta", melhor["Tempo"])
    col2.metric("Piloto", melhor["Piloto"])
    col3.metric("SessÃµes analisadas", total_sessoes)
