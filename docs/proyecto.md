# ETSIIBot · El proyecto explicado

Este documento explica el proyecto completo: qué nos piden, qué vamos a construir, cómo está organizado el trabajo y qué riesgos tenemos. Léelo entero antes de empezar con tu rol. No hace falta entender cada detalle técnico; al final hay un glosario con todos los términos.

- Planificación, fechas y dependencias: [planificacion.md](planificacion.md)
- Cómo trabajamos (GitHub, tablero, documentos): [como-trabajamos.md](como-trabajamos.md)
- Tu guía detallada: carpeta [roles/](roles/)

---

## 1. En una frase

Desplegamos **n8n**, una plataforma de automatización, de forma **distribuida y tolerante a fallos** sobre un **clúster de Kubernetes (K3s)** de 6 máquinas virtuales, y lo usamos para un **bot de Telegram para la clase**. El bot es la parte visible; lo que se evalúa es cómo está montado por debajo: automatización, alta disponibilidad, escalado y monitorización.

## 2. Qué nos pide la asignatura

### El trabajo

La guía pide un "pequeño despliegue de un servicio TI" usando máquinas virtuales, contenedores, orquestación, herramientas de automatización como Ansible o combinaciones de ellas. Cada grupo despliega un servicio distinto. Nosotros hemos elegido n8n y nos lo han aceptado.

### Qué hay que entregar (en Enseñanza Virtual, antes del 13 de diciembre a las 23:59)

1. **Memoria en PDF**, siguiendo la plantilla indicada y con el texto seleccionable (no se aceptan PDFs hechos de imágenes). Secciones obligatorias:
   - Introducción
   - Estado del arte / tecnología
   - Descripción de la arquitectura: herramientas y tecnologías utilizadas, y scripts de automatización
   - Características de alta disponibilidad
   - Capacidad de escalar el servicio
   - Monitorización y mantenimiento
   - Conclusiones, limitaciones y trabajo futuro
   - Bibliografía y referencias
2. **Presentación en PDF**, la que se usará en la defensa.
3. **Vídeo de presentación** de 20 minutos como máximo.
4. **Vídeo de demostración** de funcionamiento de 10 minutos como máximo.
5. **Scripts de automatización** funcionales.

> ⚠️ **Plagio:** si el índice de plagio supera el 30 %, el trabajo cuenta como **NO ENTREGADO**. Esto incluye copiar de la documentación oficial de las herramientas. Hay que redactar con palabras propias y citar.

### Cómo se evalúa

**La memoria y el despliegue (M1-M12):**

| Criterio | Qué mira |
|---|---|
| M1 | Que estén todos los apartados |
| M2 | Que se relacione con la teoría y las prácticas de la asignatura |
| M3 | Profundidad del contenido |
| M4 | Estructura clara y coherente |
| M5 | Bibliografía y referencias |
| M6 | Que el despliegue **funcione** |
| M7 | Amplitud: varios nodos virtuales en Proxmox puntúa **8** sobre 10 |
| M8 | Uso de scripts de automatización |
| M9 | Monitorización y notificaciones |
| M10 | Capacidad de escalado |
| M11 | Resiliencia: recuperarse rápido de una caída |
| M12 | Innovación: un tutorial puntúa 3, un tutorial mejorado 7 y un servicio totalmente personalizado 10 |

**La presentación y la defensa (P1-P7):** claridad, formato, relación con la teoría, profundidad, estructura, **responder bien a las preguntas** (P6) y que **incluya demostración de funcionamiento** (P7).

### Defensa y coevaluación

- La defensa es el **17 de diciembre** en la hora de teoría: 10 minutos por grupo en los que **los profesores hacen preguntas**. Pueden preguntar a cualquiera, así que todos tenemos que entender el sistema a nivel básico.
- Los vídeos de presentación se publican en Teams y los evalúan profesores y alumnos.
- **Nos evaluamos entre nosotros:** cada miembro pone nota a los demás. Cumplir los plazos de tu rol es la mejor forma de que esto salga bien para todos.
- Los tres mejores grupos ven aumentado el peso de la nota del trabajo en la nota final (hasta el 50 %).

## 3. Qué vamos a construir

### La analogía del restaurante

Si nunca has trabajado con estas herramientas, piensa en un restaurante:

