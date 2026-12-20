# MSO Monitoring Stack

Este repositório contém a infraestrutura de monitoramento para os servidores da MSO (Produção, Homologação, etc.).

O objetivo desta stack é fornecer visibilidade total sobre:
- **Hardware do Host**: CPU, Memória, Disco, Rede.
- **Containers Docker**: Consumo de recursos por container, OOM Kills, tráfego de rede inter-container.
- **Banco de Dados**: Saúde do Postgree, conexões, queries lentas.

---

## 🚀 Como Iniciar (Quickstart)

Este monitoramento foi desenhado para ser "plug-and-play" em qualquer servidor que já utilize Docker e Traefik.

### 1. Preparação
Acesse o servidor e clone este repositório (ou copie os arquivos para uma pasta, ex: `/opt/mso-monitoring`).

### 2. Configuração
Crie o arquivo de variáveis de ambiente baseando-se no exemplo:

```bash
cp .env.example .env
```

Edite o arquivo `.env` com os dados do servidor específico:

- **GRAFANA_HOST**: O domínio onde o dashboard será acessado (ex: `grafana.meusistemaonline.app.br` para produção ou `hml-grafana...` para homologação).
- **GRAFANA_ADMIN_PASSWORD**: Defina a senha inicial do admin do Grafana.
- **MARIADB_DSN**: String de conexão com o banco de dados. **Importante**: O usuário do banco deve ter permissões de `PROCESS`, `REPLICATION CLIENT` e `SELECT`.

  > **💡 Dica: Criando o usuário no MariaDB**
  > Caso você ainda não tenha criado o usuário específico para o monitoramento, acesse seu banco de dados e execute os comandos abaixo:
  > ```sql
  > CREATE USER 'exporter'@'%' IDENTIFIED BY 'sua_senha_segura';
  > GRANT PROCESS, REPLICATION CLIENT, SELECT ON *.* TO 'exporter'@'%';
  > FLUSH PRIVILEGES;
  > ```

### 3. Execução
Suba a stack:

```bash
docker-compose up -d
```

### 4. Acesso
Acesse o endereço configurado em `GRAFANA_HOST`. O primeiro login será `admin` e a senha definida no `.env`.

---

## 🏗 Arquitetura e Decisões Técnicas

Adotamos uma abordagem de **Monitoramento Standalone (Independente)**.

### Por que Standalone?
Cada servidor possui sua própria instância completa de monitoramento (Prometheus + Grafana).
- **Resiliência**: Se a comunicação entre servidores falhar, o monitoramento local continua funcionando e guardando dados.
- **Segurança**: Não precisamos expor as portas de métricas (9100, 8080) para a internet pública, nem configurar VPNs complexas para um servidor central "olhar" para os outros.
- **Simplicidade**: O mesmo repositório serve para qualquer máquina, mudando apenas o `.env`.

### Segurança de Rede
A stack utiliza duas redes Docker:
1.  **`monitoring_net` (Interna)**: Onde todos os componentes conversam. É isolada do mundo externo. O Prometheus coleta dados dos exporters aqui.
2.  **`traefik_containers` (Pública/Externa)**: Apenas o **Grafana** (interface visual) se conecta a esta rede para ser exposto pelo Traefik. Ninguém acessa o banco de dados de métricas (Prometheus) diretamente da internet.

---

## 🧩 Componentes da Stack

Abaixo, a explicação de cada serviço escolhido e sua função no ecossistema:

### 1. Prometheus (`prometheus`)
**O "Coração"**.
- **Função**: É um banco de dados de séries temporais (TSDB). Ele vai ativamente até os outros serviços a cada 15 segundos (scrape) e pergunta: "Como você está?".
- **Configuração**: Usa o arquivo `prometheus.yml` para saber quem consultar. Retém dados por 15 dias.

### 2. Grafana (`grafana`)
**A "Face"**.
- **Função**: Lê os dados do Prometheus e desenha gráficos bonitos e dashboards. Também gerencia os alertas.
- **Configuração**: Fica atrás do Traefik via Labels.

### 3. Node Exporter (`node-exporter`)
**O "Médico do Servidor"**.
- **Função**: Coleta métricas do Sistema Operacional Linux (Host).
- **O que monitora**: Se a CPU do servidor está em 100%, se o disco está cheio, se a memória RAM física acabou.

