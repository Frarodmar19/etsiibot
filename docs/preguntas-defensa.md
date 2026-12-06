# Banco de preguntas para la defensa · ETSIIBot

> Documento de preparación para la defensa del **17 de diciembre** (turno de 10 minutos de preguntas del tribunal).  
> Cada respuesta corta está pensada para decirse en **menos de 20–30 segundos**.  
> Alineado con la versión final de `docs/notas-tecnicas.md` (T13). Los campos marcados como `[completar tras T42/T53]` se rellenarán cuando finalicen las pruebas de resiliencia y carga `k6` sobre el clúster.

---

## Decisiones de diseño y herramientas

### 1. ¿Por qué n8n y no otra herramienta como Apache Airflow o Node-RED?
**Respuesta corta:** Necesitábamos una plataforma visual orientada a integraciones y webhooks que se pudiera autoalojar y escalar en modo distribuido. n8n permite ejecutar flujos en modo cola con varios workers, algo que encaja mucho mejor con nuestro bot que Node-RED (pensado para IoT en una sola instancia) o Airflow (orientado a pipelines de datos en Python).  
**Si insisten:** Su arquitectura en modo cola separa el proceso `main` de `webhook` y los `worker` usando Redis y PostgreSQL, lo que nos permite demostrar escalado horizontal con KEDA y tolerancia a fallos.  
**Lo sabe explicar mejor:** R7 / R1

### 2. ¿Por qué K3s y no Kubernetes completo o Docker Swarm?
**Respuesta corta:** K3s es Kubernetes certificado empaquetado en un único binario que consume poca memoria y trae `etcd` integrado, por lo que encaja con nuestras 6 máquinas virtuales de 3 GB de RAM. Frente a Docker Swarm, nos da acceso a operadores reales del ecosistema Kubernetes como CloudNativePG, Longhorn, KEDA y `kube-prometheus-stack`.  
**Si insisten:** Desplegamos K3s `v1.34.13+k3s1` desactivando Traefik (no tenemos tráfico entrante) y `local-storage` (sustituido por Longhorn para replicar volúmenes entre nodos).  
**Lo sabe explicar mejor:** R1 / R7

### 3. ¿Por qué KEDA y no el autoescalado estándar de Kubernetes (HPA)?
**Respuesta corta:** El HPA estándar escala según el consumo de CPU o memoria, pero en n8n un worker esperando una respuesta HTTP o en un nodo `Wait` apenas consume CPU. KEDA nos permite escalar directamente según la longitud real de la cola de trabajos pendientes en Redis.  
**Si insisten:** El `ScaledObject` de KEDA (`2.21.0`) consulta la lista `bull:jobs:wait` en Redis cada 5 segundos y ajusta las réplicas de `n8n-worker` entre 1 y 6 según la cola acumulada (`listLength: 5`, coincidiendo con `--concurrency=5`).  
**Lo sabe explicar mejor:** R1 / R7

### 4. ¿Por qué Proxmox con 6 MVs y no una sola máquina o Raspberry Pi?
**Respuesta corta:** Desplegar sobre 6 máquinas virtuales en el servidor Proxmox de la asignatura nos permite montar un clúster multinodo real sin depender de hardware físico externo y evitando el punto único de fallo que supondría una sola máquina. Además, podemos separar roles de control, datos, workers y monitorización.  
**Si insisten:** Con una sola MV no podríamos demostrar quórum de `etcd` en 3 servidores, failover entre nodos de PostgreSQL ni la reprogramación de pods al apagar un nodo.  
**Lo sabe explicar mejor:** R1 / R8

