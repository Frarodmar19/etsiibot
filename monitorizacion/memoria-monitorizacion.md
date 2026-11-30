# Monitorización y alertas

## 1. Objetivo y arquitectura
Para controlar en todo momento cómo funciona ETSIIBot y detectar caídas antes de que afecten a los alumnos o profesores, hemos montado una pila de monitorización basada en tres herramientas:

- **Prometheus:** recoge periódicamente las métricas que exponen los distintos servicios del sistema y evalúa las reglas de alerta configuradas.
- **Grafana:** muestra el estado de la plataforma mediante paneles visuales conectados a Prometheus.
- **Alertmanager:** recibe los avisos cuando salta una regla en Prometheus, los agrupa y envía una notificación automática a un canal de Telegram mediante un bot.

Antes de llevar esta configuración al clúster de producción, la hemos desplegado y validado en entorno local con Docker Compose. Las credenciales necesarias para el bot de Telegram se mantienen fuera del repositorio (en `local/secretos/` en entorno local y mediante secretos del clúster en producción).

## 2. Paneles de control en Grafana
Se han diseñado tres paneles en Grafana (`monitorizacion/dashboards/`) para supervisar cada capa del sistema:

- **ETSIIBot · n8n (`n8n.json`):** controla el motor de flujos. Muestra cuántos trabajos hay en cola esperando, cuántos se están ejecutando en ese momento, el ritmo de ejecuciones completadas y fallidas por minuto, los workers activos y el consumo de memoria del proceso.
- **ETSIIBot · Clúster (`cluster.json`):** vigila el estado de la infraestructura. Permite ver cuántos nodos están operativos (*Ready*), el uso de CPU, memoria RAM y disco libre, los reinicios de contenedores y cómo se reparten los pods entre nodos.
- **ETSIIBot · PostgreSQL (`postgres.json`):** supervisa la base de datos relacional donde se guarda el estado y la persistencia de los flujos, incluyendo conexiones activas y estado de replicación.

*(Espacio reservado para las capturas de los paneles sobre el clúster desplegado: `[Captura panel n8n]`, `[Captura panel clúster]`, `[Captura panel PostgreSQL]`)*

## 3. Reglas de alerta y avisos en Telegram
Las reglas de alerta están definidas en `monitorizacion/alertas/reglas.yml` y la configuración de envío en `monitorizacion/alertmanager.yml`. Se han configurado cuatro alertas principales para cubrir tanto fallos del bot como problemas en la infraestructura:

| Alerta | Gravedad | Condición y umbral | Por qué ese umbral |
| :--- | :--- | :--- | :--- |
| **N8nNoResponde** | Crítica | `up{job="n8n"} == 0` durante **2 minutos** | Un corte puntual de pocos segundos puede deberse a un reinicio breve, pero si pasan 2 minutos sin responder significa que el servicio de flujos está caído y nadie puede usar el bot. |
| **ColaAcumulada** | Aviso | Más de **50 trabajos** esperando en cola durante **5 minutos** | En uso normal los mensajes se despachan en segundos. Si se acumulan más de 50 peticiones seguidas durante 5 minutos, los workers no dan abasto o hay un cuello de botella. |
| **EjecucionesFallidas** | Aviso | Más de **5 ejecuciones fallidas** en **15 minutos** durante **5 minutos** | Un fallo aislado puede ocurrir por un error puntual de red o de entrada, pero más de 5 fallos en un cuarto de hora indica un problema real en algún flujo o servicio externo. |
| **NodoNoDisponible** | Crítica | Al menos **1 nodo** en estado no *Ready* durante **2 minutos** | Si un nodo del clúster deja de estar operativo más de 2 minutos, los pods que aloja pueden quedar inaccesibles o sobrecargar al resto de máquinas. |

## 4. Pruebas realizadas
Hemos comprobado el funcionamiento completo del circuito de alertas en local. Para ello, detuvimos intencionadamente el contenedor de `n8n` y verificamos que:
1. Prometheus detectó la caída y pasó la alerta `N8nNoResponde` de estado *Pending* a *Firing* tras cumplirse los 2 minutos configurados.
2. Alertmanager procesó la alerta y envió el mensaje de aviso al grupo de Telegram configurado.
3. Al volver a levantar el servicio, Alertmanager envió también la notificación automática de resolución.

*(Espacio reservado para la captura de notificación en Telegram: `[Captura aviso y resolución en Telegram]`)*