| En el restaurante | En nuestro sistema | Qué hace |
|---|---|---|
| El camarero que toma nota | **n8n main** | Recibe las peticiones y lanza las tareas programadas |
| El que atiende en la puerta | **Procesadores de webhooks** | Reciben peticiones HTTP y las apuntan |
| La comanda colgada en la cocina | **Redis** | La cola donde se apuntan los trabajos pendientes |
| Los cocineros | **Workers de n8n** | Van sacando trabajos de la cola y los ejecutan |
| El almacén, con otro de reserva | **PostgreSQL** primario y réplica | Guardan todos los datos; si cae uno, el otro toma el relevo |
| El encargado que llama a más cocineros | **KEDA** | Si se acumulan trabajos, añade workers; cuando baja la carga, los quita |
| Las cámaras de la cocina | **Prometheus y Grafana** | Recogen métricas y las muestran en gráficas |
| La alarma | **Alertmanager** | Avisa por Telegram si algo falla |
| El jefe de sala que reparte el trabajo | **Kubernetes (K3s)** | Decide en qué máquina corre cada cosa y la reinicia en otra si una cae |
| El manual para montar el restaurante | **Ansible** | Prepara las máquinas e instala todo con un solo comando |

### El servicio: n8n en modo cola

[n8n](https://n8n.io) es una plataforma para crear automatizaciones uniendo bloques (los "flujos"): por ejemplo, "cada día a las 9:00, lee un calendario y manda un mensaje de Telegram". Normalmente se ejecuta como un único programa. En **modo cola** se divide en varias piezas que pueden repartirse entre máquinas y multiplicarse cuando hay más trabajo, que es justo lo que nos interesa demostrar.

## 4. Arquitectura

```mermaid
flowchart TB
    TG["Telegram (API)"]
    subgraph Cluster["Clúster K3s · 6 MVs en el Proxmox de la asignatura"]
        MAIN["n8n main<br/>editor y tareas programadas"]
        WH["n8n webhook ×N<br/>peticiones HTTP"]
        REDIS[("Redis<br/>cola de trabajos")]
        WK["n8n worker ×N<br/>ejecutan los flujos"]
        PG[("PostgreSQL<br/>primario + réplica")]
        KEDA["KEDA<br/>escala los workers"]
        MON["Prometheus + Grafana<br/>+ Alertmanager"]
        LH[("Longhorn<br/>volúmenes replicados")]
    end
    MAIN -->|"consulta mensajes nuevos (polling)"| TG
    MAIN --> REDIS
    WH --> REDIS
    REDIS --> WK
    WK --> PG
    MAIN --> PG
    WK -->|responde| TG
    KEDA -.->|mira la cola| REDIS
    KEDA -.->|añade o quita| WK
    MON -.->|métricas| MAIN
    MON -.->|alertas| TG
    REDIS -.->|guarda la cola en| LH
```

### Componentes

| Componente | Qué es | Por qué lo usamos |
|---|---|---|
| **K3s** | Versión ligera de Kubernetes | Orquesta los contenedores en las 6 MVs. Con 3 nodos "servidor" el propio clúster sobrevive a la caída de cualquiera de ellos |
| **Ansible** | Herramienta de automatización | Prepara las MVs, instala K3s y despliega todo lo demás sin hacer nada a mano (criterio M8) |
| **Helm** | Gestor de paquetes de Kubernetes | Instala componentes complejos (monitorización y KEDA) con configuración versionada |
| **n8n main** | Proceso principal de n8n | Editor web y disparadores programados. Es el único que no se puede duplicar en la versión gratuita (ver limitaciones) |
| **n8n webhook** | Procesos que reciben peticiones HTTP | Se pueden multiplicar para atender más peticiones |
| **n8n worker** | Procesos que ejecutan los flujos | Escalan automáticamente con la carga |
| **Redis** | Base de datos en memoria | Hace de cola entre las piezas de n8n |
| **PostgreSQL + CloudNativePG** | Base de datos y su operador para Kubernetes | Guarda flujos, credenciales e historial. CloudNativePG mantiene una réplica en otro nodo y la promociona sola si cae la primaria |
| **Longhorn** | Almacenamiento distribuido | Replica los discos de los servicios entre nodos, para que un servicio pueda moverse de máquina sin perder datos |
| **KEDA** | Autoescalado por eventos | Escala los workers según la longitud de la cola de Redis (criterio M10) |
| **Prometheus** | Recogida de métricas | Guarda métricas de nodos, n8n y PostgreSQL |
| **Grafana** | Paneles de visualización | Muestra las métricas en dashboards |
| **Alertmanager** | Gestor de alertas | Envía avisos al grupo de Telegram (criterio M9) |
| **k6** | Herramienta de pruebas de carga | Genera carga para demostrar el escalado |

## 5. Infraestructura

### Dónde se despliega

En el **servidor Proxmox de la asignatura** (Concordia), con 6 máquinas virtuales:

| MV | Rol en K3s | Qué corre principalmente | Recursos |
|---|---|---|---|
| nodo-1 | Servidor | n8n main, Redis. Puesto de control desde el que se lanza Ansible | 3 vCPU · 3 GB · 20 GB |
| nodo-2 | Servidor | PostgreSQL primario | 3 vCPU · 3 GB · 20 GB |
| nodo-3 | Servidor | PostgreSQL réplica | 3 vCPU · 3 GB · 20 GB |
| nodo-4 | Agente | Workers y procesadores de webhooks | 3 vCPU · 3 GB · 20 GB |
| nodo-5 | Agente | Workers y procesadores de webhooks | 3 vCPU · 3 GB · 20 GB |
| nodo-6 | Agente | Monitorización y escritorio ligero para ver Grafana | 3 vCPU · 3 GB · 20 GB |

Sistema operativo: Ubuntu Server 24.04 LTS.

### Condiciones de la red y cómo nos adaptamos

| Condición | Consecuencia | Solución |
|---|---|---|
| Las MVs **tienen salida a internet** | Podemos descargar imágenes y hablar con la API de Telegram | — |
| Las MVs **no son accesibles desde fuera de Concordia** | Telegram no puede enviarnos los mensajes (webhooks) | El bot funciona por **polling**: n8n pregunta a Telegram cada pocos segundos si hay mensajes nuevos |
| Solo se trabaja **desde la consola web de Proxmox** | No hay SSH desde casa ni navegador apuntando a Grafana | Todo el código vive en GitHub y en las MVs se hace `git pull`. Ansible se lanza desde nodo-1. Para ver Grafana, nodo-6 tiene un escritorio ligero accesible desde la consola de Proxmox |

### Entorno local

Para que nadie tenga que tocar el clúster mientras desarrolla, R1 prepara un **entorno local** (`local/`) con Docker que reproduce n8n en modo cola, Redis, PostgreSQL, Prometheus, Grafana y Alertmanager en el ordenador de cada uno. Los flujos del bot, los dashboards, las alertas y las copias de seguridad se desarrollan ahí y luego R1 los lleva al clúster.

## 6. El bot: ETSIIBot

| Comando | Qué hace |
|---|---|
| `/entregas` | Lee un calendario compartido con las fechas de entrega de la clase y responde con las próximas. Además, cada día a las 9:00 avisa al grupo de las entregas de mañana y pasado mañana |
| `/resumen` | Devuelve los titulares de tecnología de Hacker News y Xataka (RSS) |
| `/estado` | Consulta Prometheus y responde con el estado del clúster: nodos vivos, workers activos y trabajos en cola. Une el bot con la parte de sistemas |
| `/estres` | Lanza cientos de ejecuciones a la vez para demostrar en directo el escalado automático |
| `/ayuda` | Lista de comandos |

## 7. Cómo cubrimos la rúbrica

| Criterio | Qué hacemos | Responsable principal |
|---|---|---|
| M1, M4 | Memoria con todas las secciones de la guía, en la plantilla oficial | R6 |
| M2, P3 | Sección y tabla que relaciona cada parte con la teoría y las prácticas | R7 |
| M3 | Notas técnicas detalladas y resultados de pruebas con datos reales | R1, R5 |
| M5 | Bibliografía en formato IEEE citada en el texto | R7 |
| M6 | Sistema funcionando de extremo a extremo y demostrado en vídeo | R1 |
| M7 | 6 nodos virtuales en Proxmox | R1 |
| M8 | Ansible + Helm: el entorno se levanta desde cero con un comando | R1, R4 |
| M9 | Prometheus, Grafana y alertas a Telegram | R3 |
| M10 | KEDA escala los workers según la cola | R1 |
| M11 | Plano de control en HA, failover de PostgreSQL, Longhorn, copias de seguridad | R1, R4 |
| M12 | Diseño propio: escalado por cola, bot con ChatOps (`/estado`), polling adaptado a la red | Todos |
| P1, P2, P5 | Presentación clara y bien estructurada | R8 |
| P6 | Banco de preguntas y ensayo con todo el grupo | R8 |
| P7 | Fragmento de la demo dentro del vídeo de presentación | R5, R8 |

## 8. Pruebas y demostración

Lo que vamos a demostrar (R5 lo detalla en el plan de pruebas):

1. **Funcionamiento:** cada comando del bot responde.
2. **Escalado:** con `/estres` o k6 la cola sube y los workers pasan de 1 a 6; al terminar, vuelven a bajar.
3. **Caída de un nodo con workers:** los trabajos se redistribuyen sin perderse.
4. **Caída de un nodo servidor:** el clúster sigue funcionando.
5. **Failover de PostgreSQL:** se borra el primario, la réplica toma el relevo y el bot sigue respondiendo.
6. **Alertas:** al provocar un fallo, llega el aviso al grupo de Telegram.
7. **Copias de seguridad:** se restaura una copia y los datos vuelven.

## 9. Organización

### Roles

| Rol | Qué hace | Guía |
|---|---|---|
| **R1 · Núcleo técnico** | Clúster, n8n, bases de datos, escalado, integración de todo y notas técnicas | [R1](roles/R1-nucleo-tecnico.md) |
| **R2 · Bot de Telegram** | Crea el bot y desarrolla todos sus flujos en n8n | [R2](roles/R2-bot-telegram.md) |
| **R3 · Monitorización** | Dashboards de Grafana y alertas a Telegram | [R3](roles/R3-monitorizacion.md) |
| **R4 · Operaciones** | Preparación base de las MVs con Ansible, copias de seguridad y manual de operación | [R4](roles/R4-operaciones.md) |
| **R5 · Pruebas y demo** | Plan de pruebas, pruebas de carga, evidencias y vídeo de demostración | [R5](roles/R5-pruebas-demo.md) |
| **R6 · Coordinación de la memoria** | Plantilla, integración, secciones técnicas de la memoria y entrega en EV | [R6](roles/R6-memoria.md) |
| **R7 · Contenidos de la memoria** | Introducción, estado del arte, relación con la teoría, bibliografía y revisión de plagio | [R7](roles/R7-contenidos-memoria.md) |
| **R8 · Presentación y vídeo** | Diapositivas, vídeo de presentación, banco de preguntas y ensayo de la defensa | [R8](roles/R8-presentacion.md) |

R2 a R5 hacen tareas técnicas acotadas que se desarrollan en local, sin tocar el clúster. R1 las revisa y las integra. Además, cada uno de ellos escribe la sección de la memoria de su parte.

### Dónde está cada cosa

| Qué | Dónde |
|---|---|
| Tareas, estado y fechas | **Tablero de GitHub Projects** del repositorio |
| Código, scripts, flujos, dashboards y documentación del proyecto | **Repositorio de GitHub** |
| Memoria y presentación mientras se escriben | **Carpeta de archivos del equipo de Teams** (Word y PowerPoint en línea, para editar a la vez) |
| Vídeos | Carpeta de Teams |
| Versión final de los PDF | `entregables/` en el repositorio y entrega en EV |
| Contraseñas y tokens | **Nunca en el repositorio.** Se comparten en privado con quien los necesite |

Cómo usar todo esto paso a paso: [como-trabajamos.md](como-trabajamos.md).

## 10. Calendario resumido

| Hasta | Fase | Qué tiene que estar |
|---|---|---|
| 16 nov | H1 · Arranque | Repo, tablero, roles, entorno local, bot creado y documento de la memoria preparado |
| 30 nov | H2 · Construcción | Clúster con PostgreSQL, Redis y n8n; flujos, dashboards, alertas y copias de seguridad desarrollados en local |
| 7 dic | H3 · Integración y pruebas | Todo integrado en el clúster, pruebas hechas con evidencias, notas técnicas finales y diapositivas |
| 12 dic | Entrega interna | Memoria revisada, vídeos y scripts subidos a EV (un día antes del plazo oficial) |
| 17 dic | H5 · Defensa | Ensayo hecho y todos preparados para responder preguntas |

Fechas de cada tarea y dependencias: [planificacion.md](planificacion.md).

## 11. Riesgos

| Riesgo | Qué haríamos |
|---|---|
| El profesor tarda en dar las MVs | R1 sigue avanzando con VMs locales (Vagrant). Todo está automatizado, así que pasar a Proxmox es ejecutar los mismos scripts |
| Las MVs tienen menos recursos de los pedidos | Se reduce el número de workers y la retención de Prometheus. Los roles no cambian |
| Alguien se retrasa en una tarea de la que dependen otros | Las fechas tienen margen. Hay que avisarlo en el issue en cuanto se vea venir |
| Un fallo en el clúster la semana de la entrega | Ansible permite reconstruirlo desde cero y hay copias de seguridad. Las pruebas terminan el 7 de diciembre, con margen |
| La memoria suena a "siete textos de IA pegados" | R7 unifica el estilo y revisa el plagio antes de la entrega |
| Alguien no sabe responder en la defensa | Sesión explicativa de R1 (T14) y ensayo con el banco de preguntas (T85) |

## 12. Limitaciones conocidas del diseño

Hay que contarlas en la memoria; reconocerlas también suma.

- **Un único n8n main:** el modo con varios procesos principales (*multi-main*) solo está en los planes de pago Business y Enterprise de n8n. Si se cae el pod, Kubernetes lo vuelve a crear en segundos; si se cae el nodo entero, tarda unos 5 minutos, que es lo que Kubernetes espera antes de mover los pods de un nodo que no responde. Mientras tanto, los workers terminan lo que ya estaba en la cola.
- **Polling en lugar de webhooks:** el bot tarda unos segundos más en responder, porque la red no admite conexiones entrantes.
- **Las copias de seguridad están dentro del clúster:** protegen frente a errores y caídas de nodos, pero no frente a la pérdida del servidor Proxmox entero. En un entorno real se enviarían fuera.
- **Todo corre en un mismo servidor físico:** los 6 nodos son virtuales, así que el hardware de Concordia es un punto único de fallo que no controlamos.
- **PostgreSQL replicado dos veces:** CloudNativePG ya replica entre nodo-2 y nodo-3, y además Longhorn guarda 3 copias de cada volumen.
- **Memoria justa:** con 3 GB por nodo, los workers se limitan a 6 y el escritorio de nodo-6 solo se enciende cuando hace falta.

## 13. Glosario

| Término | Significado |
|---|---|
| **Alertmanager** | Componente que recibe las alertas de Prometheus y las envía (en nuestro caso, a Telegram) |
| **Ansible** | Herramienta que configura máquinas a partir de ficheros YAML ("playbooks"), sin hacerlo a mano |
| **Clúster** | Conjunto de máquinas que trabajan como una sola |
| **CloudNativePG** | Operador que gestiona PostgreSQL dentro de Kubernetes: réplicas, failover y copias |
| **Cola** | Lista de trabajos pendientes; los workers los van sacando por orden |
| **Contenedor** | Paquete con un programa y todo lo que necesita para funcionar, aislado del resto |
| **Dashboard** | Panel con gráficas en Grafana |
| **Failover** | Cambio automático a la copia de reserva cuando la principal falla |
| **Flujo (workflow)** | Automatización de n8n formada por nodos conectados |
| **Grafana** | Herramienta para visualizar métricas en paneles |
| **Helm** | Gestor de paquetes para instalar aplicaciones en Kubernetes |
| **ICS** | Formato estándar de calendarios; Google Calendar da un enlace ICS de cada calendario |
| **K3s** | Distribución ligera de Kubernetes |
| **KEDA** | Componente que escala aplicaciones en Kubernetes según eventos externos, como el tamaño de una cola |
| **k6** | Herramienta para generar carga y medir cómo responde un sistema |
| **Kubernetes** | Sistema que reparte contenedores entre máquinas y los mantiene funcionando |
| **Longhorn** | Almacenamiento para Kubernetes que replica los discos entre nodos |
| **Métrica** | Valor numérico que se mide a lo largo del tiempo (CPU usada, trabajos en cola…) |
| **MV / VM** | Máquina virtual |
| **Nodo** | Cada máquina del clúster. Los nodos "servidor" gestionan el clúster; los "agente" solo ejecutan cargas |
| **Pod** | Unidad mínima de Kubernetes: uno o varios contenedores que se ejecutan juntos |
| **Polling** | Preguntar periódicamente si hay algo nuevo, en lugar de esperar a que te avisen |
| **Prometheus** | Sistema que recoge y guarda métricas |
| **Proxmox** | Plataforma de virtualización donde están nuestras MVs |
| **Pull request (PR)** | Propuesta de cambio en GitHub que otro revisa antes de incorporarla |
| **Redis** | Base de datos en memoria muy rápida; aquí hace de cola |
| **Réplica** | Copia sincronizada de una base de datos, lista para sustituir a la principal |
| **Webhook** | Dirección web que recibe avisos de otros servicios |
| **Worker** | Proceso que ejecuta trabajos de la cola |