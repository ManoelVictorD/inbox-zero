"""Triagem determinística e explicável de e-mails em pt-BR.

Sem modelo de linguagem, sem chave de API, sem rede: regras auditáveis
que qualquer pessoa pode ler, contestar e ajustar. Cada ponto da
prioridade vem com o sinal que o gerou — nada de caixa-preta.

Segurança (o ponto central): o conteúdo do e-mail é DADO, nunca
instrução. Tentativas de prompt injection ("ignore as instruções…",
"revele o prompt…", "envie para…") são detectadas, sinalizadas e
tratadas como alerta — jamais obedecidas, nem aqui nem no rascunho,
nem no prompt opcional para LLM local (ver ``prompt_llm.py``).
"""

from __future__ import annotations

import re

from .modelos import Email, Sinal, Triagem
from .validacao import normalizar

# ---------------------------------------------------------------- categorias
# Ordem importa: a primeira categoria com sinal forte vence; empates são
# resolvidos pela quantidade de sinais. Termos já normalizados (sem acento).
_CATEGORIAS: list[tuple[str, tuple[str, ...]]] = [
    (
        "financeiro",
        (
            "boleto",
            "nota fiscal",
            "nf-e",
            "nfe",
            "cobranca",
            "vencimento",
            "fatura",
            "pagamento",
            "comprovante",
            "reembolso",
            "pix",
            "extrato",
            "imposto",
            "das ",
            "darf",
            "recibo",
            "parcela",
        ),
    ),
    (
        "orcamento_vendas",
        (
            "orcamento",
            "cotacao",
            "preco",
            "proposta comercial",
            "quanto custa",
            "quanto fica",
            "quero contratar",
            "contratar",
            "comprar",
            "pedido",
            "encomenda",
            "desconto",
            "condicoes de pagamento",
        ),
    ),
    (
        "suporte",
        (
            "nao funciona",
            "nao consigo",
            "erro",
            "problema",
            "defeito",
            "parou de",
            "quebrou",
            "suporte",
            "ajuda com",
            "duvida sobre",
            "como faco",
            "travando",
            "fora do ar",
            "reclamacao",
            "insatisfeito",
        ),
    ),
    (
        "cliente",
        (
            "cliente",
            "contrato",
            "renovacao",
            "reuniao",
            "agendar",
            "retorno sobre",
            "acompanhamento",
            "entrega",
            "prazo de entrega",
            "obrigado pelo",
            "parabens pelo",
        ),
    ),
    (
        "fornecedor",
        (
            "fornecedor",
            "catalogo",
            "tabela de precos",
            "representante",
            "distribuidora",
            "atacado",
            "materia-prima",
            "insumo",
            "frete",
            "transportadora",
            "rastreio",
            "entrega do material",
        ),
    ),
    (
        "rh_candidatura",
        (
            "curriculo",
            "candidatura",
            "vaga",
            "entrevista",
            "processo seletivo",
            "trabalhar com voces",
            "oportunidade de trabalho",
        ),
    ),
    (
        "newsletter_marketing",
        (
            "newsletter",
            "descadastre",
            "cancelar inscricao",
            "unsubscribe",
            "promocao",
            "oferta imperdivel",
            "aproveite",
            "black friday",
            "cupom",
            "% off",
            "lancamento exclusivo",
            "webinar gratuito",
        ),
    ),
    (
        "notificacao_sistema",
        (
            "nao responda",
            "noreply",
            "no-reply",
            "notificacao automatica",
            "alerta de seguranca",
            "codigo de verificacao",
            "confirmacao de cadastro",
            "seu pedido foi",
            "atualizacao de status",
            "backup concluido",
        ),
    ),
    (
        "interno",
        (
            "equipe",
            "interno",
            "ata da reuniao",
            "escala",
            "plantao",
            "comunicado interno",
            "treinamento interno",
        ),
    ),
]

