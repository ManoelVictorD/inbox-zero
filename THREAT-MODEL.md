# Modelo de ameaças — Inbox Zero

## Ativos

1. **O conteúdo da caixa de entrada** — nome de cliente, valor,
   conversa interna, dado pessoal. É o ativo principal: não pode
   vazar (LGPD).
2. **A integridade da decisão** — prioridade ou categoria adulterada
   faz a pessoa responder o golpe e ignorar o cliente.
3. **A palavra da empresa** — uma resposta enviada sem revisão vira
   compromisso (preço, prazo) que ninguém aprovou.
4. **O repositório e a demo publicada** — cadeia de suprimentos.

## Fronteiras de confiança

- Todo e-mail colado/exportado é **entrada não confiável** — inclusive
  (principalmente) o que tenta se passar por instrução para uma IA ou
  para a pessoa. E-mail é dado, nunca comando.
- Não há backend, conta, banco nem chamada externa: a fronteira é a
  própria máquina do usuário (CLI) ou a aba do navegador (demo). O
  LLM local opcional roda na mesma máquina e recebe o e-mail cercado
  como dado.

## Prova de que nada sai da máquina

| Camada | Evidência verificável |
| --- | --- |
| Núcleo Python | Nenhum import de `socket`/`urllib`/`http.client`/`requests`/`httpx`/`aiohttp`/`smtplib`/`imaplib` em `src/` — testes `test_nucleo_sem_import_de_rede` e `test_nucleo_sem_capacidade_de_envio` e grep no job de CI |
| Demo | Nenhum `fetch`/`XMLHttpRequest`/`WebSocket`/`EventSource`/`sendBeacon` em `docs/app.js` — teste + CI; CSP `connect-src 'none'` impede a chamada mesmo se o código mudar |
| LLM local | Exemplo opcional fora do núcleo recusa qualquer endereço que não seja `127.0.0.1`/`localhost`/`::1` |
| Dependências | Runtime com zero dependências; dev auditado (pip-audit, Trivy, Socket Firewall) |
| Exportação | Download local via Blob / arquivo local; copiar exige aprovação marcada |

## Ameaças e mitigações (OWASP Top 10:2025, recorte aplicável)

| Ameaça | Mitigação |
| --- | --- |
| Prompt injection no e-mail (comando embutido para a IA/pessoa: ignorar regras, revelar prompt, encaminhar, transferir) | Detecção por termos auditáveis, alerta explícito, conteúdo tratado como dado; rascunho por modelo fixo não incorpora o comando (teste adversário com 7 variantes); prompt para LLM local cerca o e-mail com marcador derivado do conteúdo e neutraliza forja de delimitador |
| Phishing/golpe respondido como se fosse cliente | Sinais de golpe (senha/código, bloqueio, urgência financeira, prêmio, link encurtado, anexo executável/macro); 2+ sinais = categoria `suspeito`, ação "revisar segurança — não responder", sem rascunho |
| Resposta enviada sem aprovação / compromisso inventado | Nenhuma capacidade de envio no código; rascunho nasce não aprovado, `texto_final` exige aprovação humana explícita, edição na demo desmarca a aprovação; modelos usam `[confirmar: …]` em vez de preço/prazo inventado |
| XSS via e-mail (payload no assunto/corpo executa na demo ou no HTML exportado) | Demo só usa `textContent`/`value`, nunca `innerHTML`; HTML exportado com `html.escape` em todo campo e CSP `default-src 'none'`; Markdown neutraliza tabela/código; fuzz + payload em teste |
| DoS por entrada gigante | Limites de 200.000 caracteres, 20.000 linhas e 500 e-mails; binário (byte nulo) recusado; controles removidos |
| Vazamento para LLM em nuvem | Núcleo sem rede; integração documentada é só com modelo local e endereço local validado; prompt declara o e-mail como dado |
| Segredo vazado no repositório | Gitleaks histórico completo + trava de configuração (A51), TruffleHog verificado, secret scanning + push protection, pre-commit |
| Cadeia de suprimentos | `uv.lock`, pip-audit, Trivy, Socket Firewall, Dependabot, Actions por SHA + `actions.lock`, zizmor, Scorecard, Dependency Review |
| Site publicado vulnerável | ZAP DAST semanal, `security.txt`, console silencioso verificado (A39), frame-buster (Pages não permite header), CSP sem `frame-ancestors` em meta |
| Clickjacking da demo | Frame-buster em JS (compensação documentada: GitHub Pages não permite `X-Frame-Options` por header) |

## Fora de escopo / não aplicável

- Container: não há imagem Docker (CLI + site estático).
- Acesso à caixa real: sem IMAP/OAuth/senha por decisão de produto —
  a pessoa cola/exporta. Sem credencial, sem superfície de credencial.
- Modelo de ML no núcleo: nenhum peso é carregado; a triagem é por
  regras locais. O LLM é opcional, local e externo ao pacote.
- Autenticação/autorização: não há contas nem backend.
- PWA/service worker: não é PWA; nada é cacheado além do navegador.
- Domínio próprio: demo no `github.io` padrão.

## Resposta a incidente

1. Confirmar e reproduzir localmente; 2. corrigir na mesma passada e
re-verificar (testes + CI); 3. se houve segredo exposto, rotacionar a
credencial antes de qualquer outra ação; 4. registrar o ocorrido e a
correção neste documento e no `CHANGELOG.md` quando relevante.
Relato privado: ver `SECURITY.md`.
