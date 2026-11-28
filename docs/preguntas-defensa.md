# Banco de preguntas para la defensa · ETSIIBot

> Documento de preparación para la defensa del **17 de diciembre** (turno de 10 minutos de preguntas del tribunal).  
> Cada respuesta corta está pensada para decirse en **menos de 20–30 segundos**.  
> **Nota:** los campos marcados como `[completar tras T42/T53]` se rellenarán con los tiempos reales medidos en el clúster de Proxmox.

---

## Decisiones de diseño y herramientas

### 1. ¿Por qué n8n y no otra herramienta como Apache Airflow o Node-RED?
**Respuesta corta:** Necesitábamos un servicio de automatización visual orientado a integraciones y webhooks que se pudiera autoalojar y escalar en modo distribuido. n8n permite ejecutar flujos en modo cola con varios workers, algo que encaja mucho mejor con nuestro bot que Node-RED (pensado para IoT en una sola instancia) o Airflow (orientado a pipelines de datos por código en Python).  
**Si insisten:** Su arquitectura en modo cola separa el proceso `main` de los `webhook` y los `worker` usando Redis y PostgreSQL, lo que nos permite demostrar escalado horizontal con KEDA y tolerancia a fallos.  
**Lo sabe explicar mejor:** R7 / R1

### 2. ¿Por qué K3s y no Kubernetes completo o Docker Swarm?
**Respuesta corta:** K3s es Kubernetes certificado pero mucho más ligero, empaquetado en un único binario y pensado para entornos con recursos ajustados como nuestras 6 MVs de 4 GB de RAM. Frente a Docker Swarm, nos da un ecosistema vivo (operadores como CloudNativePG, KEDA y kube-prometheus-stack) que en Swarm no existe de forma nativa.  
**Si insisten:** K3s integra `etcd` embebido en los 3 nodos servidor y permite desactivar componentes que no necesitamos, como Traefik, ahorrando memoria para las cargas reales.  
**Lo sabe explicar mejor:** R1 / R7

### 3. ¿Por qué KEDA y no el autoescalado estándar de Kubernetes (HPA)?
**Respuesta corta:** El HPA estándar escala según el consumo de CPU o memoria, pero en n8n un worker esperando una respuesta HTTP de Telegram o en un `Wait` apenas consume CPU. KEDA nos permite escalar directamente según la longitud real de la cola de trabajos pendientes en Redis.  
**Si insisten:** El `ScaledObject` vigila la lista `bull:jobs:wait` en Redis cada 5 segundos y ajusta las réplicas de `n8n-worker` entre 1 y 6 según la carga real acumulada.  
**Lo sabe explicar mejor:** R1 / R7

### 4. ¿Por qué Proxmox con 6 MVs y no las Raspberry Pi o una sola máquina?
**Respuesta corta:** Con 6 máquinas virtuales en el Proxmox de la asignatura alcanzamos la amplitud de despliegue multi-nodo de la rúbrica (8/10 en M7) sin depender de hardware físico limitado ni arriesgarnos a una única máquina que sería un punto único de fallo. Además, nos permite aislar control, datos, workers y monitorización.  
**Si insisten:** Si hubiéramos montado todo en una sola MV, no podríamos demostrar quórum de `etcd`, failover real entre nodos de PostgreSQL ni reprogramación de pods al apagar un nodo.  
**Lo sabe explicar mejor:** R1 / R8

### 5. ¿Por qué Ansible y no Terraform o hacerlo a mano?
**Respuesta corta:** Las 6 MVs ya nos las entrega creadas el profesor en Proxmox, así que no necesitamos aprovisionar infraestructura desde cero (que es el fuerte de Terraform), sino configurarlas e instalar el software de forma reproducible e idempotente. Con Ansible levantamos todo el clúster desde `nodo-1` con un solo comando.  
**Si insisten:** Nuestro rol `base` prepara zona horaria, `chrony`, desactiva swap, configura iSCSI/multipath para Longhorn y rellena `/etc/hosts` sin aplicar cambios innecesarios en ejecuciones repetidas (`changed=0`).  
**Lo sabe explicar mejor:** R4 / R1

