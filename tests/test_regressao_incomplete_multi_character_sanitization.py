"""Regressão do alerta CodeQL js/incomplete-multi-character-sanitization (#20).

Remover trechos entre < e > de uma vez pode remontar um <script a
partir de pedaços (ex.: "<<scr<script>ipt>"), porque a remoção junta
o que sobrou dos dois lados. O nome de exibição do remetente corta no
primeiro < e remove qualquer < ou > restante, caractere a caractere.
Vale para o demo (docs/app.js) e para o espelho em Python.
"""

import pathlib

from inbox_zero.rascunho import _nome_remetente

RAIZ = pathlib.Path(__file__).resolve().parent.parent


def test_incomplete_multi_character_sanitization_demo_sem_replace_de_trecho():
    codigo = (RAIZ / "docs" / "app.js").read_text(encoding="utf-8")
    assert "replace(/<[^>]*>/g" not in codigo
    assert 'split("<")[0]' in codigo


def test_incomplete_multi_character_sanitization_nome_nao_remonta_script():
    for remetente in [
        "<<scr<script>ipt>alert(1)",
        "<script>alert(1)</script> Maria <m@exemplo.com>",
        "Maria <m@exemplo.com>",
    ]:
        nome = _nome_remetente(remetente)
        assert "<" not in nome and ">" not in nome
        assert "script" not in nome.lower()
    assert _nome_remetente("Maria Silva <m@exemplo.com>") == "Maria"
