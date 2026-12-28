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

Passada diária sobre o triagem local de e-mails colados pela pessoa usuária, base lida antes da aplicação e
HEAD remoto conferido antes do push. ESP-08 N/A nomeado: nenhum Electron
real neste repo, dependência nem empacotamento de desktop, molde em
documentação não é superfície. ESP-09 N/A nomeado: nenhum firmware nem
dispositivo neste repo, nenhuma interface de rede ou depuração de
dispositivo para desativar. ESP-10 N/A fundamentado: CLI Python de execução curta e demonstração estática, sem caixa postal conectada nem processo residente, decisão com números próprios e gatilho em docs/SLO.md. ESP-11 N/A nomeado: busca no código
não achou redirecionamento controlado por parâmetro ou entrada; o único
destino de navegação programática, quando existe, é a própria página no
frame-buster, sem destino externo vindo de entrada. ESP-12 PASSA:
docs/BUILD-CONFIG.md novo, amarrado aos 13 workflows reais e
às ferramentas neles presentes, com achados triados. ESP-13 PASSA:
encarregado pelo tratamento indicado no PRIVACY.md a partir do fluxo
real, pelo canal já existente no projeto. ESP-14 PASSA: teste novo
baseado em lista de verificação sobre categoria, prioridade e ação sugerida da triagem, com lista e cobertura
declaradas no próprio teste e rodando na suíte do repo.
