"""Leitura de e-mails colados/exportados — tudo local, sem rede.

Formatos aceitos:
- JSON: lista de objetos {remetente|from, assunto|subject, corpo|body, data, anexos}
- Texto com blocos separados por uma linha ``---``, cada bloco com
  cabeçalhos ``De:``/``From:``, ``Assunto:``/``Subject:``, ``Data:``/``Date:``
  e ``Anexos:`` opcionais, seguidos do corpo.
- Um único e-mail em formato .eml (cabeçalhos RFC 5322 + corpo), lido com
  o parser da biblioteca padrão. Anexos nunca são executados nem abertos;
  só o nome é registrado para a triagem de segurança.
"""

from __future__ import annotations

import json
from email import policy
from email.parser import Parser

from .modelos import Email
from .validacao import MAX_EMAILS, EntradaInvalida, limpar_campo, validar_texto

_CABECALHOS = {
    "de": "remetente",
    "from": "remetente",
    "remetente": "remetente",
    "assunto": "assunto",
    "subject": "assunto",
    "data": "data",
    "date": "data",
    "anexos": "anexos",
    "attachments": "anexos",
}


def _email(remetente: str, assunto: str, corpo: str, data: str = "", anexos=()) -> Email:
    return Email(
        remetente=limpar_campo(remetente) or "(remetente não informado)",
        assunto=limpar_campo(assunto) or "(sem assunto)",
        corpo=validar_texto(corpo or "", rotulo="corpo do e-mail"),
        data=limpar_campo(data, 80),
        anexos=tuple(limpar_campo(a, 160) for a in anexos if str(a).strip())[:20],
    )


def _de_json(texto: str) -> list[Email]:
    try:
        dados = json.loads(texto)
    except json.JSONDecodeError as exc:
        raise EntradaInvalida(f"JSON inválido: {exc.msg}.") from exc
    if isinstance(dados, dict):
        dados = dados.get("emails", [dados])
    if not isinstance(dados, list) or not dados:
        raise EntradaInvalida("JSON: esperado uma lista de e-mails não vazia.")
    if len(dados) > MAX_EMAILS:
        raise EntradaInvalida(f"Limite de {MAX_EMAILS} e-mails por triagem.")
    emails = []
    for item in dados:
        if not isinstance(item, dict):
            raise EntradaInvalida("JSON: cada e-mail deve ser um objeto.")
        anexos = item.get("anexos") or item.get("attachments") or []
        if isinstance(anexos, str):
            anexos = [a.strip() for a in anexos.split(",")]
        if not isinstance(anexos, list) or not all(
            isinstance(a, str) for a in anexos
        ):
            raise EntradaInvalida(
                "JSON: 'anexos' deve ser texto ou lista de textos."
            )
        for campo in ("remetente", "from", "assunto", "subject", "corpo", "body", "data", "date"):
            valor = item.get(campo)
            if valor is not None and not isinstance(valor, str):
                raise EntradaInvalida(f"JSON: campo '{campo}' deve ser texto.")
        emails.append(
            _email(
                item.get("remetente") or item.get("from") or "",
                item.get("assunto") or item.get("subject") or "",
                item.get("corpo") or item.get("body") or "",
                item.get("data") or item.get("date") or "",
                anexos,
            )
        )
    return emails


def _de_bloco(bloco: str) -> Email:
    campos: dict[str, str] = {}
    corpo_linhas: list[str] = []
    lendo_cabecalho = True
    for linha in bloco.splitlines():
        if lendo_cabecalho and ":" in linha:
            chave, _, valor = linha.partition(":")
            destino = _CABECALHOS.get(chave.strip().lower())
            if destino and destino not in campos:
                campos[destino] = valor.strip()
                continue
        if linha.strip() == "" and lendo_cabecalho and campos:
            lendo_cabecalho = False
            continue
        lendo_cabecalho = False
        corpo_linhas.append(linha)
    anexos = [a.strip() for a in campos.get("anexos", "").split(",") if a.strip()]
    return _email(
        campos.get("remetente", ""),
        campos.get("assunto", ""),
        "\n".join(corpo_linhas).strip(),
        campos.get("data", ""),
        anexos,
    )


def _de_eml(texto: str) -> list[Email]:
    mensagem = Parser(policy=policy.default).parsestr(texto)
    corpo = ""
    anexos: list[str] = []
    if mensagem.is_multipart():
        for parte in mensagem.walk():
            nome = parte.get_filename()
            if nome:
                anexos.append(nome)
            elif parte.get_content_type() == "text/plain" and not corpo:
                corpo = parte.get_content()
    else:
        corpo = mensagem.get_content() if mensagem.get_content_type() == "text/plain" else ""
    return [
        _email(
            str(mensagem.get("From", "")),
            str(mensagem.get("Subject", "")),
            corpo,
            str(mensagem.get("Date", "")),
            anexos,
        )
    ]


def ler_emails(texto: str) -> list[Email]:
    """Lê 1..500 e-mails do texto colado/exportado. Nunca acessa a rede."""
    texto = validar_texto(texto, rotulo="caixa de entrada")
    if not texto:
        raise EntradaInvalida("Nenhum e-mail encontrado: a entrada está vazia.")
    if texto.lstrip()[:1] in "[{":
        return _de_json(texto)
    primeira = texto.splitlines()[0].lower()
    if primeira.startswith(("from:", "subject:", "mime-version:", "return-path:")):
        return _de_eml(texto)
    blocos = [b.strip() for b in texto.split("\n---") if b.strip()]
    blocos = [b[3:].strip() if b.startswith("---") else b for b in blocos]
    if len(blocos) > MAX_EMAILS:
        raise EntradaInvalida(f"Limite de {MAX_EMAILS} e-mails por triagem.")
    return [_de_bloco(b) for b in blocos if b]
