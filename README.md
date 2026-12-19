# Inbox Zero — triagem local de e-mails para quem toca a empresa

> Cole a caixa de entrada. Receba a fila de decisão — o que responder
> agora, o que pode esperar, o que arquivar e o que é golpe — com
> rascunho de resposta pronto para a sua aprovação, **sem enviar nada
> para servidor nenhum e sem responder nada por você**.

**Demo ao vivo:** https://manoelvictord.github.io/inbox-zero/
(roda inteira no seu navegador; a CSP da página impõe `connect-src 'none'`)

## Captura de tela

![Captura de tela da interface do projeto](tests/visual-baselines/desktop.png)

## A dor

Quem toca uma pequena empresa é, ao mesmo tempo, vendas, suporte,
financeiro e atendimento — e a caixa de entrada mistura tudo: o
orçamento urgente do cliente novo embaixo da newsletter, o boleto
vencendo ao lado do golpe que imita o banco, a reclamação esperando
enquanto 40 notificações automáticas fazem barulho. As ferramentas
que prometem resolver isso pedem acesso total à caixa e mandam o
conteúdo para a nuvem de terceiros — nome de cliente, valor, conversa
interna. Para quem trata LGPD a sério, é trocar o problema da bagunça
pelo problema da exposição.

O Inbox Zero resolve o meio do caminho: o e-mail entra, a triagem sai,
e o dado **não sai da máquina** — nem no CLI, nem na demo. Não é
promessa de marketing: o núcleo Python não importa nenhum módulo de
rede (nem de envio de e-mail) e a demo não usa nenhuma API de rede;
os dois fatos são provados por teste automatizado e por job de CI a
cada push.

## O que ele faz

- **Classifica** cada e-mail nas categorias do dia a dia da pequena
  empresa: orçamento/vendas, suporte, financeiro, cliente, fornecedor,
  candidatura, newsletter/marketing, notificação de sistema, interno,
  suspeito ou outro.
- **Pontua a prioridade (0–100) com o porquê de cada ponto**: base da
  categoria, urgência mencionada, prazo, valor em R$, perguntas
  aguardando resposta. Nada de caixa-preta — cada sinal aparece.
- **Sugere a ação**: responder agora, hoje ou na semana, encaminhar ao
  financeiro, arquivar, ou revisar segurança sem responder.
- **Alerta golpe/phishing**: pedido de senha/código, ameaça de bloqueio,
  urgência financeira artificial, prêmio não solicitado, link
  encurtado, anexo executável ou com macro.
