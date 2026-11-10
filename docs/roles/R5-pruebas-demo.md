# R5 · Pruebas y demo

**Dedicación estimada:** unas 18 horas entre el 13 de noviembre y el 9 de diciembre (unas 4 horas por semana).

Te encargas de **demostrar que el sistema funciona**: defines qué se prueba y cómo se mide, preparas la herramienta de carga, ejecutas las pruebas con R1, recoges las evidencias y grabas el **vídeo de demostración** (10 minutos como máximo). Tu trabajo aporta los datos reales que dan profundidad a la memoria (M3) y respalda los criterios **M6, M10, M11 y P7**.

---

## Tus tareas

| ID | Tarea | Inicio | Antes de | Horas | Necesitas | Te esperan |
|---|---|---|---|---|---|---|
| T50 | Plan de pruebas | 13 nov | **22 nov** | 3 | T02 | T51, T52 |
| T51 | Script de carga con k6 | 22 nov | **29 nov** | 3 | T03 (R1), T50 | T53 |
| T52 | Guion de la demo | 28 nov | **2 dic** | 2 | T50 | T54 |
| T53 | Sesión de pruebas y evidencias (con R1) | 4 dic | **7 dic** | 4 | T10, T11, T12 (R1), T51 | T54, T55, R1 (T17) |
| T54 | Grabar y editar el vídeo de demostración | 6 dic | **9 dic** | 4 | T52, T53 | R8 (T83), R6 (T64) |
| T55 | Sección de la memoria: resultados de las pruebas | 6 dic | **8 dic** | 2 | T53 | R6 (T62, T63) |

**Con quién te coordinas:**
- **R1:** revisa tu plan (T50), ejecuta contigo las pruebas sobre el clúster (T53) y maneja el sistema durante la grabación (T54).
- **R2:** su flujo de carga (T23) es el que recibe tus peticiones de k6.
- **R3:** sus dashboards son lo que se ve en pantalla en las pruebas y en la demo.
- **R4:** la prueba de restauración (T42) forma parte de tu plan; recoge sus resultados.
- **R6:** recibe tus resultados (T55) para las secciones de alta disponibilidad y escalado.
- **R8:** necesita un fragmento de 1-2 minutos de la demo para el vídeo de presentación (criterio P7).

---

## Antes de empezar

1. Lee [proyecto.md](../proyecto.md), sobre todo las secciones 4, 7, 8 y 12.
2. Instala:
   - **Docker Desktop** (entorno local).
   - **k6**: en Windows, `winget install k6`; en Mac, `brew install k6`.
   - **OBS Studio** para grabar la pantalla.
   - Un editor de vídeo: **Clipchamp** (viene con Windows) o **DaVinci Resolve** (gratis).

### Conceptos que necesitas

- **Prueba funcional:** comprueba que algo hace lo que debe (el bot responde a `/entregas`).
- **Prueba de carga:** genera mucho trabajo a la vez para ver cómo reacciona el sistema.
- **Prueba de resiliencia:** se provoca un fallo a propósito (apagar un nodo, borrar un pod) y se mide si el sistema sigue funcionando y cuánto tarda en recuperarse.
- **Evidencia:** la prueba de que la prueba se hizo: capturas, tiempos y salida de comandos.
- **RTO:** tiempo que tarda el sistema en recuperarse tras un fallo. Es la métrica estrella de tus pruebas de resiliencia.

---

## T50 · Plan de pruebas

Crea `pruebas/plan-de-pruebas.md`. Para cada prueba:

| Campo | Contenido |
|---|---|
| **ID** | `PF-01`, `PE-01`, `PR-01`… |
| **Objetivo** | Qué se quiere comprobar |
| **Precondiciones** | Cómo tiene que estar el sistema antes |
| **Pasos** | Qué se hace, numerado |
| **Resultado esperado** | Qué debería pasar |
| **Qué se mide** | Tiempos, número de workers, errores… |
| **Evidencia** | Qué capturas o salidas se guardan |

### Pruebas mínimas

**Funcionales (PF)**

| ID | Prueba |
|---|---|
| PF-01 | `/entregas` responde con las próximas entregas |
| PF-02 | `/resumen` responde con titulares |
| PF-03 | `/estado` responde con datos reales del clúster |
| PF-04 | El aviso diario de entregas llega al grupo |

**Escalado (PE)**

| ID | Prueba | Qué medir |
|---|---|---|
| PE-01 | `/estres 200` desde Telegram | Tiempo hasta el primer worker extra, máximo de workers alcanzado, tiempo hasta vaciar la cola y tiempo hasta volver a 1 worker |
| PE-02 | Carga sostenida con k6 contra el webhook | Peticiones por segundo, latencia (p95) y porcentaje de errores, con 1 worker fijo frente a escalado automático |

**Resiliencia (PR)**

