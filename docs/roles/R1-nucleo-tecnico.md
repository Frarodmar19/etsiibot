# R1 · Núcleo técnico

**Responsable:** Francisco Javier Rodríguez Martín
**Dedicación estimada:** unas 53 horas entre el 11 de noviembre y el 11 de diciembre.

Eres el responsable técnico del proyecto: montas el clúster y los servicios principales, integras lo que desarrollan R2, R3, R4 y R5, y produces las notas técnicas de las que sale la parte técnica de la memoria y la presentación. También eres el revisor de todos los *pull requests*.

---

## Tus tareas

| ID | Tarea | Inicio | Antes de | Horas | Necesitas | Te esperan |
|---|---|---|---|---|---|---|
| T01 | Crear el repositorio, la estructura y el tablero | 11 nov | 13 nov | 3 | — | Todos |
| T02 | Reunión de arranque y asignación de roles | 12 nov | 14 nov | 1 | T01 | Todos |
| T03 | Entorno local de desarrollo para el equipo | 12 nov | 16 nov | 4 | T01 | R2, R3, R4, R5 |
| T04 | Rol de Ansible para K3s en alta disponibilidad | 15 nov | 22 nov | 6 | T01 | T06 |
| T05 | Verificar las MVs y preparar el inventario | 16 nov | 22 nov | 1 | T01 + profesor | T06 |
| T06 | Desplegar K3s y Longhorn en el Proxmox | 21 nov | 25 nov | 5 | T04, T05, T40 (R4) | T07, T08, T10 |
| T07 | Notas técnicas (borrador) | 24 nov | 27 nov | 2 | T06 | R6, R7, R8 |
| T08 | PostgreSQL HA y Redis | 24 nov | 28 nov | 5 | T06 | T09 |
| T09 | n8n en modo cola en el clúster | 26 nov | 1 dic | 6 | T08 | T11, T12, R4 |
| T10 | Monitorización en el clúster y acceso gráfico | 28 nov | 3 dic | 5 | T06, T32 (R3) | R3, R5 |
| T11 | Escalado con KEDA | 1 dic | 3 dic | 3 | T09 | R5 |
| T12 | Integrar los flujos del bot | 1 dic | 4 dic | 3 | T09, T23 (R2) | R5 |
| T13 | Notas técnicas (final) | 3 dic | 5 dic | 3 | T07, T10, T11, T12 | R6, R8 |
| T14 | Sesión explicativa para el grupo | 5 dic | 7 dic | 1,5 | T13 | — |
| T15 | Revisión técnica de las diapositivas | 7 dic | 8 dic | 1 | T82 (R8) | R8 |
| T16 | Revisión técnica de la memoria | 10 dic | 11 dic | 2 | T63 (R6) | R6 |
| T17 | Versión final del repositorio | 9 dic | 11 dic | 2 | T42, T43 (R4), T53 (R5) | R6 |

Además participas en **T42** (restauración con R4) y **T53** (sesión de pruebas con R5), y en la **revisión de los pull requests** de R2, R3, R4 y R5.

**Tu cadena crítica:** T04 → T06 → T08 → T09 → T11/T12 → T53. Si algo de esto se retrasa, se retrasan las pruebas, la demo y el vídeo. Prioriza esto sobre todo lo demás.

---

## Decisiones de diseño que conviene fijar desde el principio