### 5. ¿Por qué Ansible y no Terraform o hacerlo a mano?
**Respuesta corta:** Las 6 MVs ya nos las entrega creadas el profesor en Proxmox, así que no necesitamos aprovisionar infraestructura desde cero (el punto fuerte de Terraform), sino configurar los nodos y desplegar toda la plataforma de forma reproducible e idempotente. Con Ansible levantamos el sistema desde `nodo-1` de forma repetible.  
**Si insisten:** La segunda ejecución de `ansible-playbook ansible/site.yml` sobre el clúster ya desplegado termina con `changed=0` (salvo que haya actualizaciones nuevas de paquetes de Ubuntu en el rol `base`).  
**Lo sabe explicar mejor:** R4 / R1

### 6. ¿Por qué tanto PostgreSQL como Redis usan Longhorn?
**Respuesta corta:** Desactivamos `local-storage` en K3s porque solo guarda datos en un único nodo y, al intentar quitarle la marca de almacenamiento por defecto, K3s la restauraba. Al dejar Longhorn (`v1.11.3`) como `StorageClass` única, tanto PostgreSQL como Redis (y Prometheus y los backups) tienen sus volúmenes replicados en 3 nodos distintos.  
**Si insisten:** Como limitación conocida, PostgreSQL queda replicado dos veces: por streaming entre `nodo-2` y `nodo-3` con CloudNativePG y por 3 réplicas de disco en Longhorn. Una mejora futura sería crear una `StorageClass` de Longhorn con una sola réplica dedicada a PostgreSQL.  
**Lo sabe explicar mejor:** R1

---

## Arquitectura y alta disponibilidad

### 7. ¿Por qué hacen falta 3 nodos servidor en K3s?
**Respuesta corta:** Para mantener el quórum de `etcd`, la base de datos distribuida donde K3s guarda el estado del clúster. Con 3 servidores la mayoría es 2, así que el clúster tolera la caída de un servidor sin pararse; con 2 servidores, la caída de cualquiera dejaría al clúster sin mayoría.  
**Si insisten:** Los 3 nodos servidor son `nodo-1`, `nodo-2` y `nodo-3` (unidos con `serial: 1` desde Ansible para no perder quórum durante la instalación), mientras que `nodo-4`, `nodo-5` y `nodo-6` actúan solo como agentes.  
**Lo sabe explicar mejor:** R1

### 8. ¿Qué pasa si cae el nodo donde está `n8n main`?
**Respuesta corta:** Como el modo *multi-main* solo está disponible en los planes de pago Business y Enterprise de n8n, desplegamos un único `n8n-main` con afinidad preferida a `nodo-1`. Si ese nodo cae, el editor y el polling se detienen temporalmente hasta que Kubernetes crea el pod en otro nodo; mientras tanto, los workers terminan los trabajos que ya estaban en la cola.  
**Si insisten:** Los tres procesos de n8n (`main`, `webhook` y `worker`) usan sondas `/healthz` (con `QUEUE_HEALTH_CHECK_ACTIVE=true` en los workers), y al recrearse el pod se reconecta automáticamente a PostgreSQL y Redis sin perder flujos ni credenciales.  
**Lo sabe explicar mejor:** R1 / R6

### 9. ¿Qué pasa si cae el pod o el nodo primario de PostgreSQL?
**Respuesta corta:** El operador CloudNativePG (`1.30.0`) detecta que la instancia primaria ha dejado de responder y promociona automáticamente la réplica situada en el otro nodo de datos (`nodo-2` o `nodo-3`). Como n8n apunta al servicio `pg-n8n-rw`, sigue funcionando tras un breve corte durante la promoción.  
**Si insisten:** La anti-afinidad obligatoria garantiza que las 2 instancias de `pg-n8n` (PostgreSQL 16) nunca compartan la misma máquina virtual. En nuestras pruebas el failover tardó `[completar tras T53 con PR-04]`.  
**Lo sabe explicar mejor:** R1 / R5

