# ETSIIBot · n8n en modo cola sobre un clúster K3s

Trabajo en grupo de **CIMSI** (ETSII, Universidad de Sevilla, curso 2026-2027).

Despliegue de **n8n** distribuido y tolerante a fallos sobre un clúster **K3s** de 6 máquinas virtuales en el Proxmox de la asignatura. PostgreSQL en alta disponibilidad, almacenamiento replicado, escalado automático de los workers según la cola, monitorización con alertas a Telegram y todo automatizado con Ansible. Caso de uso: **ETSIIBot**, un bot de Telegram para la clase.

## Arquitectura

```
Telegram ⇄ n8n main (polling cada 5 s) ──► Redis (cola) ──► n8n workers (1 a 6, KEDA) ──► Telegram
                │                                                   │
                └──────────────► PostgreSQL (primario + réplica) ◄──┘

Prometheus + Alertmanager + Grafana ── alertas ──► Telegram
Longhorn: volúmenes replicados en 3 nodos
```

| Nodo | IP | Tipo | Función principal |
|---|---|---|---|
| nodo-1 | 192.168.120.67 | Servidor K3s | Control, n8n main, Redis. Desde aquí se lanza Ansible |
| nodo-2 | 192.168.120.70 | Servidor K3s | PostgreSQL primario |
| nodo-3 | 192.168.120.74 | Servidor K3s | PostgreSQL réplica |
| nodo-4 | 192.168.120.78 | Agente K3s | Workers y webhook de n8n |
| nodo-5 | 192.168.120.82 | Agente K3s | Workers de n8n |
| nodo-6 | 192.168.120.86 | Agente K3s | Prometheus, Alertmanager y escritorio para ver Grafana |

Todas con Ubuntu Server 24.04, 3 vCPU, 3 GB de RAM y 20 GB de disco.

## Tecnologías

| Componente | Versión | Para qué |
|---|---|---|
| K3s | v1.34.13+k3s1 | Kubernetes ligero, 3 servidores con etcd integrado |
| Ansible | core 2.16 | Prepara las MVs, instala K3s y despliega todo |
| Helm | 3.22 | Instala la monitorización y KEDA |
| Longhorn | 1.11.3 | Almacenamiento con 3 réplicas por volumen |
| CloudNativePG | 1.30.0 | PostgreSQL 16 con réplica y failover automático |
| Redis | 7 | Cola de trabajos de n8n, con persistencia AOF |
| n8n | 2.48.5 | Main, webhook y workers en modo cola |
| KEDA | 2.21.0 | Escala los workers según la longitud de la cola |
| kube-prometheus-stack | 94.3.0 | Prometheus, Alertmanager, Grafana y exportadores |

## Estructura del repositorio

```
.
├── ansible/          Roles base, K3s, plataforma y escritorio; playbook site.yml
├── k8s/              Manifiestos de Longhorn, PostgreSQL, Redis, n8n y KEDA
├── monitorizacion/   Valores de Helm, reglas de alertas, dashboards y monitores
├── n8n/              Flujos del bot exportados en JSON
├── backups/          Copias de seguridad programadas y procedimiento de restauración
├── scripts/          importar-flujos.sh y utilidades del repositorio
├── pruebas/          Plan de pruebas, evidencias, guion de la demo y carga con k6
├── local/            Entorno de desarrollo local con Docker y Vagrant
├── docs/             Notas técnicas, manual de operación, planificación y guías de cada rol
├── planificacion/    Datos de la planificación (tareas y usuarios)
└── entregables/      ZIP de los scripts y versiones finales en PDF
```

## Despliegue

### Requisitos

- Las 6 MVs creadas, con Ubuntu 24.04 y acceso SSH por clave desde nodo-1 al usuario `ubuntu` de todas.
- En nodo-1: Ansible, Git y este repositorio clonado en `~/etsiibot`.

### Secretos

No hay ningún secreto en el repositorio. Se pasan como variables de entorno al desplegar:

| Variable | Qué es |
|---|---|
| `K3S_TOKEN` | Token compartido del clúster K3s |
| `TELEGRAM_BOT_TOKEN` | Token del bot de Telegram de producción |
| `CALENDARIO_ICS_URL` | Dirección ICS del calendario de entregas |
| `GRAFANA_PASSWORD` | Contraseña del usuario `admin` de Grafana |
| `ESCRITORIO_PASSWORD` | Opcional. Contraseña del usuario `ubuntu` para entrar al escritorio de nodo-6 |