| ID | Fallo provocado | Qué se espera | Qué medir |
|---|---|---|---|
| PR-01 | Borrar un pod worker durante una carga | Otro worker recoge el trabajo; no se pierden ejecuciones | Ejecuciones lanzadas frente a completadas |
| PR-02 | Apagar un nodo agente (nodo-4) desde Proxmox | Sus pods se reprograman en otros nodos | Tiempo hasta que todo vuelve a estar *Running* |
| PR-03 | Apagar un nodo servidor (nodo-3) | El clúster sigue respondiendo (quórum de etcd con 2 de 3) | `kubectl` sigue funcionando desde nodo-1 |
| PR-04 | Borrar el pod primario de PostgreSQL | La réplica pasa a primaria y el bot sigue respondiendo | Tiempo de failover |
| PR-05 | Borrar el pod de n8n main | Kubernetes lo recrea | Tiempo hasta que el bot vuelve a responder |
| PR-06 | Reiniciar Redis | Los trabajos en cola se conservan | Trabajos en cola antes y después |
| PR-07 | Restaurar una copia de seguridad (T42, con R4) | Los datos vuelven | RTO |

**Monitorización (PM)**

| ID | Prueba |
|---|---|
| PM-01 | Al apagar un nodo llega `NodoNoDisponible` a Telegram, y después el "resuelto" |
| PM-02 | Durante PE-01 se ve en Grafana la cola subir y los workers aumentar |

> Dato que conviene saber para PR-02: por defecto, Kubernetes espera **unos 5 minutos** antes de mover los pods de un nodo que ha dejado de responder. No es un fallo; es una medida de prudencia para no mover cargas por un corte de red de unos segundos. Mídelo y explícalo en la memoria; si sale más rápido, mejor.

### Cómo medir

- Abre antes en la consola de nodo-1: `kubectl get pods -n etsiibot -o wide -w` (muestra los cambios en directo) y `kubectl get nodes -w`.
- Para cronometrar, ejecuta `date +%T` justo antes de provocar el fallo y apunta la hora a la que se recupera.
- Ten Grafana abierto en el escritorio de nodo-6.

Pide a R1 que revise el plan antes del 22 de noviembre.

---

## T51 · Script de carga con k6

### `pruebas/carga/carga.js`

```js
import http from 'k6/http';
import { check } from 'k6';

export const options = {
  scenarios: {
    carga: {
      executor: 'constant-arrival-rate',
      rate: Number(__ENV.RITMO || 20),
      timeUnit: '1s',
      duration: __ENV.DURACION || '2m',
      preAllocatedVUs: 20,
      maxVUs: 100,
    },
  },
  thresholds: {
    http_req_failed: ['rate<0.01'],
    http_req_duration: ['p(95)<2000'],
  },
};

const URL = __ENV.URL_CARGA || 'http://localhost:5679/webhook/carga';

export default function () {
  const r = http.post(URL, JSON.stringify({ origen: 'k6' }), {
    headers: { 'Content-Type': 'application/json' },
  });
  check(r, { 'respuesta 200': (res) => res.status === 200 });
}
```

Entiende cada parte: `rate` es cuántas peticiones por segundo, `duration` cuánto dura y `thresholds` los umbrales que dan la prueba por buena o mala.

### Probar en local

1. Arranca el entorno local.
2. Si R2 aún no ha terminado `carga.json`, crea tú un flujo provisional: **Webhook** (`POST`, path `carga`, respuesta inmediata) → **Wait** 3 segundos. Actívalo.
3. Ejecuta `k6 run pruebas/carga/carga.js`.
4. Mira en n8n (*Executions*) que se ejecutan, y en Grafana (dashboard de R3) que sube la cola.

### `pruebas/carga/job-k6.yaml`

Para lanzar la prueba **dentro del clúster** (desde fuera no se llega):

- Un `ConfigMap` llamado `k6-script` con el contenido de `carga.js`.
- Un `Job` con la imagen `grafana/k6`, comando `k6 run /scripts/carga.js`, el `ConfigMap` montado en `/scripts` y la variable `URL_CARGA=http://n8n-webhook.etsiibot.svc:5678/webhook/carga`.
- `backoffLimit: 0` (si falla, que no lo repita) y `ttlSecondsAfterFinished: 600`.

Resultados: `kubectl logs job/k6-carga -n etsiibot`.

**Hecho cuando:** funciona en local y R1 aprueba el *pull request* (rama `T51-carga-k6`).

---

## T52 · Guion de la demo

`pruebas/guion-demo.md`, con una tabla minuto a minuto. El vídeo dura **10 minutos como máximo**.