| Tema | Decisión | Motivo |
|---|---|---|
| Despliegue de aplicaciones | Ansible también despliega lo de Kubernetes (`kubernetes.core.helm` y `kubernetes.core.k8s`), lanzado desde nodo-1 | Un único comando levanta todo (M8) |
| Etiquetas de nodos | `etsiibot/rol=control` (nodo-1), `datos` (nodo-2 y 3), `workers` (nodo-4 y 5), `monitorizacion` (nodo-6) | Colocar cada carga donde dice el diseño con `nodeSelector` o afinidad |
| Namespaces | `etsiibot` (n8n, Redis, PostgreSQL), `monitoring`, `longhorn-system`, `keda`, `cnpg-system` | Separación clara |
| Almacenamiento de PostgreSQL | `local-path`, no Longhorn | CloudNativePG ya replica a nivel de base de datos; replicar también el disco duplica escrituras sin ganar nada |
| Almacenamiento de Redis | Longhorn | Redis es una sola instancia: con Longhorn puede reiniciarse en otro nodo sin perder la cola |
| Redis | `StatefulSet` propio con `redis:7-alpine` y `appendonly yes` | Las imágenes de Bitnami cambiaron de condiciones en 2025; mejor algo simple y controlado |
| n8n | Manifiestos propios con Kustomize | Control total del modo cola y más mérito en innovación (M12) |
| Versiones | Fijar versiones exactas de K3s, n8n, charts y operadores | Reproducibilidad |
| Secretos | Variables en un `.env` local (fuera del repo) que Ansible convierte en `Secret` de Kubernetes | Nada sensible en Git |
| Variables de los flujos | `N8N_BLOCK_ENV_ACCESS_IN_NODE=false` y variables `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`, `PROMETHEUS_URL`, `CALENDARIO_ICS_URL`, `N8N_WEBHOOK_CARGA_URL` | R2 usa `$env` en los flujos y el mismo JSON funciona en local y en el clúster. Las variables personalizadas de n8n son de pago |
| Zona horaria | `GENERIC_TIMEZONE=Europe/Madrid` y `TZ=Europe/Madrid` | Los avisos de entregas dependen de la hora |
| Retención de ejecuciones | `EXECUTIONS_DATA_PRUNE=true`, `EXECUTIONS_DATA_MAX_AGE=72` | El polling del bot genera muchas ejecuciones |

Apunta estas decisiones en las notas técnicas (T07): son material directo para la memoria.

---

## T01 · Crear el repositorio, la estructura y el tablero

1. Crea el repositorio **privado** `etsiibot` en tu cuenta y sube el contenido de este paquete.
2. En **Settings**:
   - Activa **Issues** y **Discussions**.
   - **Collaborators** → invita a los 7 compañeros cuando te pasen su usuario.
   - Si tienes GitHub Pro (gratis con el GitHub Student Developer Pack), en **Branches** crea una regla para `main` que exija *pull request*. Si no, simplemente acordad que nadie sube a `main`.
3. Da permisos de proyectos a la CLI de GitHub: `gh auth refresh -s project`.
4. Rellena `planificacion/usuarios.json` con los usuarios de GitHub de cada rol (puedes dejarlo vacío y asignar después a mano).
5. Ejecuta el script:
   ```bash
   python scripts/crear_tablero.py --repo Froddes/etsiibot --usuarios planificacion/usuarios.json
   ```
   Primero puedes probar con `--dry-run` para ver qué haría. El script crea las etiquetas, los hitos, los 55 issues con sus dependencias y el proyecto **ETSIIBot · Seguimiento** con los campos `Rol`, `Inicio`, `Fecha límite` y `Esfuerzo (h)`. Si se corta a medias, vuelve a lanzarlo: guarda lo creado en `.tablero-estado.json` y no duplica nada.
6. En el proyecto, crea las vistas a mano (la API no permite crearlas):
   - **Tablero:** *Board*, columnas por `Status`.
   - **Línea temporal:** *Roadmap*, fechas `Inicio` → `Fecha límite`, agrupado por `Rol`.
   - **Mis tareas:** *Table* con el filtro `assignee:@me`.
   - **Por rol:** *Table* agrupada por `Rol` y ordenada por `Fecha límite`.
7. En **Workflows** del proyecto, comprueba que están activos *Item closed → Done* y *Pull request merged → Done*.

**Hecho cuando:** los 8 tenéis acceso y el tablero muestra todas las tareas con fechas.

## T02 · Reunión de arranque

Llamada de 30-45 minutos. Orden del día:

1. El proyecto en 10 minutos con [proyecto.md](../proyecto.md), sobre todo la analogía del restaurante.
2. Los roles y la carga de cada uno ([planificacion.md](../planificacion.md)). Que cada uno elija rol.
3. Cómo se trabaja ([como-trabajamos.md](../como-trabajamos.md)): tablero, *pull requests*, carpeta de Teams, secretos.
4. Usuarios de GitHub: que te los pasen al acabar.

Después, asigna a cada uno sus issues (o vuelve a ejecutar el script con `usuarios.json` completo).

## T03 · Entorno local de desarrollo

