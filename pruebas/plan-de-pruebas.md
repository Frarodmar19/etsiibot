# Plan de Pruebas - ETSIIBot

## 1. Preparación general y herramientas de medición

## 2. Pruebas Funcionales (PF)
**Precondiciones generales:** Los nodos K3s están en estado Ready y los pods principales de etsiibot están corriendo. Un cliente de Telegram abierto con acceso al chat del bot y la consola de nodo-1 preparada para comprobar que el trabajo pasa por la cola hacia un worker. 

### PF-01 - Respuesta del comando /entregas
- **Objetivo:** Comprobar que el comando entregas responde con las próximas entregras.
- **Precondiciones:** Existen registros de entregas en la tabla correspondiente de PostgreSQL para comprobar que se consulta y formatea datos reales. Se cumplen las precondiciones generales.
- **Pasos:**
  1. En la consola de nodo-1 tener abierto el seguimiento de pods.
  2. Anotar la hora exacta de inicio.
  3. Abrir el chat con el bot en Telegram y enviar el comando /entregas .
  4. Esperar a la respuesta del bot y anotar la hora de llegada.
  5. Revisar el registro de la ejecución en n8n para confirmar qué nodo worker procesó la petición.
- **Resultado Esperado:** El bot responde en el chat con el listado formateado de las próximas entregas almacenadas en PostgreSQL sin errores. Y en n8n la ejecución consta completada por un n8n-worker.
- **Qué se mide:** El tiempo que tarda el bot en enviar el listado de entregas y si lo envía de forma correcta.
- **Evidencia:**

### PF-02 - Respuesta del comando /resumen
- **Objetivo:**
- **Precondiciones:** Los nodos worker deben tener salida a internet operativa. Se cumplen las precondiciones generales.
- **Pasos:**
  1.
  2.
- **Resultado Esperado:**
- **Qué se mide:**
- **Evidencia:**

### PF-03 - Respuesta del comando /estado
- **Objetivo:**
- **Precondiciones:**
- **Pasos:**
  1.
  2.
- **Resultado Esperado:**
- **Qué se mide:**
- **Evidencia:**


### PF-04 - Envío aviso diario de entregas
- **Objetivo:**
- **Precondiciones:**
- **Pasos:**
  1.
  2.
- **Resultado Esperado:**
- **Qué se mide:**
- **Evidencia:**

## 3. Pruebas de Escalado (PE)

### PE-01 - Prueba de Estrés
- **Objetivo:**
- **Precondiciones:**
- **Pasos:**
  1.
  2.
- **Resultado Esperado:**
- **Qué se mide:**
- **Evidencia:**

### PE-02 - Prueba de Carga k6
- **Objetivo:**
- **Precondiciones:**
- **Pasos:**
  1.
  2.
- **Resultado Esperado:**
- **Qué se mide:**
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

