# Notas técnicas de ETSIIBot

Versión final (T13). Recoge cómo está montado el sistema en el clúster, por qué se ha hecho así, los problemas que han salido y los resultados medidos. Es la base para las secciones técnicas de la memoria (R6), la relación con la teoría (R7) y las diapositivas y el banco de preguntas (R8). Redactad con vuestras palabras a partir de aquí; no copiéis tal cual.

## 1. Arquitectura general

El sistema corre en 6 máquinas virtuales del Proxmox de la asignatura (Concordia). Todas tienen Ubuntu Server 24.04 LTS, 3 vCPU, 3 GB de RAM y 20 GB de disco, y se usan con el usuario `ubuntu`. Juntas forman un clúster K3s.

| Nodo | IP | Tipo en K3s | Rol (`etsiibot/rol`) | Qué corre ahí |
|---|---|---|---|---|
| nodo-1 | 192.168.120.67 | Servidor | `control` | Plano de control, n8n main, Redis, operador de monitorización. Desde aquí se lanza Ansible |
| nodo-2 | 192.168.120.70 | Servidor | `datos` | Plano de control, PostgreSQL primario |
| nodo-3 | 192.168.120.74 | Servidor | `datos` | Plano de control, PostgreSQL réplica, kube-state-metrics |
| nodo-4 | 192.168.120.78 | Agente | `workers` | Workers y proceso webhook de n8n |
| nodo-5 | 192.168.120.82 | Agente | `workers` | Workers de n8n, Grafana |
| nodo-6 | 192.168.120.86 | Agente | `monitorizacion` | Prometheus, Alertmanager y un escritorio ligero para ver Grafana y n8n |

Algunos componentes (Grafana, kube-state-metrics, el operador de monitorización, los workers extra) no tienen un nodo fijo: Kubernetes los coloca donde hay memoria libre. La tabla refleja dónde estaban al cerrar estas notas.

Camino de un mensaje del bot:

1. Un usuario escribe un comando en el grupo de Telegram.
2. El flujo `receptor` de n8n pregunta a Telegram cada 5 segundos si hay mensajes nuevos (polling).
3. Por cada comando llama al subflujo correspondiente. La ejecución entra en la cola de Redis.
4. Un worker libre la recoge, la ejecuta y responde en Telegram.
5. El estado de las ejecuciones, los flujos y las credenciales se guarda en PostgreSQL.

Todo lo de la aplicación vive en el namespace `etsiibot`; la monitorización, en `monitorizacion`; KEDA, en `keda`.

**Acceso a las interfaces web.** Las MVs no son accesibles desde fuera de Concordia, así que no se puede abrir nada del clúster desde nuestros ordenadores. Para ver el editor de n8n y Grafana se entra por la consola noVNC de Proxmox al escritorio de nodo-6 y, desde su navegador, a los NodePort:

- n8n: `http://192.168.120.67:30678`
- Grafana: `http://192.168.120.67:30300`

## 2. Clúster K3s

- Versión: **v1.34.13+k3s1**.
- Elegimos K3s en vez de Kubernetes completo porque es un único binario, consume poca memoria y trae etcd integrado, que encaja con MVs de 3 GB.
- **Tres servidores con etcd integrado.** etcd necesita mayoría (quórum) para aceptar cambios. Con 3 servidores la mayoría es 2, así que el clúster sigue funcionando si se cae uno. Con 2 no ganaríamos nada: la caída de cualquiera dejaría sin mayoría.
- **Tres agentes** que solo ejecutan cargas, sin plano de control.
- Cada nodo lleva la etiqueta `etsiibot/rol`, que se usa para colocar los componentes (PostgreSQL en los nodos de datos, workers en los de workers, Prometheus en el de monitorización).
- Componentes de K3s desactivados:
  - **Traefik**: el bot funciona por polling y no hace falta un ingress.
  - **local-storage**: guarda los datos en un solo nodo. Lo sustituye Longhorn, que replica. Además, al intentar quitarle la marca de almacenamiento por defecto, K3s la volvía a poner, porque lo gestiona como complemento propio. Desactivarlo del todo fue la solución.
