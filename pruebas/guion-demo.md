# Guion de la demo

**Duración:** 10 minutos como máximo.

**Grabación:** el 10 de diciembre, con nodo-1 caído por un incidente real (el almacenamiento del grupo en Proxmox se llenó y la MV quedó congelada). Los bloques 1 a 6 y el 8 se graban ese día desde la consola de nodo-2; el bloque 7 se graba cuando nodo-1 vuelve. Grafana y n8n se abren con la IP de nodo-2 (`192.168.120.70`).

## Reparto

Todo se graba en una sola pantalla, la del PC de R1, porque la consola de Proxmox no admite bien dos sesiones abiertas a la vez en la misma MV.

| Quién | Durante la grabación | Después |
|---|---|---|
| **R1 (Fran)** | Graba la pantalla (OBS o Win + G). Ejecuta los comandos en la consola de nodo-2 y envía los comandos del bot desde Telegram Desktop. Mantiene a la vista Grafana (escritorio de nodo-6) | Pasa el vídeo en bruto a R5 por Teams. Graba el clip del bloque de las 8:30 cuando vuelva nodo-1 |
| **R5 (Alfonso)** | Lleva el guion y marca cuándo empieza cada bloque. Cronometra y apunta la hora de inicio y fin de cada bloque y de cada espera que haya que acelerar o cortar. Comprueba que en pantalla se ve lo que dice la voz en off | Graba la voz en off, edita (une los bloques, acelera las esperas, añade la diapositiva de cierre), exporta el vídeo final de 10 minutos como máximo y, aparte, el fragmento de 1-2 minutos de escalado y failover para la diapositiva 14 (R8) |

Antes de empezar: cerrar notificaciones del PC, poner Telegram y Proxmox a pantalla partida, aumentar el tamaño de letra de la consola y hacer `clear` en nodo-2.

| Tiempo | En pantalla | Qué se hace | Qué se cuenta |
|---|---|---|---|
| 0:00-0:30 | Diagrama de arquitectura | — | Qué vamos a demostrar |
| 0:30-1:30 | Consola de nodo-2 | `kubectl get nodes`, `kubectl get pods -n etsiibot -o wide` | 6 nodos, uno caído, y qué corre en cada uno |
| 1:30-3:00 | Telegram + Grafana | `/entregas`, `/resumen`, `/estado` | El bot funcionando y cómo cada comando es una ejecución en la cola |
| 3:00-5:00 | Grafana + Telegram | `/estres 200` | La cola sube, los workers pasan de 1 a 6, la cola se vacía y bajan |
| 5:00-6:30 | Telegram + consola | Alerta recibida y eventos del clúster | Caída real de un nodo servidor: alerta y pods reubicados |
| 6:30-8:30 | Consola + Telegram | Borrar el primario de PostgreSQL y `/estado` | Failover: la réplica toma el relevo y el bot sigue |
| 8:30-9:15 | Consola + Telegram | nodo-1 vuelve | El nodo se reincorpora y llega el "Resuelto" |
| 9:15-10:00 | Diapositiva de resumen | — | Cierre: qué se ha demostrado |

## Del minuto 0:00 al 0:30 · Qué vamos a mostrar

- **En pantalla:** diagrama de la arquitectura.
- **Acción:** ninguna.
- **Voz en off:** Bienvenidos a la demostración de ETSIIBot. En los próximos diez minutos vamos a comprobar cuatro cosas: cómo está repartido el clúster de seis nodos, el funcionamiento del bot y su cola, el escalado automático bajo carga con KEDA y la recuperación ante fallos, con avisos en Telegram. Además, el día de la grabación tuvimos una caída real de un nodo, así que la usaremos para enseñar cómo responde el sistema.

## Del minuto 0:30 al 1:30 · Estructura del clúster

- **En pantalla:** consola de nodo-2.
- **Acción:** `kubectl get nodes` y `kubectl get pods -n etsiibot -o wide`.
- **Voz en off:** El clúster tiene seis nodos. Del 1 al 3 son nodos servidor: forman el plano de control y guardan el estado del clúster en etcd. Del 4 al 6 son nodos agente. Como se ve, nodo-1 aparece como NotReady: el almacenamiento de nuestro grupo en Proxmox se llenó por los snapshots y la máquina quedó congelada. Aun así, el clúster sigue funcionando, porque etcd necesita mayoría y nodo-2 y nodo-3 la mantienen. Normalmente n8n-main y Redis están en nodo-1; ahora Kubernetes los ha movido a nodo-3. Las dos instancias de PostgreSQL están en nodo-2 y nodo-3, los workers de n8n en nodo-4 y nodo-5, y Prometheus y Alertmanager en nodo-6.

## Del minuto 1:30 al 3:00 · Comandos del bot

