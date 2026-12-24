# Produto: Inbox Zero: triagem local de e-mails para quem toca a empresa



## Persona
Quem sente a dor que este projeto resolve, no contexto de uso real
descrito no README. Sem persona inventada além do uso documentado.

## Métrica de sucesso
A tarefa principal conclui sem erro e sem vazamento: suíte verde,
console limpo, demonstração abrindo e fluxo principal executável de
ponta a ponta por um usuário novo seguindo o "Como usar".

## Critérios de aceite
- Fluxo principal funciona como documentado, com estados de erro claros.
- Nenhum dado sai do dispositivo/serviço sem necessidade declarada
  (ver PRIVACY.md quando aplicável).
- Acessível por teclado, com foco visível e movimento reduzido.
- Regressão coberta por teste automatizado no CI.

## ESP-01 Produto: árvore de oportunidade e solução (OST)

North Star (definição registrada, sem telemetria afirmada): caixas de entrada triadas localmente com fila de decisão e rascunhos aprovados por pessoa, definição registrada sem telemetria coletada hoje.

Oportunidades a partir da dor real:
- orçamento urgente some embaixo de newsletter e notificação automática
- golpe que imita o banco fica ao lado do boleto verdadeiro
- ferramenta de triagem em nuvem exige acesso total e expõe cliente e valor
- resposta automática sem aprovação promete preço e prazo que ninguém autorizou

Soluções comparadas:

| Solução | Decisão | Motivo |
|---|---|---|
| triagem local determinística com prioridade explicada, alerta de golpe e rascunho não aprovado | adotada | resolve a bagunça sem expor a caixa nem responder pela pessoa |
| assistente em nuvem com acesso total à caixa | descartada | troca bagunça por exposição, contra a proposta |
| regras manuais de filtro no cliente de e-mail | adiada como complemento | não pontua prioridade nem detecta golpe com explicação |
| modelo de linguagem local como núcleo obrigatório | adiada como opcional | custo de instalação e imprevisibilidade para o público de pequena empresa |

Hipótese: prioridade com o porquê de cada ponto gera confiança para arquivar sem reler tudo. Teste de suposição: dono de pequena empresa tria caixa de exemplo e confere os cinco primeiros itens; limiar hipotético de concordar com a ordem em 4 de 5 citando o sinal exibido. Sem amostra coletada.

## ESP-01 Produto: Kano (hipótese, sem amostra)

Classificação hipotética de produto, sem questionário aplicado e sem coeficiente inventado. Regra: funcionalidade Obrigatória incompleta reprova o lançamento; Indiferente e Reversa só permanecem com a justificativa registrada na tabela.

| Funcionalidade | Classe Kano | Justificativa |
|---|---|---|
| nenhum envio de e-mail e nenhuma rede no núcleo, provado por teste | Obrigatória | é a promessa de privacidade verificável |
| rascunho nasce não aprovado e exige aprovação humana | Obrigatória | responder pela pessoa sem aval é inaceitável |
| classificação nas categorias da pequena empresa | Unidimensional | precisão de categoria melhora a fila inteira |
| prioridade de 0 a 100 com o porquê de cada ponto | Unidimensional | explicação melhor gera decisão mais rápida |
| alerta de golpe e phishing com sinais nomeados | Atrativa | protege justamente onde a caixa mistura boleto e golpe |
| detecção de prompt injection tratada como dado | Atrativa | instrução embutida no e-mail não vira comando |
| demo web com connect-src none | Indiferente | o usuário não vê a CSP; justificada como prova da promessa |
| modelo determinístico de rascunho por categoria | Indiferente | texto simples é esperado; valor está em não inventar compromisso |
| resposta automática enviada sem revisão | Reversa | prometeria o que ninguém aprovou; não existe função de envio |
| sincronização da caixa com servidor do produto | Reversa | expõe cliente e valor; recusado por desenho |

## ESP-01 Produto: CD3 (custo de atraso dividido pela duração)

Custo de atraso por semana em ordem de grandeza declarada como estimativa de produto (unidade relativa de 1 a 10), sem dado financeiro medido. Duração até resultado utilizável em semanas. Fila ordenada da maior para a menor razão.

| Item candidato | Custo de atraso por semana (estimativa) | Duração até utilizável (semanas) | CD3 |
|---|---:|---:|---:|
| resumo do dia em uma página para imprimir | 5 | 1 | 5,00 |
| importação direta de arquivo mbox e eml com arrastar e soltar | 8 | 2 | 4,00 |
| regras personalizáveis de categoria por remetente conhecido | 7 | 2 | 3,50 |
| detecção de boleto vencendo com data extraída e destacada | 9 | 3 | 3,00 |
| modelos de rascunho editáveis por categoria | 6 | 2 | 3,00 |

## ESP-01 Produto: pré-mortem

Premissa: daqui a um ano o produto fracassou de forma espetacular e pública. Causas plausíveis específicas e a resposta de cada uma:

- Causa: golpe bem escrito não aciona sinal e é tratado como financeiro comum. Resposta: mitigação: ausência de sinal nunca é apresentada como prova de legitimidade; dono: mantenedor.
- Causa: prompt injection no e-mail contamina o rascunho ou o prompt opcional. Resposta: mitigação: instrução embutida é dado sinalizado e ignorado como comando; dono: mantenedor.
- Causa: prioridade alta demais em tudo recria a bagunça com outra cor. Resposta: sinal precoce: distribuição de prioridades na caixa de exemplo; mitigação: base por categoria calibrada; dono: mantenedor.
- Causa: usuário aprova rascunho sem preencher os campos confirmar. Resposta: mitigação: marcadores visíveis e aprovação explícita separada; dono: mantenedor.
- Causa: dado colado na demo é compartilhado por captura de tela sem cuidado. Resposta: decisão: aviso de privacidade na demo e nada sai da máquina; dono: mantenedor.
