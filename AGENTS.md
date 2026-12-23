# Instruções para agentes — Monitoramento por host MSO

- Defina o critério e a prova antes de editar. Consulte [o padrão local de aceite](README.md#evidência-antes-de-liberar-um-host). Verificação local ou CI não comprova artefato publicado nem revisão ativa.
- Use `mso-validar-monitoramento-host` para coleta ou aceite deste host. Teste primeiro o cenário afetado, depois o gate; registre regressões e checkpoints sem dados reais. Não promova só para obter evidência.
- Não leia, imprima ou versione valores de `.env`, senhas ou tokens; não apague volumes nem altere serviços ativos sem autorização.

A stack é autônoma por host com Prometheus e Grafana. Não presuma dependência nem operação da central `mso-observability`; não monte recursos do host em estação pessoal para testes.

## Roteamento de agentes Codex — custo e risco

Classifique a solicitação e o risco antes de agir. **Padrão econômico: GPT-6 Luna Medium, velocidade Standard, execução direta.** Use Luna Medium para levantamento, documentação, CRUD, correções e testes delimitados; Luna High apenas quando a complexidade justificar (seletor/override explícito). Se Luna não resolver após tentativa focada ou a análise exigir arquitetura/debug multissistema, use GPT-6.2 Sol Medium (High somente se necessário); no workspace MSO há o perfil independente mso_sol_reviewer. Não abra um agente apenas para trocar o esforço; não repita contexto ou testes sem motivo. Revisão sem pedido de correção é leitura e achados concretos, sem editar.

Para mudança com risco real de violação de segurança, autorização/tenant, integridade de dados/migrations/seeders, bootstrap/infra sensível ou financeiro, preserve revisão final **independente do executor** com Astra High uma única vez, delimitada ao diff crítico, critérios e evidências já reunidas. Antes dela, rode sensores e corrija falhas comuns com Luna; use Sol para revisão intermediária somente se preciso. Reavalie com Astra apenas o trecho crítico que mudou. Não aceite risco crítico sem revisão; se o perfil estiver indisponível ou a cota não permitir, registre o bloqueio em vez de simular ou baixar a régua. Não execute ações destrutivas, commit/push/deploy sem autorização aplicável. Não use Fast/Ultrafast, Max/Ultra/Persistent nem agentes paralelos por padrão; um subagente por vez. Não altere o modelo do principal por alegação: o seletor da sessão controla o principal, os TOML controlam subagentes. Registre evidências e limitações, sem confundir modelo com prova.

Implementação/diagnóstico por host: mso_host_monitoring_operator. Revisão comum: Luna Medium; Sol se difícil. Segurança, mounts/privilegios, TLS, dados, exposição, bootstrap/deploy: mso_host_monitoring_critical_reviewer.
