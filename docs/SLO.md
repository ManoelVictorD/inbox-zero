# SLO e recuperação — Inbox Zero — triagem local de e-mails para quem toca a empresa

- **Objetivo:** demonstração/serviço disponível e íntegro; orçamento
  de erro mensal de 1% das verificações de uptime (quando há uptime).
- **Detecção:** workflow de uptime/console do CI; falha abre alerta e
  só fecha com recuperação verificada, nunca por silêncio.
- **Recuperação:** rollback pela release anterior (docs/ROLLBACK.md);
  dado local do usuário não é tocado pela recuperação.
- **Revisão:** SLO e orçamento revistos a cada rotação de especialistas.

## Encerramento gracioso (ESP-10, A187 em 28/12/2026)

Decisão fundamentada de ausência: este repo é CLI Python de execução curta e demonstração estática, sem caixa postal conectada nem processo residente. Números
próprios conferidos nesta passada: 0 processos servidor de longa duração,
0 conexões aceitas para drenar, 11 arquivos em src/ e
13 workflows. Sem processo residente não há SIGTERM para
tratar nem conexão em andamento para concluir, por isso handler seria
código morto. Gatilho de revisão: ao nascer servidor, daemon, worker ou
transporte residente, o encerramento gracioso com parada de aceite,
drenagem e prazo declarado entra no mesmo commit que cria o processo,
com teste executável do sinal.

## Quando chamar uma pessoa (ESP-20, 2026-12-29)

Pessoa é chamada quando urgência, ação possível e impacto visível
chegam juntos, nunca por um deles sozinho. Neste produto, o trio
aparece se um e-mail de cliente puder sair da máquina por qualquer
caminho, porque a promessa central é triagem local; se o rascunho
assistido passar a obedecer a instrução escondida no corpo da mensagem
recebida, transformando remetente em autor; ou se a triagem esconder
da vista justamente a mensagem urgente que ela deveria destacar.
Lentidão de captura, fila de CI e dependência com aviso sem exploração
conhecida ficam registradas para revisão em horário normal, sem
chamado: quem é acordado por ruído aprende a não atender o chamado
que protege o cliente.
