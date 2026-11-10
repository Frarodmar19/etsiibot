# R7 · Contenidos de la memoria

**Dedicación estimada:** unas 17,5 horas entre el 16 de noviembre y el 11 de diciembre (unas 4 horas por semana).

Escribes las partes de la memoria que **sitúan el proyecto**: la introducción, el estado del arte (qué otras herramientas existen y por qué elegimos estas), la relación con la teoría de la asignatura y la bibliografía. Al final haces la **revisión de estilo y de plagio** de toda la memoria. Cubres directamente los criterios **M2, M3 y M5** y ayudas a **M4**. Un plagio por encima del 30 % anula el trabajo, así que tu revisión final es una red de seguridad para todos.

---

## Tus tareas

| ID | Tarea | Inicio | Antes de | Horas | Necesitas | Te esperan |
|---|---|---|---|---|---|---|
| T70 | Introducción y objetivos | 16 nov | **20 nov** | 2 | T60 (R6) | R6 (T63) |
| T71 | Estado del arte: plataformas de automatización | 18 nov | **25 nov** | 4 | T60 (R6) | T74, R6 (T63) |
| T72 | Estado del arte: infraestructura y automatización | 23 nov | **29 nov** | 4 | T60 (R6) | T74, R6 (T63) |
| T73 | Relación con la teoría y las prácticas | 29 nov | **3 dic** | 3 | T07 (R1) | R6 (T63) |
| T74 | Bibliografía | 3 dic | **9 dic** | 1,5 | T71, T72 | T75 |
| T75 | Revisión de estilo y de plagio | 10 dic | **11 dic** | 3 | T63 (R6), T74 | R6 (T64) |

**Con quién te coordinas:**
- **R6:** te da el documento maestro (T60), integra tus secciones y te pasa la memoria completa para revisar (T63 → T75).
- **R1:** sus notas técnicas (borrador el 27 de noviembre) te sirven para la relación con la teoría. Pregúntale lo que no entiendas.
- **R8:** el estado del arte y la relación con la teoría tendrán una diapositiva cada uno; pásale un resumen cuando termines.
- **Todos:** cada uno apunta sus referencias en la tabla de borrador de la bibliografía; tú las normalizas.

---

## Antes de empezar