- **En pantalla:** Telegram a un lado y Grafana al otro.
- **Acción:** enviar `/entregas`, `/resumen` y `/estado`, uno detrás de otro.
- **Voz en off:** Como Concordia no acepta conexiones desde fuera, n8n-main pregunta a Telegram cada cinco segundos si hay mensajes nuevos. Cada comando se encola en Redis y lo ejecuta un worker libre; en Grafana se ven las ejecuciones completadas. Con /entregas vemos las entregas de los próximos 14 días, con /resumen los titulares de Xataka y Hacker News, y /estado consulta Prometheus: ahora indica cinco nodos disponibles, porque nodo-1 sigue caído.

## Del minuto 3:00 al 5:00 · Escalado automático

- **En pantalla:** Telegram a un lado y Grafana al otro.
- **Acción:** enviar `/estres 200` y esperar a que la cola se vacíe y vuelva a haber un worker. La espera se acelera en la edición.
- **Voz en off:** Con /estres 200 encolamos 200 trabajos en una ráfaga de pocos segundos. KEDA mira la longitud de la cola en Redis y pide un worker por cada cinco trabajos en espera, de uno a seis. En Grafana vemos cómo la cola sube, los workers pasan de uno a seis repartidos entre nodo-4 y nodo-5, y la cola se vacía en menos de un minuto. Cuando lleva un minuto vacía, KEDA retira los workers sobrantes, que terminan sus trabajos antes de cerrarse, y volvemos a uno.

## Del minuto 5:00 al 6:30 · Caída de un nodo servidor y alerta

- **En pantalla:** Telegram a un lado y la consola de nodo-2 al otro.
- **Acción:** enseñar en el grupo la alerta `NodoNoDisponible` de nodo-1 y ejecutar `kubectl get events -A --sort-by=.lastTimestamp | grep -i -E "nodo-1|evict|NodeNotReady" | tail -10`.
- **Voz en off:** Esta es la caída real de nodo-1. A los dos minutos de dejar de responder, Prometheus disparó la alerta NodoNoDisponible y Alertmanager la envió a Telegram. Kubernetes espera unos cinco minutos antes de dar un nodo por perdido, para no mover pods por un corte de red breve; después volvió a crear en otros nodos lo que corría en nodo-1. Para acelerarlo, forzamos el borrado de los pods que se quedaron atrapados en el nodo caído. En ese momento vimos también un punto débil: el DNS interno del clúster tenía una sola copia y estaba en nodo-1, así que mientras no volvió a arrancar en otro nodo, los servicios no se encontraban entre sí.

## Del minuto 6:30 al 8:30 · Failover de PostgreSQL

- **En pantalla:** consola de nodo-2 a un lado y Telegram al otro.
- **Acción:** `kubectl get pods -n etsiibot -l cnpg.io/cluster=pg-n8n -L cnpg.io/instanceRole`, borrar el pod que aparece como `primary` y seguir los cambios con `-w`. Cuando la otra instancia aparezca como `primary`, enviar `/estado`. La espera se acelera en la edición.
- **Voz en off:** Ahora simulamos un fallo en la base de datos. CloudNativePG mantiene dos instancias de PostgreSQL en nodos distintos: una primaria y una réplica. Borramos el pod primario. Antes de pararse, PostgreSQL espera a que n8n cierre sus conexiones, y en cuanto se apaga, CloudNativePG promociona la réplica a primaria; en nuestras pruebas, todo el proceso tarda unos tres minutos. El pod borrado vuelve a crearse con el mismo nombre, esta vez como réplica. n8n se conecta siempre al servicio pg-n8n-rw, que apunta a la primaria, así que no hay que cambiar nada: lanzamos /estado y el bot responde con normalidad.

## Del minuto 8:30 al 9:15 · Vuelta de nodo-1 y cierre de la alerta

- **En pantalla:** consola a un lado y Telegram al otro.
- **Acción:** (se graba cuando nodo-1 vuelve) `kubectl get nodes` con los seis nodos en `Ready` y el mensaje "Resuelto" en el grupo.
- **Voz en off:** Una vez liberado el espacio, nodo-1 volvió a arrancar y se reincorporó al clúster sin hacer nada más: Kubernetes lo marca como Ready, Longhorn reconstruye sus réplicas y Alertmanager avisa en Telegram de que la incidencia se ha resuelto.

## Del minuto 9:15 al 10:00 · Cierre

- **En pantalla:** diapositiva de resumen.
- **Acción:** ninguna.
- **Voz en off:** Con esta demostración hemos visto que ETSIIBot funciona de extremo a extremo sobre un clúster de seis nodos: el bot responde, el sistema escala solo de uno a seis workers según la cola, y se recupera de la caída de la base de datos y de la de un nodo servidor real, avisándonos siempre por Telegram.
