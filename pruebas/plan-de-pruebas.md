# Plan de Pruebas - ETSIIBot

## 1. Preparación general y herramientas de medición

**Precondiciones generales:** Los nodos K3s están en estado Ready y los pods principales de etsiibot están corriendo. Un cliente de Telegram abierto con acceso al chat del bot y la consola de nodo-1 preparada para comprobar que el trabajo pasa por la cola hacia un worker.

**Herramientas de medición:** Consola de nodo-1 para la monitorización en tiempo real de nodos y pods. Navegador en nodo-6 para poder ver la representación de Grafana en tiempo real. El cliente de Telegram y los jobs de k6.

## 2. Pruebas Funcionales (PF)

### PF-01 - Respuesta del comando /entregas
- **Objetivo:** Comprobar que el comando entregas responde con las próximas entregas.
- **Precondiciones:** Existen registros de entregas en el Google Calendar dentro de 14 días para que leer para comprobar que se consulta y formatea datos reales. Se cumplen las precondiciones generales.
- **Pasos:**
  1. En la consola de nodo-1 tener abierto el seguimiento de pods.
  2. Anotar la hora exacta de inicio.
  3. Abrir el chat con el bot en Telegram y enviar el comando /entregas .
  4. Esperar a la respuesta del bot y anotar la hora de llegada.
  5. Revisar el registro de la ejecución en n8n para confirmar qué nodo worker procesó la petición.
- **Resultado Esperado:** El bot responde en el chat con el listado formateado de las próximas entregas extraídas del calendario ICS de Google Calendar sin errores. Y en n8n la ejecución consta completada por un n8n-worker.
- **Qué se mide:** El tiempo que tarda el bot en enviar el listado de entregas y si lo envía de forma correcta.
- **Evidencia:** evidencias/PF-01_entregas.png

### PF-02 - Respuesta del comando /resumen
- **Objetivo:** Comprobar que el comando resumen responde con los titulares sobre tecnología.
- **Precondiciones:** Los nodos worker deben tener salida a internet operativa. Se cumplen las precondiciones generales.
- **Pasos:**
  1. En la consola del nodo-1 tener abierto el seguimiento de pods.
  2. Anotar la hora exacta de inicio.
  3. Abrir el chat con el bot en Telegram y enviar el comando /resumen .
  4. Esperar la respuesta del bot y anotar la hora de llegada
  5. Revisar el registro de ejecución en n8n para confirmar qué nodo worker procesó la petición.
- **Resultado Esperado:** El bot responde en el chat con un listado de titulares de noticias relacionadas con el sector tecnológico de distintos medios como Hacker News.
- **Qué se mide:** El tiempo que tarda el bot en enviar el listado de titulares y si lo envía de forma correcta.
- **Evidencia:** evidencias/PF-02_resumen.png

### PF-03 - Respuesta del comando /estado
- **Objetivo:** Comprobar que el comando estado responde con el estado del clúster.
- **Precondiciones:** Los nodos workers pueden consultar Prometheus. Se cumplen las precondiciones generales.
- **Pasos:**
  1. En la consola del nodo-1 tener abierto el seguimiento de pods.
  2. Anotar la hora exacta de inicio.
  3. Abrir el chat con el bot en Telegram y enviar el comando /estado .
  4. Esperar la respuesta del bot y anotar la hora de llegada.
  5. Revisar el registro de ejecución en n8n para confirmar qué nodo worker procesó la petición.
- **Resultado Esperado:** El bot responde en el chat con el estado del clúster en ese momento. 
- **Qué se mide:** El tiempo que tarde el bot en enviar el estado del clúster y si lo enviado se corresponde con el estado real del clúster.
- **Evidencia:** evidencias/PF-03_estado.png


