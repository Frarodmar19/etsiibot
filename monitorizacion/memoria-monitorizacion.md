# Monitorización y alertas

Para saber cómo está funcionando etsiibot y ver si ocurre algún fallo hemos creado una pila de monitorización con Prometheus, Grafana y Alertmanager. Primero lo hemos levantado en local con Docker Compose para comprobar que las métricas llegaban bien y que los avisos se emitían correctamente. Finalmente, hemos llevado nuestra configuración al clúster.

Prometheus consulta periódicamente los endpoints de métricas de cada servicio y evalúa si se cumple alguna condición de error. Esos datos los lee Grafana para imprimirlos en pantalla, mientras que Alertmanager se encarga de recibir los avisos cuando "salta" una regla, agruparlos y enviarlos por Telegram mediante un bot. Las credenciales del bot las almacenamos en local, en `local/secretos/` y en el clúster deben de ir como secretos propios de Kubernetes.

En la carpeta `monitorizacion/dashboards/` tenemos tres paneles JSON. `n8n.json` es el que usamos para supervisar el motor de flujos, es decir, ver cuántos mensajes hay en cola esperando a ser procesados, qué ejecuciones están activas, los trabajos terminados o fallidos, los workers levantados y la memoria que consume el proceso. A su vez, hemos creado `cluster.json` y `postgres.json` para, en el entorno de producción, controlar el estado de los nodos, el uso de CPU, RAM y disco, reinicios de contenedores y la actividad de la base de datos de PostgreSQL.


**(AQUI CAPTURAS DE PANELES DE N8N, CLUSTER Y POSTGRESQL CUANDO ESTÉ DESPLEGADO)**

En `monitorizacion/alertas/reglas.yml` definimos las condiciones de fallo y en `monitorizacion/alertmanager.yml` la ruta de envío al grupo de Telegram. Configuramos estas cuatro alertas:

| Alerta | Gravedad | Condición y umbral | Por qué elegimos este umbral |
| :--- | :--- | :--- | :--- |
| **N8nNoResponde** | Crítica | `up{job="n8n"} == 0` durante **2 min** | Si un corte excede los 2 minuto significa que el servicio se ha caído, por tanto, el bot no contesta. |
| **ColaAcumulada** | Aviso | Más de **50 trabajos** en cola durante **5 min** | Normalmente los mensajes llegan en segundos. Si se acumulan más de 50 peticiones durante 5 minutos significa que hay atasco o faltan workers. |
| **EjecucionesFallidas** | Aviso | Más de **5 fallos** en 15 min durante **5 min** | Un error puntual puede ocurrir por un fallo de red, pero más de 5 fallos en un cuarto de hora indica que hay un error en un flujo que debemos corregir. |
| **NodoNoDisponible** | Crítica | **1 o más nodos** sin estar *Ready* durante **2 min** | Si un nodo deja de estar disponible más de 2 minutos pueden quedarse servicios inaccesibles o sobrecargarse el resto de máquinas del clúster. |

Antes de dar el visto bueno, hemos hecho una prueba en local tirando a propósito el contenedor de `n8n`. Comprobamos que Prometheus detectaba la caída poniendo la alerta en estado *Pending* y que al cumplirse los 2 minutos pasaba a *Firing* y llegaba el mensaje de aviso al grupo de Telegram. También comprobamos que al volver a arrancar el contenedor Alertmanager enviaba la notificación de que el problema se había resuelto.

**(AQUI CAPTURA DE MENSAJE DE ALERTA Y RESOLUCION DE TELEGRAM SOBRE EL CLUSTER)**