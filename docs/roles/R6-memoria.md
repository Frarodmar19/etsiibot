# R6 · Coordinación de la memoria

**Dedicación estimada:** unas 16 horas entre el 12 de noviembre y el 12 de diciembre (unas 3-4 horas por semana).

Eres el **responsable de la memoria**: preparas el documento, repartes las secciones, escribes las partes técnicas centrales a partir de las notas de R1, lo unes todo con un formato impecable y haces la **entrega final en Enseñanza Virtual**. La memoria es lo que más pesa en la nota (criterios M1 a M5), así que tu papel es clave aunque no toques nada técnico.

---

## Tus tareas

| ID | Tarea | Inicio | Antes de | Horas | Necesitas | Te esperan |
|---|---|---|---|---|---|---|
| T60 | Plantilla y documento maestro | 12 nov | **16 nov** | 2 | T02 | R7 (T70-T72) y todos los que escriben |
| T61 | Arquitectura y herramientas | 27 nov | **2 dic** | 5 | T07 (R1) | T63 |
| T62 | Alta disponibilidad, escalado y conclusiones | 5 dic | **9 dic** | 4 | T13 (R1), T55 (R5) | T63 |
| T63 | Integrar y maquetar la memoria | 8 dic | **10 dic** | 4 | Todas las secciones | R1 (T16), R7 (T75) |
| T64 | Exportar y entregar en Enseñanza Virtual | 12 dic | **12 dic** | 1 | T16, T17, T54, T75, T83, T84 | R8 (T85) |

**Con quién te coordinas:** con todos. Recibes secciones de R2, R3, R4, R5 y R7, las notas técnicas de R1 y, para la entrega, los vídeos de R5 y R8, la presentación de R8 y los scripts de R1.

---

## Antes de empezar

1. Lee [proyecto.md](../proyecto.md) entero, especialmente la sección 2 (qué nos piden y cómo se evalúa).
2. Lee por encima las guías de R2, R3, R4, R5 y R7, para saber qué va a escribir cada uno.

---

## T60 · Plantilla y documento maestro

### 1. Conseguir la plantilla oficial

La guía dice que la memoria debe seguir **"la plantilla indicada"**. Búscala en Enseñanza Virtual, en los materiales de la asignatura. Si no la encuentras, pregunta al profesor en Teams.

**En el mismo mensaje, pregunta cómo se entregan los vídeos** (si se suben a EV o basta con un enlace). Los vídeos pueden pesar demasiado para EV y es mejor saberlo ahora que el 12 de diciembre.

### 2. Carpeta compartida en Teams

Crea en Teams (o en OneDrive, compartida con los 8) esta estructura, con permisos de edición para todos:

```
ETSIIBot/
├── Memoria/          documento maestro
├── Presentación/     (la usará R8)
├── Vídeos/           (los subirán R5 y R8)
└── Material/         diagramas, capturas y referencias
```

### 3. Documento maestro

Crea `Memoria/ETSIIBot-memoria.docx` a partir de la plantilla, con este índice. Pon en cada sección un comentario con su responsable y la extensión orientativa.

| Sección | Responsable | Extensión | Tarea |
|---|---|---|---|
| Portada (asignatura, curso, título, grupo, 8 integrantes, fecha) | R6 | 1 p. | T60 |
| Índice automático | R6 | — | T63 |
| **1. Introducción** | R7 | 1,5 p. | T70 |
| **2. Estado del arte** | R7 | 4 p. | T71, T72 |
| 2.1 Plataformas de automatización de flujos | R7 | | T71 |
| 2.2 Orquestación de contenedores | R7 | | T72 |
| 2.3 Automatización de infraestructura | R7 | | T72 |
| 2.4 Autoescalado | R7 | | T72 |
| **3. Relación con los contenidos de la asignatura** | R7 | 1,5 p. | T73 |
| **4. Descripción de la arquitectura** | | 7 p. | |
| 4.1 Visión general | R6 | | T61 |
| 4.2 Servicio desplegado y caso de uso | R2 | | T24 |
| 4.3 Herramientas y tecnologías utilizadas | R6 | | T61 |
| 4.4 Scripts de automatización | R4 | | T44 |
| **5. Características de alta disponibilidad** | R6 + resultados de R5 | 3 p. | T62, T55 |
| **6. Capacidad de escalado** | R6 + resultados de R5 | 2,5 p. | T62, T55 |
| **7. Monitorización y mantenimiento** | | 4 p. | |
| 7.1 Monitorización y notificación | R3 | | T33 |
| 7.2 Mantenimiento y copias de seguridad | R4 | | T44 |
| **8. Conclusiones, limitaciones y trabajo futuro** | R6 | 1,5 p. | T62 |
| **9. Bibliografía** | R7 | — | T74 |
| Anexo A. Plan de pruebas completo (opcional) | R5 | — | T55 |

