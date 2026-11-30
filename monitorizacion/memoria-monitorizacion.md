# Sección de Memoria · Monitorización y Alertas (Rol R3 — T33)

## 1. Propósito y alcance en el sistema
El módulo de monitorización y notificación (criterio **M9**) proporciona visibilidad continua sobre el estado de los componentes del proyecto y envía avisos automáticos a Telegram ante fallos o degradaciones. Su diseño y validación inicial se han realizado en el entorno local mediante **Docker Compose** (`Prometheus`, `Alertmanager` y `Grafana`) para su posterior integración en el clúster por parte de **R1** (`T10`), sirviendo además como soporte visual en las pruebas y demostraciones (**R5**) y en los procedimientos operativos (**R4**).

## 2. Arquitectura de monitorización
- **Recolección de métricas (`Prometheus`):** realiza *scraping* periódico sobre los servicios expuestos y evalúa de forma continua las reglas de alerta definidas.
- **Visualización (`Grafana`):** consume Prometheus mediante el origen de datos configurado con `uid: prometheus` para representar el estado operativo y el rendimiento del sistema.
- **Gestión y notificación de alertas (`Alertmanager` → `Telegram`):** recibe los eventos disparados por Prometheus, aplica agrupación/enrutamiento y remite las notificaciones al canal de Telegram configurado mediante el bot correspondiente, manteniendo los secretos locales fuera del control de versiones (`local/alertmanager/secretos/` y `local/secretos/`).

## 3. Dashboards de Grafana (`monitorizacion/dashboards/`)
Se han preparado tres cuadros de mando exportados en formato JSON apuntando a `uid: prometheus`:
- **`n8n.json` (*ETSIIBot · n8n*):** panel principal orientado al seguimiento de colas, ejecución de trabajos, tasas de completados/fallidos, réplicas/workers y consumo de recursos del proceso, reforzando la observabilidad del flujo de automatización (vinculado a **M12**).
- **`cluster.json` (*ETSIIBot · Clúster*):** visión de estado de nodos, disponibilidad, uso de CPU/memoria/disco, reinicios de *pods* y distribución de carga por nodo (con métricas de clúster activas en el entorno desplegado).
- **`postgres.json` (*PostgreSQL*):** seguimiento de la base de datos relacional y su replicación/estado en el entorno de clúster.

## 4. Reglas de alerta y notificación a Telegram (`monitorizacion/alertas/reglas.yml` y `monitorizacion/alertmanager.yml`)
Las reglas de alerta se mantienen en formato estándar de Prometheus para facilitar su encapsulación como `PrometheusRule` en el clúster:
- **`N8nNoResponde` (*critical*):** se dispara cuando el *target*/*job* de `n8n` deja de responder (`up == 0`) durante el margen configurado (`for: 2m`).
- **`ColaAcumulada` (*warning*):** advierte cuando el volumen de trabajos en espera supera el umbral de 50 elementos durante 5 minutos.
- **`EjecucionesFallidas` (*warning*):** avisa cuando se acumulan más de 5 ejecuciones fallidas en una ventana de 15 minutos.
- **`NodoNoDisponible` (*critical*):** alerta sobre la indisponibilidad de nodos en el entorno de clúster.

Las notificaciones se validaron de extremo a extremo comprobando la transición de estados en Prometheus (`PENDING` → `FIRING`), el procesamiento en Alertmanager y la recepción del aviso en Telegram, manteniendo además las credenciales locales protegidas en `.gitignore`.

## 5. Estado de validación y pasos siguientes
- **Validado en entorno local:** servicios levantados y saludables, *targets* activos, reglas y configuración verificadas, alertas comprobadas con envío a Telegram y dashboards exportados en `monitorizacion/dashboards/`.
- **Pendiente en clúster / fases posteriores:** despliegue de los recursos en el clúster con las métricas reales de infraestructura y base de datos (`T10` / `T34`) y maquetación final de la memoria conjunta (`T63`).