| Tiempo | Qué se ve en pantalla | Qué se hace | Qué se dice |
|---|---|---|---|
| 0:00-0:30 | Diagrama de arquitectura | — | Qué vamos a demostrar |
| 0:30-1:30 | Consola de nodo-1 | `kubectl get nodes`, `kubectl get pods -n etsiibot -o wide` | 6 nodos, qué corre en cada uno |
| 1:30-3:00 | Telegram + Grafana | `/entregas`, `/resumen`, `/estado` | El bot funcionando y cómo cada comando es un trabajo en la cola |
| 3:00-5:30 | Grafana (cola y workers) + Telegram | `/estres 300` | La cola sube, los workers pasan de 1 a 6, la cola se vacía y bajan |
| 5:30-7:00 | Proxmox + consola | Apagar nodo-4 | Los pods se mueven a otro nodo; llega la alerta |
| 7:00-8:30 | Consola + Telegram | Borrar el primario de PostgreSQL y usar `/estado` | Failover: la réplica toma el relevo y el bot sigue |
| 8:30-9:15 | Telegram | Alerta "resuelto" al volver el nodo | Notificaciones |
| 9:15-10:00 | Diagrama o resumen | — | Cierre: qué se ha demostrado |

Consejos:

- Los ratos de espera (el escalado o la recuperación de un nodo) **se aceleran en la edición** (x4, x8). Pon siempre en pantalla un rótulo "x4" para ser honestos.
- Prepara antes los comandos en un fichero de texto para copiarlos y pegarlos.
- Decide si la voz se graba en directo o después (*voice-over*). Después suele quedar mejor.

Pide a R1 y R8 que revisen el guion.

---

## T53 · Sesión de pruebas y evidencias

Con R1, en una o dos sesiones de unas 2 horas entre el 4 y el 7 de diciembre.

1. Seguid el plan prueba a prueba.
2. Para cada una, guarda en `pruebas/evidencias/` capturas con nombres `PE-01_grafana-escalado.png`, `PR-04_failover-postgres.png`, etc.
3. Rellena `pruebas/resultados.md`:

   | ID | Fecha | Resultado | Medida | Evidencia | Observaciones |
   |---|---|---|---|---|---|
   | PR-04 | 05/12 | ✅ | Failover en 12 s | PR-04_failover-postgres.png | El bot no dejó de responder |

4. Si una prueba falla, **no pasa nada**: anótalo, R1 lo corrige si da tiempo y si no, va a "limitaciones" en la memoria. Un fallo explicado también aporta.

Esta misma sesión sirve de **ensayo general** de la demo.

---

## T54 · Grabar y editar el vídeo de demostración

### Grabación

1. R1 maneja el sistema; tú grabas y diriges siguiendo el guion.
2. **OBS Studio:** fuente "Captura de pantalla" o "Captura de ventana" del navegador con la consola de Proxmox y de Telegram Desktop. Resolución 1920×1080, 30 fps.
3. Graba **por tramos** (uno por fila del guion): si algo sale mal, se repite solo ese tramo.
4. Antes de grabar: notificaciones del ordenador desactivadas, pestañas personales cerradas y nada sensible en pantalla (ni tokens ni contraseñas).

### Edición

1. Une los tramos en orden y acelera las esperas, con su rótulo.
2. Añade la voz y rótulos breves con el nombre de cada prueba ("Prueba de escalado", "Caída de un nodo").
3. Exporta en **MP4 (H.264), 1080p**. Duración máxima: **10:00**.
4. Exporta también un **fragmento de 1-2 minutos** con lo más vistoso (escalado y failover) para **R8**.
5. Sube los dos a la carpeta `Vídeos` de Teams y avisa a R1 para que lo revise.

**Hecho cuando:** el vídeo dura 10 minutos como máximo, está revisado por R1 y R8 tiene su fragmento.

---

## T55 · Sección de la memoria: resultados de las pruebas

Prepara para R6, en el documento maestro de Teams, un apartado **"Resultados de las pruebas"** dentro de las secciones 5 (alta disponibilidad) y 6 (escalado):

1. **Tabla resumen** de todas las pruebas con su resultado y medida.
2. **Escalado:** una captura de Grafana con la cola y los workers durante PE-01, y los tiempos medidos. Si puedes, una gráfica de workers a lo largo del tiempo.
3. **Resiliencia:** tabla de fallo provocado → tiempo de recuperación (RTO).
4. **Interpretación breve** de cada resultado: qué significa y por qué sale ese número (por ejemplo, los 5 minutos de PR-02).

---

## Problemas frecuentes

| Problema | Solución |
|---|---|
| k6 da errores 404 | El flujo `carga` no está activo o la URL no es la de producción (`/webhook/`, no `/webhook-test/`) |
| Los workers no escalan | Avisa a R1: es configuración de KEDA. Mientras tanto, sigue con las demás pruebas |
| El vídeo pasa de 10 minutos | Acelera más las esperas o quita una prueba de resiliencia (déjala en la memoria) |
| OBS graba la pantalla en negro | En portátiles con dos tarjetas gráficas, cambia OBS a la gráfica integrada en la configuración de gráficos de Windows |

## Preguntas que te pueden hacer en la defensa

- ¿Cómo sabéis que no se pierden trabajos cuando cae un worker?
- ¿Por qué tarda unos minutos en recuperarse cuando se apaga un nodo?
- ¿Cuánto tarda el failover de PostgreSQL?
- ¿Qué carga aguanta el sistema y dónde está el cuello de botella?
- ¿Cómo habéis generado la carga?