Es lo que desbloquea a R2, R3, R4 y R5. Cuanto antes, mejor.

### `local/docker-compose.yml`

| Servicio | Imagen | Puerto | Notas |
|---|---|---|---|
| `postgres` | `postgres:16` | — | Base de datos `n8n` |
| `redis` | `redis:7-alpine` | — | `appendonly yes` |
| `n8n-main` | `n8nio/n8n:<versión>` | 5678 | `N8N_DISABLE_PRODUCTION_MAIN_PROCESS=true` |
| `n8n-webhook` | misma | 5679 → 5678 | `command: webhook` |
| `n8n-worker` | misma | — | `command: worker --concurrency=5`, 2 réplicas |
| `prometheus` | `prom/prometheus` | 9090 | Scrape de n8n main y workers, reglas de `monitorizacion/alertas/` y envío a Alertmanager |
| `alertmanager` | `prom/alertmanager` | 9093 | Lee `monitorizacion/alertmanager.yml` |
| `grafana` | `grafana/grafana` | 3000 | Datasource aprovisionado con `uid: prometheus` (el mismo que usa kube-prometheus-stack, para que los dashboards exportados sirvan en los dos sitios) y carga de `monitorizacion/dashboards/` |

Variables comunes de n8n en un `local/.env.example` (y `.env` en `.gitignore`):

```
EXECUTIONS_MODE=queue
QUEUE_BULL_REDIS_HOST=redis
QUEUE_HEALTH_CHECK_ACTIVE=true
DB_TYPE=postgresdb
DB_POSTGRESDB_HOST=postgres
DB_POSTGRESDB_DATABASE=n8n
DB_POSTGRESDB_USER=n8n
DB_POSTGRESDB_PASSWORD=
N8N_ENCRYPTION_KEY=
N8N_METRICS=true
N8N_METRICS_INCLUDE_QUEUE_METRICS=true
N8N_BLOCK_ENV_ACCESS_IN_NODE=false
GENERIC_TIMEZONE=Europe/Madrid
TZ=Europe/Madrid
EXECUTIONS_DATA_PRUNE=true
EXECUTIONS_DATA_MAX_AGE=72
TELEGRAM_BOT_TOKEN=
TELEGRAM_CHAT_ID=
PROMETHEUS_URL=http://prometheus:9090
CALENDARIO_ICS_URL=
N8N_WEBHOOK_CARGA_URL=http://n8n-webhook:5678/webhook/carga
```

### `local/Vagrantfile`

- Una VM `base-test` (Ubuntu 24.04, 2 GB) con el aprovisionador `ansible_local` ejecutando `ansible/pruebas-base.yml`. Así R4 prueba el rol base desde Windows sin instalar Ansible: Vagrant lo instala dentro de la VM.
- Tres VMs `k3s-1..3` para que tú pruebes el rol de K3s con alta disponibilidad (unos 6 GB de RAM en total).

### `local/README.md`

Requisitos (Docker Desktop; VirtualBox y Vagrant solo para R4), cómo arrancar (`cp .env.example .env`, rellenar, `docker compose up -d`), URLs (n8n en `localhost:5678`, webhooks en `localhost:5679`, Prometheus en `9090`, Grafana en `3000`, Alertmanager en `9093`) y cómo pararlo y borrar datos.

**Hecho cuando:** un compañero sin experiencia levanta el entorno siguiendo el README.

## T04 · Rol de Ansible para K3s

Estructura propuesta:

```
ansible/
├── ansible.cfg
├── site.yml                 base → k3s → apps
├── pruebas-base.yml         solo el rol base, para Vagrant
├── inventario/
│   ├── vagrant.yml
│   └── proxmox.yml
├── group_vars/all.yml       versión de K3s, token (desde .env), etiquetas de nodos
└── roles/
    ├── base/                (R4)
    ├── k3s_servidor/
    ├── k3s_agente/
    └── apps/                Helm y manifiestos desde nodo-1
```

Puntos clave:

