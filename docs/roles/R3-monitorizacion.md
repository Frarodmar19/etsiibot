# R3 · Monitorización

**Dedicación estimada:** unas 14 horas entre el 16 de noviembre y el 7 de diciembre (unas 3 horas por semana).

Te encargas de que podamos **ver** qué pasa en el sistema y de que nos **avise** cuando algo falla. Preparas los paneles de Grafana y las reglas de alertas que envían mensajes a Telegram. Cubre el criterio **M9 (monitorización y notificación)** y es lo que se verá en pantalla durante la demo de escalado y de caídas. Lo desarrollas todo en el **entorno local**; R1 lo lleva al clúster.

---

## Tus tareas

| ID | Tarea | Inicio | Antes de | Horas | Necesitas | Te esperan |
|---|---|---|---|---|---|---|
| T30 | Preparar el entorno y explorar las métricas | 16 nov | **19 nov** | 2 | T03 (R1) | T31, R2 |
| T31 | Dashboards de Grafana | 19 nov | **26 nov** | 5 | T30 | T32 |
| T32 | Reglas de alertas y avisos a Telegram | 25 nov | **30 nov** | 4 | T31, T20 (R2) | R1 (T10), T33 |
| T33 | Sección de la memoria: monitorización | 1 dic | **4 dic** | 2 | T32 | R6 (T63) |
| T34 | Capturas de los dashboards en el clúster real | 4 dic | **7 dic** | 1 | T10 (R1) | — |

**Con quién te coordinas:**
- **R1:** te da el entorno local (T03), integra tu trabajo en el clúster (T10) y te dirá los nombres reales de los *jobs* de Prometheus.
- **R2:** te pasa en privado el token del bot de pruebas y el ID del grupo de pruebas (T20). Usará tu `metricas.md` para su comando `/estado`.
- **R4:** su manual de operación enlazará cada alerta tuya con qué hacer cuando salta.
- **R5:** usará tus dashboards para medir y grabar las pruebas.

---

## Antes de empezar