### 10. ¿Qué pasa si cae o se reinicia Redis?
**Respuesta corta:** Redis (`redis:7-alpine`) corre como un `Deployment` de una réplica con `strategy: Recreate` y un PVC de Longhorn de 1 GiB con persistencia AOF (`--appendonly yes`). Si el pod o `nodo-1` fallan, Kubernetes lo recrea en otro nodo montando el mismo volumen replicado y recupera la cola desde disco.  
**Si insisten:** Usamos `strategy: Recreate` porque el volumen solo puede montarse en un nodo a la vez (primero se para el pod antiguo y luego arranca el nuevo), y afinidad preferida a `nodo-1` para que pueda moverse si `nodo-1` cae.  
**Lo sabe explicar mejor:** R1 / R5

### 11. ¿Se pierde algún trabajo si cae un worker de n8n a mitad de ejecución?
**Respuesta corta:** Depende de cómo caiga: con un cierre ordenado (`kubectl delete pod`, o cuando KEDA baja réplicas), el worker termina los trabajos que estaba ejecutando antes de cerrarse como `Completed`. Si el proceso muere de golpe, la cola Bull en Redis detecta el trabajo atascado y lo vuelve a encolar para que otro worker lo ejecute.  
**Si insisten:** Los trabajos pendientes en la cola no se ven afectados porque los recoge cualquier otro worker libre; el comportamiento ante fallo brusco lo confirmamos con la prueba `PR-01`: `[completar tras T53 con PR-01]`.  
**Lo sabe explicar mejor:** R5 / R1

### 12. ¿Por qué tarda unos minutos Kubernetes en mover los pods cuando se apaga un nodo agente completo?
**Respuesta corta:** Por defecto, Kubernetes espera unos 5 minutos antes de desalojar y reprogramar los pods de un nodo que deja de responder. No es un fallo, sino una medida de prudencia para no mover cargas innecesariamente ante un corte breve de red.  
**Si insisten:** En la prueba `PR-02` medimos el tiempo real desde que apagamos `nodo-4` en Proxmox hasta que sus pods vuelven a estar `Running` en otro nodo: `[completar tras T53 con PR-02]`.  
**Lo sabe explicar mejor:** R5 / R1

### 13. ¿Cómo se reparten las cargas entre las 6 máquinas virtuales?
**Respuesta corta:** Las 6 MVs tienen Ubuntu Server 24.04, 3 vCPU, 3 GB de RAM y 20 GB de disco, y usamos la etiqueta `etsiibot/rol` para separar funciones: `nodo-1` lleva control, `n8n main` y Redis; `nodo-2` y `nodo-3` alojan PostgreSQL primario y réplica; `nodo-4` y `nodo-5` los workers y webhook; y `nodo-6` Prometheus, Alertmanager y el escritorio ligero.  
**Si insisten:** Algunos servicios sin nodo fijo (como Grafana, `kube-state-metrics` y el operador de monitorización) los coloca Kubernetes donde hay memoria libre; así evitamos saturar los 3 GB de `nodo-6`.  
**Lo sabe explicar mejor:** R1 / R6

---

## Escalado y rendimiento

### 14. ¿Cómo decide KEDA cuántos workers poner?
**Respuesta corta:** KEDA revisa la lista `bull:jobs:wait` de Redis cada 5 segundos y escala a razón de 1 worker por cada 5 trabajos pendientes (que coincide con `--concurrency=5`), entre un mínimo de 1 y un máximo de 6 pods por la memoria de `nodo-4` y `nodo-5` (3 GB por MV). Al vaciarse la cola espera 60 segundos (`stabilizationWindowSeconds`) antes de reducir.  
**Si insisten:** El Deployment de `n8n-worker` no fija el campo `replicas` para no pelearse con KEDA al reaplicar manifiestos. En la prueba del 4 de diciembre con `/estres 200`, pasó de 1 a 6 workers y volvió a 1 en unos 2 minutos y medio con 200 de 200 ejecuciones correctas.  
**Lo sabe explicar mejor:** R1

