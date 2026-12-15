"""CLI do Inbox Zero — triar, avaliar e montar prompt para LLM local.

Não existe subcomando de envio, por construção: o programa tria e
rascunha; quem envia é a pessoa, pelo cliente de e-mail dela, depois
de revisar e aprovar.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import __version__
from .avaliacao import avaliar
from .parsing import ler_emails
from .prompt_llm import montar_prompt
from .render import para_html, para_json, para_markdown
from .triagem import triar_caixa
from .validacao import MAX_CARACTERES, EntradaInvalida


def _ler_entrada(caminho: str | None) -> str:
    # Teto ANTES de materializar (auditoria 15/12/2026, A9/A10): lê no
    # máximo MAX_CARACTERES+1; acima disso recusa sem carregar o todo
    # na memória. O limite fino continua em validar_texto.
    if caminho and caminho != "-":
        with Path(caminho).open(encoding="utf-8", errors="strict") as fh:
            texto = fh.read(MAX_CARACTERES + 1)
    else:
        texto = sys.stdin.read(MAX_CARACTERES + 1)
    if len(texto) > MAX_CARACTERES:
        raise EntradaInvalida(
            f"caixa de entrada: excede o limite de {MAX_CARACTERES} caracteres."
        )
    return texto


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="inbox-zero",
        description=(
            "Triagem local de e-mails em pt-BR: categoria, prioridade "
            "explicável, alertas de golpe/injeção e rascunho para "
            "aprovação humana. Nada sai da máquina; nada é enviado."
        ),
    )
    parser.add_argument("--version", action="version", version=f"inbox-zero {__version__}")
    sub = parser.add_subparsers(dest="comando", required=True)

    p_triar = sub.add_parser("triar", help="Tria uma caixa (texto, JSON ou .eml)")
    p_triar.add_argument("arquivo", nargs="?", help="Arquivo de entrada (ou stdin)")
    p_triar.add_argument("--formato", choices=("md", "json", "html"), default="md")
    p_triar.add_argument("--sem-rascunhos", action="store_true")
    p_triar.add_argument("-o", "--saida", help="Arquivo de saída (padrão: stdout)")

    sub.add_parser("avaliar", help="Roda o conjunto dourado de casos")

    p_prompt = sub.add_parser(
        "prompt-ollama",
        help="Imprime o prompt seguro (e-mail como dado) para um LLM local",
    )
    p_prompt.add_argument("arquivo", nargs="?", help="Arquivo de entrada (ou stdin)")
    p_prompt.add_argument(
        "--indice", type=int, default=0, help="Qual e-mail da caixa (0 = mais prioritário)"
    )

    args = parser.parse_args(argv)
    try:
        if args.comando == "avaliar":
            acertos, total, falhas = avaliar()
            for falha in falhas:
                print(f"FALHA {falha}")
            print(f"Conjunto dourado: {acertos}/{total} casos")
            return 0 if acertos == total else 1

        triagens = triar_caixa(ler_emails(_ler_entrada(args.arquivo)))
        if args.comando == "prompt-ollama":
            if not 0 <= args.indice < len(triagens):
                print("Índice fora da caixa triada.", file=sys.stderr)
                return 2
            print(montar_prompt(triagens[args.indice]))
            return 0

        render = {"md": para_markdown, "json": para_json, "html": para_html}[args.formato]
        saida = render(triagens, com_rascunhos=not args.sem_rascunhos)
        if args.saida:
            Path(args.saida).write_text(saida, encoding="utf-8")
            print(f"Triagem de {len(triagens)} e-mail(is) gravada em {args.saida}")
        else:
            print(saida, end="")
        return 0
    except (EntradaInvalida, OSError, UnicodeDecodeError) as exc:
        print(f"Erro: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