### PF-04 - Envío aviso diario de entregas
- **Objetivo:** Comprobar que se envía a las 09:00 un listado con las entregas cuya fecha sea mañana o pasado mañana.
- **Precondiciones:** Existen registros de entregas en el Google Calendar fechados para mañana o pasado mañana para comprobar que se envían los datos y no comprobarlo con un listado vacío. Se cumplen las condiciones generales.
- **Pasos:**
  1. En la consola del nodo-1 se tiene abierto el seguimiento de pods.
  2. Abrir el chat elegido para las entregas del aviso diario de Telegram.
  3. Ajustar el nodo Schedule Trigger para no tener que esperar hasta las 09:00 y poder comprobarlo en el momento.
  4. Observar que se envía el listado con las entregas.
  5. Ajustar el nodo Schedule Trigger para devolver el valor a las 09:00
- **Resultado Esperado:** El bot envía de forma automática las entregas programadas para mañana y pasado mañana.
- **Qué se mide:** Puntualidad del envío del listado y si se corresponde con los registros del Google Calendar
- **Evidencia:** evidencias/PF-04_aviso_diario.png

## 3. Pruebas de Escalado (PE)

### PE-01 - Prueba de Estrés
- **Objetivo:** Comprobar el comportamiento del bot al pasar de un estado de reposo a un pico de solicitudes.
- **Precondiciones:** El clúster empieza en reposo con 1 sólo worker activo y la cola de redis a 0. Se cumplen las precondiciones generales.
- **Pasos:**
  1. Abrir el escritorio visual del nodo-6 y dejar visible el dashboard de Grafana.
  2. En la consola del nodo-1 ejecutar 'kubectl get pods -n etsiibot -o wide -w' para ver como se crean y destruyen pods.
  3. Comprobar que solo hay 1 worker activo.
  4. Anotar la hora exacta de inicio.
  5. Abrir el chat con el bot en Telegram y enviar el comando /estres 200 .
  6. Observar la consola del nodo-1 y anotar cuando se activa el primer worker adicional.
  7. Observar cuando el número de workers deja de crecer y anotar cuantos workers activos hay.
  8. Anotar cuando la cola de Redis cae a 0 en Grafana.
  9. Anotar cuando el número de workers vuelve a 1.
- **Resultado Esperado:** Activación de workers suficientes para satisfacer la demanda del sistema. Los workers bajan todos a la vez a 1 una vez la cola lleva 1 minuto vacía.
- **Qué se mide:** Tiempo en el que se activa el primer worker adicional. Número máximo de workers activos simultáneamente. Tiempo de procesamiento de 200 solicitudes. Tiempo en el que el número de workers vuelve a ser 1.
- **Evidencia:** evidencias/PE-01_completadas.png y evidencias/PE-01_grafana-escalado.png

### PE-02 - Prueba de Carga k6
- **Objetivo:** Comprobar el comportamiento del bot ante un tráfico de peticiones sostenido contra el webhook de carga con un worker fijo y ver las diferencias con el autoescalado de KEDA.
- **Precondiciones:** El flujo carga.json está activo en n8n, pruebas/carga/job-k6.yaml está disponible. Se cumplen las condiciones generales.
- **Pasos:**
  1. Fijar el número de workers a 1 (Desactivar el autoescalado de KEDA) con 'kubectl annotate scaledobject n8n-worker -n etsiibot autoscaling.keda.sh/paused-replicas="1" --overwrite'.
  2. Lanzar la carga en nodo-1 con 'kubectl apply -f pruebas/carga/job-k6.yaml'.
  3. Esperar 1 minuto a que finalice la carga.
  4. Extraer las métricas con 'kubectl logs job/k6-carga -n etsiibot' y anotar los resultados.
  5. Eliminar el Job.
  6. Esperar a que la cola de Redis vuelva a 0.
  7. Reactivar el autoescalado de KEDA con 'kubectl annotate scaledobject n8n-worker -n etsiibot autoscaling.keda.sh/paused-replicas- --overwrite'.
  8. Repetir los pasos 2, 3 y 4.
  9. Comprobar la diferencia entre ambas métricas.