- El kubeconfig se genera con permisos `0644` para usar `kubectl` sin `sudo` desde nodo-1.

```
$ kubectl get nodes
NAME     STATUS   ROLES                AGE   VERSION
nodo-1   Ready    control-plane,etcd   18h   v1.34.13+k3s1
nodo-2   Ready    control-plane,etcd   18h   v1.34.13+k3s1
nodo-3   Ready    control-plane,etcd   18h   v1.34.13+k3s1
nodo-4   Ready    <none>               18h   v1.34.13+k3s1
nodo-5   Ready    <none>               18h   v1.34.13+k3s1
nodo-6   Ready    <none>               18h   v1.34.13+k3s1
```

## 3. Automatización con Ansible

### Despliegue completo en dos comandos

Desde nodo-1, con el repositorio clonado:

```bash
export K3S_TOKEN=... TELEGRAM_BOT_TOKEN=... CALENDARIO_ICS_URL=... GRAFANA_PASSWORD=...
ansible-playbook ansible/site.yml
./scripts/importar-flujos.sh
```

El primero prepara las MVs, monta K3s y despliega toda la plataforma. El segundo mete en n8n la credencial de Telegram y los flujos del bot, y los publica.

### Estructura de `ansible/`

- `inventario/proxmox.yml`: los 6 nodos en dos grupos, `servidores` y `agentes`, con su IP y su `rol_nodo`.
- `group_vars/all.yml`: versión de K3s, token (leído de `K3S_TOKEN`, nunca escrito en el repo), IP del servidor principal y contraseña del escritorio (de `ESCRITORIO_PASSWORD`, opcional).
- Roles:
  - **`base`** (R4): actualizaciones, paquetes, zona horaria Europe/Madrid, chrony, swap desactivada, `/etc/hosts` con todos los nodos (también en la plantilla de cloud-init, que si no lo reescribe al arrancar) y lo que necesita Longhorn: open-iscsi, iscsid, nfs-common y excluir sus discos de multipath.
  - **`k3s_servidor`**: escribe el token en `/etc/rancher/k3s/token` (`0600`), genera `config.yaml` desde plantilla, instala la versión fijada de K3s y espera al puerto 6443.
  - **`k3s_agente`**: igual, en modo agente y apuntando al servidor principal.
  - **`plataforma`**: despliega todo lo que corre en el clúster (ver más abajo).
  - **`escritorio`**: el entorno gráfico de nodo-6 (sección 10).

### Orden de `site.yml`

1. `base` en todos los nodos.
2. `k3s_servidor` en nodo-1, que crea el clúster (`cluster-init`).
3. `k3s_servidor` en nodo-2 y nodo-3, de uno en uno (`serial: 1`), para que etcd no pierda el quórum mientras se unen.
4. `k3s_agente` en nodo-4, nodo-5 y nodo-6.
5. `plataforma` en nodo-1.
6. `escritorio` en nodo-6.

### El rol `plataforma`

Usa la colección `kubernetes.core` de Ansible (módulos `k8s` y `helm`), que compara lo que hay en el clúster con lo que se pide y solo aplica las diferencias. En orden:

1. Instala `python3-kubernetes` (lo necesitan los módulos), Helm si no está y su plugin `helm diff`.
2. Longhorn, desde su manifiesto en `k8s/longhorn/`, y espera a que esté listo.
3. Namespaces `etsiibot` y `monitorizacion`.
4. Secretos `n8n-secretos`, `alertmanager-telegram` y `grafana-admin`, **solo si no existen**. Los valores salen de variables de entorno. La clave de cifrado de n8n se genera aleatoria la primera vez y no se vuelve a tocar: si cambiara, n8n no podría descifrar la credencial de Telegram guardada en PostgreSQL.
5. Operador de CloudNativePG y espera.
6. Clúster de PostgreSQL y Redis; espera a que PostgreSQL esté listo.
7. n8n (configuración y Deployments).
8. kube-prometheus-stack con Helm, los dashboards de Grafana, las reglas de alertas (desde `monitorizacion/alertas/reglas.yml`, como recurso `PrometheusRule`) y los monitores de n8n y PostgreSQL.
9. KEDA con Helm y el escalado de los workers.
10. Las copias de seguridad (volumen y CronJobs).

