"""Tipos de dados do domínio (imutáveis)."""

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class Sessao:
    session_key: int
    circuit_key: int
    circuito: str
    pais: str
    ano: int
    tipo: str
    data_fim: datetime | None = None


@dataclass(frozen=True)
class Piloto:
    numero: int
    nome: str
    sigla: str
    equipe: str
    cor_equipe: str | None = None


@dataclass(frozen=True)
class Volta:
    session_key: int
    numero_piloto: int
    numero_volta: int
    duracao: float | None
    saida_dos_boxes: bool
    velocidade_final: float | None = None


@dataclass(frozen=True)
class VoltaRapida:
    posicao: int
    tempo: float
    volta: Volta
    sessao: Sessao
    piloto: Piloto