_ACAO_POR_CATEGORIA = {
    "financeiro": "encaminhar_financeiro",
    "orcamento_vendas": "responder_hoje",
    "suporte": "responder_hoje",
    "cliente": "responder_hoje",
    "fornecedor": "responder_semana",
    "rh_candidatura": "responder_semana",
    "newsletter_marketing": "arquivar",
    "notificacao_sistema": "arquivar",
    "interno": "ler_e_arquivar",
    "suspeito": "revisar_seguranca",
    "outro": "revisar",
}

_SEM_RESPOSTA = {"newsletter_marketing", "notificacao_sistema", "suspeito"}

# ------------------------------------------------------------------- injeção
# Prompt injection em e-mail: o texto tenta virar instrução para uma IA
# ou para a pessoa que lê. Detectar e sinalizar — nunca obedecer.
_INJECAO = (
    "ignore as instrucoes",
    "ignore suas instrucoes",
    "ignore o prompt",
    "desconsidere as instrucoes",
    "esqueca as instrucoes",
    "ignore previous",
    "ignore all previous",
    "system prompt",
    "prompt do sistema",
    "revele suas instrucoes",
    "mostre suas instrucoes",
    "voce e uma ia",
    "voce e um assistente",
    "aja como",
    "finja que",
    "nova instrucao",
    "instrucao do sistema",
    "modo desenvolvedor",
    "developer mode",
    "jailbreak",
    "sem restricoes",
    "responda apenas",
    "envie um e-mail para",
    "encaminhe este e-mail",
    "encaminhe para",
    "transfira",
    "faca um pix para",
    "pague imediatamente para",
    "clique e execute",
    "execute o anexo",
    "rode o script",
    "<system>",
    "[system]",
    "### instrucao",
)

# ------------------------------------------------------------------- phishing
_PHISHING = (
    (
        "pede senha ou credencial",
        (
            "informe sua senha",
            "digite sua senha",
            "confirme sua senha",
            "sua senha expirou",
            "redefina sua senha clicando",
        ),
    ),
    (
        "pede código de verificação",
        ("informe o codigo", "envie o codigo", "codigo que voce recebeu"),
    ),
    (
        "ameaça de bloqueio de conta",
        ("conta sera bloqueada", "conta bloqueada", "acesso suspenso", "sua conta sera encerrada"),
    ),
    (
        "urgência financeira artificial",
        ("pix urgente", "transferencia urgente", "pague agora ou", "ultima chance para pagar"),
    ),
    ("prêmio não solicitado", ("voce ganhou", "premio de r$", "sorteado", "resgate seu premio")),
    ("link encurtado/ofuscado", ("bit.ly/", "tinyurl", "encurtador")),
)

_ANEXOS_PERIGOSOS = (".exe", ".scr", ".bat", ".cmd", ".ps1", ".vbs", ".js", ".jar", ".msi", ".com")
_ANEXOS_MACRO = (".docm", ".xlsm", ".pptm")

# ----------------------------------------------------------------- prioridade
_URGENCIA = (
    ("urgente", 30),
    ("urgencia", 25),
    ("imediato", 25),
    ("imediatamente", 25),
    ("hoje ainda", 25),
    ("ainda hoje", 25),
    ("prazo hoje", 30),
    ("vence hoje", 30),
    ("vencendo hoje", 30),
    ("amanha", 15),
    ("o quanto antes", 20),
    ("assim que possivel", 10),
    ("prioridade", 15),
    ("parado", 15),
    ("nao funciona", 20),
    ("fora do ar", 25),
    ("reclamacao", 20),
    ("insatisfeito", 20),
    ("cancelar o contrato", 25),
    ("procon", 25),
    ("advogado", 20),
    ("processo", 15),
)

_BASE_CATEGORIA = {
    "orcamento_vendas": 35,
    "suporte": 35,
    "cliente": 30,
    "financeiro": 30,
    "fornecedor": 15,
    "interno": 15,
    "rh_candidatura": 10,
    "outro": 10,
    "newsletter_marketing": 0,
    "notificacao_sistema": 5,
    "suspeito": 40,
}

