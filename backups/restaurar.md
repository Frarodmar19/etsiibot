# Restaurar las copias de seguridad

Usa este procedimiento si se pierden datos de n8n: flujos borrados, base de datos dañada, etc.
Todos los comandos se ejecutan desde nodo-1, en la raíz del repositorio.

## 1. Ver qué copias hay

```bash
kubectl apply -f backups/pod-restaurar.yaml
kubectl wait --for=condition=Ready pod/restaurar -n etsiibot --timeout=120s
kubectl exec -n etsiibot restaurar -- ls -lh /backups/postgres /backups/flujos
```

Elige la copia más reciente anterior al problema.

## 2. Parar n8n

Para que nadie escriba en la base de datos mientras se restaura.

```bash
kubectl annotate scaledobject n8n-worker -n etsiibot autoscaling.keda.sh/paused-replicas="0" --overwrite
kubectl scale deploy n8n-main n8n-webhook n8n-worker --replicas=0 -n etsiibot
kubectl get pods -n etsiibot
```

Comprobación: ya no aparece ningún pod `n8n-…`.

## 3. Restaurar la base de datos

```bash
kubectl exec -n etsiibot restaurar -- sh -c 'pg_restore --clean --if-exists -d "$PGDATABASE" /backups/postgres/<FICHERO>.dump'
```

## 4. Volver a arrancar n8n

```bash
kubectl scale deploy n8n-main --replicas=1 -n etsiibot
kubectl scale deploy n8n-webhook --replicas=1 -n etsiibot
kubectl annotate scaledobject n8n-worker -n etsiibot autoscaling.keda.sh/paused-replicas-
kubectl get pods -n etsiibot
```

Comprobación: los pods están `Running`, los flujos aparecen en el editor y el bot responde a `/entregas` en Telegram.

## 5. Restaurar solo los flujos (sin tocar la base de datos)

```bash
kubectl cp etsiibot/restaurar:/backups/flujos/<FECHA> ./flujos-restaurar
kubectl get pods -n etsiibot -l app=n8n-main
kubectl cp ./flujos-restaurar etsiibot/<POD_N8N_MAIN>:/tmp/flujos-restaurar
kubectl exec -n etsiibot <POD_N8N_MAIN> -- n8n import:workflow --separate --input=/tmp/flujos-restaurar/ --activeState=fromJson
```

`--activeState=fromJson` deja cada flujo publicado o sin publicar, como estaba en la copia.

## 6. Hacer una copia manual

Útil antes de un cambio arriesgado.

```bash
kubectl create job --from=cronjob/backup-postgres backup-manual -n etsiibot
kubectl logs -n etsiibot job/backup-manual -f
kubectl delete job backup-manual -n etsiibot
```

## 7. Al terminar: borrar el pod temporal

```bash
kubectl delete -f backups/pod-restaurar.yaml
```

Importante: el disco de las copias solo puede estar montado en un nodo a la vez. Si el pod se queda encendido, la copia de las 3:00 podría fallar.

## Datos para la memoria

- **RPO** (datos que se pueden perder como máximo): 24 horas, porque la copia es diaria.
- **RTO** (tiempo de recuperación): 5 min 40 s (restauración en sí, unos 3-4 min).
- **Limitación:** las copias están dentro del propio clúster. En producción se enviarían fuera, por ejemplo a un almacenamiento S3.