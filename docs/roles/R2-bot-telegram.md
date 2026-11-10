# R2 · Bot de Telegram

**Dedicación estimada:** unas 15,5 horas entre el 12 de noviembre y el 3 de diciembre (unas 3-4 horas por semana).

Creas el bot de Telegram y desarrollas en n8n todos los flujos que lo hacen funcionar. Es la parte "visible" del proyecto: lo que se enseña en la demo y lo que hace que el trabajo tenga personalidad. Todo lo haces en el **entorno local** de tu ordenador; R1 se encarga de llevarlo al clúster.

---

## Tus tareas

| ID | Tarea | Inicio | Antes de | Horas | Necesitas | Te esperan |
|---|---|---|---|---|---|---|
| T20 | Crear el bot, el grupo y el calendario de entregas | 12 nov | **16 nov** | 1,5 | T02 | T21, R3 (T32) |
| T21 | Flujo receptor por polling y comando `/entregas` | 16 nov | **23 nov** | 5 | T03 (R1), T20 | T22 |
| T22 | Comandos `/resumen` y `/estado` | 22 nov | **28 nov** | 4 | T21 | T23 |
| T23 | Flujo de carga, comando `/estres` y entrega de los flujos | 27 nov | **30 nov** | 3 | T22 | R1 (T12), T24 |
| T24 | Sección de la memoria: servicio y caso de uso | 30 nov | **3 dic** | 2 | T23 | R6 (T63) |

**Con quién te coordinas:**
- **R1:** te da el entorno local (T03) y revisa tus *pull requests*. Le das el token del bot en privado.
- **R3:** necesita el token del bot y el ID del grupo para que las alertas lleguen a Telegram (T32). Pásaselos en privado en cuanto termines T20.
- **R5:** usará tu flujo de carga (T23) para las pruebas de escalado. Avísale cuando esté.
- **R6:** recibe tu sección de la memoria (T24).

---

## Antes de empezar