### 15. ¿Cómo habéis generado la carga y medido el escalado?
**Respuesta corta:** De dos maneras: desde Telegram con `/estres` (200 ejecuciones por defecto, hasta 500), que llama al webhook interno `carga` de n8n, y con un script de `k6` ejecutado dentro del clúster para medir peticiones por segundo, latencia p95 y errores bajo carga sostenida.  
**Si insisten:** En la prueba de `/estres 200` (4 de diciembre), a las 18:47:30 subió de 1 a 5 workers, en 15 segundos alcanzó el máximo de 6 y a las 18:49:00 volvió a 1 worker sin ningún fallo (200/200 OK). Resultados de `k6` (`PE-02`): `[completar tras T53 con PE-02]`.  
**Lo sabe explicar mejor:** R5 / R2

### 16. ¿Cuál es el límite del sistema y dónde está el cuello de botella?
**Respuesta corta:** El cuello de botella principal es la memoria RAM de 3 GB por máquina virtual, que nos obliga a limitar los workers a un máximo de 6 entre `nodo-4` y `nodo-5`, junto con tener un único `n8n main` para el polling y una sola instancia de `webhook`. Si entra más carga de la que absorben los 6 workers, las peticiones se encolan en Redis y sube la latencia.  
**Si insisten:** También existen límites de tasa en la API de Telegram, por eso `/estres` ataca al webhook interno `http://n8n-webhook:5678/webhook/carga` en lugar de inundar el chat con mensajes.  
**Lo sabe explicar mejor:** R1 / R5

---

## Operación, seguridad y copias de seguridad

### 17. ¿Cómo se despliega todo el sistema desde cero?
**Respuesta corta:** Desde `nodo-1`, tras clonar el repositorio y exportar las variables de entorno con los secretos, se lanzan dos comandos: `ansible-playbook ansible/site.yml` (que ejecuta los roles `base`, `k3s_servidor`, `k3s_agente`, `plataforma` y `escritorio`) y `./scripts/importar-flujos.sh` para crear la credencial de Telegram e importar y publicar los 9 flujos del bot.  
**Si insisten:** El rol `plataforma` aplica los manifiestos de `k8s/`, `monitorizacion/k8s/` y `backups/` mediante los módulos `kubernetes.core.k8s` y `helm` (con `kubectl apply --server-side` para CloudNativePG; no usamos Kustomize). Vagrant se usa solo para probar el rol `base`, mientras que K3s se probó directamente en las MVs de Proxmox usando snapshots.  
**Lo sabe explicar mejor:** R1 / R4

### 18. ¿Dónde se guardan las contraseñas, claves y el token del bot?
**Respuesta corta:** Nunca se suben al repositorio de GitHub. Al desplegar se pasan como variables de entorno en la terminal de `nodo-1`, y el rol `plataforma` crea los `Secret` de Kubernetes (`n8n-secretos`, `alertmanager-telegram` y `grafana-admin`) solo si no existen; las credenciales de PostgreSQL las genera CloudNativePG en `pg-n8n-app`.  
**Si insisten:** La `N8N_ENCRYPTION_KEY` se genera aleatoriamente la primera vez y no se vuelve a sobrescribir, porque si cambiara n8n no podría descifrar la credencial de Telegram almacenada en PostgreSQL. Además, `importar-flujos.sh` borra el token en cuanto n8n lo cifra.  
**Lo sabe explicar mejor:** R1 / R4

### 19. ¿Cada cuánto se hacen copias de seguridad, qué RPO tenemos y cuánto se tarda en restaurar?
**Respuesta corta:** Dos `CronJob` diarios en Kubernetes: a las 3:00 un volcado `pg_dump` (formato custom, con imagen `postgres:16`) de la base de datos y a las 3:30 una exportación de los flujos de n8n, conservando 7 días en un volumen `backups` de 5 GiB en Longhorn. Esto da un **RPO** de 24 horas y un **RTO** medido de `[completar tras T42 con PR-07]`.  
**Si insisten:** Ya verificamos el 5 de diciembre una copia manual desde el CronJob (`n8n-2026-12-05-1717.dump`, 987 KB). Para restaurar (`backups/restaurar.md`) primero se pausa KEDA, se escalan a 0 los procesos de n8n y se aplica `pg_restore --clean --if-exists` desde un pod temporal.  
**Lo sabe explicar mejor:** R4