- Instalación con el script oficial y `INSTALL_K3S_VERSION` fijada.
- Configuración en `/etc/rancher/k3s/config.yaml` generada con plantilla:
  - Primer servidor con `cluster-init: true`.
  - El resto de servidores con `server: https://nodo-1:6443`.
  - Agentes con `K3S_URL` y el mismo token.
  - `node-label` con `etsiibot/rol=...`.
  - `write-kubeconfig-mode: "0644"` en los servidores.
  - Valora `disable: [traefik]`: no hay tráfico entrante y ahorras recursos.
- Espera a que el primer servidor esté listo antes de unir el resto (`wait_for` al puerto 6443).
- Idempotente: si K3s ya está instalado con esa versión, no se reinstala.

**Hecho cuando:** en Vagrant, `ansible-playbook site.yml` deja los nodos `Ready` y una segunda ejecución no cambia nada.

## T05 · Verificar las MVs y preparar el inventario

Cuando Daniel entregue las MVs, desde la consola de cada una:

1. Recursos: `nproc`, `free -h`, `df -h`.
2. Red: `ip a` (anota las IPs), `ping` entre nodos y salida a internet con `curl -I https://api.telegram.org` y `curl -I https://ghcr.io`.
3. En nodo-1:
   - `sudo apt install -y ansible git python3-kubernetes`
   - `ssh-keygen -t ed25519`
   - `ssh-copy-id usuario@nodo-X` para cada nodo.
4. Acceso al repo privado desde nodo-1: crea una **deploy key de solo lectura** (*Settings → Deploy keys*) con la clave pública de nodo-1 y clona por SSH.
5. Rellena `ansible/inventario/proxmox.yml` con IPs, grupos `servidores` y `agentes` y etiquetas.

**Hecho cuando:** `ansible all -m ping` responde en los 6.

Si las MVs llegan tarde, sigue con T04 y T08-T09 en Vagrant: el código es el mismo.

## T06 · Desplegar K3s y Longhorn

1. `ansible-playbook -i inventario/proxmox.yml site.yml --tags base,k3s`
2. `kubectl get nodes -o wide`: 6 nodos `Ready` con sus etiquetas.
3. Instala Helm en nodo-1.
4. Longhorn con Helm (`longhorn/longhorn`, namespace `longhorn-system`). Valores en `k8s/longhorn/values.yaml`:
   - `defaultSettings.defaultReplicaCount: 2` (los discos son pequeños).
   - Longhorn como `StorageClass` por defecto, quitando esa marca a `local-path`.
5. Prueba: un PVC de 1 Gi con un pod que escribe; comprueba las réplicas en la interfaz o con `kubectl -n longhorn-system get replicas.longhorn.io`.

El rol base de R4 ya instala `open-iscsi` y `nfs-common` y evita el conflicto con `multipathd`. Si Longhorn falla al montar volúmenes, revisa eso primero.

## T07 y T13 · Notas técnicas

Son la pieza que permite a R6, R7 y R8 escribir la parte técnica sin saber Kubernetes. Escríbelas para alguien que no ha montado nada.

`docs/notas-tecnicas.md`:

1. **Arquitectura real:** qué corre en cada nodo, con el diagrama actualizado.
2. **Versiones:** tabla de componentes y versiones exactas.
3. **Decisiones:** para cada una, qué se decidió, qué alternativas había y por qué (la tabla de arriba es el punto de partida).
4. **Despliegue:** cómo se lanza todo y qué hace cada rol de Ansible o cada chart de Helm.
5. **Alta disponibilidad:** qué pasa cuando cae cada pieza, componente por componente.
6. **Escalado:** cómo funciona KEDA aquí, con parámetros y valores.
7. **Monitorización:** qué se recoge y de dónde (completa con lo de R3).
8. **Limitaciones y trabajo futuro.**
9. **Fragmentos de configuración** para la memoria: cortos y representativos.

Borrador (T07) con 1-4 y lo que haya. Final (T13) con todo.

## T08 · PostgreSQL HA y Redis

### PostgreSQL con CloudNativePG

1. Operador con Helm (`cnpg/cloudnative-pg`, namespace `cnpg-system`).
2. Un `Cluster` llamado `pg-n8n` en `k8s/postgres/cluster.yaml`:
   - `instances: 2` y `storage.storageClass: local-path`.
   - `affinity.enablePodAntiAffinity: true` con `topologyKey: kubernetes.io/hostname`, y `nodeSelector` con `etsiibot/rol: datos`.
   - `bootstrap.initdb` con base de datos `n8n` y propietario `n8n`. Genera el secreto `pg-n8n-app`, que usan n8n y los backups de R4.
   - `monitoring.enablePodMonitor: true` cuando exista kube-prometheus-stack (T10).