1. Lee [proyecto.md](../proyecto.md), sobre todo las secciones 3, 5 y 6.
2. Instala **Telegram** en el móvil y en el ordenador ([desktop.telegram.org](https://desktop.telegram.org)).
3. Instala **Docker Desktop** y arranca el entorno local siguiendo `local/README.md` (cuando R1 termine T03).
4. Si nunca has usado n8n, dedica 30 minutos al curso oficial gratuito: [docs.n8n.io/courses](https://docs.n8n.io/courses/).

### Conceptos que necesitas

- **Flujo (workflow):** una automatización de n8n. Empieza por un nodo disparador (*trigger*) y sigue por nodos que hacen cosas.
- **Subflujo:** un flujo que se llama desde otro con el nodo **Execute Workflow** y empieza con el disparador **When Executed by Another Workflow**. Usaremos uno por comando.
- **Polling:** las MVs del clúster no reciben conexiones desde internet, así que Telegram no puede "avisarnos" de los mensajes. En su lugar, un flujo pregunta a Telegram cada pocos segundos si hay mensajes nuevos (método `getUpdates` de la API de Telegram).
- **Variables de entorno (`$env`):** datos de configuración que no se guardan dentro del flujo, como el token del bot. En un nodo se usan así: `{{ $env.TELEGRAM_BOT_TOKEN }}`. Gracias a esto, el mismo flujo funciona en tu ordenador y en el clúster.

### Variables de entorno disponibles

| Variable | Qué contiene |
|---|---|
| `TELEGRAM_BOT_TOKEN` | Token del bot |
| `TELEGRAM_CHAT_ID` | ID del grupo de Telegram |
| `CALENDARIO_ICS_URL` | Enlace ICS del calendario de entregas |
| `PROMETHEUS_URL` | Dirección de Prometheus |
| `N8N_WEBHOOK_CARGA_URL` | Dirección del webhook del flujo de carga |

En local las rellenas en `local/.env`. **Nunca escribas el token directamente en un nodo:** usa siempre `$env` o una credencial.

---

## T20 · Crear el bot, el grupo y el calendario

### Dos bots, no uno

Telegram solo permite que **un programa a la vez** lea los mensajes de un bot. Si tu n8n local y el del clúster leen el mismo bot, se "roban" los mensajes. Por eso crearás dos:

| Bot | Para qué |
|---|---|
| **ETSIIBot** | El de verdad: el del clúster y la demo |
| **ETSIIBot Dev** | El de pruebas, para tu entorno local |

### Pasos

1. En Telegram, abre **@BotFather** y envía `/newbot`.
   - Nombre: `ETSIIBot`.
   - Usuario: tiene que acabar en `bot`, por ejemplo `etsiibot_cimsi_bot`.
   - BotFather te da un **token**. Guárdalo en un sitio seguro: es la contraseña del bot.
2. Repite con `/newbot` para crear **ETSIIBot Dev**.
3. Configura los comandos en los dos bots: `/setcommands`, eliges el bot y envías:
   ```
   entregas - Próximas entregas de la clase
   resumen - Titulares de tecnología
   estado - Estado del clúster
   estres - Lanza una prueba de carga
   ayuda - Lista de comandos
   ```
4. Crea dos grupos de Telegram: **ETSIIBot** (añade el bot de verdad y a todo el equipo) y **ETSIIBot Dev** (solo tú y el bot de pruebas).
5. Consigue el **ID de cada grupo**:
   - Escribe cualquier cosa en el grupo, por ejemplo `/ayuda`.
   - En el navegador abre `https://api.telegram.org/bot<TOKEN>/getUpdates`, con el token de ese bot.
   - Busca `"chat":{"id":-100...`. Ese número negativo es el ID del grupo.
6. **Calendario de entregas:**
   - Crea un calendario nuevo en Google Calendar: `Entregas · Clase`.
   - Añade como eventos las entregas que conozcáis de todas las asignaturas, con el nombre de la asignatura en el título. Ejemplo: `CIMSI · Entrega del trabajo en grupo`, el 13 de diciembre a las 23:59.
   - No uses eventos repetitivos: el flujo no los entiende.
   - En la configuración del calendario, hazlo **público** (solo contiene fechas de entrega, nada personal) y copia la **dirección pública en formato iCal**. Termina en `.ics`. Ese es el `CALENDARIO_ICS_URL`, y al ser público se puede compartir sin problema.
   - Añade como editores a quien quiera mantenerlo.
7. Comparte **en privado** (mensaje directo, nunca en el repo ni en el grupo):
   - Con **R1**: token e ID de grupo del bot de verdad.
   - Con **R3**: token e ID de grupo del bot de pruebas (para probar alertas en local).
8. Crea `n8n/README.md` en el repo (sin secretos) con: usuario de los bots, nombre de los grupos, lista de comandos, variables que usan los flujos, nombre de la credencial de Telegram (`Telegram ETSIIBot`) y lista de flujos con su función. Lo irás completando.

**Hecho cuando:** los dos bots responden en sus grupos, el enlace ICS se abre en el navegador y R1 y R3 tienen sus datos.

---

## Estructura de los flujos

| Fichero | Disparador | Qué hace |
|---|---|---|
| `receptor.json` | Programado, cada 5 s | Lee los mensajes nuevos y llama al subflujo de cada comando |
| `leer-calendario.json` | Subflujo | Descarga el ICS y devuelve las entregas como lista |
| `entregas.json` | Subflujo | Responde a `/entregas` |
| `avisos-entregas.json` | Programado, diario a las 9:00 | Avisa al grupo de las entregas de mañana y pasado mañana |
| `resumen.json` | Subflujo | Responde a `/resumen` |
| `estado.json` | Subflujo | Responde a `/estado` |
| `estres.json` | Subflujo | Responde a `/estres` y lanza la carga |
| `carga.json` | Webhook `POST /webhook/carga` | Simula un trabajo de unos segundos |
| `ayuda.json` | Subflujo | Responde a `/ayuda`, `/start` y comandos desconocidos |

```
receptor ──► Switch por comando ──► entregas ──► leer-calendario
                                 ├─► resumen
                                 ├─► estado
                                 ├─► estres ──► (cientos de llamadas) ──► carga
                                 └─► ayuda
avisos-entregas ──► leer-calendario
```

### Reglas para todos los flujos

- Nombres de nodos claros en castellano: `Leer mensajes`, `Enviar respuesta`. Se verán en la memoria y en la demo.
- Para **enviar** mensajes, usa el nodo **Telegram** (*Send Message*) con la credencial `Telegram ETSIIBot`. En local, esa credencial lleva el token del bot de pruebas; en el clúster, R1 la crea con el de verdad.
- Para **leer** mensajes, usa **HTTP Request** con `$env.TELEGRAM_BOT_TOKEN`: el nodo de Telegram no permite `getUpdates`.
- **Parse mode HTML** en los mensajes, para poder usar `<b>negrita</b>`.
- En la configuración de cada flujo (*Settings*), zona horaria `Europe/Madrid`.

---

## T21 · Flujo receptor y comando `/entregas`

### `receptor.json`

1. **Schedule Trigger:** cada 5 segundos.
2. **Code**, nombre `Leer offset`:
   ```js
   const datos = $getWorkflowStaticData('global');
   return [{ json: { offset: datos.offset ?? 0 } }];
   ```
   El *offset* le dice a Telegram desde qué mensaje darnos. Se guarda en los "datos estáticos" del flujo para no procesar dos veces lo mismo.
3. **HTTP Request**, nombre `Leer mensajes`:
   - Método `GET`. URL: `https://api.telegram.org/bot{{ $env.TELEGRAM_BOT_TOKEN }}/getUpdates`
   - Parámetros de consulta: `offset` = `{{ $json.offset }}`, `timeout` = `0`, `allowed_updates` = `["message"]`.
4. **Code**, nombre `Extraer comandos`:
   ```js
   const datos = $getWorkflowStaticData('global');
   const actualizaciones = $input.first().json.result ?? [];
   if (actualizaciones.length) datos.offset = actualizaciones.at(-1).update_id + 1;
   return actualizaciones
     .filter(u => u.message?.text?.startsWith('/'))
     .map(u => {
       const [comando, ...argumentos] = u.message.text.trim().split(/\s+/);
       return {
         json: {
           comando: comando.split('@')[0].toLowerCase(),
           argumentos,
           chat_id: u.message.chat.id,
           usuario: u.message.from?.first_name ?? '',
         },
       };
     });
   ```
5. **Switch** sobre `{{ $json.comando }}`, con una salida por comando (`/entregas`, `/resumen`, `/estado`, `/estres`) y una salida por defecto hacia `ayuda`.
6. En cada salida, un **Execute Workflow** que llama al subflujo correspondiente (origen: *Database*, eligiendo el flujo de la lista) y le pasa el elemento tal cual.
7. **Settings** del flujo → *Save successful production executions* → **Do not save**. Si no, se guardaría una ejecución cada 5 segundos.

> ⚠️ Los datos estáticos **solo se guardan cuando el flujo está activo**, no al pulsar *Execute workflow* para probar. Mientras pruebas a mano verás los mismos mensajes una y otra vez; es normal. La prueba de verdad es con el flujo activado.

### `leer-calendario.json`

1. **When Executed by Another Workflow** (acepta cualquier dato).
2. **HTTP Request:** `GET {{ $env.CALENDARIO_ICS_URL }}` con *Response Format* = `Text`.
3. **Code**, nombre `Interpretar ICS`:
   ```js
   const texto = $input.first().json.data;
   const lineas = texto.replace(/\r?\n[ \t]/g, '').split(/\r?\n/);
   const eventos = [];
   let actual = null;
   for (const linea of lineas) {
     if (linea === 'BEGIN:VEVENT') actual = {};
     else if (linea === 'END:VEVENT') { if (actual) eventos.push(actual); actual = null; }
     else if (actual) {
       const i = linea.indexOf(':');
       if (i === -1) continue;
       const clave = linea.slice(0, i).split(';')[0];
       const valor = linea.slice(i + 1).replace(/\\n/g, '\n').replace(/\\([,;])/g, '$1');
       if (clave === 'SUMMARY') actual.titulo = valor;
       if (clave === 'DTSTART') actual.inicio = valor;
       if (clave === 'DESCRIPTION') actual.descripcion = valor;
     }
   }
   const aFecha = v => {
     const m = v?.match(/^(\d{4})(\d{2})(\d{2})(?:T(\d{2})(\d{2})(\d{2})(Z)?)?/);
     if (!m) return null;
     const [, a, mes, d, h = '23', mi = '59', s = '00', z] = m;
     return new Date(`${a}-${mes}-${d}T${h}:${mi}:${s}${z ? 'Z' : ''}`);
   };
   return eventos
     .map(e => ({ ...e, fecha: aFecha(e.inicio) }))
     .filter(e => e.fecha)
     .sort((a, b) => a.fecha - b.fecha)
     .map(e => ({ json: { titulo: e.titulo ?? '(sin título)', fecha: e.fecha.toISOString(), descripcion: e.descripcion ?? '' } }));
   ```
   Los eventos de "todo el día" se toman como si vencieran a las 23:59 de ese día.

### `entregas.json`

1. **When Executed by Another Workflow**, nombre `Entrada`.
2. **Execute Workflow** → `leer-calendario`.
3. **Code**, nombre `Formatear`:
   ```js
   const ahora = new Date();
   const limite = new Date(ahora.getTime() + 14 * 864e5);
   const proximas = $input.all().map(i => i.json).filter(e => new Date(e.fecha) >= ahora && new Date(e.fecha) <= limite);
   const formato = f => new Date(f).toLocaleString('es-ES', { weekday: 'short', day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit', timeZone: 'Europe/Madrid' });
   const texto = proximas.length
     ? '<b>📅 Entregas de los próximos 14 días</b>\n\n' + proximas.map(e => `• <b>${e.titulo}</b>\n   ${formato(e.fecha)}`).join('\n')
     : '✅ No hay entregas en los próximos 14 días.';
   return [{ json: { texto, chat_id: $('Entrada').first().json.chat_id } }];
   ```
4. **Telegram** → *Send Message*: Chat ID `{{ $json.chat_id }}`, texto `{{ $json.texto }}`, *Parse Mode* `HTML`.

### `avisos-entregas.json`

1. **Schedule Trigger:** todos los días a las 9:00.
2. **Execute Workflow** → `leer-calendario`.
3. **Code:** filtra las entregas cuya fecha sea **mañana** o **pasado mañana** (compara solo el día) y forma un mensaje tipo "⏰ Mañana: …" o "📌 Pasado mañana: …". Si no hay ninguna, devuelve una lista vacía para que el flujo termine sin enviar nada.
4. **Telegram** → *Send Message* a `{{ $env.TELEGRAM_CHAT_ID }}`.

### Cómo probarlo

1. Activa `receptor` y escribe `/entregas` en el grupo de pruebas: debe responder en unos 5 segundos.
2. Crea una entrega de prueba para mañana y ejecuta a mano `avisos-entregas`: debe llegar el aviso.
3. Envía `/entregas` tres veces seguidas: deben llegar exactamente tres respuestas.

**Hecho cuando:** `/entregas` responde bien y ningún mensaje se procesa dos veces.

---

## T22 · Comandos `/resumen` y `/estado`

### `resumen.json`

1. **When Executed by Another Workflow**, nombre `Entrada`.
2. Tres nodos **RSS Read**, uno por fuente. Elige 2 o 3 feeds de tecnología que funcionen; por ejemplo, Hacker News (`https://hnrss.org/frontpage`) y alguno en español. Ábrelos antes en el navegador para comprobar que existen.
3. **Merge** de los tres y **Code**: ordena por fecha, quédate con los 8 más recientes y forma el mensaje:
   ```
   📰 Titulares de hoy

   • Título (fuente)
   ```
   Con enlaces en HTML: `<a href="URL">Título</a>`.
4. **Telegram** → *Send Message*. Activa *Disable Web Page Preview* para que no salga una previsualización enorme.

**Opcional:** si alguien del grupo tiene una clave gratuita de algún modelo de IA, puedes añadir un resumen en dos líneas. No es obligatorio y no debe bloquear nada.

### `estado.json`

Consulta a Prometheus y responde con el estado del clúster. Es el comando que une el bot con la parte de sistemas, así que en la defensa luce mucho.

1. **When Executed by Another Workflow**, nombre `Entrada`.
2. **Code**, nombre `Consultas`: devuelve un elemento por consulta.
   ```js
   const consultas = {
     nodos: 'sum(kube_node_status_condition{condition="Ready",status="true"})',
     workers: 'sum(kube_deployment_status_replicas_available{deployment="n8n-worker"})',
     cola: 'sum(n8n_scaling_mode_queue_jobs_waiting)',
     fallos: 'sum(increase(n8n_scaling_mode_queue_jobs_failed[1h]))',
   };
   return Object.entries(consultas).map(([clave, query]) => ({ json: { clave, query } }));
   ```
3. **HTTP Request:** `GET {{ $env.PROMETHEUS_URL }}/api/v1/query` con el parámetro `query` = `{{ $json.query }}`. Se ejecuta una vez por consulta. Activa *On Error → Continue*.
4. **Code**, nombre `Formatear`:
   ```js
   const claves = $('Consultas').all().map(i => i.json.clave);
   const v = {};
   $input.all().forEach((item, i) => {
     const valor = item.json.data?.result?.[0]?.value?.[1];
     v[claves[i]] = valor === undefined ? 'n/d' : Math.round(Number(valor));
   });
   const texto = [
     '<b>🖥️ Estado del clúster</b>',
     '',
     `Nodos disponibles: <b>${v.nodos}</b>`,
     `Workers de n8n: <b>${v.workers}</b>`,
     `Trabajos en cola: <b>${v.cola}</b>`,
     `Ejecuciones fallidas (1 h): <b>${v.fallos}</b>`,
   ].join('\n');
   return [{ json: { texto, chat_id: $('Entrada').first().json.chat_id } }];
   ```
5. **Telegram** → *Send Message*.

En local, `nodos` y `workers` saldrán como `n/d`, porque esas métricas solo existen en Kubernetes. Es normal. Comprueba los nombres de las métricas de n8n en `monitorizacion/metricas.md` (lo prepara R3 en T30) y ajústalos si no coinciden.

**Hecho cuando:** los dos comandos responden en local (`/estado` al menos con la cola y los fallos).

---

## T23 · Flujo de carga, `/estres` y entrega

### `carga.json`

Simula un trabajo que tarda unos segundos, como si fuera una consulta a una IA.

1. **Webhook:** método `POST`, path `carga`, *Respond* = **Immediately**.
2. **Wait:** 3 segundos.
3. **Set:** `resultado` = `ok`.

Actívalo. En local, la dirección de producción es `http://localhost:5679/webhook/carga` (puerto de los procesadores de webhooks). Desde dentro de Docker es la de `N8N_WEBHOOK_CARGA_URL`.

### `estres.json`

1. **When Executed by Another Workflow**, nombre `Entrada`.
2. **Telegram** → *Send Message*: "🔥 Lanzando N ejecuciones. Mirad Grafana."
3. **Code**, nombre `Generar`:
   ```js
   const pedido = Number($('Entrada').first().json.argumentos?.[0]);
   const n = Math.min(Number.isFinite(pedido) && pedido > 0 ? pedido : 200, 500);
   return Array.from({ length: n }, (_, i) => ({ json: { indice: i + 1 } }));
   ```
4. **HTTP Request:** `POST {{ $env.N8N_WEBHOOK_CARGA_URL }}` con el cuerpo `{{ $json }}`. En *Options → Batching*: 50 elementos por lote y 200 ms entre lotes.
5. **Telegram** → *Send Message*: "✅ N ejecuciones encoladas."

Con 200 trabajos de 3 segundos y 5 por worker, un solo worker tardaría unos 2 minutos. Así se ve claramente cómo KEDA añade workers.

### Entregar los flujos

1. **Revisa que ningún nodo lleva el token escrito a mano.** Las credenciales no se exportan, pero lo que escribas en un nodo sí.
2. Exporta cada flujo: menú `⋯` → **Download**. Renombra los ficheros como en la tabla de arriba.
3. Súbelos a `n8n/flujos/` siguiendo [como-trabajamos.md](../como-trabajamos.md#3-subir-tu-trabajo-al-repositorio-sin-saber-git), con la rama `T23-flujos-bot`.
4. Completa `n8n/README.md`: qué hace cada flujo, de qué variables depende y cómo probarlo.
5. Avisa a **R5** de que el flujo de carga está listo.

**Hecho cuando:** `/estres` encola al menos 200 ejecuciones en local y R1 aprueba el *pull request*.

---

## T24 · Sección de la memoria: servicio y caso de uso

En el documento maestro de Teams, sección **4.2 Servicio desplegado y caso de uso**. Entre 2 y 3 páginas.

1. **El caso de uso:** qué es ETSIIBot y para qué sirve a la clase.
2. **Comandos:** tabla con cada comando y lo que hace.
3. **Diseño de los flujos:** el esquema receptor → subflujos, con una captura del flujo `receptor` en el editor de n8n.
4. **Polling frente a webhooks:** por qué no se pueden usar webhooks (la red no admite conexiones entrantes), cómo funciona el *offset* y qué se pierde (unos segundos de retraso).
5. **Cómo se aprovecha el modo cola:** cada comando es una ejecución que va a la cola y la recoge un worker; `/estres` genera cientos y obliga a escalar.
6. **Capturas:** 2 o 3 conversaciones con el bot.

Redáctalo con tus palabras. Si usas IA para un borrador, reescríbelo: la memoria pasa control de plagio.

---

## Problemas frecuentes

| Problema | Solución |
|---|---|
| El bot no responde nunca | ¿Está activo `receptor`? ¿Es el token del bot correcto? Abre la URL de `getUpdates` en el navegador para ver si llegan mensajes |
| Responde dos veces | Hay dos n8n leyendo el mismo bot (tu local y el clúster, o dos compañeros). Cada entorno, su bot |
| `$env` sale vacío | La variable no está en `local/.env` o no has reiniciado Docker (`docker compose up -d`) |
| `/entregas` no muestra nada | Comprueba que los eventos son de los próximos 14 días y no son repetitivos |
| Error 409 en `getUpdates` | El bot tiene un webhook configurado. Abre `https://api.telegram.org/bot<TOKEN>/deleteWebhook` |

## Preguntas que te pueden hacer en la defensa

- ¿Por qué el bot funciona por polling y no con webhooks?
- ¿Cómo evitáis procesar dos veces el mismo mensaje?
- ¿Qué pasa si un worker se cae mientras responde a un comando?
- ¿Dónde se guarda el token del bot?
- ¿Cómo genera `/estres` la carga y por qué sirve para demostrar el escalado?
