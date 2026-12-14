"""Validação e normalização de entrada não confiável."""

from __future__ import annotations

import re
import unicodedata

MAX_CARACTERES = 200_000
MAX_EMAILS = 500
MAX_LINHAS = 20_000

_CONTROLES = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")


class EntradaInvalida(ValueError):
    """Entrada recusada com motivo claro para a pessoa."""


def validar_texto(texto: str, *, rotulo: str = "entrada") -> str:
    if not isinstance(texto, str):
        raise EntradaInvalida(f"{rotulo}: esperado texto.")
    if "\x00" in texto:
        raise EntradaInvalida(f"{rotulo}: conteúdo binário recusado.")
    if len(texto) > MAX_CARACTERES:
        raise EntradaInvalida(
            f"{rotulo}: {len(texto)} caracteres excede o limite de {MAX_CARACTERES}."
        )
    if texto.count("\n") > MAX_LINHAS:
        raise EntradaInvalida(f"{rotulo}: excede o limite de {MAX_LINHAS} linhas.")
    return _CONTROLES.sub("", texto).strip()


def normalizar(texto: str) -> str:
    """Minúsculas sem acento — base das regras pt-BR (determinístico)."""
    decomposto = unicodedata.normalize("NFKD", texto.lower())
    return "".join(c for c in decomposto if not unicodedata.combining(c))


def limpar_campo(texto: str, limite: int = 300) -> str:
    """Campo curto de cabeçalho: uma linha, sem controles, truncado."""
    limpo = _CONTROLES.sub("", str(texto or "")).replace("\r", " ").replace("\n", " ")
    limpo = re.sub(r"\s+", " ", limpo).strip()
    return limpo[:limite]
