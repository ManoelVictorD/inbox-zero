# Runbook de operação: Inbox Zero

Procedimento derivado do README, dos workflows em `.github/workflows/`
e de `docs/SLO.md` e `docs/ROLLBACK.md` deste repositório. Nada aqui
foi inventado: sem endpoint, contato ou etapa que o repositório não
tenha. O canário de segurança do repositório nunca é acessado nem
citado por endereço neste roteiro.

## Escopo

Triagem local de e-mails para quem toca a empresa: classifica,
pontua prioridade com o porquê, sugere ação, alerta golpe e prepara
rascunho para aprovação, sem enviar nada para servidor nenhum e sem
responder por você. A demo roda inteira no navegador com CSP
`connect-src 'none'` e o núcleo Python não importa módulo de rede.

## Subida local

```bash
pip install .
uv sync --extra dev
uv run pytest
```

A demonstração é o conteúdo de `docs/` servido como site estático.

## Publicação

Push na branch principal dispara `ci.yml`, `canary-trava.yml`,
`codeql.yml`, `dependency-review.yml`, `elevacao-esp.yml`,
`mutacao.yml`, `scorecard.yml`, `secret-scan.yml`, `uptime.yml` e
`zap.yml`. O workflow `pages.yml` publica a demo em
https://manoelvictord.github.io/inbox-zero/ e `release.yml` cuida
das releases. Não publique com CI vermelho.

## Saúde e verificação

O `docs/SLO.md` pede demonstração e serviço disponíveis e íntegros,
com orçamento de erro mensal de 1% das verificações de uptime.
Confira `uptime.yml`, a demo abrindo com console limpo e a triagem
rodando sem requisição externa, como a CSP impõe.

## Incidente

- E-mail classificado errado ou golpe não alertado: reproduza com
  texto sintético, nunca com caixa real, e corrija a regra com teste.
- Rascunho enviado sem aprovação não existe neste produto: se algo
  enviar, trate como incidente grave e pare a publicação até provar
  por teste que nada sai da máquina.
- Registre o observado, o commit em produção e o horário antes de
  corrigir. Correção entra pelo fluxo normal, com CI verde, nunca por
  edição direta no artefato publicado.
- Vulnerabilidade ou segredo exposto nunca vai para issue pública:
  siga o canal privado de `SECURITY.md`.
- Roteiro geral em `INCIDENT-RESPONSE.md`.

## Rollback

- Identifique a última release ou tag boa em GitHub Releases.
- Restaure o artefato dela com redeploy do commit da tag no Pages,
  sem tocar dado do usuário, que vive só na máquina dele.
- Verifique depois: demo abrindo, console limpo e suíte verde no
  commit restaurado.
- Registre causa e correção no `CHANGELOG.md` antes de nova release.
- Exercite este roteiro a cada release maior, como pede
  `docs/ROLLBACK.md`.

## Contatos e papéis

- Mantenedor: conta `ManoelVictorD` no GitHub, dona do repositório.
- Dúvida de uso e bug: templates de issue do repositório, sem dado
  pessoal nem segredo, conforme `SUPPORT.md`.
- Segurança: somente o relato privado descrito em `SECURITY.md`.
- Não há plantão, telefone nem e-mail de suporte publicados neste
  repositório; não prometa prazo fora de `SUPPORT.md` e `docs/SLO.md`.
