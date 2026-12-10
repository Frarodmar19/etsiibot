# Guión de la demo
**Duración de la demo:** 10 minutos.


| Tiempo | Qué se ve en pantalla | Qué se hace | Qué se dice |
|---|---|---|---|
| 0:00-0:30 | Diagrama de arquitectura | — | Qué vamos a demostrar |
| 0:30-1:30 | Consola de nodo-1 | 'kubectl get nodes', 'kubectl get pods -n etsiibot -o wide' | 6 nodos, qué corre en cada uno |
| 1:30-3:00 | Telegram + Grafana | `/entregas`, `/resumen`, `/estado` | El bot funcionando y cómo cada comando es un trabajo en la cola |
| 3:00-5:30 | Grafana (cola y workers) + Telegram | `/estres 300` | La cola sube, los workers pasan de 1 a 6, la cola se vacía y bajan |
| 5:30-7:00 | Proxmox + consola | Apagar nodo-4 | Los pods se mueven a otro nodo; llega la alerta |
| 7:00-8:30 | Consola + Telegram | Borrar el primario de PostgreSQL y usar `/estado` | Failover: la réplica toma el relevo y el bot sigue |
| 8:30-9:15 | Telegram | Alerta "resuelto" al volver el nodo | Notificaciones |
| 9:15-10:00 | Diagrama o resumen | — | Cierre: qué se ha demostrado |

## Del minuto 00:00 al 00:30 - Qué vamos a mostrar:
- **En pantalla:** Diagrama de la arquitectura.
- **Acción:** Ninguna.
- **Voz en off:** Bienvenidos a la demostración de ETSIIBot, en los próximos diez minutos vamos a comprobar cuatro pilares del sistema: cómo está repartido el clúster de seis nodos, el funcionamiento del bot y su cola en tiempo real, el autoescalado automático bajo carga con KEDA y su capacidad de recuperación ante fallos reales con alertas en Telegram.
  
## Del minuto 00:30 al 01:30 - Estructura del clúster:
- **En pantalla:** Consola de nodo-1.
- **Acción:** Empleamos los comandos 'kubectl get nodes', 'kubectl get pods -n etsiibot -o wide' para ver los nodos y la información de cada pod.
- **Voz en off:** Empezamos viendo la estructura de nuestro clúster desde nodo-1. Nuestro sistema se compone de 6 nodos, dentro de los nodos hemos dividido dos grupos, por un lado tenemos los nodos servidor que van de los nodos 1 al 3 y por otro lado los nodos agentes que van del 4 al 6. En nodo-1 tenemos alojados n8n-main y Redis. En nodo-2 y nodo-3 se reparten el pod primario y réplica de PostgreSQL. En los nodos 4 y 5 tenemos los pods workers que ejecutan los flujos y en particular en nodo-5 también tenemos desplegado Grafana. Y finalmente en el nodo-6 tenemos Prometheus y Alertmanager.
  
## Del minuto 01:30 al 03:00 - Comandos del bot:
- **En pantalla:** Pantalla dividida, por un lado tenemos Telegram y por otro la interfaz gráfica de Grafana (desde el nodo-6).
- **Acción:** Enviamos al bot los comandos /entregas, /resumen y /estado de forma sucesiva.
- **Voz en off:** Ahora pasamos a probar los distintos comandos del bot de Telegram. Mientras tanto podemos observar en Grafana las ejecuciones de las tareas. Como Concordia no acepta tráfico externo entrante, n8n-main recoge los mensajes mediante polling, los encola en Redis y un pod worker se encarga al momento de la tarea correspondiente actualizando las métricas de Grafana al momento. Con /entregas consultamos las entregas de los próximos 14 días, /resumen nos ofrece un listado de titulares tecnológicos y /estado consultamos directamente Prometheus para conocer el estado del clúster.
  
## Del minuto 03:00 al 05:30 - Prueba de escalado automático:
- **En pantalla:** Pantalla dividida, por un lado tenemos Telegram y por otro la interfaz gráfica de Grafana.
- **Acción:** Enviamos al bot el comando /estres 200 y esperamos hasta que la cola de Redis se vacíe y KEDA reduzca los workers a 1.
- **Voz en off:** Ahora vamos a probar el escalado automático del bot ante una gran demanda de solicitudes simultáneas. Para ello empleamos el comando /estres 200 que introduce 200 trabajos simultáneos en Redis. Al crecer la cola en Grafana, KEDA levanta nuevos pods de n8n-worker que van desde un mínimo de 1 hasta un máximo de 6. Una vez que la cola se vacía tenemos que esperar un minuto de enfriamiento hasta que se apaguen todos los workers salvo 1, liberando así recursos que no son necesarios en el momento. Dejamos ese minuto de tiempo prudencial para asegurarnos de que no son necesarios esos workers por el momento.