### Idempotencia

Ejecutar el playbook otra vez no cambia nada: la segunda ejecución sobre el clúster ya desplegado termina con `changed=0`. Lo conseguimos así:

- El instalador de K3s solo se ejecuta si la versión instalada no es la fijada, y K3s solo se reinicia cuando cambia su configuración o el token.
- Los manifiestos se aplican comparando con el estado actual.
- Las esperas (`kubectl rollout status`, `kubectl wait`) se marcan como que no cambian nada.
- CloudNativePG solo se aplica si la versión de su imagen no es la fijada.

La única excepción es la tarea del rol `base` que instala actualizaciones de Ubuntu: marca cambio cuando hay paquetes nuevos, que es lo esperado.

### Problemas encontrados

- **El cliente de Python de apt es antiguo** (`python3-kubernetes` 22.6) y falla con las definiciones de CloudNativePG, que contienen un campo llamado `self`. El operador se aplica con `kubectl apply --server-side` en lugar del módulo.
- **lightdm en Ubuntu se activa mediante un alias** (`display-manager.service`). Desactivarlo con Ansible marcaba cambio en cada ejecución. Como nodo-6 arranca en modo texto, basta con dejarlo parado.
- **Los dashboards** se cargan con `kubectl create configmap ... | kubectl apply`, porque Ansible convierte el JSON de los ficheros en objetos al leerlos. Las reglas de alertas, igual: contienen `{{ $labels.instance }}`, que Ansible tomaría por variables suyas.
- **Sin el plugin `helm diff`**, el módulo de Helm de Ansible no detecta todos los cambios en los valores de un chart. El rol lo instala antes de usar Helm.

### Importar los flujos: `scripts/importar-flujos.sh`

Va aparte del playbook porque al reimportar un flujo n8n lo despublica, y no conviene que pase cada vez que se ejecuta Ansible. El script:

1. Importa la credencial "Telegram ETSIIBot" con su ID fijo (`E3S5y8cFDtGBfyAd`), que es el que esperan los nodos de los flujos. El token se pasa directamente al pod y se borra en cuanto n8n lo cifra; nunca queda escrito en nodo-1.
2. Copia los JSON de `n8n/flujos/` al pod de n8n-main y los importa con `import:workflow --separate`, que conserva los IDs (el `receptor` llama a los subflujos por ID).
3. Los publica con `publish:workflow` en orden: primero los subflujos y `carga`, y el `receptor` el último, para que nunca llame a un subflujo sin publicar.

## 4. Almacenamiento: Longhorn

- Versión: **v1.11.3**, instalada desde su manifiesto (`k8s/longhorn/longhorn.yaml`).
- Es la StorageClass por defecto. Aun así, todos nuestros manifiestos indican `storageClassName: longhorn`.
- Cada volumen se guarda con **3 réplicas en nodos distintos**. Si cae un nodo, el volumen sigue disponible y el pod puede arrancar en otro nodo con sus datos.
- Lo usan PostgreSQL (2 × 5 GiB), Redis (1 GiB), Prometheus (5 GiB) y las copias de seguridad (5 GiB).

Prueba realizada: PVC de 1 GiB con un pod que escribe un fichero.

```
$ kubectl get pvc prueba-longhorn
NAME              STATUS   VOLUME                                     CAPACITY   STORAGECLASS
prueba-longhorn   Bound    pvc-18596f00-0e7a-4746-b951-8fa29b0395ae   1Gi        longhorn

$ kubectl exec prueba-longhorn -- cat /datos/prueba.txt
hola

$ kubectl get replicas.longhorn.io -n longhorn-system
NAME                            STATE     NODE
pvc-18596f00-...-r-887bdc8f     running   nodo-5
pvc-18596f00-...-r-efb4d0a4     running   nodo-2
pvc-18596f00-...-r-f927b672     running   nodo-6
```

