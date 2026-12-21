"""Regressão CLS (AUD-04, 21/12/2026): CLS local 0,457/0,174/0 porque o
skeleton de boot ocupava célula do grid das colunas. Correção: skeleton
fora do fluxo (fixed) e fila vazia pré-renderizada no HTML."""

from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent


def test_cls_skeleton_fora_do_fluxo():
    css = (RAIZ / "docs/styles.css").read_text(encoding="utf-8")
    assert ".estado-carregando{position:fixed" in css
    assert "scrollbar-gutter:stable" in css


def test_cls_fila_vazia_pre_renderizada():
    html = (RAIZ / "docs/index.html").read_text(encoding="utf-8")
    assert "Nenhum e-mail triado ainda" in html.split('id="fila"', 1)[1][:300]