### 6. ¿Por qué PostgreSQL no usa Longhorn y Redis sí?
**Respuesta corta:** CloudNativePG ya gestiona la alta disponibilidad de PostgreSQL replicando los datos a nivel de base de datos entre `nodo-2` y `nodo-3`, así que usar almacenamiento replicado con Longhorn duplicaría las escrituras sin aportar nada. En cambio, Redis corre como una única instancia, por lo que Longhorn replica su disco entre nodos para no perder la cola si su nodo cae.  
**Si insisten:** PostgreSQL usa `local-path` para tener mejor rendimiento en disco local mientras CloudNativePG mantiene el quórum y la replicación por streaming hacia la réplica.  
**Lo sabe explicar mejor:** R1

---

## Arquitectura y alta disponibilidad

### 7. ¿Por qué hacen falta 3 nodos servidor en K3s?
**Respuesta corta:** Para mantener el quórum de `etcd`, que es la base de datos distribuida donde K3s guarda el estado del clúster. Con 3 servidores el clúster tolera la caída de 1 servidor manteniendo la mayoría (2 de 3), mientras que con 2 servidores la caída de uno dejaría el sistema sin mayoría.  
**Si insisten:** Los nodos servidor son `nodo-1`, `nodo-2` y `nodo-3`; además de formar el plano de control en alta disponibilidad, alojan el control, Redis/main y las dos instancias de PostgreSQL.  
**Lo sabe explicar mejor:** R1

### 8. ¿Qué pasa si cae el nodo donde está `n8n main`?
**Respuesta corta:** Es una de las limitaciones conocidas de la versión gratuita de n8n (el modo *multi-main* es de pago): si cae `n8n main`, el editor web y los disparadores programados/polling dejan de funcionar temporalmente hasta que Kubernetes lo reinicia en otro nodo disponible. Mientras tanto, los workers siguen completando los trabajos que ya estaban en la cola de Redis.  
**Si insisten:** El deployment tiene `strategy: Recreate` y sondas `/healthz` y `/healthz/readiness`; en cuanto el nodo vuelve o se reprograma el pod, se reconecta a PostgreSQL y Redis sin perder flujos ni credenciales.  
**Lo sabe explicar mejor:** R1 / R6

### 9. ¿Qué pasa si cae el pod o el nodo primario de PostgreSQL?
**Respuesta corta:** El operador CloudNativePG detecta que la instancia primaria ha dejado de responder y promociona automáticamente la réplica situada en el otro nodo de datos (`nodo-2` o `nodo-3`) a primaria. Como n8n apunta al servicio `pg-n8n-rw`, sigue funcionando tras un breve corte durante la promoción.  
**Si insisten:** Las reglas de *pod anti-affinity* garantizan que las 2 instancias de `pg-n8n` nunca caigan en la misma máquina física/virtual, y en nuestras pruebas el failover tardó `[completar tras T53 con PR-04]`.  
**Lo sabe explicar mejor:** R1 / R5

### 10. ¿Qué pasa si cae o se reinicia Redis?
**Respuesta corta:** Redis se ejecuta como un `StatefulSet` con persistencia AOF (`--appendonly yes`) sobre un volumen replicado de Longhorn. Si el pod o su nodo fallan, Kubernetes lo recrea montando el mismo volumen con la cola guardada, evitando perder los trabajos pendientes.  
**Si insisten:** No montamos Redis en clúster por simplicidad y ajuste de memoria en las MVs; la persistencia AOF más Longhorn nos da continuidad operativa ante reinicios.  
**Lo sabe explicar mejor:** R1 / R5

### 11. ¿Se pierde algún trabajo si cae un worker de n8n a mitad de ejecución?
**Respuesta corta:** Los trabajos que aún esperaban en Redis no se pierden porque otro worker los recoge, y KEDA/Kubernetes mantienen el número de réplicas deseadas levantando otro pod. Si una ejecución estaba justo a mitad en el pod caído, n8n la marca como fallida o la reintenta según la gestión de la cola de Bull.  
**Si insisten:** En la prueba `PR-01` borramos un worker bajo carga para comprobar el total de ejecuciones lanzadas frente a completadas: `[completar tras T53 con PR-01]`.  
**Lo sabe explicar mejor:** R5 / R1

