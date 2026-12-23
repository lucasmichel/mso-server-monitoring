# Instruções para agentes — Monitoramento por host MSO

- Defina o critério e a prova antes de editar. Consulte [o padrão local de aceite](README.md#evidência-antes-de-liberar-um-host). Verificação local ou CI não comprova artefato publicado nem revisão ativa.
- Use `mso-validar-monitoramento-host` para coleta ou aceite deste host. Teste primeiro o cenário afetado, depois o gate; registre regressões e checkpoints sem dados reais. Não promova só para obter evidência.
- Não leia, imprima ou versione valores de `.env`, senhas ou tokens; não apague volumes nem altere serviços ativos sem autorização.

A stack é autônoma por host com Prometheus e Grafana. Não presuma dependência nem operação da central `mso-observability`; não monte recursos do host em estação pessoal para testes.

## Roteamento de agentes Codex — custo e risco

Antes de agir, classifique a solicitação: implementação, correção, revisão ou tarefa simples/documentação; classifique risco (normal/crítico). Planeje com Luna High. Para tarefa direta de baixo risco, prefira Luna Medium ao abrir a sessão; se já estiver em High, execute diretamente, sem delegar só para trocar esforço. Em dúvida sobre o risco, adote a classificação mais conservadora. Implementação/bug: Luna High no escopo pertinente; prove regressão e execute o gate. Revisão sem pedido de correção: somente leitura e achados concretos, não edite.

Para mudanças críticas (segurança, autorização, tenant, dados/migrations/seeders, inicialização/infra de risco ou financeiro), delegue explicitamente ao perfil Astra High **independente do executor**; aguarde o resultado antes do aceite. Trate falha/lacuna com correção focada e nova revisão pertinente. Não execute operações destrutivas ou publique sem as autorizações aplicáveis. Se um perfil/modelo estiver indisponível, registre bloqueio do aceite crítico, sem simulá-lo. O orquestrador não troca seu próprio modelo automaticamente; o seletor da sessão controla o principal, os perfis TOML controlam os subagentes. Use Max apenas se necessário e autorizado pelo usuário; não lance agentes paralelos por ritual. Retorne resumos com critérios, comandos/exit codes e lacunas; não confunda escolha de modelo com prova de qualidade.

Implementação/diagnóstico por host: mso_host_monitoring_operator. Revisão comum: Luna High. Segurança, mounts/privilegios, TLS, dados, exposição, bootstrap/deploy: mso_host_monitoring_critical_reviewer.
