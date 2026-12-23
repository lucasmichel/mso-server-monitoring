# Instruções para agentes — Monitoramento por host MSO

- Defina o critério e a prova antes de editar. Consulte [o padrão local de aceite](README.md#evidência-antes-de-liberar-um-host). Verificação local ou CI não comprova artefato publicado nem revisão ativa.
- Use `mso-validar-monitoramento-host` para coleta ou aceite deste host. Teste primeiro o cenário afetado, depois o gate; registre regressões e checkpoints sem dados reais. Não promova só para obter evidência.
- Não leia, imprima ou versione valores de `.env`, senhas ou tokens; não apague volumes nem altere serviços ativos sem autorização.

A stack é autônoma por host com Prometheus e Grafana. Não presuma dependência nem operação da central `mso-observability`; não monte recursos do host em estação pessoal para testes.
