# Plan de Pruebas - ETSIIBot

## 1. Preparación general y herramientas de medición

**Precondiciones generales:** Los nodos K3s están en estado Ready y los pods principales de etsiibot están corriendo. Un cliente de Telegram abierto con acceso al chat del bot y la consola de nodo-1 preparada para comprobar que el trabajo pasa por la cola hacia un worker.

**Herramientas de medicion:** 

## 2. Pruebas Funcionales (PF)

### PF-01 - Respuesta del comando /entregas
- **Objetivo:** Comprobar que el comando entregas responde con las próximas entregras.
- **Precondiciones:** Existen registros de entregas en el Google Calendar dentro de 14 días para que leer para comprobar que se consulta y formatea datos reales. Se cumplen las precondiciones generales.
- **Pasos:**
  1. En la consola de nodo-1 tener abierto el seguimiento de pods.
  2. Anotar la hora exacta de inicio.
  3. Abrir el chat con el bot en Telegram y enviar el comando /entregas .
  4. Esperar a la respuesta del bot y anotar la hora de llegada.
  5. Revisar el registro de la ejecución en n8n para confirmar qué nodo worker procesó la petición.
- **Resultado Esperado:** El bot responde en el chat con el listado formateado de las próximas entregas extraídas del calendario ISC de Google Calendar sin errores. Y en n8n la ejecución consta completada por un n8n-worker.
- **Qué se mide:** El tiempo que tarda el bot en enviar el listado de entregas y si lo envía de forma correcta.
- **Evidencia:**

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
- **Evidencia:**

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
- **Evidencia:**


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
- **Evidencia:**

## 3. Pruebas de Escalado (PE)

### PE-01 - Prueba de Estrés
- **Objetivo:** Comprobar el comportamiento del bot al pasar de un estado de reposo a un pico de solicitudes.
- **Precondiciones:** El clúster empieza en reposo con 1 sólo worker activo y la cola de redis a 0. Se cumplen las precondiciones generales.
- **Pasos:**
  1. Abrir el escritorio visual del nodo-6 y dejar visible el dashboard de Grafana.
  2. En la consola del nodo-1 ejecutar 'kubectl get pods -n etsiibot -o wide -w' para ver como se crean y destruyen pods.
  3. Comprobar que solo hay 1 worker activo.
  4. Anotar la hora exacta de incio.
  4. Abrir el chat con el bot en Telegram y enviar el comando /estrés 200 .
  5. Observar la consola del nodo-1 y anotar cuando se activa el primer worker adicional.
  6. Observar cuando el número de workers deja de crecer y anotar cuantos workers activos hay.
  7. Anotar cuando la cola de Redis cae a 0 en Grafana
  8. Anotar cuando el número de workers vuelve a 1
- **Qué se mide:** Tiempo en el que se activa el primer worker adicional. Número máximo de workers activos simultáneamente. Tiempo de procesamiento de 200 solicitudes. Tiempo en el que el número de workers vuelve a ser 1.
- **Evidencia:**

### PE-02 - Prueba de Carga k6
- **Objetivo:** Comprobar el comportamiento del bot ante un tráfico de peticiones sostenido contra el webhook de carga con un worker fijo y ver las diferencias con el autoescalado de KEDA.
- **Precondiciones:** El flujo carha.json estña activo en n8n, "job-k6.yaml" está disponible en el nodo-1. Se cumplen las condiciones generales.
- **Pasos:**
  1. Fijar el número de workers a 1 (Desactivar el autoescalado de KEDA).
  2. Lanzar la carga en nodo-1 con 'kubectl apply -f /pruebas/carga/job-k6.yaml'
  3. Esperar 2 minutos a que finalice la carga
  4. Extraer las métricas con 'kubectl logs jobs/k6-carga -n etsiibot' y anotar los reultados
  5. Eliminar el Job
  6. Esperar a que la cola de Redis vuelva a 0
  7. Reactivar el autoescalado de KEDA.
  8. Repetir los pasos 2, 3 y 4.
  9. Comprobar la diferecia entre ambas métricas.
- **Qué se mide:** Peticiones por segundo, latencia y porcentaje de errores, primero con 1 worker fijo frente a escalado automático.
- **Evidencia:**
## 4. Pruebas de Resiliencia (PR)

### PR-01 - Eliminación de un Worker
- **Objetivo:**
- **Precondiciones:**
- **Pasos:**
  1.
  2.
- **Resultado Esperado:**
- **Qué se mide:**
- **Evidencia:**

### PR-02 - Apagado de un Nodo Agente
- **Objetivo:**
- **Precondiciones:**
- **Pasos:**
  1.
  2.
- **Resultado Esperado:**
- **Qué se mide:**
- **Evidencia:**

### PR-03 - Apagado de un Nodo Servidor
- **Objetivo:**
- **Precondiciones:**
- **Pasos:**
  1.
  2.
- **Resultado Esperado:**
- **Qué se mide:**
- **Evidencia:**

### PR-04 - Eliminación del Pod Primario PostgreSQL
- **Objetivo:**
- **Precondiciones:**
- **Pasos:**
  1.
  2.
- **Resultado Esperado:**
- **Qué se mide:**
- **Evidencia:**

### PR-05 - Eliminación del Pod n8n main
- **Objetivo:**
- **Precondiciones:**
- **Pasos:**
  1.
  2.
- **Resultado Esperado:**
- **Qué se mide:**
- **Evidencia:**

### PR-06 - Reinicio de Redis
- **Objetivo:**
- **Precondiciones:**
- **Pasos:**
  1.
  2.
- **Resultado Esperado:**
- **Qué se mide:**
- **Evidencia:**

### PR-07 - Restauración de una Copia de Seguridad
- **Objetivo:**
- **Precondiciones:**
- **Pasos:**
  1.
  2.
- **Resultado Esperado:**
- **Qué se mide:**
- **Evidencia:**
  
## 5. Pruebas de Monitorización y Alertas (PM)

### PM-01 - Avisos de un Nodo Apagado
- **Objetivo:**
- **Precondiciones:**
- **Pasos:**
  1.
  2.
- **Resultado Esperado:**
- **Qué se mide:**
- **Evidencia:**
  
### PM-02 - Repercusión del Tráfico en Grafana
- **Objetivo:**
- **Precondiciones:**
- **Pasos:**
  1.
  2.
- **Resultado Esperado:**
- **Qué se mide:**
- **Evidencia:**