3. Servicios: `pg-n8n-rw` (primario, el que usa n8n) y `pg-n8n-ro`.
4. Instala el plugin `kubectl cnpg` para ver el estado: `kubectl cnpg status pg-n8n -n etsiibot`.
5. Prueba el failover: borra el pod primario y mide cuánto tarda la réplica en ser primaria.

### Redis

`StatefulSet` con una réplica, `redis:7-alpine`, `--appendonly yes`, PVC de 1 Gi en Longhorn y `Service` `redis`. Sin contraseña dentro del clúster es aceptable para el trabajo; si te sobra tiempo, añade `requirepass` y `QUEUE_BULL_REDIS_PASSWORD`.

**Hecho cuando:** el failover funciona y `redis-cli PING` responde desde otro pod.

## T09 · n8n en modo cola en el clúster

`k8s/n8n/` con Kustomize:

| Recurso | Detalles |
|---|---|
| `Secret n8n-secretos` | `N8N_ENCRYPTION_KEY`, `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`, `CALENDARIO_ICS_URL` (creado por Ansible desde `.env`) |
| `ConfigMap n8n-config` | Variables comunes (las de T03), con `DB_POSTGRESDB_HOST=pg-n8n-rw`, `QUEUE_BULL_REDIS_HOST=redis`, `PROMETHEUS_URL` del servicio de kube-prometheus-stack y `N8N_WEBHOOK_CARGA_URL=http://n8n-webhook.etsiibot.svc:5678/webhook/carga` |
| `Deployment n8n-main` | 1 réplica, `strategy: Recreate`, `N8N_DISABLE_PRODUCTION_MAIN_PROCESS=true`, en nodo-1 |
| `Deployment n8n-webhook` | 2 réplicas, `command: ["n8n", "webhook"]`, en nodos `workers` |
| `Deployment n8n-worker` | `command: ["n8n", "worker", "--concurrency=5"]`, réplicas gestionadas por KEDA, `topologySpreadConstraints` entre nodos `workers` |
| `Service` | `n8n-main` y `n8n-webhook` en el puerto 5678 |
| Sondas | `readinessProbe` a `/healthz/readiness` y `livenessProbe` a `/healthz` (activadas por `QUEUE_HEALTH_CHECK_ACTIVE`) |
| `ServiceMonitor` | Para main y workers, en `/metrics` (tras T10) |

La contraseña de PostgreSQL sale del secreto `pg-n8n-app` (`valueFrom.secretKeyRef`). **La misma `N8N_ENCRYPTION_KEY` en todos los procesos**; si no, los workers no pueden descifrar las credenciales.

Acceso al editor: desde el escritorio de nodo-6 (T10) con `kubectl port-forward svc/n8n-main 5678 -n etsiibot`.

**Hecho cuando:** un flujo de prueba se ejecuta en un worker (se ve en sus logs) y `/metrics` responde.

## T10 · Monitorización en el clúster y acceso gráfico

1. `kube-prometheus-stack` con Helm en `monitoring`, con `nodeSelector` a nodo-6. Valores en `k8s/monitorizacion/values.yaml`:
   - `prometheus.prometheusSpec.retention: 3d` y `retentionSize`.
   - `serviceMonitorSelectorNilUsesHelmValues: false` y `podMonitorSelectorNilUsesHelmValues: false`, para que recoja los monitores de n8n y CloudNativePG.
   - Alertmanager con la configuración de R3 (el token del bot desde un `Secret`).
   - Recursos limitados (4 GB en nodo-6 van justos).
2. Dashboards de R3 como `ConfigMap` con la etiqueta `grafana_dashboard: "1"` (Kustomize `configMapGenerator` sobre `monitorizacion/dashboards/`).
3. Reglas de R3 dentro de un `PrometheusRule` (su fichero ya tiene el formato `groups:`; solo hay que envolverlo).
4. **Acceso gráfico:** en nodo-6, un escritorio mínimo (`xfce4` o `openbox`) y Firefox. Desde la consola de Proxmox se ve el escritorio, y con `kubectl port-forward` se abren Grafana y el editor de n8n. Es lo que se usa para la demo. Si nodo-6 va corto de RAM, pide a Daniel que la suba a 6 GB.
5. Pasa a R2 la URL interna de Prometheus y a R3 los nombres reales de los `job`, para que ajusten consultas y reglas.

