import json
from pathlib import Path

import pytest

from inbox_zero.avaliacao import avaliar
from inbox_zero.cli import main
from inbox_zero.parsing import ler_emails
from inbox_zero.render import para_html, para_json, para_markdown
from inbox_zero.triagem import triar_caixa
from inbox_zero.validacao import EntradaInvalida

RAIZ = Path(__file__).resolve().parents[1]


def test_ler_blocos_texto():
    emails = ler_emails(
        "De: Maria <m@x.example>\nAssunto: Orçamento\n\nQuanto custa?\n"
        "---\nDe: João <j@x.example>\nAssunto: Boleto\nAnexos: nota.pdf, recibo.pdf\n\nSegue."
    )
    assert len(emails) == 2
    assert emails[0].remetente.startswith("Maria")
    assert emails[1].anexos == ("nota.pdf", "recibo.pdf")


def test_ler_json():
    emails = ler_emails(
        json.dumps([{"from": "a@b.example", "subject": "Oi", "body": "Quanto custa?"}])
    )
    assert emails[0].assunto == "Oi"


def test_ler_eml():
    eml = (
        "From: Maria <maria@x.example>\nSubject: Orcamento\n"
        "MIME-Version: 1.0\nContent-Type: text/plain; charset=utf-8\n\nQuanto custa?\n"
    )
    emails = ler_emails(eml)
    assert emails[0].assunto == "Orcamento"
    assert "Quanto custa" in emails[0].corpo


def test_entrada_vazia_e_binaria_recusadas():
    with pytest.raises(EntradaInvalida):
        ler_emails("   ")
    with pytest.raises(EntradaInvalida):
        ler_emails("texto\x00binario")


def test_json_invalido():
    with pytest.raises(EntradaInvalida):
        ler_emails("[{quebrado")


def test_limite_caracteres():
    with pytest.raises(EntradaInvalida):
        ler_emails("a" * 200_001)


def test_exemplo_do_repo_tria_oito():
    texto = (RAIZ / "examples" / "caixa-exemplo.txt").read_text(encoding="utf-8")
    triagens = triar_caixa(ler_emails(texto))
    assert len(triagens) == 8
    categorias = {t.categoria for t in triagens}
    assert {"orcamento_vendas", "suspeito", "newsletter_marketing", "financeiro"} <= categorias


def test_conjunto_dourado():
    acertos, total, falhas = avaliar()
    assert falhas == []
    assert acertos == total == 10


def _triagens_xss():
    return triar_caixa(
        ler_emails(
            "De: <script>alert(1)</script>\nAssunto: <img src=x onerror=alert(1)> | tabela\n\n"
            "Quanto custa o orçamento? | tabela | `codigo`"
        )
    )


def test_html_escapa_payload():
    html = para_html(_triagens_xss())
    assert "<script>alert(1)</script>" not in html
    assert "&lt;script&gt;" in html
    assert "onerror=alert(1)>" not in html.replace("&gt;", "")
    assert "default-src 'none'" in html


def test_markdown_neutraliza_tabela():
    md = para_markdown(_triagens_xss())
    assert "\\|" in md
    assert "não aprovado" in md


def test_json_estruturado_sem_aprovacao():
    dados = json.loads(para_json(_triagens_xss()))
    assert dados["resumo"]["total"] == 1
    assert dados["emails"][0]["rascunho"]["aprovado"] is False


def test_cli_triar_avaliar_prompt(tmp_path, capsys):
    arquivo = tmp_path / "caixa.txt"
    arquivo.write_text(
        "De: Maria <m@x.example>\nAssunto: Orçamento urgente\n\nQuanto custa até amanhã?",
        encoding="utf-8",
    )
    assert main(["triar", str(arquivo)]) == 0
    assert "Inbox Zero" in capsys.readouterr().out
    assert main(["avaliar"]) == 0
    assert "10/10" in capsys.readouterr().out
    assert main(["prompt-ollama", str(arquivo)]) == 0
    assert "EMAIL-DADO-" in capsys.readouterr().out


def test_cli_sem_subcomando_de_envio():
    with pytest.raises(SystemExit):
        main(["enviar", "x.txt"])


def test_cli_erro_entrada(tmp_path):
    arquivo = tmp_path / "vazio.txt"
    arquivo.write_text("", encoding="utf-8")
    assert main(["triar", str(arquivo)]) == 2

# Regressão auditoria quíntupla 15/12/2026 (A9/A10)
import pytest as _pytest

from inbox_zero.cli import _ler_entrada
from inbox_zero.parsing import ler_emails as _ler
from inbox_zero.validacao import MAX_CARACTERES, MAX_EMAILS, EntradaInvalida


def test_anexos_nao_lista_recusa_sem_traceback():
    with _pytest.raises(EntradaInvalida):
        _ler('[{"remetente": "a@b.c", "assunto": "x", "corpo": "y", "anexos": 123}]')


def test_campo_nao_texto_recusa_sem_traceback():
    with _pytest.raises(EntradaInvalida):
        _ler('[{"remetente": 42, "assunto": "x", "corpo": "y"}]')


def test_json_acima_do_limite_recusa_sem_truncar():
    caixa = "[" + ",".join(
        '{"remetente": "a@b.c", "assunto": "x", "corpo": "y"}'
        for _ in range(MAX_EMAILS + 1)
    ) + "]"
    with _pytest.raises(EntradaInvalida):
        _ler(caixa)


def test_ler_entrada_recusa_acima_do_teto(tmp_path):
    grande = tmp_path / "grande.txt"
    grande.write_text("x" * (MAX_CARACTERES + 1), encoding="utf-8")
    with _pytest.raises(EntradaInvalida):
        _ler_entrada(str(grande))
