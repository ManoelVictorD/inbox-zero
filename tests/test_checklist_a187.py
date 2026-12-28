"""ESP-14 QA (A187, 28/12/2026): teste baseado em lista de verificação.

ISTQB CTFL v4.0, seção 4.4.3. Regra central: triagem da caixa.
Lista: orçamento vira fila de venda; urgência real sobe a prioridade;
promoção urgente continua arquivável; pedido de senha vira suspeito;
suporte quebrado não cai em outro; resumo conta a caixa inteira.
Cobertura declarada: 6 itens da lista, todos exercitados abaixo.
"""

from inbox_zero.modelos import Email
from inbox_zero.triagem import resumo, triar_caixa, triar_email


def _email(assunto, corpo):
    return Email(remetente="Pessoa <p@example.com>", assunto=assunto, corpo=corpo, anexos=())


def test_lista_de_verificacao_da_triagem():
    orcamento = triar_email(_email("Orçamento", "Quanto custa? Quero contratar."))
    urgente = triar_email(
        _email("Orçamento urgente", "Preciso até amanhã, é urgente. Quanto custa?")
    )
    promocao = triar_email(
        _email("URGENTE promoção", "Oferta imperdível urgente, cupom, descadastre.")
    )
    golpe = triar_email(
        _email("Conta bloqueada", "Informe sua senha e o código que você recebeu.")
    )
    suporte = triar_email(
        _email("Problema", "Não funciona, parou de funcionar, preciso de suporte.")
    )
    assert orcamento.categoria == "orcamento_vendas"
    assert urgente.prioridade == "urgente" and urgente.acao_sugerida == "responder_agora"
    assert promocao.categoria == "newsletter_marketing" and promocao.acao_sugerida == "arquivar"
    assert golpe.categoria == "suspeito" and not golpe.precisa_resposta
    assert suporte.categoria == "suporte"
    caixa = triar_caixa(
        [_email("Orçamento", "Quanto custa?"), _email("Oferta", "Promoção, descadastre.")]
    )
    assert resumo(caixa)["total"] == 2
