"""Modelos de dados do Inbox Zero.

E-mail é dado não confiável: nenhum campo aqui é instrução para o
sistema. A triagem classifica, pontua e sugere; quem decide e envia é
sempre a pessoa — este pacote não tem capacidade de envio.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Email:
    """Um e-mail já normalizado, pronto para triagem."""

    remetente: str
    assunto: str
    corpo: str
    data: str = ""
    anexos: tuple[str, ...] = ()

    @property
    def texto(self) -> str:
        return f"{self.assunto}\n{self.corpo}"


@dataclass(frozen=True)
class Sinal:
    """Um sinal que contribuiu para a classificação/prioridade."""

    codigo: str
    descricao: str
    pontos: int = 0


@dataclass
class Triagem:
    """Resultado da triagem de um e-mail (explicável, sem caixa-preta)."""

    email: Email
    categoria: str
    prioridade: str  # urgente | alta | normal | baixa
    pontuacao: int  # 0..100
    acao_sugerida: str
    precisa_resposta: bool
    tom: str  # positivo | neutro | negativo | reclamacao
    sinais: list[Sinal] = field(default_factory=list)
    alertas_seguranca: list[str] = field(default_factory=list)
    injecao_detectada: bool = False
    prazo_mencionado: str = ""
    valor_mencionado: str = ""
    perguntas: int = 0

    def para_dict(self) -> dict:
        return {
            "remetente": self.email.remetente,
            "assunto": self.email.assunto,
            "data": self.email.data,
            "anexos": list(self.email.anexos),
            "categoria": self.categoria,
            "prioridade": self.prioridade,
            "pontuacao": self.pontuacao,
            "acao_sugerida": self.acao_sugerida,
            "precisa_resposta": self.precisa_resposta,
            "tom": self.tom,
            "sinais": [
                {"codigo": s.codigo, "descricao": s.descricao, "pontos": s.pontos}
                for s in self.sinais
            ],
            "alertas_seguranca": list(self.alertas_seguranca),
            "injecao_detectada": self.injecao_detectada,
            "prazo_mencionado": self.prazo_mencionado,
            "valor_mencionado": self.valor_mencionado,
            "perguntas": self.perguntas,
        }


@dataclass
class Rascunho:
    """Rascunho de resposta — nasce NÃO aprovado e nunca é enviado aqui.

    O fluxo é: gerar → pessoa revisa/edita → pessoa aprova explicitamente
    → pessoa copia e envia pelo cliente de e-mail dela. Não existe função
    de envio neste pacote, por construção.
    """

    para: str
    assunto: str
    corpo: str
    categoria: str
    aprovado: bool = False
    avisos: list[str] = field(default_factory=list)

    def aprovar(self, *, confirmacao_humana: bool) -> None:
        """Aprova somente com confirmação humana explícita."""
        if not confirmacao_humana:
            raise ValueError(
                "Aprovação exige confirmação humana explícita; rascunho nunca se aprova sozinho."
            )
        self.aprovado = True

    def texto_final(self) -> str:
        """Texto pronto para copiar — só depois da aprovação humana."""
        if not self.aprovado:
            raise ValueError(
                "Rascunho ainda não aprovado por uma pessoa. Revise, edite e aprove antes de usar."
            )
        return f"Para: {self.para}\nAssunto: {self.assunto}\n\n{self.corpo}"
