"""Prova de zero rede (núcleo + demo), console silencioso e fuzz."""

import random
import re
import string
from pathlib import Path

from inbox_zero.modelos import Email
from inbox_zero.parsing import ler_emails
from inbox_zero.rascunho import gerar_rascunho
from inbox_zero.render import para_html, para_json, para_markdown
from inbox_zero.triagem import triar_caixa, triar_email
from inbox_zero.validacao import EntradaInvalida

RAIZ = Path(__file__).resolve().parents[1]


def test_nucleo_sem_import_de_rede():
    proibido = re.compile(
        r"^\s*(import|from)\s+(socket|urllib|http\.client|requests|httpx|aiohttp|smtplib|imaplib|poplib)\b",
        re.MULTILINE,
    )
    for arquivo in (RAIZ / "src").rglob("*.py"):
        assert not proibido.search(arquivo.read_text(encoding="utf-8")), arquivo


def test_nucleo_sem_capacidade_de_envio():
    fonte = "\n".join(p.read_text(encoding="utf-8") for p in (RAIZ / "src").rglob("*.py")).lower()
    for termo in ("smtplib", "sendmail", "send_message", "imaplib"):
        assert termo not in fonte


def test_demo_sem_api_de_rede_e_csp_fechada():
    app = (RAIZ / "docs" / "app.js").read_text(encoding="utf-8")
    assert not re.search(r"\b(fetch|XMLHttpRequest|WebSocket|EventSource|sendBeacon)\b", app)
    assert "innerHTML" not in app
    indice = (RAIZ / "docs" / "index.html").read_text(encoding="utf-8")
    assert "connect-src 'none'" in indice
    assert "frame-ancestors" not in indice
    assert not re.search(r"<script(?![^>]*src=)", indice)


def test_demo_console_silencioso():
    for nome in ("app.js", "frame-buster.js"):
        fonte = (RAIZ / "docs" / nome).read_text(encoding="utf-8")
        assert not re.search(r"console\.(log|warn|error|info|debug)", fonte), nome


def test_ollama_exemplo_so_local():
    fonte = (RAIZ / "examples" / "ollama_local_exemplo.py").read_text(encoding="utf-8")
    assert "_HOSTS_LOCAIS" in fonte
    assert "127.0.0.1" in fonte


def test_fuzz_triagem_nunca_quebra():
    rng = random.Random(20261214)
    alfabeto = string.printable + "áéíóúçãõ€<script>|`"
    for _ in range(500):
        texto = "".join(rng.choice(alfabeto) for _ in range(rng.randint(0, 600)))
        t = triar_email(Email(remetente=texto[:50], assunto=texto[:80], corpo=texto))
        assert 0 <= t.pontuacao <= 100
        gerar_rascunho(t)  # nunca levanta


def test_fuzz_parsing_e_render():
    rng = random.Random(42)
    for _ in range(200):
        texto = "".join(rng.choice(string.printable) for _ in range(rng.randint(1, 800)))
        try:
            triagens = triar_caixa(ler_emails(texto))
        except EntradaInvalida:
            continue
        para_markdown(triagens)
        para_json(triagens)
        html = para_html(triagens)
        assert "<script>alert" not in html
