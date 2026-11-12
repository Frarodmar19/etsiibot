# ETSIIBot · n8n en modo cola sobre clúster K3s

Trabajo en grupo de **CIMSI** (ETSII, Universidad de Sevilla, curso 2026-2027).

Despliegue de **n8n** distribuido y tolerante a fallos sobre un clúster **K3s** de 6 máquinas virtuales, con PostgreSQL en alta disponibilidad, escalado automático de workers con KEDA, monitorización con Prometheus y Grafana, y automatización con Ansible. Caso de uso: **ETSIIBot**, un bot de Telegram para la clase.

## Empieza aquí

| Documento | Para qué |
|---|---|
| [docs/proyecto.md](docs/proyecto.md) | Qué es el proyecto, qué nos piden y cómo está montado |
| [docs/planificacion.md](docs/planificacion.md) | Tareas, fechas, dependencias y carga de cada rol |
| [docs/como-trabajamos.md](docs/como-trabajamos.md) | Cómo usar el tablero, subir ficheros y comunicarnos |
| [docs/roles/](docs/roles/) | Guía detallada de cada rol |
| Pestaña **Projects** | Tablero de seguimiento |

## Estructura del repositorio

```
.
├── ansible/          Preparación de las MVs e instalación de K3s
├── k8s/              Manifiestos y valores de Helm de cada componente
├── n8n/flujos/       Flujos del bot exportados en JSON
├── monitorizacion/   Dashboards de Grafana, reglas de alertas y Alertmanager
├── backups/          Copias de seguridad y procedimiento de restauración
├── pruebas/          Plan de pruebas, scripts de carga y evidencias
├── local/            Entorno de desarrollo local con Docker
├── docs/             Documentación del proyecto y guías de rol
├── planificacion/    Datos de la planificación (tareas.json)
├── scripts/          Utilidades del repositorio
└── entregables/      Versiones finales en PDF y ZIP de scripts
```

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

> Las instrucciones de despliegue se añadirán aquí en la tarea T43.
