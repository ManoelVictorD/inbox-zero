"""Relatório da triagem em Markdown, JSON e HTML autossuficiente.

Todo texto vindo do e-mail é escapado no HTML e neutralizado no
Markdown: e-mail com payload não vira código em lugar nenhum.
"""

from __future__ import annotations

import html
import json

from .modelos import Triagem
from .rascunho import gerar_rascunho, motivo_sem_rascunho
from .triagem import resumo

_ROTULO_PRIORIDADE = {
    "urgente": "🔴 Urgente",
    "alta": "🟠 Alta",
    "normal": "🟡 Normal",
    "baixa": "⚪ Baixa",
}
_ROTULO_ACAO = {
    "responder_agora": "Responder agora",
    "responder_hoje": "Responder hoje",
    "responder_semana": "Responder nesta semana",
    "encaminhar_financeiro": "Encaminhar ao financeiro",
    "arquivar": "Arquivar",
    "ler_e_arquivar": "Ler e arquivar",
    "revisar_seguranca": "Revisar segurança — não responder",
    "revisar": "Revisar",
}


def _md(texto: str) -> str:
    return (
        texto.replace("\\", "\\\\")
        .replace("|", "\\|")
        .replace("`", "\\`")
        .replace("\n", " ")
        .strip()
    )


def para_markdown(triagens: list[Triagem], *, com_rascunhos: bool = True) -> str:
    r = resumo(triagens)
    linhas = [
        "# Inbox Zero — triagem da caixa de entrada",
        "",
        f"**{r['total']} e-mails** · {r['urgentes']} urgentes · "
        f"{r['precisam_resposta']} precisam de resposta · "
        f"{r['arquivaveis']} arquiváveis · {r['suspeitos']} suspeitos",
        "",
        "| Prioridade | Pontos | Categoria | De | Assunto | Ação |",
        "| --- | ---: | --- | --- | --- | --- |",
    ]
    for t in triagens:
        linhas.append(
            f"| {_ROTULO_PRIORIDADE[t.prioridade]} | {t.pontuacao} | {t.categoria} "
            f"| {_md(t.email.remetente)} | {_md(t.email.assunto)} "
            f"| {_ROTULO_ACAO.get(t.acao_sugerida, t.acao_sugerida)} |"
        )
    for t in triagens:
        linhas += [
            "",
            f"## {_ROTULO_PRIORIDADE[t.prioridade]} — {_md(t.email.assunto)}",
            "",
            f"- De: {_md(t.email.remetente)} · Categoria: {t.categoria} · "
            f"Pontos: {t.pontuacao} · Tom: {t.tom}",
            f"- Ação sugerida: **{_ROTULO_ACAO.get(t.acao_sugerida, t.acao_sugerida)}**",
        ]
        if t.sinais:
            linhas.append("- Por quê: " + "; ".join(_md(s.descricao) for s in t.sinais))
        for alerta in t.alertas_seguranca:
            linhas.append(f"- ⚠️ {_md(alerta)}")
        if com_rascunhos:
            rascunho = gerar_rascunho(t)
            if rascunho:
                linhas += [
                    "",
                    "### Rascunho (não aprovado — revise antes de usar)",
                    "",
                    "```text",
                    rascunho.corpo.replace("```", "` ` `"),
                    "```",
                ]
            else:
                linhas += ["", f"Sem rascunho: {_md(motivo_sem_rascunho(t))}"]
    linhas += [
        "",
        "---",
        "Triagem local e determinística do Inbox Zero. Nenhum e-mail foi "
        "enviado: rascunhos exigem revisão e aprovação humana.",
    ]
    return "\n".join(linhas) + "\n"


def para_json(triagens: list[Triagem], *, com_rascunhos: bool = True) -> str:
    itens = []
    for t in triagens:
        item = t.para_dict()
        if com_rascunhos:
            rascunho = gerar_rascunho(t)
            item["rascunho"] = (
                {
                    "para": rascunho.para,
                    "assunto": rascunho.assunto,
                    "corpo": rascunho.corpo,
                    "aprovado": False,
                    "avisos": rascunho.avisos,
                }
                if rascunho
                else None
            )
            item["motivo_sem_rascunho"] = motivo_sem_rascunho(t)
        itens.append(item)
    return json.dumps({"resumo": resumo(triagens), "emails": itens}, ensure_ascii=False, indent=2)


def para_html(triagens: list[Triagem], *, com_rascunhos: bool = True) -> str:
    r = resumo(triagens)
    cartoes = []
    for t in triagens:
        alertas = "".join(f"<li>⚠️ {html.escape(a)}</li>" for a in t.alertas_seguranca)
        sinais = "; ".join(html.escape(s.descricao) for s in t.sinais)
        bloco_rascunho = ""
        if com_rascunhos:
            rascunho = gerar_rascunho(t)
            if rascunho:
                bloco_rascunho = (
                    f"<h3>Rascunho (não aprovado)</h3><pre>{html.escape(rascunho.corpo)}</pre>"
                )
            else:
                bloco_rascunho = f"<p>Sem rascunho: {html.escape(motivo_sem_rascunho(t))}</p>"
        cartoes.append(
            f"<article><h2>{_ROTULO_PRIORIDADE[t.prioridade]} — "
            f"{html.escape(t.email.assunto)}</h2>"
            f"<p>De: {html.escape(t.email.remetente)} · {html.escape(t.categoria)} · "
            f"{t.pontuacao} pontos · Ação: "
            "<strong>"
            + html.escape(_ROTULO_ACAO.get(t.acao_sugerida, t.acao_sugerida))
            + "</strong></p>"
            f"<p>Por quê: {sinais}</p>"
            + (f"<ul>{alertas}</ul>" if alertas else "")
            + bloco_rascunho
            + "</article>"
        )
    return (
        '<!DOCTYPE html>\n<html lang="pt-BR"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        "<title>Inbox Zero — triagem</title>"
        '<meta http-equiv="Content-Security-Policy" content="default-src \'none\'; '
        "style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'\">"
        "<style>body{font-family:system-ui,sans-serif;margin:2rem auto;max-width:56rem;"
        "padding:0 1rem;line-height:1.55;color:#12211d}article{border:1px solid #b9d2c9;"
        "border-radius:12px;padding:1rem 1.2rem;margin:1rem 0}pre{white-space:pre-wrap;"
        "background:#eef6f2;padding:1rem;border-radius:8px}</style></head><body>"
        "<h1>Inbox Zero — triagem da caixa de entrada</h1>"
        f"<p><strong>{r['total']} e-mails</strong> · {r['urgentes']} urgentes · "
        f"{r['precisam_resposta']} precisam de resposta · {r['arquivaveis']} arquiváveis · "
        f"{r['suspeitos']} suspeitos</p>"
        + "".join(cartoes)
        + "<footer><p>Nenhum e-mail foi enviado: rascunhos exigem revisão e "
        "aprovação humana.</p></footer></body></html>\n"
    )