- **Resultado Esperado:** Con KEDA la cola se vacía bastante antes que con 1 worker fijo, y el webhook responde sin errores en los dos casos.
- **Qué se mide:** Respecto a k6, el webhook aguanta el ritmo sin cometer errores. Desde Grafana el tiempo hasta que la cola de Redis vuelve a 0 con un worker frente a con KEDA.
- **Evidencia:** evidencias/PE-02_un_worker.png y evidencias/PE-02_autoescalado_keda.png
## 4. Pruebas de Resiliencia (PR)

### PR-01 - Eliminación de un Worker
- **Objetivo:** Comprobar como reacciona el sistema al eliminar un pod worker durante una carga.
- **Precondiciones:** El flujo carga.json está activo. Tenemos abierto el dashboard de Grafana en nodo-6. Se cumplen las condiciones generales.
- **Pasos:**
  1. En la consola de nodo-1 tener abierto el seguimiento de los pods.
  2. Abrir el bot de telegram y ejecutar el comando /estres 30 .
  3. Esperar a que haya al menos 2 workers levantados.
  4. Eliminar uno de los workers que esté llevando a cabo una tarea con 'kubectl delete pod <nombre-worker> -n etsiibot'.
  5. Esperar a que la cola de Redis sea 0.
  6. Anotar el número de tareas completadas desde el panel de "Completados y fallidos" de Grafana.
- **Resultado Esperado:** Un pod worker toma la tarea que estaba ejecutando el worker eliminado, de esta forma no perdemos ejecuciones.
- **Qué se mide:** El número de ejecuciones lanzadas frente a las completadas.
- **Evidencia:** evidencias/PR-01_eliminacion_worker.png

### PR-02 - Apagado de un Nodo Agente
- **Objetivo:** Comprobar como reacciona el sistema al eliminar un nodo agente.
- **Precondiciones:** Tener encendido el nodo-4. Se cumplen las condiciones generales.
- **Pasos:**
  1. En la consola de nodo-1 tener abierto el seguimiento de los pods.
  2. Anotar la hora exacta de inicio.
  3. Apagar el nodo-4 desde Proxmox.
  4. Observar en la consola del nodo-1 los pods nuevos que se activan. Por defecto Kubernetes espera unos 5 minutos antes de mover los pods de nodo.
  5. Anotar cuando se tienen los pods que tenía el nodo-4 en otros nodos.
- **Resultado Esperado:** Los pods del nodo-4 se reprograman en otros nodos.
- **Qué se mide:** Tiempo hasta que todos los pods vuelven a estar en estado Running.
- **Evidencia:** evidencias/PR-02_pods_nodo_4.png , evidencias/PR-02_pods_levantados_nodo-5.png , evidencias/PR-02_mensaje_telegram.png

### PR-03 - Apagado de un Nodo Servidor
- **Objetivo:** Comprobar que el plano de control K3s sigue disponible y el clúster sigue operativo antes la caída de un nodo servidor.
- **Precondiciones:** Los tres nodos servidor: nodo-1, nodo-2 y nodo-3 están en estado Ready. Se cumplen las condiciones generales.
- **Pasos:**
  1. En la consola de nodo-1 tenemos abierto el seguimiento de los nodos.
  2. Anotar la hora exacta de inicio.
  3. Apagar el nodo-3 desde Proxmox.
  4. Observar en nodo-1 como nodo-3 pasa a estar Not Ready.
  5. Ejecutar comandos de administración con la cabecera 'kubectl ...' desde nodo-1.
- **Resultado Esperado:** El clúster sigue respondiendo (quórum de etcd con 2 de 3).
- **Qué se mide:** kubectl sigue funcionando desde nodo-1.
- **Evidencia:** evidencias/PR-03_nodo-3_apagado.png

### PR-04 - Eliminación del Pod Primario PostgreSQL
- **Objetivo:** Comprobar la disponibilidad de la capa de persistencia, verficando que al eliminar el pod primario de PostgreSQL la réplica asume el rol de pod primario.
- **Precondiciones:** El pod primario y réplica de PostgreSQL están activos. Se cumplen las condiciones generales.
- **Pasos:**
  1. En la consola de nodo-1 tenemos abierto el seguimiento de los pods.
  2. Identificar cual de los pods de PostgreSQL es el primario
  3. Anotar la hora exacta de inicio.
  4. Eliminar el pod primario.
  5. Observar en la consola de nodo-1 cómo el pod réplica pasa a ser primario y se recrea el pod eliminado.
  6. Anotar la hora en la que la réplica pasa a ser el pod primario.
  7. Enviar comandos al bot de Telegram como /estado para verficiar que n8n sigue leyendo y registrando ejecuciones.