### 12. ¿Por qué tarda unos minutos Kubernetes en mover los pods cuando se apaga un nodo agente completo?
**Respuesta corta:** Por defecto, Kubernetes espera unos 5 minutos antes de desalojar y reprogramar los pods de un nodo que deja de responder (*node eviction timeout*). No es un error, sino una medida de seguridad para no mover cargas innecesariamente ante un microcorte de red.  
**Si insisten:** En la prueba `PR-02` medimos el tiempo real desde que apagamos `nodo-4` en Proxmox hasta que sus pods vuelven a estar `Running` en `nodo-5`: `[completar tras T53 con PR-02]`.  
**Lo sabe explicar mejor:** R5 / R1

### 13. ¿Cómo se reparten las cargas entre las 6 máquinas virtuales?
**Respuesta corta:** Usamos etiquetas de nodo (`etsiibot/rol`) junto con `nodeSelector` y afinidades: `nodo-1` lleva el control, `n8n main` y Redis; `nodo-2` y `nodo-3` alojan el plano de control y las dos réplicas de PostgreSQL; `nodo-4` y `nodo-5` ejecutan los webhooks y workers; y `nodo-6` centraliza la monitorización y el escritorio gráfico.  
**Si insisten:** Cada nodo tiene 2 vCPU y 4 GB de RAM (con discos entre 20 y 40 GB), por lo que separar los datos, los workers y Prometheus evita que una prueba de carga sature la base de datos o las gráficas.  
**Lo sabe explicar mejor:** R1 / R6

---

## Escalado y rendimiento

### 14. ¿Cómo decide KEDA cuántos workers poner?
**Respuesta corta:** KEDA consulta Redis cada 5 segundos para ver cuántos trabajos esperan en `bull:jobs:wait` y calcula las réplicas necesarias con un umbral de 5 trabajos por worker, escalando entre un mínimo de 1 y un máximo de 6 pods. Cuando la cola se vacía, espera 60 segundos (*cooldown*) antes de reducir de nuevo a 1.  
**Si insisten:** El límite máximo de 6 workers se ajustó teniendo en cuenta la RAM disponible en `nodo-4` y `nodo-5` (4 GB por nodo) para no provocar expulsiones por falta de memoria.  
**Lo sabe explicar mejor:** R1

### 15. ¿Cómo habéis generado la carga y medido el escalado?
**Respuesta corta:** De dos formas complementarias: desde Telegram con el comando `/estres`, que encola cientos de llamadas al webhook `carga` de n8n, y con un script de `k6` ejecutado como `Job` dentro del clúster para medir peticiones por segundo, latencia p95 y porcentaje de errores bajo carga sostenida.  
**Si insisten:** Cada trabajo del flujo `carga` incluye una espera de 3 segundos, de modo que con 200 peticiones y 5 ejecuciones concurrentes por worker, 1 solo worker tardaría ~2 minutos, haciendo muy visible el efecto de pasar a 6 workers.  
**Lo sabe explicar mejor:** R5 / R2

### 16. ¿Cuál es el límite del sistema y dónde está el cuello de botella?
**Respuesta corta:** El cuello de botella principal está en la memoria RAM de los dos nodos de workers (`nodo-4` y `nodo-5`, 4 GB cada uno) y en el único `n8n main` para el polling y la entrada no-webhook. Si la carga supera la capacidad de los 6 workers, las peticiones se acumulan en Redis y sube la latencia hasta que se procesan.  
**Si insisten:** También hay un límite en la propia API de Telegram (límites de tasa al enviar muchos mensajes seguidos), por eso `/estres` ataca al webhook interno `/webhook/carga` y no spamea al chat.  
**Lo sabe explicar mejor:** R1 / R5

---

## Operación, seguridad y copias de seguridad

### 17. ¿Cómo se despliega todo el sistema desde cero?
**Respuesta corta:** Desde `nodo-1`, tras clonar el repositorio y rellenar el fichero `.env` con los secretos fuera de Git, se ejecuta un único playbook de Ansible (`site.yml`) que aplica el rol `base`, instala K3s en alta disponibilidad y despliega Longhorn, CloudNativePG, Redis, n8n, KEDA y la pila de monitorización mediante Helm y Kustomize.  
**Si insisten:** El equipo de desarrollo no necesita tocar el clúster real para trabajar: disponemos de un entorno local equivalente en `local/docker-compose.yml` y máquinas Vagrant para validar los playbooks antes de llevarlos a Proxmox.  
**Lo sabe explicar mejor:** R1 / R4

