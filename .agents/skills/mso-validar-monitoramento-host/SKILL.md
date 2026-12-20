---
name: mso-validar-monitoramento-host
description: Valida a configuração Prometheus, exporters e Grafana de um host MSO. Não inicia infraestrutura nem se aplica à central privada.
---

# Validar monitoramento por host

1. Abra o [aceite por host](../../../README.md#evidência-antes-de-liberar-um-host). Separe coleta do SO, cAdvisor e MariaDB: um scrape bem-sucedido não prova que o banco está acessível. Não declare PostgreSQL monitorado.
2. Rode `python3 tests/check_compose.py`. Só prova que o Compose renderizado satisfaz as restrições documentadas; sem subir, não atribua evidência ao host real, à autenticação ou aos dashboards.
3. Se houver laboratório solicitado e isolado, confira scrape `up`, dados recentes e `mysql_up`; verifique consulta no Grafana com conta fictícia e só simule falha/retorno de uma dependência descartável. Não pare serviços reais.
4. Registre ambiente, revisão, artefato/digests, comando, resultado e cenários não verificados. Guarde teste de regressão quando corrigir falha. Não publique o ambiente para obter evidência.
