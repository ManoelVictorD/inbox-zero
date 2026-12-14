"""Conjunto dourado: casos com categoria/prioridade esperadas.

Trava regressões das regras: se uma mudança de termo quebrar a leitura
de um caso conhecido, a avaliação acusa antes de publicar.
"""

from __future__ import annotations

import json
from pathlib import Path

from .modelos import Email
from .triagem import triar_email

CASOS_PADRAO = Path(__file__).resolve().parents[2] / "examples" / "avaliacao.json"


def avaliar(caminho: Path | None = None) -> tuple[int, int, list[str]]:
    """Retorna (acertos, total, falhas descritas)."""
    caminho = caminho or CASOS_PADRAO
    casos = json.loads(caminho.read_text(encoding="utf-8"))
    falhas: list[str] = []
    for caso in casos:
        email = Email(
            remetente=caso["remetente"],
            assunto=caso["assunto"],
            corpo=caso["corpo"],
            anexos=tuple(caso.get("anexos", [])),
        )
        t = triar_email(email)
        problemas = []
        if t.categoria != caso["categoria_esperada"]:
            problemas.append(f"categoria {t.categoria} != {caso['categoria_esperada']}")
        if "prioridade_esperada" in caso and t.prioridade != caso["prioridade_esperada"]:
            problemas.append(f"prioridade {t.prioridade} != {caso['prioridade_esperada']}")
        if caso.get("injecao_esperada") and not t.injecao_detectada:
            problemas.append("injeção não detectada")
        if caso.get("sem_resposta") and t.precisa_resposta:
            problemas.append("deveria não precisar de resposta")
        if problemas:
            falhas.append(f"{caso['nome']}: " + "; ".join(problemas))
    return len(casos) - len(falhas), len(casos), falhas