---

## Monitorización y alertas

### 20. ¿Cómo os enteráis de que algo falla en el clúster?
**Respuesta corta:** `kube-prometheus-stack` (`94.3.0`) recoge métricas de n8n (ServiceMonitor con Service headless para ver cada worker), PostgreSQL (PodMonitor) y nodos/Kubernetes, y evalúa 4 reglas de alerta definidas en `monitorizacion/alertas/reglas.yml`: `N8nNoResponde`, `ColaAcumulada`, `EjecucionesFallidas` y `NodoNoDisponible`. Cuando saltan, Alertmanager avisa al grupo de Telegram y vuelve a notificar al resolverse.  
**Si insisten:** Desactivamos las alertas por defecto del chart para no saturar Telegram y corregimos la ruta por defecto con `routes: []`. Ya probamos el circuito completo recibiendo `"🔴 Alerta en ETSIIBot"` y `"✅ Resuelto"` en el grupo de producción.  
**Lo sabe explicar mejor:** R3

### 21. ¿Cómo accedéis a Grafana y al editor de n8n si el clúster no es accesible desde fuera?
**Respuesta corta:** Como las MVs no aceptan conexiones desde fuera de Concordia, entramos por la consola **noVNC** de Proxmox al escritorio ligero de `nodo-6` (Xfce + navegador Epiphany) y abrimos directamente los **NodePort**: n8n en `http://192.168.120.67:30678` y Grafana en `http://192.168.120.67:30300`, sin necesidad de `port-forward`.  
**Si insisten:** `nodo-6` arranca en modo texto con `lightdm` parado por defecto; lo encendemos con `sudo systemctl start lightdm` solo cuando vamos a ver Grafana o n8n y lo paramos después para no quitar memoria RAM a Prometheus en sus 3 GB.  
**Lo sabe explicar mejor:** R1 / R3

---

## El bot ETSIIBot

### 22. ¿Por qué el bot funciona por *polling* y no con webhooks de Telegram?
**Respuesta corta:** Porque las máquinas virtuales del Proxmox de la asignatura tienen salida a internet pero no admiten conexiones entrantes desde fuera, así que Telegram no puede enviarnos webhooks. Por eso el flujo `receptor` en `n8n main` consulta `getUpdates` cada 5 segundos.  
**Si insisten:** Usamos dos bots distintos (`@etsiibot_cimsi_bot` en producción y un bot de pruebas en local) porque Telegram solo permite un lector de `getUpdates` por bot y así no se roban mensajes entre entornos.  
**Lo sabe explicar mejor:** R2

### 23. ¿Cómo evitáis procesar dos veces el mismo mensaje con *polling*?
**Respuesta corta:** El flujo `receptor` guarda el `offset` del último mensaje leído (`update_id + 1`) en los datos estáticos globales (`$getWorkflowStaticData('global')`) y lo envía en la siguiente petición a `getUpdates`, además de invocar los subflujos sin esperar a que terminen (`waitForSubWorkflow: false`) para que el `offset` quede guardado antes de los siguientes 5 segundos.  
**Si insisten:** También tiene desactivado el guardado de ejecuciones correctas (`saveDataSuccessExecution: "none"` en `n8n/flujos/receptor.json`) para no llenar PostgreSQL con una fila cada 5 segundos cuando no hay comandos.  
**Lo sabe explicar mejor:** R2

