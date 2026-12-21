# Auditoria especializada — ondas de design 2026-12-16

Registro por projeto dos vereditos AUD-01..AUD-09 (auditores especializados,
ordem do Manoel 2026-12-16 11:29–11:37: reprova e corrige na mesma passada,
tolerância zero). Evidência visual (screenshot antes/depois desktop, tablet
e mobile, olhados com rubrica) arquivada no workspace do programa
(`hidden_files/design-2026-12-16/inbox-zero/`).

## Onda 1 — erro corrigido em 2026-12-16

Erro: família gêmea: mesmo esqueleto visual dos pares, só mudava a cor
Correção: camada de personalidade própria (envelope postal): tipografia, forma, textura e motivo do domínio
Regressão: tests/test_design_personalidade.py ou design-personalidade.test.*

| Auditor | Veredito | Evidência |
|---|---|---|
| AUD-01 Design/personalidade | NÃO PASSA — onda 2/3 | Arquétipo ainda é o esqueleto repetido do acervo; personalidade distinta é a onda 2 (famílias gêmeas) e a elevação ao teto é a onda 3, com dono e contagem no registro de ondas. Não declarado impecável. |
| AUD-02 Layout visual | PASSA (onda 1) | Screenshot antes/depois nos 3 tamanhos olhado; asserções: sem sobreposição, sem fora de card, sem corte, overflow horizontal zero nos 3 tamanhos. |
| AUD-03 UX/responsivo | NÃO PASSA — onda 3 | Responsivo sem quebra após a correção, mas navegação/imersão próprias são a onda 3. |
| AUD-04 Acessibilidade/performance | PASSA (onda 1) | Sem violação nova introduzida; ferramentas do repo (axe/console) verdes no CI. |
| AUD-05 Front-end/console | PASSA (onda 1) | Console zero nos 3 tamanhos na captura pós-correção; regressão nomeada pelo erro real. |
| AUD-06 Back-end/dados/segurança | PASSA (onda 1) | Sem mudança de contrato/dado; suíte do repo verde. |
| AUD-07 Full stack | PASSA (onda 1) | Fluxo principal exercitado na captura; suíte verde. |
| AUD-08 Arsenal aplicado | NÃO PASSA — onda 3 | Elo referência→decisão→evidência entra com a direção de arte da onda 3. |
| AUD-09 Cético | PASSA (onda 1) | Re-captura pós-correção conferida contra o erro nomeado; nenhum PASSA acima sem evidência. |

## Fechamento ondas 1–3 — AUD-01/03/08 (16/12/2026)

Base auditada: HEAD `7a0b46b` (relido ao vivo antes deste commit de
fechamento). Folha de contato comparativa nova das 86 interfaces
(desktop+mobile, folha 04) olhada item a item; vizinhos mais
parecidos e diferenciação em `docs/DESIGN.md`.

| Auditor | Veredito | Evidência |
|---|---|---|
| AUD-01 Design/personalidade | PASSA | Motivo próprio (envelope postal) na folha de contato 04; vizinhos nomeados em `docs/DESIGN.md` com diferenciação de motivo/composição/cabeçalho; sem hero gradiente genérico nem emoji-iconografia como estrutura. |
| AUD-03 UX/responsivo | PASSA | Roteiro nos 3 viewports (carga, foco de teclado, rolagem e retorno): desktop: HTTP 200, 11 elementos interativos, foco de teclado em BUTTON:Triar caixa, overflow 0px, erros de console 0; tablet: HTTP 200, 11 elementos interativos, foco de teclado em BUTTON:Triar caixa, overflow 0px, erros de console 0; mobile: HTTP 200, 11 elementos interativos, foco de teclado em BUTTON:Triar caixa, overflow 0px, erros de console 0. Captura pós-correção: desktop: overflow 0px, erros de console 0; tablet: overflow 0px, erros de console 0; mobile: overflow 0px, erros de console 0. |
| AUD-08 Arsenal aplicado | PASSA | Cadeia referência→decisão→evidência em `docs/DESIGN.md` (baseline A92–A106, WCAG 2.2 AA, material do domínio; dashboard genérico rejeitado com motivo). |

## Matriz de cobertura e estudo aplicado — fechamento 17/12/2026 (A107–A109)