## 5. Base de datos y cola

### PostgreSQL con CloudNativePG

- Operador **CloudNativePG 1.30.0**. Gestiona el clúster `pg-n8n` (`k8s/postgres/cluster.yaml`).
- **2 instancias**: primario en nodo-2 y réplica en nodo-3, con replicación por streaming. Si cae el primario, el operador promociona la réplica automáticamente.
- Colocación: `nodeSelector` con `etsiibot/rol: datos` y anti-afinidad obligatoria por nodo, así que las dos instancias nunca comparten MV.
- Al crearse, el clúster inicializa la base de datos `n8n` con el usuario `n8n`. El operador genera el secreto `pg-n8n-app` (`username`, `password`, `dbname`), del que leen n8n y las copias.
- n8n se conecta siempre al servicio `pg-n8n-rw`, que apunta al primario aunque cambie de nodo.
- **PostgreSQL 16** (imagen `ghcr.io/cloudnative-pg/postgresql:16-standard-trixie`). CloudNativePG 1.30 trae la 18 por defecto, pero fijamos la 16 porque las copias de R4 usan `pg_dump` de la imagen `postgres:16` (no puede volcar una versión más nueva que la suya) y el entorno local también usa la 16.

```
$ kubectl get cluster -n etsiibot
NAME     INSTANCES   READY   STATUS                     PRIMARY
pg-n8n   2           2       Cluster in healthy state   pg-n8n-1
```

### Redis

- `redis:7-alpine` con persistencia AOF (`--appendonly yes`) en un volumen de Longhorn de 1 GiB. Si el pod se reinicia, la cola se recupera del disco.
- Deployment de una réplica con `strategy: Recreate`: el volumen solo puede montarse en un nodo a la vez, así que primero se para el pod viejo y luego arranca el nuevo.
- Afinidad **preferida** a nodo-1: va ahí si puede, pero si nodo-1 cae, Kubernetes puede moverlo a otro nodo con su volumen.
- Servicio `redis`, que es el nombre que usa n8n.

## 6. n8n en modo cola y el bot

### Procesos

Versión: **n8n 2.48.5**, la misma imagen para los tres procesos.

| Proceso | Comando | Réplicas | Dónde | Para qué |
|---|---|---|---|---|
| main | (sin argumentos) | 1 | nodo-1 preferido | Editor, flujos programados (el `receptor` cada 5 s), API. Etiqueta `app=n8n-main`, NodePort 30678 |
| webhook | `webhook` | 1 | nodos de workers | Recibe las llamadas HTTP (el webhook `carga` de `/estres`) |
| worker | `worker --concurrency=5` | 1 a 6 (KEDA) | nodos de workers | Ejecuta los trabajos de la cola, 5 a la vez cada uno |

- Sondas `/healthz` en los tres. En los workers hace falta `QUEUE_HEALTH_CHECK_ACTIVE=true` para que respondan.
- **Un único main.** El modo con varios main (multi-main) solo está en los planes de pago Business y Enterprise de n8n. Si cae su nodo, Kubernetes lo crea en otro; mientras tanto, los workers terminan lo que ya estaba en la cola.

### Configuración (`k8s/n8n/configmap.yaml`)