### 18. ¿Dónde se guardan las contraseñas, claves y el token del bot?
**Respuesta corta:** Nunca se suben al repositorio de GitHub; en los ficheros versionados solo aparecen marcadores o referencias. Los secretos reales viven en un `.env` local ignorado por Git que Ansible transforma en objetos `Secret` de Kubernetes (`n8n-secretos`), mientras que las credenciales de PostgreSQL las genera CloudNativePG en `pg-n8n-app`.  
**Si insisten:** Es crítico que todos los procesos de n8n (`main`, `webhook` y `worker`) compartan exactamente la misma `N8N_ENCRYPTION_KEY`; si no, los workers no podrían descifrar la credencial de Telegram guardada en PostgreSQL.  
**Lo sabe explicar mejor:** R1 / R4

### 19. ¿Cada cuánto se hacen copias de seguridad, qué RPO tenemos y cuánto se tarda en restaurar?
**Respuesta corta:** Ejecutamos dos `CronJob` diarios en Kubernetes: a las 3:00 un volcado completo de PostgreSQL con `pg_dump` y a las 3:30 una exportación de todos los flujos de n8n en JSON, conservando los últimos 7 días en un PVC de Longhorn. Esto fija un **RPO** máximo de 24 horas y un **RTO** medido de `[completar tras T42]`.  
**Si insisten:** Antes de restaurar con `pg_restore --clean --if-exists` hay que escalar a 0 los despliegues de n8n y pausar KEDA para evitar escrituras concurrentes durante la recuperación.  
**Lo sabe explicar mejor:** R4

---

## Monitorización y alertas

### 20. ¿Cómo os enteráis de que algo falla en el clúster?
**Respuesta corta:** Prometheus recoge métricas cada pocos segundos de K3s, los nodos, CloudNativePG y los endpoints `/metrics` de n8n, y evalúa reglas de alerta continuas. Cuando una condición se mantiene el tiempo configurado, Alertmanager envía automáticamente una notificación al grupo de Telegram y vuelve a avisar cuando se resuelve (`send_resolved: true`).  
**Si insisten:** Tenemos alertas específicas tanto de aplicación (`N8nNoResponde`, `ColaAcumulada`, `EjecucionesFallidas`) como de infraestructura (`NodoNoDisponible`, reinicios de pods, memoria, disco y réplicas de PostgreSQL).  
**Lo sabe explicar mejor:** R3

### 21. ¿Cómo accedéis a Grafana y al editor de n8n si el clúster no es accesible desde fuera?
**Respuesta corta:** Las máquinas de Proxmox tienen salida a internet pero no aceptan conexiones entrantes desde fuera de Concordia, así que habilitamos un escritorio ligero con navegador en `nodo-6` accesible desde la consola web de Proxmox y abrimos túneles locales con `kubectl port-forward`.  
**Si insisten:** Así evitamos exponer puertos de administración al exterior y reducimos la superficie de ataque, manteniendo dashboards de clúster, PostgreSQL y n8n aprovisionados automáticamente.  
**Lo sabe explicar mejor:** R1 / R3

---

## El bot ETSIIBot

### 22. ¿Por qué el bot funciona por *polling* y no con webhooks de Telegram?
**Respuesta corta:** Porque las máquinas virtuales del servidor Proxmox de la asignatura no tienen IP pública ni admiten conexiones HTTP entrantes desde internet, de modo que Telegram no puede empujarnos mensajes a un webhook. Por eso un flujo programado en `n8n main` consulta `getUpdates` cada 5 segundos.  
**Si insisten:** Además, usamos dos bots separados (`ETSIIBot` para el clúster y `ETSIIBot Dev` para local) porque Telegram solo permite un consumidor de `getUpdates` por bot y así no nos robamos mensajes al desarrollar.  
**Lo sabe explicar mejor:** R2