- **Resultado Esperado:** La réplica pasa a ser el pod primario en pocos segundos. El pod eliminado se vuelve a crear pero pasa a ser réplica. Y el bot sigue respondiendo en Telegram sin errores de base de datos.
- **Qué se mide:** Tiempo que tarda el pod réplica en asumir el puesto de pod primario (Tiempo de failover).
- **Evidencia:** evidencias/PR-04_estado.png y evidencias/PR-04_failover.png

### PR-05 - Eliminación del Pod n8n main
- **Objetivo:** Comprobar que Kubernetes crea automáticamente el pod de n8n-main tras haber sido eliminado.
- **Precondiciones:** El pod de n8n-main está en estado Running. Se cumplen las condiciones generales.
- **Pasos:**
  1. En la consola de nodo-1 tenemos abierto el seguimiento de los pods.
  2. Anotar la hora exacta de inicio.
  3. Eliminamos el pod de n8n-main.
  4. Observar en la consola de nodo-1 que se detecta la eliminación del pod y esperar a que Kubernetes lo vuelva a levantar.
  5. Anotar la hora cuando el pod de n8n-main vuelva a estar en estado Running.
- **Resultado Esperado:** Kubernetes vuelve a crear el pod de n8n-main en pocos segundos.
- **Qué se mide:** El tiempo que tarda en levantarse un nuevo pod de n8n-main.
- **Evidencia:** evidencias/PR-05_eliminacion_creacion_n8nmain.png

### PR-06 - Reinicio de Redis
- **Objetivo:** Comprobar que se conserva la cola de Redis al haber un reinicio forzoso de esta.
- **Precondiciones:** El flujo carga.json está activo. Redis emplea almacenamiento persistente respaldado por Longhorn. Se cumplen las condiciones generales.
- **Pasos:**
  1. En la consola de nodo-1 tenemos abierto el seguimiento de los pods.
  2. Pausar los workers con 'kubectl annotate scaledobject n8n-worker -n etsiibot autoscaling.keda.sh/paused-replicas="0" --overwrite' para que se acumule la cola.
  3. Abrir el chat del bot de Telegram y enviar el comando /estres 50 para generar una cola de Redis
  4. Comprobar la longitud de la cola de Redis con 'kubectl exec -n etsiibot deploy/redis -- redis-cli llen bull:jobs:wait'.
  5. Anotar la hora exacta de inicio.
  6. Eliminar el pod de Redis.
  7. Esperar a que Kubernetes levante el nuevo pod de Redis.
  8. Anotar la hora exacta en que se vuelve a levantar el pod de Redis.
  9. Consultar la longitud de la cola de Redis.
  10. Reanudar los workers con 'kubectl annotate scaledobject n8n-worker -n etsiibot autoscaling.keda.sh/paused-replicas- --overwrite'.
- **Resultado Esperado:** Los trabajos que estaban en cola se conservan.
- **Qué se mide:** Trabajos en cola antes y después de eliminar el pod de Redis.
- **Evidencia:** evidencias/PR-06_reinicio_redis.png

### PR-07 - Restauración de una Copia de Seguridad
- **Objetivo:** Comprobar el correcto funcionamiento del procedimiento completo de recuperación ante desastres restaurando una copia de seguridad de los datos del sistema.
- **Precondiciones:** Existe una copia de seguridad válida y el procedimiento de restauración está documentado y listo en nodo-1. Se cumplen las condiciones generales.
- **Pasos:**
  1. Verificar el estado inicial de los datos del sistema.
  2. En la consola de nodo-1 tenemos abierto el seguimiento de los pods.
  3. Anotar la hora exacta de inicio.
  4. Seguir el procedimiento de backups/restaurar.md (Pasos 1 a 4).
  5. Supervisar en la consola de nodo-1 el reinicio de los servicios afectados hasta que todos los pods vuelvan a estar en estado Running.
  6. Anotar la hora exacta de finalización.
  7. Abrir el chat con el bot de Telegram e introducir algunos comandos para ver que todo funciona correctamente.
