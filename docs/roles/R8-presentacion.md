# R8 · Presentación y vídeo

**Dedicación estimada:** unas 17,5 horas entre el 16 de noviembre y el 16 de diciembre (unas 3-4 horas por semana).

Te encargas de cómo se **presenta** el proyecto: las diapositivas, el **vídeo de presentación** (20 minutos como máximo), el **banco de preguntas** para la defensa y el **ensayo** con todo el grupo. Los vídeos se publican en Teams y los puntúan profesores y alumnos, y en la defensa el tribunal pregunta a cualquiera. Cubres los criterios **P1 a P7**.

---

## Tus tareas

| ID | Tarea | Inicio | Antes de | Horas | Necesitas | Te esperan |
|---|---|---|---|---|---|---|
| T80 | Estructura y estilo de la presentación | 16 nov | **25 nov** | 2 | T02 | T82 |
| T81 | Banco de preguntas para la defensa | 25 nov | **10 dic** | 3 | T07 (R1) | T85 |
| T82 | Diapositivas completas | 1 dic | **7 dic** | 5 | T80, T13 (R1) | R1 (T15) |
| T83 | Vídeo de presentación | 8 dic | **11 dic** | 5 | T15 (R1), T54 (R5) | R6 (T64) |
| T84 | Presentación final en PDF | 9 dic | **11 dic** | 1 | T15 (R1) | R6 (T64) |
| T85 | Ensayo de la defensa con todo el grupo | 14 dic | **16 dic** | 1,5 | T64 (R6), T81 | — |

**Con quién te coordinas:**
- **R1:** sus notas técnicas son tu fuente principal (borrador el 27 de noviembre y final el 5 de diciembre). Revisa tus diapositivas (T15) y las respuestas del banco de preguntas.
- **R5:** te pasa un fragmento de 1-2 minutos de la demo para el vídeo (criterio P7).
- **R6:** su diagrama de arquitectura (T61) sirve también para las diapositivas. Le entregas el PDF y el vídeo para subirlos a EV.
- **R7:** te pasa el resumen del estado del arte y la tabla de relación con la teoría.
- **R3 y R5:** sus capturas de Grafana y de las pruebas.
- **Todos:** quienes pongan voz al vídeo y todo el grupo en el ensayo.

---

## Antes de empezar

1. Lee [proyecto.md](../proyecto.md) entero; tienes que entender el proyecto lo bastante para contarlo.
2. Repasa los criterios de la presentación (sección 2 de `proyecto.md`):

   | Criterio | Qué significa para ti |
   |---|---|
   | P1 Claridad | Que alguien de otro grupo lo entienda a la primera |
   | P2 Formato | Diapositivas limpias, legibles y coherentes |
   | P3 Relación con la teoría | Una diapositiva explícita (te la da R7) |
   | P4 Profundidad | Datos reales: tiempos, workers, capturas |
   | P5 Estructura | Hilo claro: problema → solución → cómo → resultados |
   | P6 Responder preguntas | Banco de preguntas y ensayo |
   | P7 Demostración | Fragmento de la demo dentro del vídeo |

---

## T80 · Estructura y estilo

### Estructura propuesta (unas 18 diapositivas para un vídeo de 15-18 minutos)

| # | Diapositiva | Contenido | Fuente |
|---|---|---|---|
| 1 | Portada | Título, asignatura, grupo y 8 nombres | — |
| 2 | Índice | — | — |
| 3 | El problema | Automatizar procesos y que el servicio no se caiga | R7 (introducción) |
| 4 | Objetivos | General y específicos | R7 |
| 5 | n8n y el modo cola | Qué es y cómo se reparte el trabajo (analogía del restaurante) | `proyecto.md` |
| 6 | Estado del arte | Tabla resumen de alternativas y por qué elegimos estas | R7 |
| 7 | Arquitectura | **Diagrama** | R6 |
| 8 | Infraestructura | 6 MVs en Proxmox y qué corre en cada una | Notas de R1 |
| 9 | Automatización | Ansible + Helm: un comando para levantar todo | Notas de R1, R4 |
| 10 | Alta disponibilidad | Qué pasa si cae cada pieza | Notas de R1 |
| 11 | Escalado | KEDA y la gráfica de workers frente a cola | R5, R3 |
| 12 | Monitorización | Captura de Grafana y de una alerta en Telegram | R3 |
| 13 | El bot | Comandos con capturas | R2 |
| 14 | **Demo** | Fragmento de vídeo de 1-2 minutos | R5 |
| 15 | Relación con la asignatura | Tabla resumida | R7 |
| 16 | Resultados de las pruebas | Tabla con tiempos de recuperación | R5 |
| 17 | Limitaciones y trabajo futuro | — | R6, R1 |
| 18 | Conclusiones | 3-4 ideas | R6 |

### Estilo

- PowerPoint en línea, en la carpeta `Presentación` de Teams, para editar a la vez.
- Formato **16:9**. Letra mínima de **20 pt**.
- **Más imagen que texto:** como mucho 5 líneas por diapositiva. El detalle se dice en voz, no se lee.
- Diagramas y capturas grandes y legibles.
- Número de diapositiva en todas.
- Una paleta de 2-3 colores, la misma en todas.

### Reparto de voces

El vídeo queda mejor con **4-5 personas** hablando, cada una un bloque. Propón un reparto y que lo apruebe el grupo, por ejemplo:

| Bloque | Diapositivas | Quién |
|---|---|---|
| Introducción y estado del arte | 1-6 | |
| Arquitectura e infraestructura | 7-9 | |
| Alta disponibilidad y escalado | 10-11 | |
| Monitorización, bot y demo | 12-14 | |
| Teoría, resultados y cierre | 15-18 | |

Es recomendable que R1 haga uno de los bloques técnicos.

**Hecho cuando:** la estructura y el reparto están aprobados por el grupo.

---

## T81 · Banco de preguntas

Crea `docs/preguntas-defensa.md` en el repositorio. Formato:

```markdown
### ¿Por qué K3s y no Kubernetes completo?
**Respuesta corta:** (2-3 frases que se puedan decir en 20 segundos)
**Si insisten:** (un dato o detalle más)
**Lo sabe explicar mejor:** R1
```

Mínimo **25 preguntas**. Puntos de partida (las guías de cada rol tienen más al final):

**Decisiones**
- ¿Por qué n8n y no otra herramienta?
- ¿Por qué K3s y no Kubernetes completo o Docker Swarm?
- ¿Por qué KEDA y no el autoescalado estándar?
- ¿Por qué Proxmox y no las Raspberry Pi?

**Arquitectura y alta disponibilidad**
- ¿Qué pasa si cae el nodo de n8n main?
- ¿Qué pasa si cae PostgreSQL? ¿Y Redis?
- ¿Por qué hacen falta 3 nodos servidor?
- ¿Se pierde algún trabajo si se cae un worker?

**Escalado**
- ¿Cómo decide KEDA cuántos workers poner?
- ¿Cuál es el límite del sistema? ¿Dónde está el cuello de botella?

**Operación**
- ¿Cómo se despliega todo desde cero?
- ¿Cada cuánto se hacen copias de seguridad y cuánto se tarda en restaurar?
- ¿Dónde se guardan las contraseñas y el token del bot?

**Monitorización**
- ¿Cómo os enteráis de que algo falla?

**Bot**
- ¿Por qué polling y no webhooks?

**Teoría y crítica**
- ¿Qué conceptos de la asignatura habéis aplicado?
- ¿Qué cambiaríais para producción?
- ¿Qué fue lo más difícil?

Redacta tú las respuestas con la documentación del repo (sobre todo `proyecto.md` y `notas-tecnicas.md`) y pide a **R1** que las revise antes del 10 de diciembre. Súbelo con un *pull request* (rama `T81-preguntas`).

---

## T82 · Diapositivas completas

Del 1 al 7 de diciembre, con las notas técnicas finales de R1 (5 de diciembre):

1. Rellena cada diapositiva según la estructura de T80.
2. Pide las capturas: Grafana (R3, T34), pruebas (R5, T53) y bot (R2).
3. Usa el diagrama de R6 (`Material/` de Teams).
4. Comprueba que los datos coinciden con la memoria: mismos números, mismos nombres.
5. Avisa a R1 para la revisión técnica (T15, 7-8 de diciembre).

---

## T83 · Vídeo de presentación

**Duración máxima: 20 minutos.** Apunta a 15-18.

### Opción recomendada: llamada de Teams grabada

1. Convoca a quienes ponen voz a una llamada de Teams.
2. Cada uno comparte las diapositivas y presenta su bloque.
3. Graba la llamada (**Más → Iniciar grabación**).
4. Si alguien se equivoca, se repite su bloque al final y se corta en la edición.

### Alternativa: grabación por bloques

Cada persona graba su bloque por separado (PowerPoint de escritorio tiene **Grabar** para narrar diapositivas, o con OBS) y tú los unes.

### Edición (Clipchamp o DaVinci Resolve)

1. Une los bloques y quita silencios y errores.
2. Inserta en la diapositiva 14 el **fragmento de la demo** de R5.
3. Revisa que el audio se oye bien y con un volumen parecido entre personas.
4. Exporta en **MP4 (H.264), 1080p**.
5. Comprueba la duración: **20:00 como máximo**.
6. Súbelo a la carpeta `Vídeos` de Teams y pide al grupo que lo vea y comente antes del 11 de diciembre.

Consejos de grabación: auriculares con micrófono, sitio sin ruido, notificaciones desactivadas y hablar despacio. Mejor un guion de puntos clave que leer frases enteras.

---

## T84 · Presentación final en PDF

1. Aplica los comentarios de R1 (T15).
2. **Archivo → Exportar → PDF**. Revisa que no se descoloca nada y que las imágenes se ven bien.
3. Guárdala como `entregables/presentacion.pdf` y pásasela a R6 para la entrega.

---

## T85 · Ensayo de la defensa

Entre el 14 y el 16 de diciembre, una llamada de 45 minutos con **todo el grupo**:

1. Repaso rápido de la arquitectura con el diagrama (5 minutos).
2. **Simulacro:** haz preguntas del banco al azar a personas al azar, como haría el tribunal. Cada respuesta, en menos de un minuto.
3. Apunta las preguntas que cuesten y repasad entre todos la respuesta.
4. Acordad quién responde por defecto a cada tema (técnico → R1; memoria → R6; teoría → R7…), aunque el tribunal puede preguntar a cualquiera.

La defensa es el **17 de diciembre** en la hora de teoría: 10 minutos por grupo en los que **los profesores hacen preguntas**.

## Preguntas que te pueden hacer en la defensa

Cualquiera del banco. Como mínimo, debes saber explicar la arquitectura con el diagrama y qué demuestra la demo.