1. Lee [proyecto.md](../proyecto.md) entero. Tu trabajo es explicar el proyecto a alguien de fuera, así que necesitas la visión completa.
2. Ten a mano los **apuntes de teoría y las prácticas de la asignatura** (Enseñanza Virtual). Los necesitarás en T73.
3. Lee [como-trabajamos.md](../como-trabajamos.md#7-uso-de-la-ia), en especial la parte sobre el uso de la IA.

### Reglas de oro para todo lo que escribas

1. **Fuentes reales y comprobadas.** Cada dato del estado del arte tiene que salir de una fuente que hayas abierto: documentación oficial, artículos o libros. **La IA inventa referencias**: si te da una, ábrela antes de usarla.
2. **Con tus palabras.** Lee la fuente, ciérrala y escribe. Si copias frases de la documentación oficial, el detector de plagio las encuentra.
3. **Citar no es copiar.** Una cita textual va entre comillas y con referencia, y debe ser excepcional (una frase como mucho).
4. **Profundidad, no relleno.** Mejor una comparativa con criterios concretos que tres páginas de generalidades.

---

## T70 · Introducción y objetivos

Sección **1** del documento maestro. Unas 1,5 páginas.

1. **Contexto** (1 párrafo): la automatización de procesos en las organizaciones y por qué un servicio así necesita estar siempre disponible y aguantar picos de trabajo.
2. **Motivación** (1 párrafo): por qué hemos elegido n8n y este caso de uso (un bot útil para la clase que a la vez sirve para demostrar el escalado y la resiliencia).
3. **Objetivos:**
   - **General:** desplegar n8n de forma distribuida, escalable y tolerante a fallos sobre un clúster de Kubernetes, de forma automatizada y monitorizada.
   - **Específicos:** uno por cada aspecto (automatizar el despliegue con Ansible, alta disponibilidad de la base de datos, escalado automático según la carga, monitorización con alertas, caso de uso real). Que se puedan comprobar: R6 los retomará en las conclusiones.
4. **Alcance:** qué incluye el trabajo y qué no (por ejemplo, el acceso desde internet).
5. **Estructura del documento** (1 párrafo): qué contiene cada sección.

---

## T71 · Estado del arte: plataformas de automatización

Sección **2.1**. Unas 2 páginas.

### Qué comparar

| Herramienta | Qué es |
|---|---|
| **n8n** | La nuestra |
| **Apache Airflow** | Orquestador de flujos de datos, muy usado en ingeniería de datos |
| **Node-RED** | Programación visual por flujos, muy usada en IoT |
| **Zapier** | Servicio comercial de automatización en la nube |
| **Make** (antes Integromat) | Servicio comercial de automatización en la nube |

### Criterios de la tabla comparativa

| Criterio | Qué mirar |
|---|---|
| Modelo de licencia | Software libre, *fair-code* o comercial (la licencia de n8n es particular: compruébala en su documentación) |
| Autoalojable | ¿Se puede instalar en servidores propios? |
| Interfaz | Visual, código o ambos |
| Escalado distribuido | ¿Puede repartir el trabajo entre varias máquinas? ¿Cómo? (modo cola en n8n, ejecutores distribuidos en Airflow…) |
| Casos de uso típicos | Integraciones, datos, IoT… |
| Coste | Gratuito, por uso, por suscripción |

### Estructura

1. Párrafo introductorio: qué son las plataformas de automatización de flujos.
2. Un párrafo corto por herramienta.
3. **Tabla comparativa.**
4. **Justificación de la elección:** por qué n8n encaja para este trabajo (autoalojable, visual, escala con modo cola, gratuito en su versión comunitaria).

Fuentes: la documentación oficial de cada herramienta. Anota URL y fecha de consulta en la tabla de borrador de la bibliografía.

---

## T72 · Estado del arte: infraestructura y automatización

Secciones **2.2, 2.3 y 2.4**. Unas 2 páginas en total. Misma estructura: párrafo, tabla comparativa y justificación.

### 2.2 Orquestación de contenedores

| Opción | Puntos a comparar |
|---|---|
| **Kubernetes** (instalación estándar con kubeadm) | Recursos necesarios, complejidad, ecosistema |
| **K3s** (la nuestra) | Qué quita y qué simplifica respecto a Kubernetes, consumo, alta disponibilidad con etcd integrado |
| **Docker Swarm** | Simplicidad, limitaciones, situación actual del proyecto |

### 2.3 Automatización de infraestructura

| Opción | Puntos a comparar |
|---|---|
| **Ansible** (la nuestra) | Sin agente, por SSH, YAML, modelo de "estado deseado" |
| **Terraform** | Pensado para *crear* infraestructura (MVs, redes) más que para configurarla |
| **Puppet / Chef** | Con agente instalado en cada máquina, modelo *pull* |

Explica que se pueden **combinar** (Terraform para crear MVs y Ansible para configurarlas) y por qué nosotros solo necesitamos Ansible (las MVs nos las da el profesor).

### 2.4 Autoescalado

| Opción | Puntos a comparar |
|---|---|
| **HPA** (autoescalado estándar de Kubernetes) | Escala por CPU o memoria |
| **KEDA** (la nuestra) | Escala por eventos externos (longitud de una cola, mensajes pendientes…) y puede bajar a cero |

Justificación: en n8n la carga real es **cuántos trabajos hay en la cola**, no cuánta CPU se usa (un worker esperando una respuesta de Telegram apenas gasta CPU). Por eso KEDA encaja mejor que HPA.

---

## T73 · Relación con la teoría y las prácticas

Sección **3**. Unas 1,5 páginas. Es la que asegura los criterios **M2** de la memoria y **P3** de la presentación.

1. Abre el **temario de la asignatura** en Enseñanza Virtual y apunta los temas y los conceptos de cada uno.
2. Lee las notas técnicas de R1 (borrador del 27 de noviembre) y [proyecto.md](../proyecto.md).
3. Haz una tabla:

   | Tema de la asignatura | Concepto | Dónde se aplica en el proyecto | Sección de la memoria |
   |---|---|---|---|
   | (nombre real del tema) | Virtualización | 6 MVs en Proxmox | 4.1 |
   | | Contenedores | Todos los servicios corren en contenedores | 4.3 |
   | | Orquestación | K3s reparte y reinicia los contenedores | 4.1, 5 |
   | | Automatización / infraestructura como código | Ansible, Helm, manifiestos en Git | 4.4 |
   | | Alta disponibilidad: redundancia, failover, quórum | 3 servidores etcd, réplica de PostgreSQL | 5 |
   | | Escalabilidad horizontal | Workers escalados por KEDA | 6 |
   | | Monitorización | Prometheus, Grafana, alertas | 7.1 |
   | | Copias de seguridad, RPO y RTO | CronJobs de copia, prueba de restauración | 7.2 |

   Usa **los nombres reales de los temas** de vuestra asignatura y añade los conceptos de las prácticas que hayáis hecho en clase (si habéis usado Vagrant, Docker o Ansible en prácticas, dilo).
4. Después de la tabla, 2 o 3 párrafos sobre las relaciones más interesantes. Por ejemplo, cómo el quórum de etcd aplica lo visto sobre consenso y tolerancia a fallos.
5. Pásale a **R8** la tabla: irá resumida en una diapositiva.

---

## T74 · Bibliografía

Sección **9**.

1. Recoge todas las referencias de la tabla de borrador (las han ido apuntando todos) y las tuyas.
2. Comprueba que **cada una existe** (abre el enlace) y que **cada una se cita** en el texto con [n].
3. Formato **IEEE**, numeradas por orden de aparición. Ejemplos:

   - Documentación web:
     `[1] n8n GmbH, "Queue mode," n8n Docs. [En línea]. Disponible en: https://docs.n8n.io/. [Accedido: 20-nov-2026].`
   - Libro:
     `[2] B. Burns, J. Beda, K. Hightower y L. Evenson, Kubernetes: Up and Running, 3.ª ed. Sebastopol, CA, EE. UU.: O'Reilly, 2022.`

   Word tiene un gestor de referencias (**Referencias → Insertar cita**) con estilo IEEE que numera solo. Si lo usáis desde el principio, ahorra trabajo; si no, hazlo a mano con cuidado.
4. Apunta a unas **15-25 referencias**. Prioriza documentación oficial y, si puedes, 2 o 3 artículos o libros (más peso académico).

---

## T75 · Revisión de estilo y de plagio

Cuando R6 te avise (10 de diciembre), tienes hasta el 11 para leer **toda** la memoria.

### Estilo

- [ ] Misma persona verbal en todo el documento (primera del plural).
- [ ] Mismos términos para lo mismo (no "nodo" en una sección y "máquina" en otra para lo mismo).
- [ ] Sin frases típicas de IA: "En el mundo actual…", "Es importante destacar que…", "En conclusión, podemos afirmar…", listas interminables de adjetivos, párrafos que repiten la misma idea con otras palabras.
- [ ] Sin cambios bruscos de tono entre secciones (se nota cuando cada parte la ha escrito una persona o una IA distinta).
- [ ] Sin faltas de ortografía (pasa el corrector de Word).

### Plagio

1. Busca párrafos "demasiado perfectos" o muy técnicos: suelen venir copiados de la documentación.
2. Copia frases sueltas y búscalas en Google **entre comillas**. Si aparecen tal cual, hay que reescribirlas.
3. Comprueba que las citas textuales van entre comillas y con referencia.
4. Si la universidad os da acceso a una herramienta antiplagio, úsala.

Corrige directamente lo que sea de estilo. Si algo cambia el contenido técnico, deja un comentario a su autor y a R1.

**Hecho cuando:** has leído todo, has corregido y avisas a R6 de que puede exportar.

---

## Preguntas que te pueden hacer en la defensa

- ¿Por qué n8n y no Airflow o Node-RED?
- ¿Por qué K3s y no Kubernetes completo o Docker Swarm?
- ¿Qué diferencia hay entre Ansible y Terraform?
- ¿Por qué KEDA y no el autoescalado normal de Kubernetes?
- ¿Qué conceptos de la asignatura habéis aplicado?
