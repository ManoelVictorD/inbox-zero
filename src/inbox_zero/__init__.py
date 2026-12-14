"""Inbox Zero — triagem local de e-mails em pt-BR, com aprovação humana.

Núcleo determinístico por regras auditáveis, zero dependências de
runtime e zero import de rede (provado por teste e por CI). O LLM local
é opcional e fica fora do núcleo: ver ``prompt_llm`` e ``docs/ollama.md``.
"""

from .modelos import Email, Rascunho, Triagem
from .parsing import ler_emails
from .rascunho import gerar_rascunho
from .triagem import resumo, triar_caixa, triar_email

__version__ = "1.0.0"
__all__ = [
    "Email",
    "Rascunho",
    "Triagem",
    "__version__",
    "gerar_rascunho",
    "ler_emails",
    "resumo",
    "triar_caixa",
    "triar_email",
]
