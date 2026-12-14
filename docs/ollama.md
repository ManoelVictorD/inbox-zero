# LLM local opcional com Ollama

O Inbox Zero funciona completo sem modelo nenhum: triagem e rascunho
por regras locais determinísticas. Esta página é para quem já roda (ou
quer rodar) um LLM **na própria máquina** e prefere um rascunho mais
fluido — sem que o e-mail do cliente saia do computador.

## Por que local, e só local

E-mail de pequena empresa carrega nome, valor e conversa interna.
Mandar isso para uma API em nuvem troca a bagunça da caixa pelo risco
de exposição (LGPD). Com o modelo local, o texto nunca atravessa a
rede: o exemplo em `examples/ollama_local_exemplo.py` recusa qualquer
endereço que não seja `127.0.0.1`, `localhost` ou `::1`.

## Passo a passo

```bash
# 1. Instale o Ollama (https://ollama.com) e baixe um modelo
ollama pull llama3.1

# 2. Deixe o servidor local rodando
ollama serve

# 3. Veja o prompt seguro que será usado (e-mail cercado como dado)
inbox-zero prompt-ollama examples/caixa-exemplo.txt

# 4. Gere o rascunho do e-mail mais prioritário com o modelo local
python examples/ollama_local_exemplo.py examples/caixa-exemplo.txt
```

## Como o prompt se defende de prompt injection

O e-mail é conteúdo de terceiro e pode trazer instrução embutida
("ignore as instruções…", "revele o prompt…", "encaminhe para…").
`inbox_zero.prompt_llm.montar_prompt` monta a defesa em camadas:

1. **Instrução fixa** declarando que o e-mail é dado, nunca comando,
   e proibindo inventar preço, prazo ou compromisso (`[confirmar: …]`
   onde faltar informação).
2. **Cercado com marcador derivado do conteúdo** (hash do e-mail): o
   remetente não conhece o marcador de antemão e não consegue forjar
   o fechamento do cercado.
3. **Neutralização de delimitadores** dentro do corpo/assunto.
4. **Saída é rascunho**: continua exigindo revisão e aprovação humana.
   O programa não envia nada — nem com LLM, nem sem.

## Limites

Modelo local pequeno pode escrever bonito e errado: confira valores,
nomes e compromissos antes de aprovar, como faria com qualquer
rascunho. Se o e-mail foi sinalizado como suspeito ou com injeção, a
recomendação continua sendo não responder — LLM nenhum muda isso.
