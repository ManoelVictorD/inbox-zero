# Arquitetura — Inbox Zero

```
e-mails colados/exportados (texto | JSON | .eml)
        │
        ▼
validacao.py ── limites, binário recusado, controles removidos
        │
        ▼
parsing.py ──── blocos De:/Assunto: · JSON · .eml (stdlib)
        │
        ▼
triagem.py ──── categoria · prioridade explicável · ação · tom
        │       alertas de golpe + prompt injection (dado, nunca comando)
        ├── rascunho.py ── modelo pt-BR por categoria, [confirmar: …],
        │                  nasce não aprovado, sem função de envio
        ├── prompt_llm.py  prompt seguro p/ LLM local opcional (Ollama)
        ▼
render.py ────── Markdown · JSON · HTML autossuficiente escapado
```

- **Zero rede e zero envio por construção:** nenhum módulo do núcleo
  importa rede ou e-mail; a demo impõe `connect-src 'none'` na CSP.
  Teste e CI provam os dois.
- **Determinístico:** mesma caixa ⇒ mesma triagem. O conjunto dourado
  (`examples/avaliacao.json`) trava regressões das regras.
- **Aprovação humana é a fronteira:** rascunho só vira texto
  utilizável após aprovação explícita; quem envia é a pessoa, pelo
  cliente de e-mail dela.
- **Demo espelha o núcleo:** `docs/app.js` reimplementa as mesmas
  regras em JS puro para a fila de decisão no navegador.