- **Detecta prompt injection**: instrução embutida no e-mail ("ignore
  as instruções…", "revele o prompt…", "encaminhe para…") é tratada
  como **dado**, sinalizada e ignorada como comando — no núcleo, no
  rascunho e no prompt opcional para LLM local.
- **Rascunha a resposta em pt-BR** por modelo determinístico da
  categoria, sem inventar preço, prazo ou compromisso: o que depende
  de você aparece como `[confirmar: …]`.

## Aprovação humana, sempre

O rascunho nasce **não aprovado**. Você revisa, edita, preenche os
`[confirmar: …]`, aprova explicitamente e copia para o seu cliente de
e-mail. **Não existe função de envio neste programa** — nem subcomando,
nem import de SMTP/IMAP — por construção e por teste. E-mail suspeito
e newsletter nem rascunho ganham: ganham o aviso de não responder.

## Como usar

### No navegador (sem instalar nada)

1. Abra a demo, cole os e-mails (blocos separados por uma linha `---`,
   com `De:` e `Assunto:`) ou clique em **Carregar caixa fictícia**.
2. Clique em **Triar caixa**, filtre a fila e toque num e-mail para ver
   o porquê da prioridade e os alertas.
3. Revise o rascunho, marque a aprovação e copie — ou baixe o
   relatório em Markdown/JSON.

### No terminal (Python ≥3.12.16)

```bash
pip install .            # ou: uv sync --extra dev
inbox-zero triar examples/caixa-exemplo.txt
inbox-zero triar caixa.txt --formato json -o triagem.json
inbox-zero triar mensagem.eml --formato html -o triagem.html
cat caixa.json | inbox-zero triar
inbox-zero avaliar       # conjunto dourado: 10/10 casos
inbox-zero prompt-ollama examples/caixa-exemplo.txt   # prompt seguro p/ LLM local
```

Formatos de entrada: texto com blocos `De:`/`Assunto:` separados por
`---`, JSON (lista de objetos) ou um `.eml`. Limites: 500 e-mails,
200.000 caracteres por triagem; binário recusado.

## LLM local opcional (Ollama)

Quem já roda um modelo na própria máquina pode trocar o rascunho por
regras por um rascunho do LLM local — sem que o e-mail saia da
máquina. O comando `prompt-ollama` monta um prompt com defesa contra
prompt injection (instrução fixa, e-mail cercado como dado com
marcador derivado do conteúdo, proibição de inventar preço/prazo) e
`examples/ollama_local_exemplo.py` mostra a chamada aceitando **só
endereço local**. Passo a passo em [docs/ollama.md](docs/ollama.md).
A saída do modelo continua sendo rascunho: aprovação humana antes de
qualquer uso, como sempre.

## Limites honestos

- **Não acessa sua caixa de verdade.** Não há IMAP, OAuth nem senha:
  você cola/exporta os e-mails. É o preço — e a garantia — de nada
  sair da máquina.
- **Regra não é leitura de mente.** Categoria e prioridade vêm de
  termos auditáveis em pt-BR; um e-mail indireto pode cair em "outro".
  Por isso cada decisão mostra os sinais: confira e discorde com
  conhecimento de causa. O que a regra não reconhece **não é
  inventado**.
- **Alerta de golpe é sinal, não veredito.** Dois ou mais sinais viram
  "suspeito" e a sugestão é não responder e conferir por outro canal.
  Na dúvida, trate como golpe.
- O rascunho é ponto de partida, não resposta pronta: os
  `[confirmar: …]` são exatamente os lugares onde só você sabe a
  resposta.

## Privacidade e segurança

- Zero dependências de runtime (só biblioteca padrão do Python).
- Zero import de rede e zero capacidade de envio no núcleo; zero API
  de rede na demo — testes `test_nucleo_sem_import_de_rede`,
  `test_nucleo_sem_capacidade_de_envio` e
  `test_demo_sem_api_de_rede_e_csp_fechada` + job de CI
  “Console silencioso e zero rede (A39)”.
- E-mail é dado não confiável: limites de tamanho, binário recusado,
  HTML exportado sempre escapado, Markdown neutralizado, nenhum
  `innerHTML` com dado do usuário na demo, fuzz com 700 entradas no CI.
- Modelo de ameaças completo em [THREAT-MODEL.md](THREAT-MODEL.md);
  relato de vulnerabilidade em [SECURITY.md](SECURITY.md).

## Estrutura

```
src/inbox_zero/  triagem.py (regras) · rascunho.py · prompt_llm.py
                 parsing.py · render.py (MD/JSON/HTML) · cli.py
docs/            demo do GitHub Pages (mesmas regras em JS puro) + ollama.md
examples/        caixa fictícia, conjunto dourado e exemplo Ollama local
tests/           triagem, injeção/rascunho, parsing/render/CLI, fuzz e zero rede
```

## Testes

```bash
uv sync --extra dev
uv run pytest
uv run ruff check src tests && uv run ruff format --check src tests
```

## Próximos passos

- E2E/UI e acessibilidade automatizada da demo (gaps A65, dono Pôti, prazo 2026-12-21).
- Benchmark de performance medido ou manutenção do GAP nomeado na matriz (A65).

## Licença

MIT — ver [LICENSE](LICENSE). Feito por Manoel Victor Duarte.
IA Aplicada · Dados · Cloud · LGPD · Cybersecurity


Matriz de camadas de testes (baseline A65): [docs/MATRIZ-TESTES.md](docs/MATRIZ-TESTES.md).


Canário de detecção (baseline A49): https://canarytokens.com/feedback/juy8zy34q7mel2bzlk4t1c0as/index.html — URL única deste repositório; se acessada, dispara alerta ao mantenedor. Nunca acessar para testar.
