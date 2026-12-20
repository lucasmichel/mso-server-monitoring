#!/usr/bin/env python3
"""Validação estática da stack por host; somente docker compose config."""
import json
import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
env = dict(os.environ, GRAFANA_HOST="grafana.fixture.invalid",
           GRAFANA_ADMIN_PASSWORD="fixture-somente-renderizacao",
           MARIADB_DSN="fixture:fixture@(host.docker.internal:3306)/")
run = subprocess.run(
    ["docker", "compose", "--project-name", "mso-host-config-fixture",
     "--env-file", os.devnull, "-f", str(ROOT / "docker-compose.yml"),
     "config", "--format", "json"],
    cwd=ROOT, env=env, text=True, capture_output=True, check=False,
)
if run.returncode:
    raise SystemExit("Compose não renderizou; verifique se o Docker Compose está disponível.")
cfg = json.loads(run.stdout)
services = cfg["services"]
desired = {"prometheus", "grafana", "node-exporter", "cadvisor", "mysqld-exporter"}
if not desired.issubset(services):
    raise SystemExit("Faltam serviços obrigatórios da topologia.")
for name, service in services.items():
    if service.get("ports") or service.get("network_mode"):
        raise SystemExit(f"{name}: porta publicada ou modo de rede direto não esperado.")
    networks = set(service.get("networks", {}))
    expected = {"monitoring_net", "traefik_containers"} if name == "grafana" else {"monitoring_net"}
    if networks != expected:
        raise SystemExit(f"{name}: redes fora do contrato da stack.")
grafana = services["grafana"]
if grafana.get("environment", {}).get("GF_USERS_ALLOW_SIGN_UP") != "false":
    raise SystemExit("Grafana não desativou cadastro público.")
if not cfg["networks"].get("traefik_containers", {}).get("external"):
    raise SystemExit("A rede compartilhada com Traefik não foi declarada externa.")
if grafana.get("labels", {}).get("traefik.http.routers.monitoramento-grafana.tls") != "true":
    raise SystemExit("O roteador de Grafana não exige TLS.")
print("Configuração válida: 5 serviços obrigatórios, sem portas publicadas, "
      "somente o Grafana na rede do Traefik, TLS e cadastro público desabilitado. "
      "Execução, métricas e autenticação não verificadas.")