- **Resultado Esperado:** El sistema se restaura al mismo estado que el guardado en la copia de seguridad, volviendo los datos almacenados en PostgreSQL, recuperando el bot su funcionamiento normal.
- **Qué se mide:** RTO completo del proceso de restauración.
- **Evidencia:** evidencias/PR-07_copias.png, evidencias/PR-07_error_duplicados.png, evidencias/PR-07_estado.png y evidencias/PR-07_flujos.png
  
## 5. Pruebas de Monitorización y Alertas (PM)

### PM-01 - Avisos de un Nodo Apagado
- **Objetivo:** Comprobar que Prometheus y Alertmanager detectan la caída de un nodo del clúster y lo alertan a través del bot.
- **Precondiciones:** Prometheus y Alertmanager están operativos y configurados con el token del bot y el TELEGRAM_CHAT_ID. Se cumplen las condiciones generales.
- **Pasos:**
  1. Abrir el chat de alertas del bot en Telegram.
  2. En la consola de nodo-1 tenemos abierto el seguimiento de nodos.
  3. Anotar la hora exacta de inicio.
  4. Apagar el nodo-4 desde Proxmox.
  5. Esperar a recibir la alerta de NodoNoDisponible al chat de Telegram.
  6. Anotar la hora exacta en que llega la alerta.
  7. Encender el nodo-4 desde Proxmox.
  8. Esperar a que llegue el aviso de resuelto al chat de Telegram.
  9. Anotar la hora exacta en que llega la alerta.
- **Resultado Esperado:** Alertmanager dispara ambas alertas poco tiempo después de haber apagado y encendido el nodo-4.
- **Qué se mide:** Tiempo de detección y notificación de la caída y recuperación de un nodo.
- **Evidencia:** evidencias/PM-01_mensaje_telegram.png
  
### PM-02 - Repercusión del Tráfico en Grafana
- **Objetivo:** Comprobar que Grafana muestra la cola subir y el número de workers aumentar en PE-01.
- **Precondiciones:** Tenemos abierto el dashboard principal del bot en nodo-6. Se cumplen las condiciones generales
- **Pasos:**
  1. Realizar los mismos pasos que en PE-01.
  2. Observar como varía las gráficas en Grafana.
- **Resultado Esperado:** Las gráficas en Grafana se actualizan en tiempo real con el número de workers que se va activando y con la variación de la cola de Redis.
- **Qué se mide:** Coherencia y sincronización de las gráficas con el estado del sistema.
- **Evidencia:** evidencias/PM-02_aumento_cola_workers.png