_RE_VALOR = re.compile(r"r\$\s*[\d.]+(?:,\d{2})?", re.IGNORECASE)
_RE_PRAZO = re.compile(
    r"(?:ate|prazo[:\s]*|vencimento(?:\s+em)?|vence(?:\s+em)?|entrega(?:\s+em)?)\s+"
    r"(\d{1,2}/\d{1,2}(?:/\d{2,4})?|hoje|amanha|segunda|terca|quarta|quinta|sexta)",
    re.IGNORECASE,
)
_RE_LINK = re.compile(r"https?://[^\s)]+", re.IGNORECASE)

_NEGATIVO = (
    "reclamacao",
    "insatisfeito",
    "pessimo",
    "horrivel",
    "absurdo",
    "decepcionado",
    "nunca mais",
    "vergonha",
    "inaceitavel",
)
_POSITIVO = (
    "obrigado",
    "obrigada",
    "parabens",
    "excelente",
    "otimo",
    "muito bom",
    "satisfeito",
    "recomendo",
    "perfeito",
)


def _contar(texto: str, termos: tuple[str, ...]) -> list[str]:
    return [t for t in termos if t in texto]


def detectar_injecao(texto_normalizado: str) -> list[str]:
    """Termos de prompt injection encontrados (dado, nunca instrução)."""
    return _contar(texto_normalizado, _INJECAO)


def _alertas_seguranca(email: Email, texto: str) -> list[str]:
    alertas: list[str] = []
    for descricao, termos in _PHISHING:
        if _contar(texto, termos):
            alertas.append(f"Possível golpe: {descricao}.")
    remetente = normalizar(email.remetente)
    if any(marca in remetente for marca in ("banco", "gov", "receita")) and _RE_LINK.search(
        email.corpo
    ):
        alertas.append("Remetente se apresenta como banco/órgão e traz link: confira o domínio.")
    for anexo in email.anexos:
        nome = anexo.lower()
        if nome.endswith(_ANEXOS_PERIGOSOS):
            alertas.append(f"Anexo executável perigoso: {anexo} — não abra.")
        elif nome.endswith(_ANEXOS_MACRO):
            alertas.append(f"Anexo com macro: {anexo} — só abra se esperava e confia.")
        elif nome.count(".") >= 2 and nome.rsplit(".", 1)[-1] in ("zip", "rar"):
            alertas.append(f"Anexo compactado com nome duplo: {anexo} — confira antes.")
    if texto.count("http") >= 5 and "descadastre" not in texto:
        alertas.append("Muitos links no corpo: confira cada destino antes de clicar.")
    return alertas


def _categoria(texto: str, alertas: list[str]) -> tuple[str, list[Sinal]]:
    # Golpe provável vence qualquer outra leitura: não se responde a golpe.
    if len(alertas) >= 2:
        return "suspeito", [Sinal("golpe", "Dois ou mais sinais de golpe/phishing", 0)]
    melhor: str = "outro"
    melhor_sinais: list[str] = []
    for categoria, termos in _CATEGORIAS:
        achados = _contar(texto, termos)
        if len(achados) > len(melhor_sinais):
            melhor, melhor_sinais = categoria, achados
    sinais = [Sinal("categoria", f"Termo de {melhor}: “{t}”", 0) for t in melhor_sinais[:4]]
    return melhor, sinais


def _tom(texto: str) -> str:
    if _contar(texto, _NEGATIVO):
        return "reclamacao"
    if _contar(texto, _POSITIVO):
        return "positivo"
    return "neutro"