### 23. ¿Cómo evitáis procesar dos veces el mismo mensaje con *polling*?
**Respuesta corta:** Guardamos el `offset` del último mensaje procesado (`update_id + 1`) en los datos estáticos globales del flujo (`$getWorkflowStaticData('global')`) y se lo pasamos en la siguiente llamada a `getUpdates`. Así Telegram solo nos devuelve mensajes nuevos.  
**Si insisten:** Además desactivamos el guardado de ejecuciones exitosas en el flujo `receptor` para no llenar PostgreSQL con una fila cada 5 segundos cuando no hay comandos.  
**Lo sabe explicar mejor:** R2

### 24. ¿Qué aporta el comando `/estado` respecto a un bot normal?
**Respuesta corta:** `/estado` conecta la capa de servicio con la de infraestructura (enfoque ChatOps): consulta en tiempo real la API HTTP de Prometheus para devolver desde Telegram cuántos nodos están `Ready`, cuántos workers hay activos, cuántos trabajos esperan en la cola y si ha habido fallos en la última hora.  
**Si insisten:** De este modo cualquier miembro del equipo puede comprobar la salud del clúster desde el móvil sin entrar en la consola de Proxmox ni abrir Grafana.  
**Lo sabe explicar mejor:** R2 / R3

---

## Teoría, autocrítica y trabajo futuro

### 25. ¿Qué conceptos de la asignatura habéis aplicado en el proyecto?
**Respuesta corta:** Aplicamos virtualización (6 MVs en Proxmox), gestión de capacidad y escalado horizontal (KEDA sobre cola Redis y pruebas con k6), microservicios y contenedores (K3s con piezas desacopladas), alta disponibilidad y quórum (3 servidores `etcd`, PostgreSQL primario/réplica y Longhorn) y mantenimiento preventivo/correctivo (monitorización, runbook y copias con RPO/RTO).  
**Si insisten:** También trasladamos directamente las prácticas de Vagrant, Ansible (roles idempotentes) y orquestación/monitorización de contenedores a un caso de uso real integrado de extremo a extremo.  
**Lo sabe explicar mejor:** R7 / R8

### 26. ¿Qué cambiaríais si esto fuera a producción real?
**Respuesta corta:** Cuatro cosas principales: sacar las copias de seguridad fuera del clúster (por ejemplo a un almacenamiento S3 externo), usar licencia *enterprise* de n8n para tener múltiples instancias `main` en activo-activo, desplegar Redis en modo Sentinel/Cluster y separar los nodos en varios servidores físicos con acceso HTTPS seguro por Ingress/VPN.  
**Si insisten:** En nuestro entorno actual las 6 MVs comparten el mismo servidor físico Proxmox (Concordia), por lo que el host físico sigue siendo un punto único de fallo fuera de nuestro control.  
**Lo sabe explicar mejor:** R6 / R1

### 27. ¿Qué fue lo más difícil del proyecto y cómo lo resolvisteis?
**Respuesta corta:** Coordinar el trabajo de 8 personas sin pisarnos sobre un clúster al que solo se accede por consola web de Proxmox, y ajustar los recursos de 4 GB por MV para que Longhorn, PostgreSQL, n8n y Prometheus convivieran sin saturarse. Lo resolvimos replicando el entorno en local con Docker/Vagrant y separando las cargas por etiquetas de nodo.  
**Si insisten:** También hubo que adaptar la arquitectura del bot a *polling* por las restricciones de red y vigilar detalles de Kubernetes como la desactivación de swap y el conflicto de `multipathd` con Longhorn en Ubuntu 24.04.  
**Lo sabe explicar mejor:** R1 / R8

### 28. ¿Qué demuestra exactamente la demo en vídeo?
**Respuesta corta:** Demuestra que el sistema funciona de extremo a extremo en las 6 MVs: los comandos reales del bot en Telegram, el autoescalado de 1 a 6 workers al inyectar carga y ver la gráfica en Grafana, el failover automático al caer el primario de PostgreSQL, la reubicación de pods tras apagar un nodo y la llegada de alertas a Telegram.  
**Si insisten:** Todos los comandos pasan por la cola de Redis y se ejecutan en los workers, no en el proceso `main`, validando que la arquitectura distribuida responde bajo fallo y bajo carga.  
**Lo sabe explicar mejor:** R5 / R8