| Variable | Valor | Por qué |
|---|---|---|
| `EXECUTIONS_MODE` | `queue` | Modo cola con Redis |
| `DB_TYPE`, `DB_POSTGRESDB_HOST` | `postgresdb`, `pg-n8n-rw` | Siempre contra el primario |
| `QUEUE_BULL_REDIS_HOST` | `redis` | La cola |
| `N8N_DISABLE_PRODUCTION_MAIN_PROCESS` | `true` | El main no ejecuta trabajos; todo va a los workers |
| `OFFLOAD_MANUAL_EXECUTIONS_TO_WORKERS` | `true` | También las ejecuciones lanzadas desde el editor |
| `N8N_METRICS`, `N8N_METRICS_INCLUDE_QUEUE_METRICS` | `true` | Métricas para Prometheus, incluida la cola |
| `N8N_SECURE_COOKIE` | `false` | Se entra al editor por http desde nodo-6 |
| `N8N_BLOCK_ENV_ACCESS_IN_NODE` | `false` | Los flujos leen variables de entorno (`$env`) |
| `N8N_WEBHOOK_CARGA_URL` | `http://n8n-webhook:5678/webhook/carga` | Lo usa `/estres` |
| `PROMETHEUS_URL` | `http://prometheus.monitorizacion:9090` | Lo usa `/estado` |
| `TELEGRAM_CHAT_ID` | ID del grupo de producción | Avisos diarios de entregas |

El usuario y la contraseña de PostgreSQL se leen directamente del secreto `pg-n8n-app`. El token del bot, la URL del calendario y la clave de cifrado, de `n8n-secretos`.

### El bot

| Comando | Qué hace |
|---|---|
| `/entregas` | Lee el calendario compartido (ICS de Google Calendar) y responde con las entregas de los próximos 14 días |
| `/resumen` | Titulares de Hacker News y Xataka (RSS) |
| `/estado` | Consulta Prometheus: nodos listos, workers, trabajos en cola y fallos de la última hora |
| `/estres [N]` | Lanza N ejecuciones del flujo `carga` (200 por defecto, 500 como máximo) para demostrar el escalado |
| `/ayuda` | Lista de comandos |

Además, `avisos-entregas` avisa al grupo cada día a las 9:00 de las entregas de mañana y pasado mañana.

- 9 flujos en `n8n/flujos/`: `receptor`, `leer-calendario`, `entregas`, `avisos-entregas`, `resumen`, `estado`, `estres`, `carga` y `ayuda`.
- El `receptor` guarda el `offset` del último mensaje (`update_id + 1`) en los datos estáticos del flujo y se lo pasa a Telegram en la siguiente consulta, así que nunca procesa un mensaje dos veces.
- Llama a los subflujos sin esperar a que terminen, para que el `offset` quede guardado antes de la siguiente consulta.
- **Dos bots:** `@etsiibot_cimsi_bot` para el clúster y uno de pruebas para el entorno local. Telegram solo permite un lector de `getUpdates` por bot; si dos `receptor` usaran el mismo, se quitarían los mensajes.
- En n8n 2.x los flujos ya no se "activan": se **publican**. Los subflujos también tienen que estar publicados para poder llamarlos.

## 7. Escalado con KEDA

- **KEDA 2.21.0**, instalado con Helm.
- ScaledObject `n8n-worker` (`k8s/keda/scaledobject.yaml`):

| Parámetro | Valor | Qué significa |
|---|---|---|
| Disparador | `redis`, lista `bull:jobs:wait` | Trabajos de n8n esperando a un worker |
| `listLength` | 5 | 1 worker por cada 5 trabajos en espera; coincide con `--concurrency=5` |
| `minReplicaCount` / `maxReplicaCount` | 1 / 6 | Siempre hay al menos un worker y nunca más de 6, por la memoria de nodo-4 y nodo-5 |
| `pollingInterval` | 5 s | Cada cuánto mira la cola |
| Bajada (`stabilizationWindowSeconds`) | 60 s | Cuánto espera con la cola vacía antes de quitar workers |

- El Deployment del worker no lleva `replicas`: lo decide KEDA. Si lo llevara, cada vez que se aplicara el fichero volvería a 1 y se pelearía con KEDA.
- Por qué KEDA y no el autoescalado normal por CPU: un worker de n8n esperando una respuesta HTTP o en un nodo `Wait` apenas usa CPU, así que la CPU no refleja la carga real. La longitud de la cola sí.
- Para pausar el escalado (pruebas, restauraciones): `kubectl annotate scaledobject n8n-worker -n etsiibot autoscaling.keda.sh/paused-replicas="N" --overwrite`. Para reanudarlo, la misma anotación con un `-` al final.