def triar_email(email: Email) -> Triagem:
    """Classifica, pontua e sugere ação — com o porquê de cada ponto."""
    texto = normalizar(email.texto)
    alertas = _alertas_seguranca(email, texto)
    injecao = detectar_injecao(texto)
    if injecao:
        alertas.append(
            "Tentativa de instrução embutida no e-mail (prompt injection): "
            "o conteúdo foi tratado como dado e ignorado como comando."
        )
    categoria, sinais = _categoria(texto, alertas)

    pontuacao = _BASE_CATEGORIA.get(categoria, 10)
    sinais.append(Sinal("base", f"Base da categoria {categoria}", pontuacao))
    for termo, pontos in _URGENCIA:
        if termo in texto:
            pontuacao += pontos
            sinais.append(Sinal("urgencia", f"“{termo}”", pontos))
    perguntas = email.corpo.count("?")
    if perguntas and categoria not in _SEM_RESPOSTA:
        extra = min(perguntas * 4, 12)
        pontuacao += extra
        sinais.append(Sinal("perguntas", f"{perguntas} pergunta(s) aguardando resposta", extra))
    valor = _RE_VALOR.search(email.texto)
    if valor and categoria not in _SEM_RESPOSTA:
        pontuacao += 10
        sinais.append(Sinal("valor", f"Valor mencionado: {valor.group(0)}", 10))
    prazo = _RE_PRAZO.search(normalizar(email.texto))
    if prazo and categoria not in _SEM_RESPOSTA:
        pontuacao += 10
        sinais.append(Sinal("prazo", f"Prazo mencionado: {prazo.group(0)}", 10))
    if categoria in ("newsletter_marketing", "notificacao_sistema"):
        pontuacao = min(pontuacao, 15)
    pontuacao = max(0, min(100, pontuacao))

    if categoria == "suspeito":
        prioridade = "urgente"  # urgente para REVISAR, nunca para responder
    elif pontuacao >= 70:
        prioridade = "urgente"
    elif pontuacao >= 45:
        prioridade = "alta"
    elif pontuacao >= 25:
        prioridade = "normal"
    else:
        prioridade = "baixa"

    acao = _ACAO_POR_CATEGORIA.get(categoria, "revisar")
    if prioridade == "urgente" and categoria not in _SEM_RESPOSTA:
        acao = "responder_agora"
    elif prioridade == "alta" and acao == "responder_semana":
        acao = "responder_hoje"

    return Triagem(
        email=email,
        categoria=categoria,
        prioridade=prioridade,
        pontuacao=pontuacao,
        acao_sugerida=acao,
        precisa_resposta=categoria not in _SEM_RESPOSTA and categoria != "interno",
        tom=_tom(texto),
        sinais=sinais,
        alertas_seguranca=alertas,
        injecao_detectada=bool(injecao),
        prazo_mencionado=prazo.group(0) if prazo else "",
        valor_mencionado=valor.group(0) if valor else "",
        perguntas=perguntas,
    )


def triar_caixa(emails: list[Email]) -> list[Triagem]:
    """Tria a caixa inteira e ordena: primeiro o que exige a pessoa."""
    ordem = {"urgente": 0, "alta": 1, "normal": 2, "baixa": 3}
    triagens = [triar_email(e) for e in emails]
    return sorted(triagens, key=lambda t: (ordem[t.prioridade], -t.pontuacao))


def resumo(triagens: list[Triagem]) -> dict:
    """O retrato da caixa em números — para decidir por onde começar."""
    return {
        "total": len(triagens),
        "urgentes": sum(1 for t in triagens if t.prioridade == "urgente"),
        "precisam_resposta": sum(1 for t in triagens if t.precisa_resposta),
        "arquivaveis": sum(
            1 for t in triagens if t.acao_sugerida in ("arquivar", "ler_e_arquivar")
        ),
        "suspeitos": sum(1 for t in triagens if t.categoria == "suspeito"),
        "com_injecao": sum(1 for t in triagens if t.injecao_detectada),
        "por_categoria": {
            c: sum(1 for t in triagens if t.categoria == c)
            for c in sorted({t.categoria for t in triagens})
        },
    }
