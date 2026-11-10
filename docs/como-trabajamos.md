# Cómo trabajamos

Todo el seguimiento del proyecto está en **GitHub**: ahí están las tareas, quién las tiene, las fechas y en qué estado está cada una. Así no hace falta preguntar por WhatsApp ni revisar archivos para saber cómo va el trabajo.

No necesitas saber programar ni usar Git para seguir esta guía. Todo se puede hacer desde la web.

---

## 1. Primeros pasos (una sola vez)

1. **Crea una cuenta en GitHub** en [github.com/signup](https://github.com/signup) si no tienes. Usa un nombre de usuario reconocible.
2. **Pásale tu usuario a R1** por el grupo.
3. **Acepta la invitación** que te llegará por correo (o en [github.com/notifications](https://github.com/notifications)). Sin aceptarla no verás el repositorio.
4. **Instala la app de GitHub en el móvil** (opcional, pero muy recomendable). Te llegarán notificaciones cuando alguien te mencione o te asigne algo.
5. **Lee** [proyecto.md](proyecto.md) y **tu guía de rol** en la carpeta [roles/](roles/).

## 2. El tablero

En el repositorio, pestaña **Projects** → **ETSIIBot · Seguimiento**.

Cada tarjeta del tablero es una tarea (en GitHub se llaman *issues*). Cada tarea tiene:

- **Rol** y **persona asignada** (*Assignees*).
- **Inicio** y **Fecha límite**.
- **Esfuerzo** estimado en horas.
- **Estado:** `Todo` (pendiente), `In Progress` (en curso) o `Done` (hecha).
- En la descripción: qué hay que hacer, cuándo está hecha, qué hay que entregar y de qué otras tareas depende.

### Vistas útiles

| Vista | Para qué |
|---|---|
| **Tablero** | Ver de un vistazo qué está pendiente, en curso y hecho |
| **Línea temporal** | Ver las tareas en el tiempo, como un diagrama de Gantt |
| **Mis tareas** | Filtrar por `assignee:@me` para ver solo lo tuyo |

### Reglas del tablero

1. **Cuando empieces una tarea**, cámbiala a `In Progress`.
2. **Cuando la termines**, ciérrala (*Close issue*). Pasa sola a `Done`.
3. **Si te bloqueas o te vas a retrasar**, escríbelo como comentario en el issue y menciona a quien corresponda con `@usuario`. No esperes a la fecha límite.
4. **Antes de cerrar una tarea**, comprueba que cumple lo que pone en "Hecho cuando" de su descripción.
5. **Cada domingo**, dedica 2 minutos a revisar que el estado de tus tareas es el real.

Una tarea bloqueada aparece marcada como *Blocked by* con la tarea de la que depende. Puedes empezarla igualmente con la parte que no depende de nada.

## 3. Subir tu trabajo al repositorio (sin saber Git)

Los ficheros técnicos (flujos de n8n, dashboards, scripts, documentos `.md`) van al repositorio. Para subirlos desde la web:

1. Entra en la carpeta donde va tu fichero (lo indica tu guía de rol). Por ejemplo, `n8n/flujos/`.
2. Pulsa **Add file** → **Upload files** (o **Create new file** para escribir directamente).
3. Arrastra tus ficheros.
4. Abajo, en *Commit changes*:
   - Escribe qué subes, por ejemplo: `Flujo /entregas`.
   - Marca **Create a new branch for this commit and start a pull request**.
   - Nombra la rama con el ID de la tarea, por ejemplo: `T21-entregas`.
5. Pulsa **Propose changes** y después **Create pull request**.
6. En la descripción del *pull request* escribe `Closes #NÚMERO`, con el número del issue de tu tarea. Así la tarea se cerrará sola cuando R1 lo apruebe.
7. R1 revisará el *pull request*. Si te pide cambios, súbelos a la misma rama.

> Si sabes usar Git: trabaja en una rama `T<id>-descripcion`, haz commits pequeños y abre el *pull request* contra `main`. Nadie sube directamente a `main`.

## 4. Documentos de la memoria y la presentación

La memoria y la presentación **no van en el repositorio** mientras se escriben: se editan a la vez en Word y PowerPoint en línea, en una **carpeta compartida de Teams** que crea R6.

```
ETSIIBot/
├── Memoria/          documento maestro (Word)
├── Presentación/     diapositivas (PowerPoint)
├── Vídeos/           vídeo de presentación y de demo
└── Material/         diagramas, capturas y recursos
```

Las versiones finales en PDF se suben a `entregables/` en el repositorio y a Enseñanza Virtual.

Cuando termines tu sección de la memoria, cierra su issue y deja en un comentario el enlace o la página donde está.

## 5. Contraseñas y tokens

- **Nunca** subas al repositorio contraseñas, tokens del bot, claves de API ni ficheros `.env`.
- Los ficheros de configuración llevan marcadores como `<TOKEN_DEL_BOT>` donde irían los secretos.
- Los secretos se comparten **en privado** solo con quien los necesita.
- Si subes uno por error, avisa a R1 enseguida: hay que cambiarlo, no basta con borrar el fichero.

## 6. Comunicación

| Para… | Usa… |
|---|---|
| Dudas, avances o bloqueos de una tarea | **Comentario en el issue** de esa tarea |
| Dudas generales del proyecto | Pestaña **Discussions** del repositorio (o un issue con la etiqueta `duda`) |
| Algo urgente o quedar para una llamada | WhatsApp |

Solo hay tres reuniones fijas: **arranque** (T02), **sesión explicativa** del sistema (T14) y **ensayo de la defensa** (T85). El resto se coordina por el tablero.

## 7. Uso de la IA

Usar IA está bien, pero:

1. **Entiende lo que entregas.** En la defensa te pueden preguntar por tu parte.
2. **No pegues texto de la IA tal cual en la memoria.** Reescríbelo con tus palabras; el plagio por encima del 30 % anula el trabajo.
3. **Comprueba cada referencia bibliográfica.** La IA inventa artículos y enlaces. Solo se cita lo que has abierto y existe.
4. **Nunca pegues contraseñas ni tokens** en una IA.
5. **Prueba lo que te genere** antes de entregarlo: un flujo o script que no has ejecutado no está hecho.

## 8. Nombres de ficheros

- Sin espacios, tildes ni mayúsculas: `entregas.json`, `dashboard-n8n.json`, `plan-de-pruebas.md`.
- Capturas de evidencias: `PRUEBA-ID_descripcion.png`, por ejemplo `PR-03_failover-postgres.png`.