Las secciones 1-2 y 4-9 son las que exige la guía. La 3 la añadimos nosotros para asegurar los criterios M2 y P3 (relacionar con la teoría).

Extensión total orientativa: **25-30 páginas** sin anexos.

### 4. Normas de estilo (escríbelas en la primera página del documento)

- **Persona:** primera del plural ("hemos desplegado", "utilizamos"). Todos igual.
- **Términos:** los del glosario de [proyecto.md](../proyecto.md#13-glosario). Los términos en inglés que no se traducen (*worker*, *webhook*, *pod*), en cursiva la primera vez.
- **Figuras y tablas:** numeradas y con pie ("Figura 3. Arquitectura del clúster"). Cada una se menciona en el texto.
- **Citas:** formato IEEE, con números entre corchetes [1]. Cada uno apunta sus referencias en la tabla de borrador de la sección 9 (URL y fecha de consulta); R7 las normaliza.
- **Código y comandos:** como **texto** en fuente monoespaciada, **nunca como captura**. La guía exige que el PDF sea legible por un lector automático.
- **Capturas de pantalla:** sí, pero que se lean bien y sin datos sensibles.

### 5. Avisa al grupo

Mensaje en el grupo con el enlace al documento y una línea: "Cada uno tiene su sección marcada con un comentario; escribid solo dentro de la vuestra".

**Hecho cuando:** todos pueden editar y saben qué sección es suya.

---

## T61 · Arquitectura y herramientas

Fuentes: [proyecto.md](../proyecto.md) (secciones 3 a 5) y el borrador de las notas técnicas de R1 (`docs/notas-tecnicas.md`, listo el 27 de noviembre).

### 4.1 Visión general (unas 2 páginas)

1. Explicación del servicio en modo cola y por qué se reparte así.
2. **Diagrama de arquitectura** hecho por ti en [diagrams.net](https://app.diagrams.net) (gratis): los 6 nodos, qué corre en cada uno y cómo se comunican. Toma como base el de `proyecto.md`. Guarda el fichero editable en `Material/` y exporta PNG a buena resolución.
3. Tabla de nodos con su rol y sus recursos.
4. Cómo es el flujo de un mensaje: llega por polling → entra en la cola → lo ejecuta un worker → responde.
5. Condiciones de la red y cómo se ha adaptado el diseño.

### 4.3 Herramientas y tecnologías (unas 2 páginas)

Tabla con cada herramienta: qué es, para qué la usamos y versión (las versiones vienen en las notas de R1). Después, un párrafo por cada decisión importante: por qué K3s, por qué CloudNativePG, por qué KEDA, por qué Longhorn. Las notas técnicas tienen la tabla de decisiones con alternativas y motivos.

Al terminar, pide a R1 que lo revise con un comentario.

---

## T62 · Alta disponibilidad, escalado y conclusiones

Fuentes: las notas técnicas finales de R1 (5 de diciembre) y los resultados de las pruebas de R5 (8 de diciembre). Puedes empezar con las notas y añadir los resultados al final.

### 5. Alta disponibilidad (unas 3 páginas)

Recorre cada pieza y explica **qué pasa si cae**:

| Pieza | Qué la protege |
|---|---|
| Plano de control | 3 nodos servidor con etcd: aguanta la caída de uno |
| PostgreSQL | Réplica en otro nodo con failover automático (CloudNativePG) |
| Workers | Varios, en nodos distintos; si cae uno, los demás siguen sacando trabajos de la cola |
| n8n main y Redis | Una sola instancia, pero Kubernetes los reinicia en otro nodo; Longhorn conserva los datos de Redis |
| Datos | Copias de seguridad diarias |

Después, los resultados de las pruebas de resiliencia de R5 (tabla y capturas).

### 6. Capacidad de escalado (unas 2,5 páginas)

1. Escalado horizontal frente a vertical: qué hacemos nosotros.
2. Cómo funciona KEDA aquí: qué mira (la longitud de la cola), mínimo y máximo de workers, cada cuánto comprueba.
3. Resultados de PE-01 y PE-02 de R5: captura de Grafana y tiempos.

### 8. Conclusiones, limitaciones y trabajo futuro (unas 1,5 páginas)

- **Conclusiones:** qué se ha conseguido respecto a los objetivos de la introducción.
- **Limitaciones:** las de la sección 12 de `proyecto.md` y las que aparezcan en las pruebas.
- **Trabajo futuro:** copias fuera del clúster, n8n con varios *main* (versión de pago), Redis en alta disponibilidad, HTTPS y acceso externo seguro, despliegue en nodos físicos…

---

## T63 · Integrar y maquetar

El 8 de diciembre ya deberían estar todas las secciones. Si falta alguna, avisa en el issue de esa tarea mencionando a su responsable.

Lista de comprobación:

- [ ] Están **todas** las secciones de la guía (criterio M1).
- [ ] Portada con los 8 nombres completos.
- [ ] Índice automático actualizado.
- [ ] Mismo formato en todo el documento: fuentes, tamaños, espaciado y títulos con los estilos de la plantilla.
- [ ] Figuras y tablas numeradas, con pie y mencionadas en el texto.
- [ ] Todas las citas [n] tienen su referencia en la bibliografía, y al revés.
- [ ] Ningún código ni texto importante en forma de imagen.
- [ ] Sin comentarios ni marcas de revisión pendientes.
- [ ] Las secciones no se repiten entre sí (por ejemplo, el escalado explicado dos veces).

Cuando esté, avisa a **R1** (revisión técnica, T16) y a **R7** (revisión de estilo y plagio, T75). Tienen hasta el 11 de diciembre.

---

## T64 · Exportar y entregar

**El 12 de diciembre**, un día antes del plazo oficial:

1. Aplica las correcciones de R1 y R7.
2. Exporta a PDF desde Word (**Archivo → Guardar como → PDF**). **No** imprimas a PDF ni hagas capturas.
3. **Comprueba que el texto es seleccionable:** abre el PDF, pulsa Ctrl+F y busca una palabra. Si la encuentra, está bien.
4. Reúne los ficheros:

   | Fichero | De quién |
   |---|---|
   | `memoria.pdf` | Tú |
   | `presentacion.pdf` | R8 |
   | Vídeo de presentación (20 min como máximo) | R8 |
   | Vídeo de demostración (10 min como máximo) | R5 |
   | `scripts.zip` | R1 |

5. Súbelos a la tarea de Enseñanza Virtual tal como haya indicado el profesor (sobre todo los vídeos).
6. Haz una captura del justificante de entrega y compártela en el grupo.
7. Sube también `memoria.pdf` a `entregables/` en el repositorio.

**Plazo oficial: 13 de diciembre a las 23:59.** Entregar el 12 deja un día de margen por si EV falla o falta algo.

---

## Seguimiento semanal (domingos, 10 minutos)

Revisa en el documento maestro cómo va cada sección y compáralo con el tablero. Si alguien va retrasado, coméntalo en su issue con tiempo. Es mucho mejor el 1 de diciembre que el 9.

## Preguntas que te pueden hacer en la defensa

- Explica la arquitectura con el diagrama.
- ¿Qué características de alta disponibilidad tiene el sistema?
- ¿Cuáles son sus principales limitaciones?
- ¿Qué haríais si tuvierais más tiempo?