## Del minuto 05:30 al 07:00 - Caída de un nodo agente y alertas:
- **En pantalla:** Pantalla dividida por un lado tenemos Proxmox que cuando apaguemos nodo-4 lo cambiamos por el chat de Telegram y por otro lado la consola de nodo-1.
- **Acción:** Mostramos los pods activos en nodo-4, apagamos nodo-4 desde Proxmox y esperamos a que Kubernetes reprograme los pods en otros nodos y la alerta de NodoNoDisponible.
- **Voz en off:** Pasamos ahora a la prueba de resiliencia donde veremos como actúa el clúster ante la caída de un nodo, en este caso un nodo agente. Primero comprobamos que pods están corriendo en nodo-4 para ver posteriormente que se trasladan de forma satisfactoria al nodo otros nodos agentes una vez que apaguemos este nodo. Apagamos el nodo-4 y tras el unos dos minutos de espera podemos ver en el chat de Telegram que Alertmanager nos envía la alerta NodoNoDisponible. Además esperando unos 5 minutos desde que apagamos el nodo-4. este es el tiempo por defecto de Kubernetes, vemos que efectivamente los pods que antes estaban en el nodo-4 han pasado a nodo-5 otro nodo agente, van a este en particular y no se reparten entre este y el nodo-6 porque los workers y Webhook tienen afinidad preferida por los nodos workers. No van a los nodos servidor porque están protegidos para el plano de control y la base de datos. (Aceleramos en edición los tiempos de espera para encajar la grabación con el tiempo del bloque).
## Del minuto 07:00 al 08:30 - Failover automático de PostgreSQL:
- **En pantalla:** Pantalla dividida, por un lado tenemos la consola de nodo-1 y por otro lado Telegram.
- **Acción:** Listamos los pods de PostgreSQL con su rol y borramos el pod primario e inmediatamente después le mandamos al bot por telegram el comando /estado
- **Voz en off:** Ahora vamos a simular un fallo en la base de datos. Primero vemos cuales son los pods que están relacionados con PostgreSQL junto con sus roles pues aquí lo que queremos es borrar el primario y ver como la réplica toma el papel de primario. Una vez localizado el pod primario lo eliminamos y pasados unos minutos vemos como la  réplica ha sido promocionada a primario y se ha levantado el mismo pod que hemos eliminado previamente pero esta vez como réplica para mantener la redundancia del clúster. Ahora lanzamos el comando /estado en Telegram para comprobar que efectivamente n8n sigue leyendo y registrando ejecuciones con total normalidad. (Aceleramos el vídeo para no salirnos del tiempo)

## Del minuto 08:30 al 09:15 - Recuperación de nodo y cierre de alerta:
- **En pantalla:** Pantalla dividida, por un lado tenemos la consola de nodo-1 y por otro lado Telegram.
- **Acción:** Esperamos a que nodo-4 pase a estar en estado Ready y mostramos por Telegram la notificación de cierre.
- **Voz en off:** Para no perder tiempo en la demo hemos vuelto a levantar el nodo-4 en Proxmox. Vemos ahora desde la consola de nodo-1 que nodo-4 vuelve a estar en estado Ready y se ha reincorporado al clúster. Por tanto Prometheus cierra la incidencia de tener un nodo no disponible y Alertmanager nos avisa el grupo de Telegram que se ha resuelto esta incidencia a través de la alerta resuelta.
  
## Del minuto 09:15 al 10:00 :
- **En pantalla:** Diapositiva final de resumen preparada por R5.
- **Acción:** Ninguna.
- **Voz en off:** Por resumir esta demostración, con estas pruebas queda demostrado que ETSIIBot funciona de extremo a extremo. Hemos visto cómo una arquitectura distribuida en seis nodos es capaz de ofrecer métricas en directo, escalar automáticamente hasta seis workers con KEDA y recuperarse sola tanto de la caída de un nodo como de un fallo en PostgreSQL, manteniéndonos siempre informados por Telegram.
