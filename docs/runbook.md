# Manual de operación
En este documento se redactan todos los comandos para realizar consultas y operaciones en el cluster de ETSIIBot. Todos estos comandos deben ser ejecutados desde el **nodo-1** y desde dentro del repositorio.

Cada operación indica cuándo usarla, los comandos y cómo comprobar que ha ido bien. Para entender cómo está montado el sistema, consulta [notas-tecnicas.md](notas-tecnicas.md).

## Índice

- [1. Ver el estado general](#1-ver-el-estado-general)
- [2. Ver los logs de un componente](#2-ver-los-logs-de-un-componente)
- [3. Reiniciar un componente](#3-reiniciar-un-componente)
- [4. Escalar los workers a mano](#4-escalar-los-workers-a-mano)
- [5. Forzar una copia de seguridad](#5-forzar-una-copia-de-seguridad)
- [6. Restaurar una copia](#6-restaurar-una-copia)
- [7. Comprobar el estado de PostgreSQL](#7-comprobar-el-estado-de-postgresql)
- [Qué hacer cuando salta una alerta](#qué-hacer-cuando-salta-una-alerta)
  - [N8nNoResponde](#n8nnoresponde)
  - [ColaAcumulada](#colaacumulada)
  - [EjecucionesFallidas](#ejecucionesfallidas)
  - [NodoNoDisponible](#nodonodisponible)

---

## 1. Ver el estado general

**Cuándo:** al empezar a trabajar, después de cualquier cambio o cuando algo no funciona.

```bash
kubectl get nodes
kubectl get pods -n etsiibot
kubectl get pods -A
```

**Cómo comprobar que va bien:**
- Los 6 nodos aparecen en `Ready`.
- Los pods están en `Running`. Los de las copias de seguridad (`backup-...`) aparecen
  como `Completed`, y es normal: son tareas que terminan.

---

## 2. Ver los logs de un componente

**Cuándo:** un componente falla, se reinicia solo o no hace lo que debería.

| Componente | Qué hace |
|---|---|
| `n8n-main` | Editor de n8n y gestión de los flujos, lee los mensajes de Telegram y lanza los avisos programados. |
| `n8n-webhook` | Recibe las llamadas HTTP internas |
| `n8n-worker` | Ejecuta los flujos (de 1 a 6 réplicas) |
| `redis` | Cola de trabajos pendientes |

```bash
# Últimas 50 líneas de un componente
kubectl logs -n etsiibot deploy/n8n-main --tail=50

# Seguir el log en directo (Ctrl+C para salir)
kubectl logs -n etsiibot deploy/n8n-main -f

# Logs de todos los workers a la vez
kubectl logs -n etsiibot -l app=n8n-worker --tail=50 --prefix

# Si un pod se ha reiniciado: log de antes del reinicio
kubectl get pods -n etsiibot
kubectl logs -n etsiibot <NOMBRE_DEL_POD> --previous
```

**Cómo leerlo:** busca líneas con `Error` o `error`. Si se repite el mismo error,
esa es la causa.

---

## 3. Reiniciar un componente

**Cuándo:** un componente está colgado (en `Running` pero sin responder) o después
de cambiar su configuración.

```bash
kubectl rollout restart deploy/n8n-main -n etsiibot
kubectl rollout status deploy/n8n-main -n etsiibot
```

Cambia `n8n-main` por `n8n-webhook`, `n8n-worker` o `redis` según el caso.

**Cómo comprobar que va bien:** `rollout status` termina con
`successfully rolled out` y el pod nuevo está en `Running`. Los datos no se pierden,
porque están en PostgreSQL, pero el bot puede tardar unos segundos en responder.

> PostgreSQL **no** se reinicia así: lo gestiona CloudNativePG. Ver la operación 7.

---

## 4. Escalar los workers a mano

**Cuándo:** para fijar un número de workers durante una prueba o una demostración.

Normalmente KEDA ajusta solo el número de workers entre 1 y 6, según los trabajos
que esperan en la cola: más o menos uno por cada 5 trabajos.

> `kubectl scale` **no sirve**: KEDA deshace el cambio en unos segundos. Hay que
> pausar KEDA indicándole el número de workers que queremos.

```bash
# Fijar 3 workers (KEDA queda en pausa)
kubectl annotate scaledobject n8n-worker -n etsiibot autoscaling.keda.sh/paused-replicas="3" --overwrite

# Volver al escalado automático
kubectl annotate scaledobject n8n-worker -n etsiibot autoscaling.keda.sh/paused-replicas-
```

**Cómo comprobar que va bien:**

```bash
kubectl get deploy n8n-worker -n etsiibot
kubectl get scaledobject n8n-worker -n etsiibot -o jsonpath='{.metadata.annotations}'
```

- `READY` muestra el número pedido, por ejemplo `3/3`.
- Mientras esté fijado, en las anotaciones aparece `paused-replicas`.
  **No olvides volver al automático**: si no, los workers no escalarán nunca.

---

## 5. Forzar una copia de seguridad

**Cuándo:** antes de un cambio arriesgado (una actualización, una restauración…).
Las copias automáticas se hacen cada día a las 3:00 (base de datos) y a las 3:30 (flujos).

```bash
# Copia de la base de datos
kubectl create job --from=cronjob/backup-postgres backup-manual -n etsiibot
kubectl logs -n etsiibot job/backup-manual -f
kubectl delete job backup-manual -n etsiibot

# Copia de los flujos
kubectl create job --from=cronjob/backup-flujos backup-manual-flujos -n etsiibot
kubectl logs -n etsiibot job/backup-manual-flujos -f
kubectl delete job backup-manual-flujos -n etsiibot
```

**Cómo comprobar que va bien:** el log termina con la lista de copias y aparece
una con la fecha y la hora de hoy.

> Si `create job` dice que el Job ya existe, quedó de una copia anterior: bórralo
> con el comando `delete` y repite.

---

## 6. Restaurar una copia

**Cuándo:** se han perdido datos de n8n (un flujo borrado, la base de datos dañada…).

El procedimiento completo está en [backups/restaurar.md](../backups/restaurar.md).

> Mientras se restaura, el bot está parado unos minutos. Se vuelve al momento de
> la copia: los cambios posteriores se pierden.

---

## 7. Comprobar el estado de PostgreSQL

**Cuándo:** n8n no arranca o da errores de base de datos.

```bash
kubectl get cluster pg-n8n -n etsiibot
kubectl get pods -n etsiibot -l cnpg.io/cluster=pg-n8n -L cnpg.io/instanceRole
```

**Cómo comprobar que va bien:**
- El clúster muestra `Cluster in healthy state` y 2 instancias listas.
- Hay dos pods en `Running`: uno con el papel `primary` y otro `replica`.

Si está instalado el plugin de CloudNativePG, este comando da más detalle
(cuál es el primario y si la réplica está al día):

```bash
kubectl cnpg status pg-n8n -n etsiibot
```

---

## Qué hacer cuando salta una alerta

Las alertas llegan al grupo de Telegram como **"🔴 Alerta en ETSIIBot: …"** y,
cuando se solucionan, como **"✅ Resuelto"**. Están definidas en
[monitorizacion/alertas/reglas.yml](../monitorizacion/alertas/reglas.yml).

| Alerta | Gravedad | Salta cuando |
|---|---|---|
| [N8nNoResponde](#n8nnoresponde) | Crítica | n8n lleva 2 min sin responder |
| [ColaAcumulada](#colaacumulada) | Aviso | Más de 50 trabajos esperando durante 5 min |
| [EjecucionesFallidas](#ejecucionesfallidas) | Aviso | Más de 5 ejecuciones fallidas en 15 min, durante 5 min |
| [NodoNoDisponible](#nodonodisponible) | Crítica | Un nodo lleva 2 min sin estar `Ready` |

### N8nNoResponde

**Qué significa:** Prometheus no puede leer las métricas de n8n. Lo normal es que
`n8n-main` esté caído, reiniciándose o colgado. El bot seguramente no responde.

**Qué hacer:**
1. Ver el estado de los pods: `kubectl get pods -n etsiibot`.
2. Si `n8n-main` está en `CrashLoopBackOff` o `Error`, leer su log de antes del
   reinicio (operación 2, con `--previous`).
3. n8n no arranca sin PostgreSQL ni Redis: comprobar PostgreSQL (operación 7) y
   que el pod `redis` está en `Running`.
4. Si `n8n-main` está en `Running` pero no responde, reiniciarlo (operación 3).

**Está resuelto cuando:** `n8n-main` está en `Running`, el bot responde a `/estado`
y llega el "✅ Resuelto".

### ColaAcumulada

**Qué significa:** se acumulan trabajos en la cola porque los workers no dan abasto.

**Qué hacer:**
1. Ver cuántos workers hay: `kubectl get deploy n8n-worker -n etsiibot`.
2. **Si ya hay 6** (el máximo), es un pico de carga, por ejemplo un `/estres` o una
   prueba de carga. Esperar a que baje. Si no baja, mirar los logs de los workers
   (operación 2).
3. **Si hay menos de 6 y no suben**, el problema es KEDA:
   - Comprobar que no se quedó en pausa (operación 4). Si aparece `paused-replicas`,
     volver al automático.
   - Ver su log: `kubectl logs -n keda deploy/keda-operator --tail=50`.
4. Comprobar que el pod `redis` está en `Running`.

**Está resuelto cuando:** la cola baja en el dashboard de n8n de Grafana y llega
el "✅ Resuelto".

### EjecucionesFallidas

**Qué significa:** varios flujos están terminando con error.

**Qué hacer:**
1. En el editor de n8n (ver *Acceso a las interfaces web* en el README), abrir
   **Executions**, filtrar por error y ver qué flujo y qué nodo fallan.
2. Ver los logs de los workers (operación 2).
3. Causas típicas:
   - Un servicio externo caído (Telegram, el calendario, Hacker News, Xataka):
     no depende de nosotros, se resuelve solo cuando el servicio vuelve.
   - Un problema con la credencial de Telegram: avisar a R1.

**Está resuelto cuando:** las ejecuciones nuevas salen en verde. La alerta se
resuelve sola cuando en los últimos 15 minutos hay 5 fallos o menos.

### NodoNoDisponible

**Qué significa:** al menos un nodo ha dejado de funcionar.

**Qué hacer:**
1. Ver cuál es: `kubectl get nodes`.
2. En Proxmox, comprobar si esa máquina está encendida. Si está apagada, encenderla (**Start**).
3. Si está encendida, entrar en su consola y mirar K3s:
   - nodo-1, nodo-2 y nodo-3: `sudo systemctl status k3s`
   - nodo-4, nodo-5 y nodo-6: `sudo systemctl status k3s-agent`

   Si está parado, arrancarlo con `sudo systemctl restart k3s` (o `k3s-agent`).
   Mirar también si se ha quedado sin memoria (`free -h`) o sin disco (`df -h`).

> Con un servidor caído el clúster sigue funcionando (2 de 3). Si caen dos,
> `kubectl` deja de responder: recuperar uno de ellos es lo primero.
> Kubernetes mueve los pods del nodo caído a otros nodos pasados unos 5 minutos.

**Está resuelto cuando:** el nodo vuelve a `Ready`, todos los pods están en
`Running` (`kubectl get pods -A`) y llega el "✅ Resuelto".
