# Segurança — Inbox Zero

## Relatar uma vulnerabilidade

Use o **relato privado de vulnerabilidades** do GitHub neste repositório
(aba *Security* → *Report a vulnerability*) ou escreva para
victorduarterabelo@gmail.com. Não abra issue pública com detalhe de
exploração antes da correção. Resposta inicial em até 7 dias.

## O que este projeto promete

- **Nada sai da máquina.** O núcleo Python não importa módulo de rede
  (socket, urllib, requests, httpx etc.) nem de e-mail (smtplib,
  imaplib) e a demo não usa API de rede (fetch, WebSocket, beacon) —
  provado por teste e por job de CI. A CSP da demo impõe
  `connect-src 'none'`.
- **Nada é enviado sem a pessoa.** Não existe função de envio; o
  rascunho nasce não aprovado e só vira texto utilizável após
  aprovação humana explícita.
- **E-mail é dado, nunca instrução.** Prompt injection embutida é
  detectada, sinalizada e ignorada como comando — no núcleo, no
  rascunho e no prompt opcional para LLM local. Limites de tamanho,
  binário recusado, HTML exportado escapado, nenhum `innerHTML` com
  texto do usuário na demo.
- **Sem segredos e sem dependências de runtime.** Só biblioteca padrão;
  dependências de desenvolvimento auditadas (pip-audit, Trivy, Socket
  Firewall, Dependabot) e Actions fixadas por SHA com `actions.lock`.

## O que ele não faz

Não acessa caixa de e-mail (sem IMAP/OAuth/senha), não envia resposta,
não sincroniza com nuvem, não tem contas nem backend. O exemplo
opcional de Ollama só aceita endereço local. Quem roda o CLI já tem
acesso ao arquivo que lê; o controle de acesso é do sistema de
arquivos do operador.
