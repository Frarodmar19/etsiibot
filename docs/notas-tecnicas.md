# Notas técnicas de ETSIIBot

Borrador. Las secciones marcadas como **pendiente** se completan cuando se despliegue esa parte en el clúster.

## 1. Arquitectura general

El sistema corre en 6 máquinas virtuales del Proxmox de la asignatura (Concordia), todas con Ubuntu Server 24.04 LTS y el usuario `ubuntu`. Juntas forman un clúster K3s.

| Nodo | IP | Tipo en K3s | Rol (`etsiibot/rol`) | Qué corre ahí |
|---|---|---|---|---|
| nodo-1 | 192.168.120.67 | Servidor | `control` | Plano de control, n8n main, Redis. Desde aquí se lanza Ansible |
| nodo-2 | 192.168.120.70 | Servidor | `datos` | Plano de control, PostgreSQL primario |
| nodo-3 | 192.168.120.74 | Servidor | `datos` | Plano de control, PostgreSQL réplica |
| nodo-4 | 192.168.120.78 | Agente | `workers` | Workers y procesos webhook de n8n |
| nodo-5 | 192.168.120.82 | Agente | `workers` | Workers y procesos webhook de n8n |
| nodo-6 | 192.168.120.86 | Agente | `monitorizacion` | Prometheus, Grafana, Alertmanager y un escritorio ligero para ver Grafana desde la consola de Proxmox |

Camino de un mensaje del bot:

1. Un usuario escribe un comando en el grupo de Telegram.
2. El flujo `receptor` de n8n pregunta a Telegram cada 5 segundos si hay mensajes nuevos (polling).
3. Por cada comando llama al subflujo correspondiente. La ejecución se mete en la cola de Redis.
4. Un worker libre la recoge, la ejecuta y responde en Telegram.
5. El estado de las ejecuciones y los flujos se guarda en PostgreSQL.

Todo lo de la aplicación vive en el namespace `etsiibot`.

## 2. Clúster K3s

- Versión: **v1.34.13+k3s1**.
- Elegimos K3s en vez de Kubernetes completo porque es un único binario, consume poca memoria y trae etcd integrado, que encaja con MVs pequeñas.
- **Tres servidores con etcd integrado.** etcd necesita mayoría (quórum) para aceptar cambios. Con 3 servidores la mayoría es 2, así que el clúster sigue funcionando si se cae uno. Con 2 servidores no ganaríamos nada: la caída de cualquiera dejaría sin mayoría.
- **Tres agentes** que solo ejecutan cargas, sin plano de control.
- Cada nodo lleva la etiqueta `etsiibot/rol`, que usamos para decidir dónde se coloca cada componente (PostgreSQL en los nodos de datos, workers en los de workers, etc.).
- Componentes desactivados:
  - **Traefik**: el bot funciona por polling y no necesitamos un ingress para recibir tráfico de fuera.
  - **local-storage**: guarda los datos en un solo nodo. Lo sustituye Longhorn, que replica. Además, K3s volvía a marcar `local-path` como almacenamiento por defecto en cada reinicio, así que lo quitamos del todo.
- El kubeconfig se genera con permisos `0644` para usar `kubectl` sin `sudo` desde nodo-1.

Comprobación:

```
$ kubectl get nodes
NAME     STATUS   ROLES                AGE   VERSION
nodo-1   Ready    control-plane,etcd   11h   v1.34.13+k3s1
nodo-2   Ready    control-plane,etcd   11h   v1.34.13+k3s1
nodo-3   Ready    control-plane,etcd   11h   v1.34.13+k3s1
nodo-4   Ready    <none>               11h   v1.34.13+k3s1
nodo-5   Ready    <none>               11h   v1.34.13+k3s1
nodo-6   Ready    <none>               11h   v1.34.13+k3s1
```

## 3. Automatización con Ansible

Todo el clúster se levanta desde nodo-1 con un solo comando:

```bash
export K3S_TOKEN=...
ansible-playbook site.yml
```

Estructura de `ansible/`:

- `inventario/proxmox.yml`: los 6 nodos en dos grupos, `servidores` y `agentes`, con su IP y su `rol_nodo`.
- `group_vars/all.yml`: versión de K3s, token (leído de la variable de entorno `K3S_TOKEN`, nunca escrito en el repo) e IP del servidor principal.
- Roles:
  - **`base`** (R4): paquetes, zona horaria Europe/Madrid, chrony, swap desactivada, `/etc/hosts` con todos los nodos y lo que necesita Longhorn (open-iscsi, iscsid y nfs-common). Como cloud-init reescribe `/etc/hosts` en cada arranque, también se modifica su plantilla.
  - **`k3s_servidor`**: escribe el token en `/etc/rancher/k3s/token` (permisos `0600`), genera `config.yaml` desde una plantilla, instala la versión fijada de K3s y espera a que responda el puerto 6443.
  - **`k3s_agente`**: igual, pero en modo agente y apuntando al servidor principal.

Orden de `site.yml`:

1. Rol `base` en todos los nodos.
2. `k3s_servidor` en nodo-1, que crea el clúster (`cluster-init`).
3. `k3s_servidor` en nodo-2 y nodo-3, de uno en uno (`serial: 1`), para que etcd no pierda el quórum mientras se unen.
4. `k3s_agente` en nodo-4, nodo-5 y nodo-6.

Decisiones:

- **Idempotencia.** El instalador solo se ejecuta si la versión instalada no coincide con la fijada, y K3s solo se reinicia (handler) cuando cambia el token o la configuración. Una segunda ejecución del playbook no cambia nada.
- **El token va en un fichero aparte (`token-file`)** y no dentro de `config.yaml`. Así `config.yaml` puede ser legible por todos sin exponer el secreto.
- **Versión fijada.** Instalamos siempre la misma versión de K3s para que el resultado sea reproducible.

## 4. Almacenamiento: Longhorn

- Versión: **v1.11.3**, instalada con su manifiesto (`k8s/longhorn/longhorn.yaml`).
- Es la StorageClass por defecto del clúster. Aun así, todos nuestros manifiestos indican `storageClassName: longhorn` de forma explícita.
- Cada volumen se guarda con **3 réplicas en nodos distintos**. Si se cae un nodo, el volumen sigue disponible con las otras dos copias y el pod puede arrancar en otro nodo con sus datos.

Prueba realizada: se creó un PVC de 1 GiB y un pod que escribe un fichero en él.

```
$ kubectl get pvc prueba-longhorn
NAME              STATUS   VOLUME                                     CAPACITY   STORAGECLASS
prueba-longhorn   Bound    pvc-18596f00-0e7a-4746-b951-8fa29b0395ae   1Gi        longhorn

$ kubectl exec prueba-longhorn -- cat /datos/prueba.txt
hola

$ kubectl get replicas.longhorn.io -n longhorn-system
NAME                                                  STATE     NODE
pvc-18596f00-...-r-887bdc8f                           running   nodo-5
pvc-18596f00-...-r-efb4d0a4                           running   nodo-2
pvc-18596f00-...-r-f927b672                           running   nodo-6
```

## 5. Base de datos y cola (pendiente, T08)

- **PostgreSQL con CloudNativePG.** El operador gestiona el clúster `pg-n8n`: un primario en nodo-2 y una réplica en nodo-3. Si cae el primario, promociona la réplica automáticamente.
  - Servicio de escritura: `pg-n8n-rw` (siempre apunta al primario).
  - Credenciales: secreto `pg-n8n-app` (`username`, `password`, `dbname`), generado por el operador.
- **Redis** en nodo-1, para la cola de trabajos de n8n. Su volumen va en Longhorn, así que si cae nodo-1 puede arrancar en otro nodo sin perder la cola.

Pendiente: prueba de failover.

## 6. n8n en modo cola (pendiente, T09)

- Versión: **n8n 2.48.5**.
- Tres tipos de proceso:
  - **main**: editor, programación de flujos (el `receptor` cada 5 s) y API. Pod con etiqueta `app=n8n-main`.
  - **webhook**: recibe las llamadas HTTP (el webhook `carga` de `/estres`).
  - **worker**: ejecuta los trabajos de la cola.
- Configuración en el ConfigMap `n8n-config` y secretos en `n8n-secretos`. La contraseña de la base de datos se lee directamente de `pg-n8n-app`.
- **Un único main:** el modo con varios main (multi-main) solo existe en los planes de pago de n8n. Si cae su nodo, Kubernetes lo vuelve a crear en otro.

Pendiente: recursos de cada proceso, probes, importación de flujos (T12).

## 7. Escalado (pendiente, T11)

- **KEDA** vigila la longitud de la cola de Redis (`bull:jobs:wait`) y escala el Deployment `n8n-worker` mediante el ScaledObject `n8n-worker`.
- Rango previsto: de 1 a 6 workers.
- Se prueba con `/estres`, que lanza hasta 500 ejecuciones del flujo `carga`.

Pendiente: umbral por worker, tiempos de subida y bajada, resultados de la prueba.

## 8. Monitorización (pendiente, T10)

- Prometheus v3.5.0, Alertmanager v0.28.1 y Grafana 12.1.0, en nodo-6.
- Dashboards de R3: n8n, clúster y PostgreSQL.
- Alertas al grupo de Telegram. El token del bot se lee de un fichero (`bot_token_file`), no se escribe en la configuración.
- El comando `/estado` del bot consulta Prometheus y devuelve nodos listos, workers, trabajos en cola y fallos de la última hora.

Pendiente: despliegue en el clúster, reglas de alertas unificadas en `monitorizacion/alertas/`.

## 9. Copias de seguridad

Manifiestos en `backups/` (R4):

| Qué | Cuándo | Cómo | Retención |
|---|---|---|---|
| Base de datos | Todos los días a las 3:00 | `pg_dump` en formato custom | 7 días |
| Flujos | Todos los días a las 3:30 | `n8n export:workflow --separate` | 7 días |

- Se guardan en el PVC `backups` (5 GiB, Longhorn).
- El procedimiento de restauración está en `backups/restaurar.md`. Para restaurar se pausa KEDA, se paran los procesos de n8n, se restaura con `pg_restore` y se vuelve a arrancar.
- **RPO:** 24 horas, porque la copia es diaria.
- **RTO:** pendiente de medir (T42).

## 10. Decisiones y limitaciones

- **Polling en lugar de webhooks de Telegram.** Las MVs no son accesibles desde fuera de Concordia, así que Telegram no puede llamarnos. El bot tarda unos segundos más en responder.
- **Un único n8n main** (ver sección 6).
- **Las copias están dentro del clúster.** Protegen frente a errores y caídas de nodos, pero no frente a la pérdida del Proxmox entero. En producción se mandarían fuera (por ejemplo, a un almacenamiento S3).
- **Un solo servidor físico.** Los 6 nodos son virtuales, así que el hardware de Concordia es un punto único de fallo que no controlamos.