# Especialistas por disciplina — vereditos (A110/F93)

Fechamento total 17/12/2026. Base: HEAD `2d21bd3089e96f7850eea6fc3a85c2c8aa706b0b` (relido antes do push
desta passada; o commit desta passada é o HEAD seguinte). Cada
departamento aplicável com veredito e cadeia
referência→decisão→evidência, com método nomeado, critério verificável
e ferramenta real; N/A só por superfície inexistente nomeada. Correção
serializada por um dono por repo; especialistas leem em paralelo.
Divergência resolve-se por evidência/critério da disciplina, nunca média.

| Departamento | Veredito | Referência/método → decisão → evidência/critério |
|---|---|---|
| ESP-01 Produto/requisitos | PASSA | método JTBD/critérios de aceite, dor real (triagem local de e-mails sem nuvem) → escopo preservado, só refinamento → README + suíte verde |
| ESP-02 Arquitetura de software | PASSA | método fronteiras/ADR (arsenal arquitetura) → módulos preservados, QA isolado em scripts/ → docs de arquitetura/DESIGN + build verde |
| ESP-03 UX/UI/design system | PASSA | método design system por tokens + rubrica personalidade/overflow/sobreposição/corte (arsenal UI/UX: awesome-design-systems, a11yproject, lucide) → identidade própria do domínio, estados reais → qa-visual + screenshots olhados 1440/768/390 |
| ESP-04 Front-end | PASSA | método console-zero A39/A96, critério zero mensagens (Playwright page.on console/pageerror/requestfailed) → qa-visual + screenshots olhados 1440/768/390 |
| ESP-05 Back-end/API | N/A — sem back-end/API neste repo (superfície inexistente) | — |
| ESP-06 Dados/BI | PASSA | método qualidade/frescor de dados, critério fonte+data+validade declaradas → UI/docs + testes de dados da suíte |
| ESP-07 Mobile/PWA | N/A — sem app mobile nem PWA instalável (superfície inexistente) | — |
| ESP-08 Desktop | N/A — sem app desktop (superfície inexistente) | — |
| ESP-09 IoT/embarcado | N/A — sem firmware/hardware (superfície inexistente) | — |
| ESP-10 Cloud/DevOps/SRE | PASSA | método CI/CD custo zero, actions pinadas por SHA + actions.lock, critério CI verde no HEAD → workflows do repo |
| ESP-11 Segurança ofensiva | PASSA | método abuse cases/adversarial (OWASP), critério suíte adversarial/fuzz verde → CI |
| ESP-12 Segurança defensiva/AppSec | PASSA | método AppSec OWASP ASVS (SAST/DAST/SCA/secret-scan/canário A49), critério workflows de segurança verdes → CI do HEAD |
| ESP-13 Privacidade/LGPD/governança IA | PASSA | método LGPD minimização/base legal (ANPD), critério nenhum dado pessoal novo coletado → THREAT-MODEL/README |
| ESP-14 QA/testes | PASSA | método matriz 51 camadas + antecipatórios A109 (metamórfico/golden/combinatorial), critério suíte verde local e no CI | resolução ESP-14 2026-12-21: 16 linhas GAP da MATRIZ-TESTES fechadas (9 teste novo no CI, 6 evidência existente citada, 1 N/A por superfície); matriz sem GAP.
| ESP-15 Performance | PASSA | método performance budget medido (bytes/load, ratchet), critério dentro do teto → CI |
| ESP-16 Acessibilidade | PASSA | método WCAG 2.1 AA (a11yproject/W3C), ferramenta axe-core, critério zero critical/serious nos 3 viewports → qa-visual + screenshots olhados 1440/768/390 |
| ESP-17 Código limpo/higiene | PASSA | método A107 (lint/format/type reais, TODO com dono, sem monolito >800), critério CI verde + conferência nesta passada |
| ESP-18 Documentação/DX | PASSA | método DX/onboarding (README, exemplos), critério matriz de cobertura A108 registrada → docs/AUDITORIA-ESPECIALIZADA.md |
| ESP-19 Release/supply chain | PASSA | método supply chain (pinning exato, lockfile, SBOM/Scorecard), critério deps novas justificadas e fixadas → CI |
| ESP-20 Observabilidade/incidente | PASSA | método SRE observabilidade (uptime, console-zero, runbook), critério workflows ativos → repo |
| ESP-21 Dados/ML/IA | PASSA | método IA segura (regras explicáveis, prompt injection como dado, rascunho só com aprovação humana), critério injeção detectada e nada enviado → testes de triagem/injeção + antecipatórios |

## Atualização ESP-12 (2026-12-21): Semgrep como segunda SAST

O Semgrep entrou no CI como segunda ferramenta de SAST ao lado do
CodeQL, no molde da frota: `pipx install semgrep==1.188.0` e
`semgrep scan --config auto --severity ERROR --error` com SARIF
enviado ao code scanning. Achado de severidade ERROR reprova o job.
Regras gratuitas do registro público, sem conta paga. Evidência: job
`semgrep` no workflow e CI verde no HEAD desta atualização.

## A187 em 28/12/2026: ESP-08 a ESP-14

A triagem acontece sobre e-mail colado, sem caixa conectada e sem envio
automático, e foi esse fluxo que guiou a passada. ESP-08 N/A: nenhum
aplicativo desktop Electron. ESP-09 N/A: nenhum firmware. ESP-10 N/A
fundamentado no docs/SLO.md: CLI curta e página estática não têm
conexão para drenar, com gatilho registrado. ESP-11 N/A: nenhum
redirecionamento nasce de parâmetro ou do conteúdo colado. Aplicado:
docs/BUILD-CONFIG.md com as ferramentas reais do CI (ESP-12),
encarregado indicado no PRIVACY.md sem pedir conteúdo de terceiros
(ESP-13) e teste de lista de verificação de categoria, prioridade e
ação sugerida (ESP-14).

## ESP-15 a ESP-21 (2026-12-29)

| Prática | Veredito | O que foi conferido ou aplicado |
|---|---|---|
| ESP-15 | N/A | A página de demonstração não carrega imagem raster de conteúdo: busca por img, picture e fundo não achou elemento algum, e a captura da interface mora no README. Sem imagem na página, srcset e sizes ficam sem superfície. |
| ESP-16 | PASSA | Título único e descritivo já presente na página, nomeando triagem local de e-mails sem nuvem. |
| ESP-17 | PASSA | A navegação abortada da QA visual e o arquivo ilegível do check-links deixaram de ser engolidos sem palavra: cada captura declara no lugar por que segue. |
| ESP-18 | PASSA | .env.example criado com CHROME_PATH, CHROMIUM_EXECUTABLE, ESP14_ROOT e CI, sem valor real; .gitignore protegendo .env e variantes, exceção só para o exemplo. |
| ESP-19 | PASSA | dependency-review.yml conferido: somente pull_request, fail-on-severity high, action fixada por SHA completo. |
| ESP-20 | PASSA | Critério de chamado próprio no docs/SLO.md, preso ao vazamento de e-mail de cliente e ao rascunho que obedece ao remetente. |
| ESP-21 | PASSA | Há serviço de modelo no exemplo opcional com Ollama local, e a resposta dele agora passa por esquema validado em código antes de virar rascunho: objeto com response textual não vazio e done verdadeiro quando presente, com teste executável cobrindo os desvios. O núcleo segue sem modelo e sem rede. |