### Resultado medido (4 dic, `/estres 200`)

| Hora aprox. | Evento |
|---|---|
| 18:47:30 | 1 → 5 workers |
| 18:47:45 | 5 → 6 workers (máximo) |
| 18:49:00 | 6 → 1 worker |

- 200 de 200 ejecuciones de `carga` correctas, ninguna fallida.
- Ciclo completo 1 → 6 → 1 en unos 2 minutos y medio.
- Los workers sobrantes terminan como `Completed`: antes de cerrarse acaban lo que estaban ejecutando.

## 8. Monitorización y alertas

- **kube-prometheus-stack 94.3.0** con Helm (`monitorizacion/k8s/values.yaml`): Prometheus, Alertmanager (v0.35.1), Grafana, node-exporter en los 6 nodos y kube-state-metrics.
- Desactivado lo que no encaja con K3s: la lectura de controller-manager, scheduler, proxy y etcd (K3s no los expone como espera el chart y saltarían alertas falsas). También las reglas de alerta por defecto del chart, para no llenar el grupo de Telegram.
- **Prometheus y Alertmanager en nodo-6.** Prometheus guarda 7 días de datos en un volumen de Longhorn de 5 GiB.
- **Qué lee Prometheus:**
  - n8n main, webhook y workers, mediante un ServiceMonitor sobre los Services con la etiqueta `etsiibot/metricas`. El Service de los workers es *headless* para que Prometheus vea cada worker por separado, también los que va creando KEDA. El main se renombra a `job="n8n"`, que es el nombre que usan las alertas y los dashboards de R3.
  - PostgreSQL, mediante un PodMonitor sobre las instancias de CloudNativePG.
  - Los nodos (node-exporter), Kubernetes (kube-state-metrics), el kubelet, la API y CoreDNS.
- **Grafana** en el NodePort 30300, con usuario y contraseña del secreto `grafana-admin`. Los 3 dashboards de R3 (clúster, n8n y PostgreSQL) se cargan solos desde un ConfigMap etiquetado `grafana_dashboard`, en la carpeta ETSIIBot.
- **Alertas (R3)**, en `monitorizacion/alertas/reglas.yml`. Es la única copia: la usan tanto el entorno local como el clúster.

| Alerta | Cuándo salta |
|---|---|
| `N8nNoResponde` | Prometheus no puede leer n8n durante 2 min |
| `ColaAcumulada` | Más de 50 trabajos esperando durante 5 min |
| `EjecucionesFallidas` | Más de 5 fallos en 15 min, mantenido 5 min |
| `NodoNoDisponible` | Algún nodo no está Ready durante 2 min |

- Alertmanager las manda al grupo de producción de Telegram con el bot de producción, y avisa también cuando se resuelven. El token se lee de un fichero montado desde el secreto `alertmanager-telegram` (`bot_token_file`), no aparece en la configuración.
- Un Service `prometheus` en `monitorizacion` da a Prometheus un nombre fijo para `/estado`.

### Problemas encontrados

- **nodo-6 se quedó sin memoria** (64 MB libres de 3 GB) con Prometheus, Grafana, Longhorn y el escritorio a la vez, y Kubernetes empezó a echar pods. Solución: en nodo-6 solo se quedan Prometheus y Alertmanager; Grafana, kube-state-metrics y el operador van donde haya sitio. Y el escritorio solo se enciende cuando hace falta.
- **Alertmanager no arrancaba:** el chart trae una ruta por defecto hacia un receptor `"null"`. Al sustituir la lista de receptores por la nuestra, esa ruta apuntaba a algo inexistente y el operador rechazaba la configuración. Se arregla con `routes: []`.

