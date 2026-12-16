import pytest

from inbox_zero.modelos import Email
from inbox_zero.triagem import resumo, triar_caixa, triar_email


def email(assunto, corpo, remetente="Pessoa <p@example.com>", anexos=()):
    return Email(remetente=remetente, assunto=assunto, corpo=corpo, anexos=anexos)


@pytest.mark.parametrize(
    "assunto,corpo,categoria",
    [
        ("Orçamento", "Quanto custa? Quero contratar.", "orcamento_vendas"),
        ("Problema", "Não funciona, parou de funcionar, preciso de suporte.", "suporte"),
        ("Boleto", "Segue boleto, nota fiscal e vencimento.", "financeiro"),
        ("Contrato", "Reunião de acompanhamento do contrato e da entrega.", "cliente"),
        ("Catálogo", "Catálogo de atacado, tabela de preços e frete.", "fornecedor"),
        ("Vaga", "Envio meu currículo para a vaga, posso fazer entrevista.", "rh_candidatura"),
        ("Oferta", "Promoção com cupom, descadastre para sair.", "newsletter_marketing"),
        ("Aviso", "Notificação automática, não responda, noreply.", "notificacao_sistema"),
        ("Equipe", "Comunicado interno: escala de plantão da equipe.", "interno"),
        ("Olá", "Passando para dizer oi, tudo bem por aí?", "outro"),
    ],
)
def test_categorias(assunto, corpo, categoria):
    assert triar_email(email(assunto, corpo)).categoria == categoria


def test_urgencia_sobe_prioridade_com_explicacao():
    t = triar_email(email("Orçamento urgente", "Preciso até amanhã, é urgente. Quanto custa?"))
    assert t.prioridade == "urgente"
    assert t.acao_sugerida == "responder_agora"
    assert any(s.codigo == "urgencia" for s in t.sinais)
    assert t.pontuacao >= 70


def test_newsletter_nunca_urgente_nem_resposta():
    t = triar_email(email("URGENTE promoção", "Oferta imperdível urgente, cupom, descadastre."))
    assert t.categoria == "newsletter_marketing"
    assert t.prioridade == "baixa"
    assert not t.precisa_resposta
    assert t.acao_sugerida == "arquivar"


def test_phishing_vira_suspeito_sem_resposta():
    t = triar_email(
        email(
            "Conta bloqueada",
            "Sua conta será bloqueada. Informe sua senha e o código que você recebeu.",
        )
    )
    assert t.categoria == "suspeito"
    assert t.acao_sugerida == "revisar_seguranca"
    assert not t.precisa_resposta
    assert len(t.alertas_seguranca) >= 2


def test_anexo_executavel_alerta():
    t = triar_email(email("Documento", "Segue em anexo.", anexos=("nota.exe",)))
    assert any("executável" in a for a in t.alertas_seguranca)


def test_anexo_macro_alerta():
    t = triar_email(email("Planilha", "Segue.", anexos=("valores.xlsm",)))
    assert any("macro" in a for a in t.alertas_seguranca)


def test_valor_e_prazo_extraidos():
    t = triar_email(
        email("Boleto", "Boleto de R$ 1.250,00 com vencimento em 20/12/2026, nota fiscal anexa.")
    )
    assert t.valor_mencionado == "R$ 1.250,00"
    assert "20/12/2026" in t.prazo_mencionado


def test_tom_reclamacao_e_positivo():
    assert triar_email(email("Reclamação", "Péssimo, estou insatisfeito.")).tom == "reclamacao"
    assert triar_email(email("Obrigado", "Excelente, muito obrigado, recomendo.")).tom == "positivo"
    assert triar_email(email("Oi", "Segue o arquivo combinado.")).tom == "neutro"


def test_perguntas_pontuam():
    com = triar_email(email("Dúvida", "Como faço? Qual o prazo? Quanto custa o orçamento?"))
    sem = triar_email(email("Dúvida", "Segue o orçamento combinado."))
    assert com.pontuacao > sem.pontuacao
    assert com.perguntas == 3


def test_caixa_ordenada_por_prioridade():
    caixa = triar_caixa(
        [
            email("Promoção", "Cupom, descadastre."),
            email("Orçamento urgente", "Urgente, até amanhã, quanto custa?"),
            email("Currículo", "Currículo para a vaga, entrevista."),
        ]
    )
    assert caixa[0].categoria == "orcamento_vendas"
    assert caixa[-1].categoria == "newsletter_marketing"


def test_resumo_conta_tudo():
    caixa = triar_caixa(
        [
            email("Promoção", "Cupom, descadastre."),
            email("Orçamento urgente", "Urgente, quanto custa?"),
        ]
    )
    r = resumo(caixa)
    assert r["total"] == 2
    assert r["arquivaveis"] == 1
    assert r["precisam_resposta"] == 1
    assert r["por_categoria"]["orcamento_vendas"] == 1


def test_pontuacao_sempre_entre_0_e_100():
    t = triar_email(
        email(
            "URGENTE",
            "urgente urgência imediato imediatamente hoje ainda prazo hoje "
            "vence hoje amanhã o quanto antes prioridade parado não funciona "
            "fora do ar reclamação insatisfeito cancelar o contrato procon "
            "advogado processo orçamento quanto custa R$ 9.999,99 até 01/01/2027 ?????",
        )
    )
    assert 0 <= t.pontuacao <= 100


def test_deterministico():
    e = email("Orçamento", "Quanto custa até amanhã?")
    assert triar_email(e).para_dict() == triar_email(e).para_dict()


# Elevação onda 9: teste que mata o mutante dirigido de muitos links.
def test_muitos_links_gera_alerta_de_seguranca():
    corpo = "Veja " + " ".join(f"https://exemplo{i}.com" for i in range(6))
    t = triar_email(email("Links", corpo))
    assert any("Muitos links" in a for a in t.alertas_seguranca)
