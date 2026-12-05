# Monitorización y alertas

Prometheus recoge métricas de los nodos, de Kubernetes, de n8n y de PostgreSQL. Grafana las muestra en dashboards y Alertmanager avisa al grupo de Telegram cuando algo falla. Las reglas y los dashboards son los mismos en el entorno local y en el clúster.

## Contenido

```text
monitorizacion/
├── alertas/reglas.yml           Reglas de alerta (única copia; la usan el entorno local y el clúster)
├── dashboards/                  Dashboards de Grafana: clúster, n8n y PostgreSQL
├── k8s/values.yaml              Configuración del chart kube-prometheus-stack en el clúster
├── k8s/extra.yaml               Qué lee Prometheus de n8n y PostgreSQL en el clúster
└── memoria-monitorizacion.md    Texto de esta parte para la memoria
```

La configuración de Alertmanager del entorno local está en `local/alertmanager/alertmanager.yml`; la del clúster, dentro de `k8s/values.yaml`.

## Alertas

| Alerta | Cuándo salta | Gravedad |
|---|---|---|
| `N8nNoResponde` | Prometheus no puede leer las métricas de n8n durante 2 min | crítica |
| `ColaAcumulada` | Más de 50 trabajos esperando en la cola durante 5 min | aviso |
| `EjecucionesFallidas` | Más de 5 ejecuciones fallidas en 15 min, mantenido 5 min | aviso |
| `NodoNoDisponible` | Algún nodo del clúster no está Ready durante 2 min | crítica |

Alertmanager manda un mensaje al grupo cuando salta la alerta ("🔴 Alerta en ETSIIBot") y otro cuando se resuelve ("✅ Resuelto"). El token del bot se lee de un fichero, nunca está escrito en la configuración.

`NodoNoDisponible` solo tiene sentido en el clúster: en local no hay nodos de Kubernetes.

## Dashboards

Aparecen solos en Grafana, en la carpeta **ETSIIBot**:

- **Clúster:** nodos listos, réplicas de workers, CPU, memoria y disco por nodo, pods por nodo y reinicios.
- **n8n:** trabajos en cola y en ejecución, completados y fallidos por minuto, memoria y event loop de cada proceso.
- **PostgreSQL:** instancias listas, conexiones, retraso de la réplica y tamaño de la base de datos.

Para cambiar un dashboard: edítalo en Grafana, expórtalo en JSON (*Share → Export*) y sustituye el fichero de `dashboards/`.

## En el clúster

Lo despliega el rol `plataforma` de Ansible con el chart **kube-prometheus-stack**:

- Prometheus y Alertmanager en nodo-6. Prometheus guarda 7 días.
- Grafana en `http://192.168.120.67:30300`, desde el navegador del escritorio de nodo-6.
- Las reglas de `alertas/reglas.yml` se cargan como un recurso `PrometheusRule` llamado `etsiibot`.

Comprobar que Prometheus tiene las reglas:

```bash
kubectl get prometheusrule -n monitorizacion
```

## En local

Ver `local/README.md`. Para probar una alerta:

1. Para el main de n8n: `docker compose stop n8n-main`
2. En http://localhost:9090/alerts, `N8nNoResponde` pasa a *Pending* y, a los 2 minutos, a *Firing*.
3. Llega el aviso al grupo de pruebas de Telegram.
4. Arráncalo de nuevo: `docker compose start n8n-main`. Llega el aviso de resuelto.