1. Lee [proyecto.md](../proyecto.md), sobre todo las secciones 3, 4 y 8.
2. Instala **Docker Desktop** y arranca el entorno local siguiendo `local/README.md`.
3. Si no conoces Grafana, mira el tutorial oficial [Get started with Grafana and Prometheus](https://grafana.com/docs/grafana/latest/getting-started/get-started-grafana-prometheus/) (unos 20 minutos).

### Conceptos que necesitas

- **Métrica:** un número que se mide cada pocos segundos. Por ejemplo, cuántos trabajos hay en la cola.
- **Prometheus:** cada 15-30 segundos pregunta a cada servicio por sus métricas (lo llama *scrape*) y las guarda. Cada servicio vigilado es un *target* y pertenece a un *job*.
- **PromQL:** el lenguaje de consultas de Prometheus. Ejemplos:
  - `n8n_scaling_mode_queue_jobs_waiting`: valor actual de trabajos en espera.
  - `rate(n8n_scaling_mode_queue_jobs_completed[5m])`: trabajos completados por segundo en los últimos 5 minutos.
  - `up{job="n8n"}`: vale 1 si Prometheus llega al servicio y 0 si no.
- **Grafana:** se conecta a Prometheus y dibuja las consultas en paneles. Un **dashboard** es un conjunto de paneles.
- **Regla de alerta:** una consulta con una condición, por ejemplo "si `up{job="n8n"}` vale 0 durante 2 minutos". Prometheus la evalúa continuamente.
- **Alertmanager:** recibe las alertas de Prometheus, las agrupa y las envía (en nuestro caso, a Telegram).

### Direcciones del entorno local

| Servicio | URL |
|---|---|
| Prometheus | http://localhost:9090 |
| Grafana | http://localhost:3000 (usuario y contraseña en `local/README.md`) |
| Alertmanager | http://localhost:9093 |
| Métricas de n8n | http://localhost:5678/metrics |

---

## T30 · Preparar el entorno y explorar las métricas

1. Arranca el entorno local y crea un flujo cualquiera en n8n (http://localhost:5678) que se ejecute cada minuto, para que haya actividad.
2. Abre http://localhost:5678/metrics. Verás un texto largo con todas las métricas de n8n. Fíjate en las que empiezan por `n8n_`.
3. En Prometheus (http://localhost:9090):
   - **Status → Targets:** comprueba que todos los *targets* están en verde (`UP`).
   - **Graph:** escribe `n8n_` y mira las sugerencias. Prueba algunas.
4. Crea `monitorizacion/metricas.md` con una tabla:

   | Métrica | Qué mide | Tipo | Dónde la usaremos |
   |---|---|---|---|
   | `n8n_scaling_mode_queue_jobs_waiting` | Trabajos esperando en la cola | gauge | Panel de cola, alerta de cola acumulada, `/estado` |
   | … | … | … | … |

   Incluye como mínimo:
   - **n8n:** trabajos en espera, activos, completados y fallidos; uso de memoria y CPU del proceso.
   - **Nodos** (solo en el clúster, vienen de *node-exporter*): CPU, memoria y disco. Por ejemplo `node_cpu_seconds_total`, `node_memory_MemAvailable_bytes` y `node_filesystem_avail_bytes`.
   - **Kubernetes** (solo en el clúster, vienen de *kube-state-metrics*): nodos *Ready* (`kube_node_status_condition`), réplicas disponibles (`kube_deployment_status_replicas_available`) y reinicios de pods (`kube_pod_container_status_restarts_total`).
   - **PostgreSQL** (solo en el clúster, vienen de CloudNativePG): estado, conexiones y retraso de la réplica. Las que empiezan por `cnpg_`.

   Los nombres exactos de las métricas de n8n **cópialos de `/metrics`**, no de esta guía ni de una IA: cambian entre versiones.
5. Avisa a **R2** de que el fichero está listo: lo necesita para `/estado`.

**Hecho cuando:** `metricas.md` está subido con las métricas reales comprobadas.

---

## T31 · Dashboards de Grafana

### Qué dashboards

| Dashboard | Fichero | Cómo |
|---|---|---|
| **ETSIIBot · n8n** | `n8n.json` | **Hecho por ti desde cero.** Es el más importante y suma en innovación (M12) |
| **ETSIIBot · Clúster** | `cluster.json` | Hecho por ti: resumen de nodos y pods |
| **PostgreSQL** | `postgres.json` | Importa el dashboard oficial de CloudNativePG (está en grafana.com y en el repositorio de CloudNativePG) y adáptalo si hace falta |

El clúster ya traerá además los dashboards estándar de Kubernetes de kube-prometheus-stack; no hace falta rehacerlos.

### ETSIIBot · n8n

| Panel | Tipo | Consulta orientativa |
|---|---|---|
| Trabajos en cola | *Stat* + *Time series* | `sum(n8n_scaling_mode_queue_jobs_waiting)` |
| Trabajos en ejecución | *Stat* | `sum(n8n_scaling_mode_queue_jobs_active)` |
| Completados por minuto | *Time series* | `sum(rate(n8n_scaling_mode_queue_jobs_completed[1m])) * 60` |
| Fallidos por minuto | *Time series* (en rojo) | `sum(rate(n8n_scaling_mode_queue_jobs_failed[1m])) * 60` |
| Workers disponibles | *Stat* + *Time series* | `sum(kube_deployment_status_replicas_available{deployment="n8n-worker"})` |
| Memoria por proceso de n8n | *Time series* | Según la métrica de memoria que encuentres en T30 |

El panel **Workers disponibles** junto a **Trabajos en cola** es el que demuestra el escalado: cuando sube la cola, suben los workers. Ponlos uno al lado del otro, arriba y bien grandes.

### ETSIIBot · Clúster

| Panel | Consulta orientativa |
|---|---|
| Nodos *Ready* | `sum(kube_node_status_condition{condition="Ready",status="true"})` |
| CPU por nodo (%) | `100 * (1 - avg by (instance) (rate(node_cpu_seconds_total{mode="idle"}[5m])))` |
| Memoria por nodo (%) | `100 * (1 - node_memory_MemAvailable_bytes / node_memory_MemTotal_bytes)` |
| Disco libre por nodo (%) | `100 * node_filesystem_avail_bytes{mountpoint="/"} / node_filesystem_size_bytes{mountpoint="/"}` |
| Reinicios de pods (1 h) | `sum by (pod) (increase(kube_pod_container_status_restarts_total[1h])) > 0` |
| Pods por nodo | `count by (node) (kube_pod_info)` |

### Cómo hacerlo

1. En Grafana: **Dashboards → New → New dashboard → Add visualization**, elige el origen de datos **Prometheus** y escribe la consulta.
2. Pon título y unidades a cada panel (*Standard options → Unit*).
3. Organiza: lo más importante arriba; usa *Rows* para agrupar.
4. Muchas consultas no tendrán datos en local (las de nodos, Kubernetes y PostgreSQL). Déjalas igual: funcionarán en el clúster. Comprueba en local solo las de n8n.
5. **Exporta:** icono de compartir → **Export** → **Export as JSON**, con la opción *Export for sharing externally* **desactivada**. Así el dashboard apunta al origen de datos con `uid: prometheus`, que es el que existe tanto en local como en el clúster.
6. Guarda los ficheros en `monitorizacion/dashboards/` y súbelos con un *pull request* (rama `T31-dashboards`).

**Hecho cuando:** los tres dashboards están exportados y los paneles de n8n muestran datos en local.

---

## T32 · Reglas de alertas y avisos a Telegram

### Reglas: `monitorizacion/alertas/reglas.yml`

Formato estándar de Prometheus. R1 lo envolverá en un `PrometheusRule` para el clúster, sin tocar tu contenido.

```yaml
groups:
  - name: etsiibot
    rules:
      - alert: N8nNoResponde
        expr: up{job="n8n"} == 0
        for: 2m
        labels:
          severity: critical
        annotations:
          summary: "n8n no responde"
          description: "Prometheus no puede leer las métricas de {{ $labels.instance }} desde hace 2 minutos."
```

Alertas mínimas:

| Alerta | Condición orientativa | Gravedad | En local |
|---|---|---|---|
| `N8nNoResponde` | `up` del *job* de n8n a 0 durante 2 min | critical | ✅ |
| `ColaAcumulada` | Más de 50 trabajos en espera durante 5 min | warning | ✅ |
| `EjecucionesFallidas` | Más de 5 fallos en 15 min | warning | ✅ |
| `NodoNoDisponible` | Un nodo no *Ready* durante 2 min | critical | ❌ solo clúster |
| `PodReiniciandose` | Más de 3 reinicios de un pod en 15 min | warning | ❌ solo clúster |
| `MemoriaAlta` | Memoria de un nodo por encima del 90 % durante 10 min | warning | ❌ solo clúster |
| `DiscoCasiLleno` | Menos del 15 % libre en un nodo | warning | ❌ solo clúster |
| `PostgresSinReplica` | CloudNativePG con menos de 2 instancias listas durante 5 min | critical | ❌ solo clúster |

- El nombre del *job* de n8n compruébalo en **Status → Targets**. En el clúster será otro: R1 te lo dirá en T10.
- Usa `for:` siempre, para que un fallo de un segundo no genere una alerta.
- Escribe `summary` y `description` en castellano y que se entiendan sin saber nada: es lo que llegará al móvil.

### Alertmanager: `monitorizacion/alertmanager.yml`

```yaml
route:
  receiver: telegram
  group_by: [alertname]
  group_wait: 30s
  group_interval: 5m
  repeat_interval: 4h
receivers:
  - name: telegram
    telegram_configs:
      - bot_token: "<TOKEN_DEL_BOT>"
        chat_id: <ID_DEL_GRUPO>
        parse_mode: HTML
        send_resolved: true
```

- En el repositorio, **siempre con los marcadores** `<TOKEN_DEL_BOT>` y `<ID_DEL_GRUPO>`. En tu `local/.env` o en una copia local sin subir pones los del bot de pruebas que te pasó R2.
- `send_resolved: true` hace que también avise cuando el problema se arregla. En la demo queda muy bien.
- Opcional: una plantilla de mensaje propia, más bonita, con emoji según la gravedad.

### Cómo probarlo

1. Añade temporalmente una regla que siempre salta:
   ```yaml
   - alert: AlertaDePrueba
     expr: vector(1)
     for: 0m
     labels:
       severity: warning
     annotations:
       summary: "Alerta de prueba"
   ```
   Recarga Prometheus y comprueba que llega al grupo de pruebas. Después **quítala**.
2. Prueba real: para el worker con `docker compose stop n8n-worker`, lanza ejecuciones y espera a `ColaAcumulada`. Vuelve a arrancarlo y comprueba que llega el aviso de "resuelto".
3. En Prometheus, **Alerts** muestra el estado de cada regla (*inactive*, *pending*, *firing*).

**Hecho cuando:** una alerta provocada a propósito llega al grupo de Telegram y R1 aprueba el *pull request* (rama `T32-alertas`).

---

## T33 · Sección de la memoria: monitorización

En el documento maestro de Teams, sección **7.1 Monitorización y notificación**. Entre 2 y 3 páginas.

1. **Qué se monitoriza y por qué:** n8n, nodos, Kubernetes y PostgreSQL.
2. **Cómo funciona:** Prometheus recoge métricas de cada servicio, Grafana las muestra y Alertmanager notifica. Un diagrama sencillo ayuda.
3. **Dashboards:** una captura de cada uno y qué se ve en ella.
4. **Alertas:** tabla con alerta, condición, umbral y por qué ese umbral.
5. **Notificación:** cómo llegan los avisos a Telegram, con una captura de una alerta y de su "resuelto".

Para empezar usa capturas locales; en T34 las cambias por las del clúster.

---

## T34 · Capturas en el clúster real

Cuando R1 termine T10, desde el escritorio de nodo-6 (consola de Proxmox):

1. Abre cada dashboard con datos reales; mejor durante una prueba de carga de R5.
2. Haz capturas a buena resolución.
3. Guárdalas en `pruebas/evidencias/monitorizacion/` con nombres como `dashboard-n8n-carga.png`.
4. Sustitúyelas en tu sección de la memoria.

---

## Problemas frecuentes

| Problema | Solución |
|---|---|
| Un *target* aparece en rojo | El servicio está parado o el puerto es incorrecto. Mira el error que muestra la página *Targets* |
| Un panel dice *No data* | La consulta no devuelve nada: pruébala en Prometheus (*Graph*). En local, las métricas de Kubernetes no existen |
| La alerta no llega a Telegram | Mira los logs (`docker compose logs alertmanager`). Lo habitual: token mal copiado o `chat_id` sin el signo menos |
| El dashboard importado no muestra nada en otro Grafana | Se exportó con *Export for sharing externally*. Vuelve a exportarlo sin esa opción |

## Preguntas que te pueden hacer en la defensa

- ¿Qué diferencia hay entre Prometheus y Grafana?
- ¿Cómo sabe Prometheus qué servicios vigilar?
- ¿Por qué esos umbrales en las alertas?
- ¿Qué pasa si se cae el propio nodo de monitorización?
- ¿Cómo se ve en los paneles que el escalado funciona?