## Tabla de Resultados:
| ID | Prueba | Fecha | Resultado | Medida | Observaciones |
| --- | --- | --- | --- | --- | --- |
| PF-01 | /entregas responde con las próximas entregas | 09/12/26 | Esperado, se envía el listado de entregas de los próximos 14 días | Responde en unos 3-4 s | El tiempo depende del polling cada 5 s |
| PF-02 | /resumen responde con titulares | 09/12/26 | Esperado, se envía un listado de titulares de Xataka y Hacker News | Unos 3 s; la primera vez del día puede tardar hasta unos 15 s | - |
| PF-03 | /estado responde con datos reales del clúster | 09/12/26 | Esperado, se envía el número de nodos, workers, trabajos en cola y fallos | Unos 3 s; los datos coinciden con el estado real | - |
| PF-04 | El aviso diario de entregas llega al grupo | 12/12/26 | Esperado, a las 09:00 se envía el aviso con las entregas de los dos días siguientes | Ejecución diaria a las 09:00 sin errores (6, 7, 8, 9 y 12 dic); el 12 detectó la entrega del 13 y envió el aviso | No se ejecutó el 10 ni el 11 por el incidente de almacenamiento; del 6 al 9 no avisó porque no había entregas en los dos días siguientes |
| PE-01 | /estres 200 desde Telegram | 09/12/26 | Esperado, se activan workers hasta el máximo de 6 | 200/200 completadas y 0 fallidas; 6 workers (3 en nodo-4 y 3 en nodo-5); primer worker adicional a los ~8 s; pico de ~175 en cola; vuelta a 1 worker en ~2 min | No se activan uno a uno: se levantan hasta 4 a la vez desde el inicio |
| PE-02 | Carga sostenida con k6 contra el webhook | 10/12/26 | Esperado, con KEDA la cola se vacía antes que con 1 worker fijo | k6: 300 peticiones a 5/s, 0 % de errores, p95 ~51 ms. Con 1 worker fijo, la cola llega a 170 y tarda 3 min en vaciarse; con KEDA, pico de 63 y 1 min 15 s | - |
| PR-01 | Borrar un pod worker durante una carga | 10/12/26 | Esperado, el worker borrado termina sus trabajos antes de cerrarse y KEDA lo sustituye | El pod borrado acaba en Completed (cierre ordenado) y KEDA crea otro en ~1 s; se completan todas las tareas | - |
| PR-02 | Apagar un nodo agente (nodo-4) desde Proxmox | 11/12/26 | Esperado, los pods de nodo-4 migran a nodo-5 | Tardan unos 5 min en migrar todos los pods a nodo-5 | Los pods de nodo-4 se quedan como Terminating hasta que el nodo vuelve a encenderse |
| PR-03 | Apagar un nodo servidor (nodo-3) | 11/12/26 | Esperado, el clúster sigue funcionando | Los comandos kubectl siguen respondiendo (quórum 2 de 3) | El 10/12 se produjo además una caída real de nodo-1 por el incidente de almacenamiento: el clúster siguió funcionando y n8n-main, Redis y CoreDNS se reubicaron en otros nodos |
| PR-04 | Borrar el pod primario de PostgreSQL | 09/12/26 | Esperado, la réplica pasa a primaria y el pod borrado vuelve como réplica | 3 min 7 s (09/12); ~45 s en la repetición del 10/12 | Casi todo el tiempo es el apagado ordenado del primario, que espera a que n8n cierre sus conexiones. Durante el cambio el bot puede repetir respuestas, pero no se pierden mensajes |
| PR-05 | Borrar el pod de n8n main | 11/12/26 | Esperado, Kubernetes vuelve a crear el pod automáticamente | Unos 33 s hasta volver a Running | - |
| PR-06 | Reiniciar Redis | 11/12/26 | Esperado, Redis se vuelve a levantar y conserva la cola | Se mantienen los trabajos anteriores y se añaden los que llegan mientras arranca | - |
| PR-07 | Restaurar una copia de seguridad (T42, con R4) | 12/12/26 | Esperado, el sistema vuelve al estado de la copia | RTO de 5 min 40 s (incluye un primer intento fallido; la restauración en sí, ~3-4 min); RPO de 24 h; el flujo creado tras la copia desaparece y el bot responde | La copia del 12 tenía ids duplicados en execution_entity (índice dañado desde el 9 dic); se restauró la del 9 a las 3:00. Solo se pierde el historial de ejecuciones |
| PM-01 | Al apagar un nodo llega NodoNoDisponible a Telegram y después el "resuelto" | 11/12/26 | Esperado, llegan los dos avisos | ~2 min hasta el aviso de NodoNoDisponible y otros 2-3 min hasta el "resuelto" | Si se apaga nodo-6 no llega el aviso, porque ahí está Alertmanager |
| PM-02 | Durante PE-01 se ve en Grafana la cola subir y los workers aumentar | 09/12/26 y 11/12/26 | Esperado, Grafana muestra la cola y los workers en directo | Grafana refleja correctamente el estado del sistema | El ciclo completo con 6 workers se ve en PE-01_grafana-escalado.png |