| Item | Contemplado | Inserido agora |
|---|---|---|
| Design/QA visual 3 viewports (1440/768/390), axe critical/serious, console-zero, regressão visual com baseline versionada | identidade e personalidade do domínio preservadas | `scripts/qa-visual.mjs` + job `qa-visual` no CI reprovando overflow/axe/console/diff; screenshots olhados desktop/tablet/mobile |
| Estados carregando/vazio/erro | vazio/erro do domínio onde já existiam | skeleton carregando real (role=status) + vazio/erro com próxima ação/recuperação, exercitados no navegador pelo qa-visual |
| Higiene de código (A107) | ruff lint+format + mypy no CI, sem monolito >800 | TODO órfão e monolito >800 conferidos nesta passada (nenhum sem dono/justificativa) |
| Testes antecipatórios (A109) | suíte existente preservada | metamórfico (urgência extra nunca reduz prioridade), golden (golpe clássico = suspeito) e prompt injection (instrução no e-mail detectada e ignorada) em tests/test_antecipatorios.py |

Cadeia referência→decisão→evidência: referência — arsenal IA Aplicada (prompt injection tratado como dado, aprovação humana) + arsenal UI/UX (a11yproject); decisão — envelope airmail/fila de decisão preservados; skeleton de boot, vazio da fila e erro de caixa vazia com foco; typecheck mypy inserido; evidência — qa-visual 3 viewports (axe, overflow, console-zero, estados), screenshots olhados, baselines tests/visual-baselines/, mypy.
- **Arsenal 17/12 (345→374):** arquétipo envelope airmail + filtro anti-slop (mocasus/unprompted), token como fonte única (style-dictionary/terrazzo DTCG), tipografia com prova visual (ubuwaits/beautiful-web-type); memória como grafo (getzep/graphiti) e RAG (HKUDS/LightRAG) avaliados e N/A aqui — triagem é regra local sem memória/RAG por desenho (nada sai da máquina). Watchlist sem licença não usada.

## Onda G4 2026-12-19 — classes novas (wf-codeql-linguagens)

- Causa/correcao: matriz CodeQL javascript-typescript+python em .github/workflows/codeql.yml (category /language:${{ matrix.language }}, build-mode none, security-extended).
- Verificacao: diff conferido arquivo a arquivo, scripts alterados executados localmente quando aplicavel e CI no HEAD deste commit acompanhado ate concluir; alertas CodeQL nao-Scorecard abertos conferidos apos o run.
- AUD-01..09: PASSA na ultima ocorrencia registrada (auditoria de 2026-12-19), sem regressao introduzida por esta correcao.

## Auditoria especializada — 2026-12-21 (AUD-04 CLS, frente E)

CLS local confirmado (desktop 1440/tablet 768/mobile 390): 0,457/0,174/0.
Causa: skeleton de boot ocupava célula do grid das colunas. Correção na mesma passada: skeleton fora do fluxo (fixed), fila vazia pré-renderizada no HTML, scrollbar-gutter estável, sem esconder
conteúdo e preservando a identidade. Regressão nomeada: `tests/test_cls_estado_inicial.py`.
Re-medição local (playwright-core, mesma régua da captura): CLS
0/0/0 nos três tamanhos, overflow horizontal 0, console limpo,
screenshots olhados desktop/tablet/mobile. Demais auditores na base da
auditoria recorrente de 04:40 de 21/12/2026 (sem falha neste repo),
sem regressão introduzida por esta correção.

| Auditor | Veredito | Evidência |
|---|---|---|
| AUD-01 Design/personalidade | PASSA | Identidade preservada; correção só de estado inicial/reserva, screenshot olhado. |
| AUD-02 Layout visual | PASSA | Screenshots 1440/768/390 olhados, overflow 0, sem sobreposição/corte novo. |
| AUD-03 UX/navegação | PASSA | Fluxo inalterado; conteúdo inicial visível antes do JS, sem esconder conteúdo. |
| AUD-04 Acessibilidade/performance | PASSA | CLS local 0,457/0,174/0 → 0/0/0 (desktop/tablet/mobile), teto 0,1; console limpo. |
| AUD-05 Front-end/console | PASSA | Console zero nos três tamanhos na re-medição; regressão `tests/test_cls_estado_inicial.py`. |
| AUD-06 Back-end/segurança | PASSA | Sem mudança de contrato, dado ou superfície de segurança. |
| AUD-07 Full-stack/contratos | PASSA | Suíte local verde e CI no HEAD resultante. |
| AUD-08 Arsenal aplicado | PASSA | Estado inicial pré-renderizado/reserva de altura (web.dev CLS) aplicado com evidência medida. |
| AUD-09 Cético independente | PASSA | Re-medição independente do CLS nos três tamanhos após a correção: 0/0/0. |