### 4. cAdvisor (`cadvisor`)
**O "Médico do Docker"**.
- **Função**: Ferramenta do Google para monitorar containers.
- **Por que é essencial**: Ele nos diz quanto de RAM e CPU **cada container específico** está usando.
- **Uso Crítico**: É aqui que descobrimos se um container específico (ex: `fastmanager-api`) está vazando memória ou sendo "morto" pelo sistema (OOM Kill) durante processos pesados como a sincronização.

### 5. MySQLd Exporter (`mysqld-exporter`)
**O "Médico do Banco"**.
- **Função**: Conecta no MariaDB e extrai status interno.
- **Uso Crítico**: Monitora conexões abortadas (erros de rede/app), lentidão (slow queries) e uso do buffer. Ajuda a diferenciar se a lentidão é culpa do código ou do banco.

---

## 🛠 Diagnóstico de Problemas Comuns

Este sistema foi projetado pensando em diagnosticar falhas de sincronização e performance. Aqui estão algumas dicas do que procurar nos dashboards:

1.  **Sincronização Falhando?** Verifique no cAdvisor se o container da API teve picos de memória seguidos de uma queda abrupta (isso indica que o container caiu e reiniciou).
2.  **Sistema Lento?** Verifique o *Node Exporter* (CPU/IO Wait do Host) e o *MySQL Exporter* (Queries lentas ou Locks).
3.  **Erro de Conexão com Banco?** Verifique no *MySQL Exporter* a métrica `aborted_clients`.

---

## Evidência antes de liberar um host

Classifique cada critério: **comprovado** (evidência correspondente), **reprovado** (resultado divergente), **não verificado** (teste ausente ou prova insuficiente) ou **não se aplica** (com justificativa). Registre ambiente, revisão ou digest, comando/consulta, resultado esperado e observado e local da evidência sem segredos. Critério obrigatório sem prova bloqueia o aceite. Se corrigir falha, guarde o cenário original e o menor teste repetível, com a mesma entrada antes/depois; se não der, registre a limitação e um roteiro verificável.

| Frente | Critério de aceite |
| --- | --- |
| Arquivos e revisão | Passe o verificador estático abaixo. Registre separadamente a revisão validada, os digests das imagens realmente usadas e o que o host carrega. Como o Compose usa tags mutáveis, a tag sozinha não identifica o artefato. |
| Coleta por alvo | No próprio ambiente autorizado, consulte `up{job="node_exporter"}`, `up{job="cadvisor"}` e `up{job="mysqld_exporter"}`; confirme série recente representativa de cada componente no Prometheus. `up=1` comprova scrape, não acesso ao MariaDB; para o banco, confirme também `mysql_up=1` e uma métrica de status. O Compose não inclui coletor PostgreSQL. |
| Dashboard e rede | Valide login pelo Traefik e consulta atual do painel com conta de teste. Os exporters e o Prometheus não devem publicar portas no host nem entrar na rede externa do Traefik. Renderização sozinha não prova isolamento de rede em execução ou autenticação. |
| Falha e recuperação | Só em laboratório descartável com Docker Linux e MariaDB fictício: interrompa uma dependência por vez, observe o valor de `up` ou `mysql_up` esperado conforme a falha, mantenha as outras fontes e confirme retorno com dados novos, respeitando mais de um intervalo de scrape. Não simule falha parando serviço real. |

Cheque estática e localmente, sem iniciar serviços ou carregar o `.env` do usuário:

```bash
python3 tests/check_compose.py
```

O verificador usa Docker Compose para renderizar com parâmetros fictícios. Ele prova a configuração, não a coleta do host, o login ou a recuperação. O cAdvisor monta caminhos do host e usa `/dev/kmsg`; não inicie essa stack em estação pessoal ou em um daemon diferente só para aprovar o teste. A credencial padrão de exemplo não é válida como evidência de segurança.

## 📂 Estrutura de Arquivos

```
.
├── .env.example       # Exemplo de configurações (copie para .env)
├── .gitignore         # Ignora arquivos sensíveis
├── docker-compose.yml # Orquestração dos serviços
├── prometheus.yml     # Configuração de coleta do Prometheus
└── README.md          # Esta documentação
```
