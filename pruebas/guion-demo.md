# Guión de la demo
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

## 00:00-00:30:
