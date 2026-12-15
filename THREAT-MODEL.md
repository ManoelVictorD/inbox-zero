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

## Cobertura por catálogo (A57–A64) — auditoria quíntupla 14/12/2026

Catálogo canônico de 40 ameaças (`catalogo-ameacas-prevencoes.md`): OWASP
Top10 2025/ASVS 5/API 2023/LLM 2026/Agentic 2026, MITRE ATT&CK/ATLAS, CWE
Top25, SSDF, SLSA, KEV. Cobertura declarada por catálogo e superfície,
nunca absoluta. ASVS por risco (A58); LLM/MCP onde houver IA (A59);
KEV∩inventário diário (A60 — 14/12/2026: KEV 2026.12.11 × alertas = 0);
SLSA sem release binária = N/A registrado (A61); humano com callback em
número conhecido e dupla aprovação, voz/vídeo não autenticam (A63);
resposta exercitada com tabletop registrado (A64, ver INCIDENT-RESPONSE).
Toda vulnerabilidade, ainda que improvável, entra na matriz ou é N/A por
superfície inexistente — probabilidade baixa nunca exclui ameaça.

| # | Ameaça (catálogo) | Aplicação | Prevenção/detecção/teste/evidência ou motivo do N/A |
|---|---|---|
| 1 | Broken Access Control/IDOR/BOLA | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |
| 2 | Misconfiguration/headers/CSP | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |
| 3 | Supply chain/pacote malicioso | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |
| 4 | Injection | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |
| 5 | XSS | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |
| 6 | SSRF | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |
| 7 | Auth quebrada/credential stuffing | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |
| 8 | Phishing/deepfake IA (humano) | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |
| 9 | Segredo vazado | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |
| 10 | Crypto fraca/JWT | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |
| 11 | Desserialização/upload/path traversal | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |
| 12 | XXE/zip-slip | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |
| 13 | Rate limit/custo/DoS | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |
| 14 | Prompt injection | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |
| 15 | Excessive agency/tool misuse MCP | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |
| 16 | Tool poisoning/memória/RAG | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |
| 17 | Vazamento prompt/PII em LLM | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |
| 18 | Modelo ML malicioso/pickle | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |
| 19 | CI/CD poisoning/PPE | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |
| 20 | Conta bot/GitHub roubada | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |
| 21 | KEV sem patch | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |
| 22 | Container/K8s privilegiado | N/A | superfície inexistente neste repo (docker) — nunca por improbabilidade |
| 23 | Cloud IAM/rede exposta | N/A | superfície inexistente neste repo (cloud) — nunca por improbabilidade |
| 24 | IoT credencial/OTA/debug | N/A | superfície inexistente neste repo (iot) — nunca por improbabilidade |
| 25 | Mobile storage/pinning | N/A | superfície inexistente neste repo (mobile) — nunca por improbabilidade |
| 26 | Desktop auto-update/segredo binário | N/A | superfície inexistente neste repo (desktop) — nunca por improbabilidade |
| 27 | Insider/offboarding | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |
| 28 | Físico: tela/dispositivo | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |
| 29 | Privacidade/LGPD/RIPD | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |
| 30 | Webhook replay/pagamento | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |
| 31 | Race/TOCTOU | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |
| 32 | DNS/domain takeover/email spoof | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |
| 33 | Localhost/dev server exposto | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |
| 34 | Extensão editor/navegador | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |
| 35 | Malware que chama LLM/agente atacante | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |
| 36 | Data poisoning/backdoor | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |
| 37 | Roubo de modelo/inferência | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |
| 38 | Backup/ransomware/restore | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |
| 39 | Log forjado/ausente | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |
| 40 | Licença/acessibilidade/performance | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |


Canário de detecção (baseline A49): https://canarytokens.com/feedback/juy8zy34q7mel2bzlk4t1c0as/index.html — URL única deste repositório; se acessada, dispara alerta ao mantenedor. Nunca acessar para testar.

## GAP A15 — branch protection (15/12/2026)

Auditoria quíntupla 15/12/2026: a proteção remota exige só 1 check (`Testes (pytest)`), sem os jobs de segurança do CI. Correção é configuração remota do repositório (acrescentar os contexts de segurança aos required checks, sem exigir PR); até a re-verificação remota, A15 **não** é declarado conforme. Dono: Pôti (configuração) com verificação do coordenador.
