# Monitorización Local y Sistema de Alertas (Rol R3 - TSIIBot)

Este directorio contiene el despliegue local mediante **Docker Compose** de la pila de monitorización del proyecto (**Prometheus**, **Alertmanager** y **Grafana**), así como el flujo automatizado de detección de incidencias y envío de notificaciones hacia **Telegram**.

---

## 📁 Estructura del entorno local (`local/`)

```text
local/
├── docker-compose.yml              # Orquestación de los contenedores locales
├── README.md                       # Documentación de despliegue y verificación
├── alertmanager/
│   └── alertmanager.yml            # Configuración del receptor de alertas (Bot de Telegram)
└── prometheus/
    ├── prometheus.yml              # Configuración de scraping y targets monitorizados
    └── alertas/
        └── reglas.yml              # Reglas de alerta en producción
```

---

## 🛠️ Componentes implementados y validados

1. **Orquestación de servicios (`docker-compose.yml`):**
   - Despliegue aislado en red local de **Prometheus**, **Alertmanager** y **Grafana**.
2. **Recolección de métricas (`prometheus/prometheus.yml`):**
   - Monitorización activa mediante *scraping* periódico de los siguientes *targets*:
     - `prometheus` (`localhost:9090`)
     - `alertmanager` (`alertmanager:9093`)
     - `grafana` (`grafana:3000`)
3. **Reglas de alerta (`prometheus/alertas/reglas.yml`):**
   - Regla **`InstanciaCaida`**: Evalúa la condición `up == 0` durante un margen de `1m` (`for: 1m`). Si un servicio deja de responder, clasifica la incidencia con severidad `critical` y dispara la alerta hacia Alertmanager.
4. **Notificaciones automáticas en Telegram (`alertmanager/alertmanager.yml`):**
   - Integración directa con la API de Telegram mediante el bot de desarrollo (`@etsiibot_cimsi_dev_bot`) para entregar avisos en tiempo real al chat privado configurado.

---

## 🚀 Cómo arrancar el entorno

1. Abrir una terminal y situarse en el directorio `local/`:
   ```powershell
   cd local
   ```
2. Levantar todos los servicios en segundo plano:
   ```powershell
   docker compose up -d
   ```

### Accesos web locales
* **Prometheus:** `http://localhost:9090` *(Estado de targets en `/targets` y alertas en `/alerts`)*
* **Alertmanager:** `http://localhost:9093`
* **Grafana:** `http://localhost:3000`

---

## 🧪 Procedimiento de verificación (Prueba de caída)

Para validar de extremo a extremo que Prometheus detecta una caída, Alertmanager la procesa y Telegram entrega la notificación:

1. **Simular la caída de un servicio monitorizado** (manteniendo Alertmanager encendido para que pueda enviar el aviso):
   ```powershell
   docker compose stop grafana
   ```
2. **Comprobar el disparo en Prometheus:**
   - Acceder a `http://localhost:9090/alerts`.
   - La alerta `InstanciaCaida` pasará inicialmente a estado **PENDING** (amarillo). Tras cumplirse el margen de **1 minuto** (`for: 1m`), cambiará automáticamente a estado **FIRING** (rojo).
3. **Verificar la recepción en Telegram:**
   - Alertmanager recibirá la alerta activa y enviará de inmediato el mensaje de aviso al chat configurado en Telegram.
4. **Restaurar el servicio:**
   ```powershell
   docker compose start grafana
   ```

---

## 📅 Estado de avance (Planificación R3)
- [x] **T30:** Entorno local de monitorización operativo y targets configurados.
- [x] **T32:** Reglas de alerta (`InstanciaCaida`) e integración de avisos automáticos con Telegram validadas.
- [ ] **T31:** Diseño de dashboards visuales en Grafana *(próximo hito)*.