## T11 · Escalado con KEDA

1. KEDA con Helm (`kedacore/keda`, namespace `keda`).
2. `ScaledObject` en `k8s/keda/scaledobject-workers.yaml`:
   - `scaleTargetRef: n8n-worker`, `minReplicaCount: 1`, `maxReplicaCount: 6`, `pollingInterval: 5`, `cooldownPeriod: 60`.
   - Disparador `redis` con `address: redis.etsiibot.svc:6379`, `listName: bull:jobs:wait` y `listLength: "5"`.
3. **Comprueba el nombre de la lista** durante una carga: `redis-cli KEYS 'bull:*'` y `redis-cli LLEN bull:jobs:wait`. Si no coincide, ajústalo. Alternativa: disparador `prometheus` sobre la métrica de trabajos en espera de n8n.
4. Prueba con 200 ejecuciones y mira en Grafana cómo suben y bajan los workers.

## T12 · Integrar los flujos del bot

1. Copia los JSON de `n8n/flujos/` al pod: `kubectl cp`.
2. Importa **conservando los IDs**, para que los subflujos sigan enlazados:
   ```bash
   kubectl exec -n etsiibot deploy/n8n-main -- n8n import:workflow --separate --input=/tmp/flujos
   ```
3. Crea en el editor la credencial **Telegram** con el nombre que indique R2 en `n8n/README.md`.
4. Activa los flujos y prueba los cuatro comandos desde el grupo de Telegram.

## T14 · Sesión explicativa

Una hora, grabada en Teams:

1. Recorrido por la arquitectura con el diagrama.
2. Demostración en vivo: nodos, pods, Grafana, bot.
3. Qué pasa si cae cada pieza.
4. Preguntas.

Objetivo: que cualquiera pueda responder lo básico en la defensa.

## T15 y T16 · Revisiones técnicas

Deja comentarios directamente en PowerPoint o Word en línea. Céntrate en errores técnicos y en afirmaciones que no se correspondan con lo montado. El estilo es cosa de R7 y R8.

## T17 · Versión final del repositorio

1. Repasa el README y el runbook de R4.
2. Comprueba un despliegue desde cero **en Vagrant**, no en el Proxmox: no rompas el entorno de la demo a dos días de la entrega.
3. Revisa que no hay secretos: `git log -p | grep -i token` y `git grep -i password`.
4. Crea la etiqueta: `git tag v1.0 && git push --tags`.
5. Genera el ZIP:
   ```bash
   git archive --format=zip -o entregables/scripts.zip v1.0 ansible k8s n8n monitorizacion backups pruebas local scripts README.md
   ```
6. Pásaselo a R6 para la entrega.

---

## Revisión de pull requests

- Revisa en menos de 48 horas; si no, el resto se bloquea.
- Comprueba que no hay secretos, que respeta la estructura de carpetas y que cumple el "Hecho cuando" del issue.
- Si hay que cambiar algo, comenta en líneas concretas y explica por qué. Para ellos también es aprendizaje.

## Seguimiento semanal (domingos, 15 minutos)

1. Vista **Línea temporal**: ¿alguna tarea pasada de fecha?
2. Issues con comentarios de bloqueo sin responder.
3. Si alguien va muy retrasado, habla con él o con ella antes de que afecte a otros.

## Preguntas que te pueden hacer en la defensa

- ¿Por qué K3s y no Kubernetes completo o Docker Swarm?
- ¿Qué pasa si cae el nodo donde está n8n main? ¿Y el de PostgreSQL? ¿Y Redis?
- ¿Por qué 3 nodos servidor? ¿Qué es el quórum de etcd?
- ¿Cómo decide KEDA cuántos workers poner?
- ¿Por qué PostgreSQL no usa Longhorn?
- ¿Cómo se gestionan los secretos?
- ¿Qué cambiaríais para producción?
