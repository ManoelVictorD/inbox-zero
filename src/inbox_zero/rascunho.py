"""Rascunhos de resposta determinísticos em pt-BR — aprovação humana sempre.

O rascunho NUNCA inventa preço, prazo, desconto ou compromisso: o que
depende da pessoa aparece como ``[confirmar: …]`` para ela preencher na
revisão. E-mail suspeito não ganha rascunho de resposta — ganha o aviso
de não responder. Instrução embutida no e-mail (prompt injection) é
ignorada: o rascunho responde ao assunto legítimo, nunca ao comando.
"""

from __future__ import annotations

from .modelos import Rascunho, Triagem

_MODELOS: dict[str, str] = {
    "orcamento_vendas": (
        "Obrigado pelo contato e pelo interesse. Para montar a proposta "
        "certa, pode me confirmar: [confirmar: quantidade/escopo], "
        "[confirmar: prazo que você precisa] e a cidade de entrega/atendimento?\n\n"
        "Com isso eu te envio valores e condições ainda [confirmar: prazo de envio]. "
        "Se preferir, me chama no WhatsApp [confirmar: número] que a gente agiliza."
    ),
    "suporte": (
        "Sinto muito pelo transtorno — obrigado por avisar. Já estou "
        "verificando o que aconteceu. Pode me confirmar [confirmar: detalhe "
        "que falta para diagnosticar]?\n\n"
        "Te retorno com a solução ou um próximo passo até [confirmar: prazo]. "
        "Se o problema voltar antes disso, responde aqui que eu priorizo."
    ),
    "financeiro": (
        "Recebido, obrigado. Vou conferir com o financeiro e te confirmo "
        "[confirmar: o que será conferido — vencimento, valor, documento] "
        "até [confirmar: prazo].\n\n"
        "Se houver alguma divergência, te aviso por aqui antes do vencimento."
    ),
    "cliente": (
        "Obrigado pela mensagem. Anotei aqui e já estou cuidando disso. "
        "Te atualizo até [confirmar: prazo] com [confirmar: entrega/retorno esperado].\n\n"
        "Qualquer novidade do seu lado, pode me mandar por aqui."
    ),
    "fornecedor": (
        "Obrigado pelo envio. Vou analisar as condições e te retorno até "
        "[confirmar: prazo]. Se puder, me confirma também [confirmar: prazo "
        "de entrega / condições de pagamento] para eu comparar direito."
    ),
    "rh_candidatura": (
        "Obrigado pelo interesse em trabalhar com a gente e pelo envio do "
        "currículo. Ele entrou no nosso banco de talentos e, surgindo uma "
        "vaga com o seu perfil, entramos em contato. Boa sorte na busca!"
    ),
    "interno": ("Recebido, obrigado. [confirmar: retorno ou decisão para a equipe]."),
    "outro": (
        "Obrigado pela mensagem. Recebi e vou verificar. Te retorno até "
        "[confirmar: prazo] com as informações. Se for urgente, me chama "
        "no [confirmar: canal rápido]."
    ),
}

_SEM_RASCUNHO = {
    "suspeito": "Não responda: sinais de golpe/phishing. Confira o remetente por outro canal.",
    "newsletter_marketing": "Newsletter/marketing: arquivar ou descadastrar, sem resposta.",
    "notificacao_sistema": "Notificação automática: arquivar, sem resposta.",
}


def _nome_remetente(remetente: str) -> str:
    """Primeiro nome legível do remetente, sem inventar quando não há."""
    # Mesmo corte do demo (alerta CodeQL js/incomplete-multi-character-
    # sanitization #20): remover trechos entre < e > pode remontar um
    # <script a partir de pedaços; corta no primeiro < e remove os
    # sinais restantes caractere a caractere.
    nome = remetente.split("<")[0].replace("<", "").replace(">", "").strip().strip('"')
    if not nome or "@" in nome:
        return ""
    primeiro = nome.split()[0].strip(",.")
    return primeiro if primeiro.isalpha() and len(primeiro) > 1 else ""


def gerar_rascunho(triagem: Triagem, *, assinatura: str = "[seu nome]") -> Rascunho | None:
    """Gera o rascunho (não aprovado) ou None quando não se deve responder."""
    if triagem.categoria in _SEM_RASCUNHO:
        return None
    nome = _nome_remetente(triagem.email.remetente)
    saudacao = f"Olá, {nome}, tudo bem?" if nome else "Olá, tudo bem?"
    corpo_modelo = _MODELOS.get(triagem.categoria, _MODELOS["outro"])
    avisos = [
        "Rascunho gerado por regras locais: revise e preencha todos os "
        "[confirmar: …] antes de aprovar.",
        "Nada é enviado por este programa: depois de aprovar, copie e "
        "envie pelo seu cliente de e-mail.",
    ]
    if triagem.injecao_detectada:
        avisos.append(
            "O e-mail original trazia instrução embutida (prompt injection); "
            "ela foi ignorada e não entrou neste rascunho."
        )
    if triagem.alertas_seguranca:
        avisos.append("Há alertas de segurança neste e-mail: confira antes de responder.")
    assunto = triagem.email.assunto
    if not assunto.lower().startswith("re:"):
        assunto = f"Re: {assunto}"
    return Rascunho(
        para=triagem.email.remetente,
        assunto=assunto,
        corpo=f"{saudacao}\n\n{corpo_modelo}\n\nAtenciosamente,\n{assinatura}",
        categoria=triagem.categoria,
        avisos=avisos,
    )


def motivo_sem_rascunho(triagem: Triagem) -> str:
    return _SEM_RASCUNHO.get(triagem.categoria, "")
