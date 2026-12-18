# Changelog — Inbox Zero

## [Não publicado]

### Adicionado
- Elevações ESP-01–21 aplicadas (especialistas 2026-12-18): documentação de produto/arquitetura/privacidade/SLO/rollback, release fechada com SBOM e atestação, acessibilidade de teclado, lint/format reais e dependências vigiadas.

Todas as mudanças relevantes deste projeto são registradas aqui.
Formato baseado em [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/),
versionamento [SemVer](https://semver.org/lang/pt-BR/).

## [1.0.0] — 2026-12-14

### Adicionado

- Triagem determinística e 100% local de e-mails em pt-BR: categoria,
  prioridade 0–100 explicável sinal a sinal, ação sugerida, tom,
  prazo e valor mencionados.
- Alertas de golpe/phishing (senha/código, bloqueio, urgência
  financeira, prêmio, link encurtado, anexo executável/com macro) e
  detecção de prompt injection tratada como dado, nunca instrução.
- Rascunho de resposta por categoria sem inventar preço/prazo
  (`[confirmar: …]`), nascendo não aprovado; aprovação humana
  explícita obrigatória e nenhuma capacidade de envio no programa.
- Entrada em texto com blocos, JSON ou `.eml`; saída em Markdown,
  JSON e HTML autossuficiente escapado; CLI `triar`, `avaliar`
  (conjunto dourado) e `prompt-ollama`.
- Prompt seguro para LLM local opcional (Ollama) com e-mail cercado
  como dado e exemplo que só aceita endereço local (`docs/ollama.md`).
- Demo no GitHub Pages com fila de decisão filtrável, detalhe com
  sinais/alertas, rascunho editável com trava de aprovação e
  exportação, CSP `connect-src 'none'`.
- Zero dependências de runtime, zero import de rede e zero envio no
  núcleo, provado por teste automatizado e por job de CI.