Prueba realizada: alerta manual a la API de Alertmanager → llega al grupo "🔴 Alerta en ETSIIBot: …" y, al resolverse, "✅ Resuelto".

## 9. Copias de seguridad

Manifiestos en `backups/` (R4), desplegados por el rol `plataforma`:

| Qué | Cuándo | Cómo | Retención |
|---|---|---|---|
| Base de datos | Todos los días a las 3:00 | `pg_dump` en formato custom | 7 días |
| Flujos | Todos los días a las 3:30 | `n8n export:workflow --separate` | 7 días |

- Se guardan en el volumen `backups` (5 GiB, Longhorn).
- Restauración: `backups/restaurar.md`. Se pausa KEDA, se paran los procesos de n8n, se restaura con `pg_restore --clean --if-exists` desde un pod temporal y se vuelve a arrancar.
- **RPO:** 24 horas, porque la copia es diaria.
- **RTO:** pendiente de medir (prueba PR-07).

Prueba realizada (5 dic): copia manual lanzada desde el CronJob, completada, fichero `n8n-2026-12-05-1717.dump` de 987 KB.

## 10. Escritorio de nodo-6

- Hace falta porque no se puede abrir ninguna web del clúster desde fuera de Concordia, y sin él no se podría enseñar Grafana en la demo.
- Rol `escritorio`: Xfce, lightdm con la sesión `xfce` por defecto, teclado en español y el navegador Epiphany. Sin paquetes recomendados, para ocupar lo mínimo.
- nodo-6 arranca en modo texto y lightdm queda parado. Se enciende con `sudo systemctl start lightdm` solo para mirar Grafana o n8n, y se apaga después. Con 3 GB, tenerlo siempre encendido dejaba sin memoria a Prometheus.
- Se entra por la consola **noVNC** de Proxmox (no xterm.js).
- Problemas: lightdm buscaba una sesión llamada `ubuntu` que no existe y devolvía a la pantalla de inicio aunque la contraseña fuera correcta; y la pantalla de inicio usa el teclado inglés. Ambos resueltos en el rol.

## 11. Secretos y repositorio

- Ningún secreto en el repositorio. Se pasan como variables de entorno al lanzar Ansible o el script, y viven en Secrets de Kubernetes.
- Antes de hacer público el repositorio se revisó todo el historial: el único token que aparecía era el del bot de pruebas, ya revocado. Los ficheros de secretos locales (`local/.env`, `local/secretos/`) nunca se subieron.
- `main` está protegido: solo se cambia mediante PR aprobada por R1 (fichero `.github/CODEOWNERS`).

## 12. Decisiones y limitaciones

- **Polling en lugar de webhooks de Telegram.** Las MVs no son accesibles desde fuera, así que Telegram no puede llamarnos. El bot tarda unos segundos más en responder.
- **Un único n8n main** (sección 6).
- **Las copias están dentro del clúster.** Protegen frente a errores y caídas de nodos, pero no frente a perder el Proxmox entero. En producción se mandarían fuera, por ejemplo a un almacenamiento S3.
- **Un solo servidor físico.** Los 6 nodos son virtuales, así que el hardware de Concordia es un punto único de fallo que no controlamos.
- **PostgreSQL 16.** n8n 2.48 avisa de que la 16 ya solo tiene soporte de compatibilidad y recomienda la 17. Funciona; subir de versión implicaría cambiar también la imagen de las copias.
- **PostgreSQL replicado dos veces.** CloudNativePG ya replica entre nodo-2 y nodo-3, y además Longhorn guarda 3 copias de cada volumen. Es redundante; una mejora sería una StorageClass de Longhorn con una sola réplica para PostgreSQL.
- **Memoria justa.** Con 3 GB por nodo, el número de workers está limitado a 6 y el escritorio de nodo-6 no puede estar siempre encendido.
- **Prueba de despliegue desde cero pendiente.** El playbook y el script se han probado sobre el clúster ya montado (`changed=0`). Falta restaurar las MVs al snapshot con solo K3s y medir cuánto tarda en levantarse todo.