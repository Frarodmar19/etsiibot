# ETSIIBot · Flujos de n8n

Aquí están los flujos de n8n que dan vida al bot de Telegram de la clase. Este documento no contiene ningún secreto: los tokens y los IDs de grupo se pasan por mensaje privado y se guardan como variables de entorno.

## Bots y grupos

Hay dos bots, porque Telegram solo permite que un programa a la vez lea los mensajes de cada bot. Así, el n8n local y el del clúster no se roban los mensajes.

| Bot | Usuario | Grupo | Uso |
|---|---|---|---|
| ETSIIBot | @etsiibot_cimsi_bot | CIMSI | Clúster y demo |
| ETSIIBot Dev | @etsiibot_cimsi_dev_bot | Yo solo | Pruebas en local |

## Comandos

| Comando | Qué hace |
|---|---|
| `/entregas` | Próximas entregas de la clase (14 días) |
| `/resumen` | Titulares de tecnología |
| `/estado` | Estado del clúster, consultando a Prometheus |
| `/estres` | Lanza una prueba de carga |
| `/ayuda` | Lista de comandos |

## Variables de entorno

| Variable | Qué contiene |
|---|---|
| `TELEGRAM_BOT_TOKEN` | Token del bot (secreto, nunca en el repo) |
| `TELEGRAM_CHAT_ID` | ID del grupo de Telegram |
| `CALENDARIO_ICS_URL` | Enlace público ICS del calendario de entregas |
| `PROMETHEUS_URL` | Dirección de Prometheus |
| `N8N_WEBHOOK_CARGA_URL` | Dirección del webhook del flujo de carga |

En local se rellenan en `local/.env`. Los nodos las leen con `{{ $env.NOMBRE }}`.

## Credencial de Telegram

Para enviar mensajes se usa la credencial de n8n llamada **Telegram ETSIIBot**. En local lleva el token del bot de pruebas y en el clúster el del bot de verdad. Para leer mensajes (`getUpdates`) se usa un nodo HTTP Request con `$env.TELEGRAM_BOT_TOKEN`.

## Calendario de entregas

Calendario de Google público llamado «Entregas · Clase». Solo contiene fechas de entrega. Las entregas se añaden como eventos que no se repiten, con la asignatura en el título.

## Flujos

Los ficheros se guardarán en `n8n/flujos/`.

| Fichero | Disparador | Qué hace | Estado |
|---|---|---|---|
| `receptor.json` | Programado, cada 5 s | Lee los mensajes nuevos y llama al subflujo de cada comando | Pendiente (T21) |
| `leer-calendario.json` | Subflujo | Descarga el ICS y devuelve las entregas como lista | Pendiente (T21) |
| `entregas.json` | Subflujo | Responde a `/entregas` | Pendiente (T21) |
| `avisos-entregas.json` | Programado, diario a las 9:00 | Avisa de las entregas de mañana y pasado mañana | Pendiente (T21) |
| `resumen.json` | Subflujo | Responde a `/resumen` | Pendiente (T22) |
| `estado.json` | Subflujo | Responde a `/estado` | Pendiente (T22) |
| `estres.json` | Subflujo | Responde a `/estres` y lanza la carga | Pendiente (T23) |
| `carga.json` | Webhook `POST /webhook/carga` | Simula un trabajo de unos segundos | Pendiente (T23) |
| `ayuda.json` | Subflujo | Responde a `/ayuda`, `/start` y comandos desconocidos | Pendiente (T21) |

## Cómo probarlo

*(Se completará al entregar los flujos.)*
