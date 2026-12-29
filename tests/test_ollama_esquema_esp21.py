"""ESP-21: esquema da resposta do modelo local do exemplo Ollama."""

from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

_CAMINHO = Path(__file__).resolve().parents[1] / "examples" / "ollama_local_exemplo.py"
_SPEC = importlib.util.spec_from_file_location("ollama_local_exemplo", _CAMINHO)
assert _SPEC is not None and _SPEC.loader is not None
_MODULO = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(_MODULO)
validar = _MODULO.validar_resposta_modelo


def test_resposta_no_esquema_passa() -> None:
    assert validar({"response": "Rascunho educado.", "done": True}) == "Rascunho educado."


@pytest.mark.parametrize(
    "carga",
    [
        "texto solto",
        {},
        {"response": 42},
        {"response": "   "},
        {"response": "ok", "done": False},
        {"response": "ok", "done": "sim"},
    ],
)
def test_resposta_fora_do_esquema_e_recusada(carga: object) -> None:
    with pytest.raises(ValueError, match="esquema|incompleta"):
        validar(carga)
