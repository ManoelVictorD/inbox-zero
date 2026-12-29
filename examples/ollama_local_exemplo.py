#!/usr/bin/env python3
"""Exemplo OPCIONAL: rascunho com LLM local via Ollama (fora do núcleo).

O núcleo do Inbox Zero não tem rede. Este script é um exemplo para quem
já roda o Ollama na própria máquina: ele monta o prompt seguro com
``inbox_zero.prompt_llm`` (e-mail cercado como dado, nunca instrução),
chama SOMENTE um endereço local e imprime o rascunho para revisão
humana. Ele não envia e-mail nenhum — aprovação e envio continuam da
pessoa, pelo cliente de e-mail dela.

Uso:
    ollama serve                      # em outro terminal, na sua máquina
    ollama pull llama3.1              # modelo da sua escolha
    python examples/ollama_local_exemplo.py examples/caixa-exemplo.txt
"""

from __future__ import annotations

import json
import sys
import urllib.request
from pathlib import Path
from urllib.parse import urlparse

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from inbox_zero.parsing import ler_emails  # noqa: E402
from inbox_zero.prompt_llm import montar_prompt  # noqa: E402
from inbox_zero.triagem import triar_caixa  # noqa: E402

ENDERECO_PADRAO = "http://127.0.0.1:11434"
_HOSTS_LOCAIS = {"127.0.0.1", "localhost", "::1"}


def validar_endereco_local(endereco: str) -> str:
    """Recusa qualquer destino que não seja a própria máquina (LGPD)."""
    partes = urlparse(endereco)
    if partes.scheme != "http" or partes.hostname not in _HOSTS_LOCAIS:
        raise ValueError(
            "Só endereço local é aceito (http://127.0.0.1:11434 ou "
            "http://localhost:11434): e-mail de cliente não sai da máquina."
        )
    return endereco.rstrip("/")


def validar_resposta_modelo(carga: object) -> str:
    """ESP-21: esquema da saída do modelo antes de qualquer uso.

    A resposta do serviço local só vira rascunho se for um objeto com
    ``response`` textual não vazio e, quando presente, ``done`` booleano
    verdadeiro. Qualquer desvio levanta ValueError nomeado, em vez de
    deixar texto fora do esquema seguir para a revisão humana.
    """
    if not isinstance(carga, dict):
        raise ValueError("resposta do modelo fora do esquema: objeto esperado")
    texto = carga.get("response")
    if not isinstance(texto, str) or not texto.strip():
        raise ValueError("resposta do modelo fora do esquema: response textual esperado")
    if "done" in carga and carga["done"] is not True:
        raise ValueError("resposta do modelo incompleta: done diferente de verdadeiro")
    return texto


def pedir_rascunho(prompt: str, *, modelo: str = "llama3.1", endereco: str = ENDERECO_PADRAO) -> str:
    base = validar_endereco_local(endereco)
    dados = json.dumps({"model": modelo, "prompt": prompt, "stream": False}).encode()
    requisicao = urllib.request.Request(
        f"{base}/api/generate",
        data=dados,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(requisicao, timeout=120) as resposta:  # noqa: S310
        return validar_resposta_modelo(json.loads(resposta.read()))


def main() -> int:
    arquivo = sys.argv[1] if len(sys.argv) > 1 else "examples/caixa-exemplo.txt"
    triagens = triar_caixa(ler_emails(Path(arquivo).read_text(encoding="utf-8")))
    alvo = triagens[0]
    print(f"E-mail mais prioritário: {alvo.email.assunto} ({alvo.categoria})")
    rascunho = pedir_rascunho(montar_prompt(alvo))
    print("\n--- RASCUNHO DO LLM LOCAL (não aprovado, nada foi enviado) ---\n")
    print(rascunho)
    print("\nRevise, edite e aprove você mesmo antes de usar.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