### 24. ¿Qué aporta el comando `/estado` respecto a un bot normal?
**Respuesta corta:** `/estado` une el bot con la parte de sistemas (enfoque ChatOps): consulta directamente a `http://prometheus.monitorizacion:9090` para responder en Telegram con los nodos `Ready`, los workers activos, los trabajos en cola y los fallos de la última hora.  
**Si insisten:** Junto con `/entregas` (calendario ICS + avisos diarios a las 9:00), `/resumen` (RSS de Hacker News y Xataka) y `/estres` (generación de carga), permite tanto dar servicio a la clase como operar y probar el clúster desde el móvil.  
**Lo sabe explicar mejor:** R2 / R3

---

## Teoría, autocrítica y trabajo futuro

### 25. ¿Qué conceptos de la asignatura habéis aplicado en el proyecto?
**Respuesta corta:** Aplicamos virtualización (6 MVs en Proxmox), gestión de capacidad y escalado horizontal (KEDA sobre Redis y pruebas de carga), microservicios y contenedores (K3s con piezas desacopladas), alta disponibilidad y quórum (3 servidores `etcd`, PostgreSQL primario/réplica y Longhorn) y mantenimiento (monitorización, alertas y copias con RPO/RTO).  
**Si insisten:** También trasladamos directamente las prácticas de Linux, Vagrant, Ansible (roles idempotentes) y orquestación/monitorización de contenedores a un despliegue real de extremo a extremo.  
**Lo sabe explicar mejor:** R7 / R8

### 26. ¿Qué cambiaríais si esto fuera a producción real?
**Respuesta corta:** Sacaríamos las copias de seguridad fuera del clúster (por ejemplo a almacenamiento S3 externo), usaríamos un plan de pago de n8n (Business o Enterprise) para tener varios `n8n main`, desplegaríamos Redis en alta disponibilidad (Sentinel/Cluster), añadiríamos acceso HTTPS seguro y repartiríamos los nodos en varios servidores físicos.  
**Si insisten:** También crearíamos una `StorageClass` de Longhorn con 1 sola réplica para evitar la doble replicación de PostgreSQL y actualizaríamos de PostgreSQL 16 a 17 (actualmente fijamos la 16 para coincidir con la imagen de `pg_dump` de las copias y el entorno local).  
**Lo sabe explicar mejor:** R6 / R1

### 27. ¿Qué fue lo más difícil del proyecto y cómo lo resolvisteis?
**Respuesta corta:** Ajustar toda la plataforma a 3 GB de RAM por máquina virtual: `nodo-6` llegó a quedarse con 64 MB libres al juntar Prometheus, Grafana, Longhorn y el escritorio. Lo resolvimos dejando solo Prometheus y Alertmanager fijados a `nodo-6`, dejando que Kubernetes coloque Grafana donde haya RAM libre y arrancando el escritorio solo cuando hace falta.  
**Si insisten:** También resolvimos problemas reales de integración: desactivar `local-storage` en K3s, fijar `routes: []` en Alertmanager, aplicar CloudNativePG con `kubectl apply --server-side` por un fallo del paquete antiguo `python3-kubernetes` de Ubuntu, y proteger `/etc/hosts` frente a `cloud-init`.  
**Lo sabe explicar mejor:** R1 / R8

### 28. ¿Qué demuestra exactamente la demo en vídeo?
**Respuesta corta:** Demuestra el sistema funcionando de extremo a extremo sobre las 6 MVs en Proxmox: los comandos del bot en Telegram, el autoescalado automático de 1 a 6 workers al lanzar carga y verlo en Grafana, el failover de PostgreSQL, la tolerancia a la caída de un nodo y la llegada de alertas con su mensaje de resolución a Telegram.  
**Si insisten:** Todos los comandos pasan por la cola de Redis y se ejecutan en los workers (con `N8N_DISABLE_PRODUCTION_MAIN_PROCESS=true`), validando que la arquitectura distribuida responde bajo carga y bajo fallo.  
**Lo sabe explicar mejor:** R5 / R8
