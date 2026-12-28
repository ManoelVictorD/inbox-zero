# Configuração aprovada de construção: inbox-zero

Registro de 28/12/2026 da prática ESP-12 da A187, NIST SSDF PW.6, para o
triagem local de e-mails colados pela pessoa usuária. Este documento amarra a construção aprovada às ferramentas
reais deste repositório; mudança de ferramenta sem atualizar este registro
é achado de revisão, não detalhe livre.

## Construção aprovada

- Base: Python com dependências declaradas em pyproject.toml e arquivos de requisitos do repositório; trava de versões em uv.lock.
- Workflows vigentes (13): canary-trava.yml, ci.yml, codeql.yml, dependency-review.yml, elevacao-esp.yml, links-integros.yml, mutacao.yml, pages.yml, release.yml, scorecard.yml, secret-scan.yml, uptime.yml, zap.yml.
- Ferramentas de verificação presentes nos workflows: CodeQL, Gitleaks, OWASP ZAP, OpenSSF Scorecard, SBOM Anchore, Socket, TruffleHog, atestado de proveniência, revisão de dependências.
- Ações de terceiros fixadas por SHA nos workflows, conferidas na leitura
  desta passada; referência móvel nova exige justificativa registrada.
- Segredo nenhum entra na construção: credencial de publicação, quando
  existe, vive no cofre do provedor e nunca no código nem no artefato.

## Achados triados nesta passada

- Superfície de construção lida arquivo a arquivo: 11 arquivos
  em src/ e 13 workflows. Nenhum script de construção novo foi
  introduzido pela A187 neste repo.
- Achado aberto de construção: nenhum. Ferramenta ausente da lista acima
  não foi declarada como se existisse.
- Revisão obrigatória quando entrar compilador, empacotador, imagem de
  contêiner ou ação de terceiros nova, antes do primeiro uso em release.
