# Entorno local de desarrollo

Reproduce en tu ordenador el software del proyecto: **n8n en modo cola** (main, webhook y 2 workers), **Redis**, **PostgreSQL**, **Prometheus**, **Alertmanager** y **Grafana**. Sirve para desarrollar y probar sin tocar el clúster.

| Rol | Para qué lo usa |
|---|---|
| R2 | Desarrollar y probar los flujos del bot |
| R3 | Métricas, dashboards y alertas |
| R4 | Probar copias de seguridad y el rol base de Ansible (Vagrant) |
| R5 | Probar el script de carga con k6 |

## Estructura

```text
local/
├── docker-compose.yml          Todos los servicios
├── .env.example                Plantilla de variables (copiar a .env)
├── Vagrantfile                 VM para probar el rol base de Ansible (R4)
├── prometheus/
│   └── prometheus.yml          Qué se mide
├── alertmanager/
│   └── alertmanager.yml        Envío de alertas a Telegram
├── grafana/provisioning/       Origen de datos y carpeta de dashboards
└── secretos/                  Token del bot (NO se sube al repo)
```

Los dashboards se guardan en `monitorizacion/dashboards/` y aparecen solos en Grafana, en la carpeta **ETSIIBot**.

Las reglas de alerta se leen de `monitorizacion/alertas/reglas.yml`, las mismas que en el clúster.

## Primera vez

Requisito: **Docker Desktop** instalado y abierto.

Desde la carpeta `local/`:

1. Crea tu configuración a partir de la plantilla:
   ```powershell
   Copy-Item .env.example .env
   ```
2. Rellena en `.env` como mínimo:
   - `POSTGRES_PASSWORD`: la que quieras (solo para tu ordenador).
   - `N8N_ENCRYPTION_KEY`: genera una con
     ```powershell
     -join ((1..32) | ForEach-Object { '{0:x2}' -f (Get-Random -Maximum 256) })
     ```
   No las cambies después: PostgreSQL y las credenciales de n8n se quedan con las primeras.
3. Si vas a usar alertas, guarda el token del bot de pruebas (te lo pasan por privado):
   ```powershell
   New-Item -ItemType Directory -Force secretos
   [System.IO.File]::WriteAllText("$PWD\secretos\bot_token", "TOKEN")
   ```
4. Arranca:
   ```powershell
   docker compose up -d
   ```
5. Abre http://localhost:5678 y crea tu usuario de n8n (es local, cada uno el suyo).

> `.env` y `secretos/` **nunca se suben** al repositorio. Nunca escribas tokens ni contraseñas en ficheros del repo.

## Direcciones

| Servicio | URL |
|---|---|
| Editor de n8n | http://localhost:5678 |
| Webhooks de producción | http://localhost:5679/webhook/... |
| Prometheus | http://localhost:9090 (*Status → Targets* y *Alerts*) |
| Alertmanager | http://localhost:9093 |
| Grafana | http://localhost:3000 (`admin` / `admin` la primera vez) |
| Métricas de n8n | http://localhost:5678/metrics |

Desde dentro de Docker (por ejemplo, en un flujo de n8n) los servicios se llaman por su nombre: `http://prometheus:9090`, `http://n8n-webhook:5678/webhook/carga`, `redis`, `postgres`.

## Variables que pueden usar los flujos

En n8n se leen con `{{ $env.NOMBRE }}`: `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`, `CALENDARIO_ICS_URL`, `PROMETHEUS_URL` y `N8N_WEBHOOK_CARGA_URL`. En el clúster tendrán los mismos nombres.

## Comandos habituales

| Para… | Comando |
|---|---|
| Arrancar o aplicar cambios | `docker compose up -d` |
| Ver el estado | `docker compose ps` |
| Ver logs | `docker compose logs -f n8n-worker` |
| Recargar Prometheus tras cambiar reglas | `curl.exe -X POST http://localhost:9090/-/reload` |
| Reiniciar un servicio | `docker compose restart alertmanager` |
| Más workers | `docker compose up -d --scale n8n-worker=4` |
| Parar sin borrar datos | `docker compose down` |
| Parar y **borrar todos los datos** | `docker compose down -v` |

## Prueba de alertas (R3)

1. Para el main de n8n: `docker compose stop n8n-main`
2. En http://localhost:9090/alerts, `N8nNoResponde` pasa a *Pending* y, a los 2 minutos, a *Firing*.
3. Llega el aviso al grupo de pruebas de Telegram.
4. Arráncalo de nuevo: `docker compose start n8n-main`. Llega el aviso de resuelto.

## Prueba del rol base de Ansible (R4)

Requisitos: **VirtualBox** y **Vagrant**. Desde `local/`:

```powershell
vagrant up base-test          # crea la VM y aplica ansible/pruebas-base.yml
vagrant provision base-test   # segunda pasada: debe acabar con changed=0
vagrant ssh base-test         # entrar a comprobar
vagrant destroy -f base-test  # borrarla
```

## Problemas frecuentes

| Problema | Solución |
|---|---|
| `port is already allocated` | Otro programa usa ese puerto. Para Grafana, pon otro en `GRAFANA_PORT` del `.env` |
| n8n no arranca por la clave de cifrado | `N8N_ENCRYPTION_KEY` vacía o cambiada |
| Un *target* en rojo en Prometheus | Ese servicio está parado: `docker compose ps` |
| La alerta no llega a Telegram | `docker compose logs alertmanager`. Revisa el token en `secretos/bot_token` y que el bot está en el grupo |