Los secretos de Kubernetes solo se crean si no existen, así que volver a ejecutar el playbook no los cambia.

### Dos comandos

Desde nodo-1:

```bash
cd ~/etsiibot
export K3S_TOKEN=... TELEGRAM_BOT_TOKEN=... CALENDARIO_ICS_URL=... GRAFANA_PASSWORD=...
ansible-playbook ansible/site.yml
./scripts/importar-flujos.sh
```

1. `site.yml` prepara las 6 MVs, monta el clúster K3s y despliega Longhorn, PostgreSQL, Redis, n8n, la monitorización, KEDA y las copias de seguridad. Es idempotente: una segunda ejecución termina con `changed=0`.
2. `importar-flujos.sh` crea en n8n la credencial de Telegram e importa y publica los flujos del bot.

### Comprobar que funciona

```bash
kubectl get nodes
kubectl get pods -n etsiibot
kubectl get cluster -n etsiibot
kubectl get scaledobject -n etsiibot
```

Los 6 nodos tienen que estar `Ready`, los pods `Running` y el clúster de PostgreSQL `Cluster in healthy state`. En Telegram, `/estado` tiene que responder con 6 nodos y 1 worker.

### Acceso a las interfaces web

Las MVs no son accesibles desde fuera de Concordia. Se entra al escritorio de nodo-6 por la consola **noVNC** de Proxmox, después de encenderlo con `sudo systemctl start lightdm`, y desde su navegador:

| Servicio | Dirección |
|---|---|
| Editor de n8n | http://192.168.120.67:30678 |
| Grafana (carpeta ETSIIBot) | http://192.168.120.67:30300 |

Al terminar, `sudo systemctl stop lightdm` para liberar memoria.

## El bot

| Comando | Qué hace |
|---|---|
| `/entregas` | Próximas entregas de la clase, leídas del calendario compartido |
| `/resumen` | Titulares de tecnología (Hacker News y Xataka) |
| `/estado` | Estado del clúster consultando Prometheus |
| `/estres [N]` | Lanza N ejecuciones de prueba para ver el escalado de 1 a 6 workers |
| `/ayuda` | Lista de comandos |

Además, avisa al grupo cada día a las 9:00 de las entregas de mañana y pasado mañana.

## Documentación

| Documento | Para qué |
|---|---|
| [docs/notas-tecnicas.md](docs/notas-tecnicas.md) | Cómo está montado todo, decisiones, problemas y resultados |
| [backups/restaurar.md](backups/restaurar.md) | Cómo restaurar una copia de seguridad |
| [docs/runbook.md](docs/runbook.md) | Manual de operación: comandos del día a día y qué hacer ante cada alerta |
| [pruebas/plan-de-pruebas.md](pruebas/plan-de-pruebas.md) | Pruebas funcionales, de escalado, de resiliencia y de alertas |
| [pruebas/evidencias/](pruebas/evidencias/) | Capturas de cada prueba |
| [pruebas/guion-demo.md](pruebas/guion-demo.md) | Guion del vídeo de demostración |
| [entregables/](entregables/) | ZIP de los scripts y versiones finales para la entrega |
| [local/README.md](local/README.md) | Entorno de desarrollo local con Docker |
| [n8n/README.md](n8n/README.md) | Flujos del bot |
| [monitorizacion/README.md](monitorizacion/README.md) | Dashboards y alertas |
| [docs/proyecto.md](docs/proyecto.md) | Qué es el proyecto y qué nos piden |
| [docs/planificacion.md](docs/planificacion.md) | Tareas, fechas y dependencias |
| [docs/como-trabajamos.md](docs/como-trabajamos.md) | Tablero, ramas, PR y comunicación |

## Equipo

| Rol | Responsable |
|---|---|
| R1 · Núcleo técnico | Francisco Javier Rodríguez Martín |
| R2 · Bot de Telegram | Gonzalo Gutierrez Garamendi |
| R3 · Monitorización | Ricardo Guisado Arenas |
| R4 · Operaciones | Rafael Guil Valero |
| R5 · Pruebas y demo | Alfonso Peñas Calonge |
| R6 · Coordinación de la memoria | Lourdes Oriana Torres Gómez |
| R7 · Contenidos de la memoria | Irene Romero de la Cruz |
| R8 · Presentación y vídeo | Haoxue Fan |
