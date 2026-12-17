"""Estados da UI (A95) — guarda; exercício real no qa-visual (CI)."""

import json
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent


def test_carregando_skeleton_removido():
    html = (RAIZ / "docs/index.html").read_text(encoding="utf-8")
    app = (RAIZ / "docs/app.js").read_text(encoding="utf-8")
    assert 'data-estado="carregando"' in html
    assert "carregando" in app


def test_vazio_fila_sem_triagem():
    qa = json.loads((RAIZ / "scripts/qa-visual.json").read_text(encoding="utf-8"))
    assert "Nenhum e-mail triado" in qa["estados"]["vazio"]["esperarTexto"]


def test_erro_caixa_vazia_com_recuperacao():
    app = (RAIZ / "docs/app.js").read_text(encoding="utf-8")
    assert 'nota.dataset.estado = "erro"' in app
