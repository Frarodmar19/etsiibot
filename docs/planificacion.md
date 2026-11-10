# Planificación del proyecto

> Este documento se genera automáticamente desde `planificacion/tareas.json` con `python scripts/generar_planificacion.py`. No lo edites a mano: cambia el JSON y vuelve a generarlo. El seguimiento del día a día (qué está hecho y qué no) se lleva en el **tablero de GitHub Projects**.

## Cómo leer las fechas

- **Inicio orientativo:** cuándo conviene empezar. No es obligatorio; si lo que necesitas ya está listo antes, puedes adelantarte.
- **Antes de:** fecha límite de la tarea. Ya incluye margen: todas las tareas terminan bastante antes de que sean imprescindibles, para poder corregir errores sin agobios.
- **Horas:** esfuerzo estimado en total, no por día. Fuera del núcleo técnico, cada rol queda en unas 3-4 horas por semana.
- **Necesita:** tareas de otros que tienen que estar hechas (o al menos avanzadas) para poder terminar la tuya.
- **La necesitan:** quién está esperando a que termines. Si te vas a retrasar, avísales en el issue cuanto antes.

Si una tarea de la que dependes se retrasa, empieza por la parte que no depende de ella y comenta en su issue. Nunca te quedes parado sin decir nada.

## Fechas clave

| Fecha | Qué pasa |
|---|---|
| lun 16 nov | Fin de **H1 · Arranque** |
| lun 30 nov | Fin de **H2 · Construcción** |
| lun 7 dic | Fin de **H3 · Integración y pruebas** |
| sáb 12 dic | **Entrega interna:** todo subido a EV, un día antes del plazo |
| dom 13 dic | **H4 · Entrega:** plazo oficial en Enseñanza Virtual (23:59) |
| jue 17 dic | **H5 · Defensa:** hora de teoría, 10 minutos por grupo |

## Carga de trabajo por rol

Calculada sobre unas 4.6 semanas de trabajo (del mié 11 nov al sáb 12 dic).

| Rol | Tareas | Horas totales | Media por semana |
|---|---|---|---|
| [R1 · Núcleo técnico](roles/R1-nucleo-tecnico.md) | 17 | 53.5 h | 11.7 h |
| [R2 · Bot de Telegram](roles/R2-bot-telegram.md) | 5 | 15.5 h | 3.4 h |
| [R3 · Monitorización](roles/R3-monitorizacion.md) | 5 | 14 h | 3.1 h |
| [R4 · Operaciones](roles/R4-operaciones.md) | 5 | 17.5 h | 3.8 h |
| [R5 · Pruebas y demo](roles/R5-pruebas-demo.md) | 6 | 18 h | 3.9 h |
| [R6 · Coordinación de la memoria](roles/R6-memoria.md) | 5 | 16 h | 3.5 h |
| [R7 · Contenidos de la memoria](roles/R7-contenidos-memoria.md) | 6 | 17.5 h | 3.8 h |
| [R8 · Presentación y vídeo](roles/R8-presentacion.md) | 6 | 17.5 h | 3.8 h |

## Diagrama de Gantt

```mermaid
gantt
    title ETSIIBot · planificación
    dateFormat YYYY-MM-DD
    axisFormat %d/%m
    section R1 Núcleo técnico
    T01 Crear el repositorio, la estructura y el tablero :t01, 2026-11-11, 2026-11-14
    T02 Reunión de arranque y asignación de roles :t02, 2026-11-12, 2026-11-15
    T03 Entorno local de desarrollo para el equipo :t03, 2026-11-12, 2026-11-17
    T04 Rol de Ansible para instalar K3s en alta dispo… :t04, 2026-11-15, 2026-11-23
    T05 Verificar las MVs del Proxmox y preparar el in… :t05, 2026-11-16, 2026-11-23
    T06 Desplegar el clúster K3s y Longhorn en el Prox… :t06, 2026-11-21, 2026-11-26
    T07 Notas técnicas para la memoria (borrador) :t07, 2026-11-24, 2026-11-28
    T08 PostgreSQL en alta disponibilidad y Redis :t08, 2026-11-24, 2026-11-29
    T09 n8n en modo cola en el clúster :t09, 2026-11-26, 2026-12-02
    T10 Monitorización en el clúster y acceso gráfico :t10, 2026-11-28, 2026-12-04
    T11 Escalado automático con KEDA :t11, 2026-12-01, 2026-12-04
    T12 Integrar los flujos del bot en el clúster :t12, 2026-12-01, 2026-12-05
    T13 Notas técnicas para la memoria (versión final) :t13, 2026-12-03, 2026-12-06
    T14 Sesión explicativa para todo el grupo :t14, 2026-12-05, 2026-12-08
    T15 Revisión técnica de las diapositivas :t15, 2026-12-07, 2026-12-09
    T16 Revisión técnica de la memoria :t16, 2026-12-10, 2026-12-12
    T17 Versión final del repositorio :t17, 2026-12-09, 2026-12-12
    section R2 Bot de Telegram
    T20 Crear el bot, el grupo de Telegram y el calend… :t20, 2026-11-12, 2026-11-17
    T21 Flujo receptor por polling y comando /entregas :t21, 2026-11-16, 2026-11-24
    T22 Comandos /resumen y /estado :t22, 2026-11-22, 2026-11-29
    T23 Flujo de carga y comando /estres; entregar flu… :t23, 2026-11-27, 2026-12-01
    T24 Sección de la memoria · servicio y caso de uso :t24, 2026-11-30, 2026-12-04
    section R3 Monitorización
    T30 Preparar el entorno y explorar las métricas :t30, 2026-11-16, 2026-11-20
    T31 Dashboards de Grafana :t31, 2026-11-19, 2026-11-27
    T32 Reglas de alertas y avisos a Telegram :t32, 2026-11-25, 2026-12-01
    T33 Sección de la memoria · monitorización :t33, 2026-12-01, 2026-12-05
    T34 Capturas de los dashboards en el clúster real :t34, 2026-12-04, 2026-12-08
    section R4 Operaciones
    T40 Rol base de Ansible :t40, 2026-11-13, 2026-11-21
    T41 Copias de seguridad y procedimiento de restaur… :t41, 2026-11-20, 2026-12-01
    T42 Prueba de restauración en el clúster :t42, 2026-12-02, 2026-12-07
    T43 README del repositorio y manual de operación :t43, 2026-12-01, 2026-12-07
    T44 Sección de la memoria · scripts y mantenimiento :t44, 2026-11-30, 2026-12-05
    section R5 Pruebas y demo
    T50 Plan de pruebas :t50, 2026-11-13, 2026-11-23
    T51 Script de carga con k6 :t51, 2026-11-22, 2026-11-30
    T52 Guion de la demo :t52, 2026-11-28, 2026-12-03
    T53 Sesión de pruebas y recogida de evidencias :t53, 2026-12-04, 2026-12-08
    T54 Grabar y editar el vídeo de demostración :t54, 2026-12-06, 2026-12-10
    T55 Sección de la memoria · resultados de las prue… :t55, 2026-12-06, 2026-12-09
    section R6 Coordinación de la memoria
    T60 Plantilla y documento maestro de la memoria :t60, 2026-11-12, 2026-11-17
    T61 Secciones de arquitectura y herramientas :t61, 2026-11-27, 2026-12-03
    T62 Alta disponibilidad, escalado y conclusiones :t62, 2026-12-05, 2026-12-10
    T63 Integrar y maquetar la memoria :t63, 2026-12-08, 2026-12-11
    T64 Exportar y entregar en Enseñanza Virtual :t64, 2026-12-12, 2026-12-13
    section R7 Contenidos de la memoria
    T70 Introducción y objetivos :t70, 2026-11-16, 2026-11-21
    T71 Estado del arte · plataformas de automatización :t71, 2026-11-18, 2026-11-26
    T72 Estado del arte · infraestructura y automatiza… :t72, 2026-11-23, 2026-11-30
    T73 Relación con la teoría y las prácticas :t73, 2026-11-29, 2026-12-04
    T74 Bibliografía :t74, 2026-12-03, 2026-12-10
    T75 Revisión de estilo y de plagio :t75, 2026-12-10, 2026-12-12
    section R8 Presentación y vídeo
    T80 Estructura y estilo de la presentación :t80, 2026-11-16, 2026-11-26
    T81 Banco de preguntas para la defensa :t81, 2026-11-25, 2026-12-11
    T82 Diapositivas completas :t82, 2026-12-01, 2026-12-08
    T83 Vídeo de presentación :t83, 2026-12-08, 2026-12-12
    T84 Presentación final en PDF :t84, 2026-12-09, 2026-12-12
    T85 Ensayo de la defensa con todo el grupo :t85, 2026-12-14, 2026-12-17
    section Hitos
    Entrega EV :milestone, m1, 2026-12-13, 0d
    Defensa :milestone, m2, 2026-12-17, 0d
```

## Cadena crítica

Estas tareas van encadenadas hasta la entrega: si una se retrasa, empuja a todas las siguientes. Son las que más hay que vigilar.

**T01** (R1) → **T04** (R1) → **T06** (R1) → **T08** (R1) → **T09** (R1) → **T12** (R1) → **T53** (R5) → **T54** (R5) → **T83** (R8) → **T64** (R6)

## Tareas por rol

### R1 · Núcleo técnico

Guía detallada: [docs/roles/R1-nucleo-tecnico.md](roles/R1-nucleo-tecnico.md)

| ID | Tarea | Inicio orientativo | Antes de | Horas | Necesita | La necesitan |
|---|---|---|---|---|---|---|
| T01 | Crear el repositorio, la estructura y el tablero | mié 11 nov | **vie 13 nov** | 3 h | — | T02 (R1), T03 (R1), T04 (R1), T05 (R1) |
| T02 | Reunión de arranque y asignación de roles | jue 12 nov | **sáb 14 nov** | 1 h | T01 (R1) | T20 (R2), T40 (R4), T50 (R5), T60 (R6), T80 (R8) |
| T03 | Entorno local de desarrollo para el equipo | jue 12 nov | **lun 16 nov** | 4 h | T01 (R1) | T21 (R2), T30 (R3), T41 (R4), T51 (R5) |
| T04 | Rol de Ansible para instalar K3s en alta disponibilidad | dom 15 nov | **dom 22 nov** | 6 h | T01 (R1) | T06 (R1) |
| T05 | Verificar las MVs del Proxmox y preparar el inventario | lun 16 nov | **dom 22 nov** | 1 h | T01 (R1) | T06 (R1) |
| T06 | Desplegar el clúster K3s y Longhorn en el Proxmox | sáb 21 nov | **mié 25 nov** | 5 h | T04 (R1), T05 (R1), T40 (R4) | T07 (R1), T08 (R1), T10 (R1) |
| T07 | Notas técnicas para la memoria (borrador) | mar 24 nov | **vie 27 nov** | 2 h | T06 (R1) | T13 (R1), T61 (R6), T73 (R7), T81 (R8) |
| T08 | PostgreSQL en alta disponibilidad y Redis | mar 24 nov | **sáb 28 nov** | 5 h | T06 (R1) | T09 (R1) |
| T09 | n8n en modo cola en el clúster | jue 26 nov | **mar 1 dic** | 6 h | T08 (R1) | T11 (R1), T12 (R1), T42 (R4), T43 (R4) |
| T10 | Monitorización en el clúster y acceso gráfico | sáb 28 nov | **jue 3 dic** | 5 h | T06 (R1), T32 (R3) | T13 (R1), T34 (R3), T53 (R5) |
| T11 | Escalado automático con KEDA | mar 1 dic | **jue 3 dic** | 3 h | T09 (R1) | T13 (R1), T53 (R5) |
| T12 | Integrar los flujos del bot en el clúster | mar 1 dic | **vie 4 dic** | 3 h | T09 (R1), T23 (R2) | T13 (R1), T53 (R5) |
| T13 | Notas técnicas para la memoria (versión final) | jue 3 dic | **sáb 5 dic** | 3 h | T07 (R1), T10 (R1), T11 (R1), T12 (R1) | T14 (R1), T62 (R6), T82 (R8) |
| T14 | Sesión explicativa para todo el grupo | sáb 5 dic | **lun 7 dic** | 1.5 h | T13 (R1) | — |
| T15 | Revisión técnica de las diapositivas | lun 7 dic | **mar 8 dic** | 1 h | T82 (R8) | T83 (R8), T84 (R8) |
| T16 | Revisión técnica de la memoria | jue 10 dic | **vie 11 dic** | 2 h | T63 (R6) | T64 (R6) |
| T17 | Versión final del repositorio | mié 9 dic | **vie 11 dic** | 2 h | T42 (R4), T43 (R4), T53 (R5) | T64 (R6) |

### R2 · Bot de Telegram

Guía detallada: [docs/roles/R2-bot-telegram.md](roles/R2-bot-telegram.md)

| ID | Tarea | Inicio orientativo | Antes de | Horas | Necesita | La necesitan |
|---|---|---|---|---|---|---|
| T20 | Crear el bot, el grupo de Telegram y el calendario de entregas | jue 12 nov | **lun 16 nov** | 1.5 h | T02 (R1) | T21 (R2), T32 (R3) |
| T21 | Flujo receptor por polling y comando /entregas | lun 16 nov | **lun 23 nov** | 5 h | T03 (R1), T20 (R2) | T22 (R2) |
| T22 | Comandos /resumen y /estado | dom 22 nov | **sáb 28 nov** | 4 h | T21 (R2) | T23 (R2) |
| T23 | Flujo de carga y comando /estres; entregar flujos | vie 27 nov | **lun 30 nov** | 3 h | T22 (R2) | T12 (R1), T24 (R2) |
| T24 | Sección de la memoria: servicio y caso de uso | lun 30 nov | **jue 3 dic** | 2 h | T23 (R2) | T63 (R6) |

### R3 · Monitorización

Guía detallada: [docs/roles/R3-monitorizacion.md](roles/R3-monitorizacion.md)

| ID | Tarea | Inicio orientativo | Antes de | Horas | Necesita | La necesitan |
|---|---|---|---|---|---|---|
| T30 | Preparar el entorno y explorar las métricas | lun 16 nov | **jue 19 nov** | 2 h | T03 (R1) | T31 (R3) |
| T31 | Dashboards de Grafana | jue 19 nov | **jue 26 nov** | 5 h | T30 (R3) | T32 (R3) |
| T32 | Reglas de alertas y avisos a Telegram | mié 25 nov | **lun 30 nov** | 4 h | T31 (R3), T20 (R2) | T10 (R1), T33 (R3) |
| T33 | Sección de la memoria: monitorización | mar 1 dic | **vie 4 dic** | 2 h | T32 (R3) | T63 (R6) |
| T34 | Capturas de los dashboards en el clúster real | vie 4 dic | **lun 7 dic** | 1 h | T10 (R1) | — |

### R4 · Operaciones

Guía detallada: [docs/roles/R4-operaciones.md](roles/R4-operaciones.md)

| ID | Tarea | Inicio orientativo | Antes de | Horas | Necesita | La necesitan |
|---|---|---|---|---|---|---|
| T40 | Rol base de Ansible | vie 13 nov | **vie 20 nov** | 5 h | T02 (R1) | T06 (R1), T44 (R4) |
| T41 | Copias de seguridad y procedimiento de restauración | vie 20 nov | **lun 30 nov** | 5 h | T03 (R1) | T42 (R4), T44 (R4) |
| T42 | Prueba de restauración en el clúster | mié 2 dic | **dom 6 dic** | 2 h | T09 (R1), T41 (R4) | T17 (R1) |
| T43 | README del repositorio y manual de operación | mar 1 dic | **dom 6 dic** | 3 h | T09 (R1) | T17 (R1) |
| T44 | Sección de la memoria: scripts y mantenimiento | lun 30 nov | **vie 4 dic** | 2.5 h | T40 (R4), T41 (R4) | T63 (R6) |

### R5 · Pruebas y demo

Guía detallada: [docs/roles/R5-pruebas-demo.md](roles/R5-pruebas-demo.md)

| ID | Tarea | Inicio orientativo | Antes de | Horas | Necesita | La necesitan |
|---|---|---|---|---|---|---|
| T50 | Plan de pruebas | vie 13 nov | **dom 22 nov** | 3 h | T02 (R1) | T51 (R5), T52 (R5) |
| T51 | Script de carga con k6 | dom 22 nov | **dom 29 nov** | 3 h | T03 (R1), T50 (R5) | T53 (R5) |
| T52 | Guion de la demo | sáb 28 nov | **mié 2 dic** | 2 h | T50 (R5) | T54 (R5) |
| T53 | Sesión de pruebas y recogida de evidencias | vie 4 dic | **lun 7 dic** | 4 h | T10 (R1), T11 (R1), T12 (R1), T51 (R5) | T17 (R1), T54 (R5), T55 (R5) |
| T54 | Grabar y editar el vídeo de demostración | dom 6 dic | **mié 9 dic** | 4 h | T52 (R5), T53 (R5) | T64 (R6), T83 (R8) |
| T55 | Sección de la memoria: resultados de las pruebas | dom 6 dic | **mar 8 dic** | 2 h | T53 (R5) | T62 (R6), T63 (R6) |

### R6 · Coordinación de la memoria

Guía detallada: [docs/roles/R6-memoria.md](roles/R6-memoria.md)

| ID | Tarea | Inicio orientativo | Antes de | Horas | Necesita | La necesitan |
|---|---|---|---|---|---|---|
| T60 | Plantilla y documento maestro de la memoria | jue 12 nov | **lun 16 nov** | 2 h | T02 (R1) | T70 (R7), T71 (R7), T72 (R7) |
| T61 | Secciones de arquitectura y herramientas | vie 27 nov | **mié 2 dic** | 5 h | T07 (R1) | T63 (R6) |
| T62 | Alta disponibilidad, escalado y conclusiones | sáb 5 dic | **mié 9 dic** | 4 h | T13 (R1), T55 (R5) | T63 (R6) |
| T63 | Integrar y maquetar la memoria | mar 8 dic | **jue 10 dic** | 4 h | T24 (R2), T33 (R3), T44 (R4), T55 (R5), T61 (R6), T62 (R6), T70 (R7), T71 (R7), T72 (R7), T73 (R7) | T16 (R1), T75 (R7) |
| T64 | Exportar y entregar en Enseñanza Virtual | sáb 12 dic | **sáb 12 dic** | 1 h | T16 (R1), T75 (R7), T83 (R8), T84 (R8), T54 (R5), T17 (R1) | T85 (R8) |

### R7 · Contenidos de la memoria

Guía detallada: [docs/roles/R7-contenidos-memoria.md](roles/R7-contenidos-memoria.md)

| ID | Tarea | Inicio orientativo | Antes de | Horas | Necesita | La necesitan |
|---|---|---|---|---|---|---|
| T70 | Introducción y objetivos | lun 16 nov | **vie 20 nov** | 2 h | T60 (R6) | T63 (R6) |
| T71 | Estado del arte: plataformas de automatización | mié 18 nov | **mié 25 nov** | 4 h | T60 (R6) | T63 (R6), T74 (R7) |
| T72 | Estado del arte: infraestructura y automatización | lun 23 nov | **dom 29 nov** | 4 h | T60 (R6) | T63 (R6), T74 (R7) |
| T73 | Relación con la teoría y las prácticas | dom 29 nov | **jue 3 dic** | 3 h | T07 (R1) | T63 (R6) |
| T74 | Bibliografía | jue 3 dic | **mié 9 dic** | 1.5 h | T71 (R7), T72 (R7) | T75 (R7) |
| T75 | Revisión de estilo y de plagio | jue 10 dic | **vie 11 dic** | 3 h | T63 (R6), T74 (R7) | T64 (R6) |

### R8 · Presentación y vídeo

Guía detallada: [docs/roles/R8-presentacion.md](roles/R8-presentacion.md)

| ID | Tarea | Inicio orientativo | Antes de | Horas | Necesita | La necesitan |
|---|---|---|---|---|---|---|
| T80 | Estructura y estilo de la presentación | lun 16 nov | **mié 25 nov** | 2 h | T02 (R1) | T82 (R8) |
| T81 | Banco de preguntas para la defensa | mié 25 nov | **jue 10 dic** | 3 h | T07 (R1) | T85 (R8) |
| T82 | Diapositivas completas | mar 1 dic | **lun 7 dic** | 5 h | T80 (R8), T13 (R1) | T15 (R1) |
| T83 | Vídeo de presentación | mar 8 dic | **vie 11 dic** | 5 h | T15 (R1), T54 (R5) | T64 (R6) |
| T84 | Presentación final en PDF | mié 9 dic | **vie 11 dic** | 1 h | T15 (R1) | T64 (R6) |
| T85 | Ensayo de la defensa con todo el grupo | lun 14 dic | **mié 16 dic** | 1.5 h | T64 (R6), T81 (R8) | — |

## Entregas entre roles

Qué le pasa cada rol a otro, y cuándo. Es la parte que más coordinación necesita.

| Cuándo (antes de) | De | Para | Qué |
|---|---|---|---|
| sáb 14 nov | R1 | R2, R4, R5, R6, R8 | T02 · Roles asignados en el tablero |
| lun 16 nov | R1 | R2, R3, R4, R5 | T03 · local/docker-compose.yml, local/Vagrantfile y local/README.md |
| lun 16 nov | R2 | R3 | T20 · Bot, grupo, calendario y n8n/README.md con los datos no secretos |
| lun 16 nov | R6 | R7 | T60 · Documento maestro en la carpeta de Teams |
| vie 20 nov | R4 | R1 | T40 · ansible/roles/base/ |
| vie 20 nov | R7 | R6 | T70 · Sección en la memoria |
| mié 25 nov | R7 | R6 | T71 · Sección en la memoria |
| vie 27 nov | R1 | R6, R7, R8 | T07 · docs/notas-tecnicas.md (borrador) |
| dom 29 nov | R7 | R6 | T72 · Sección en la memoria |
| lun 30 nov | R2 | R1 | T23 · n8n/flujos/carga.json y n8n/flujos/estres.json |
| lun 30 nov | R3 | R1 | T32 · monitorizacion/alertas/reglas.yml y monitorizacion/alertmanager.yml |
| mar 1 dic | R1 | R4 | T09 · k8s/n8n/ |
| jue 3 dic | R1 | R3, R5 | T10 · k8s/monitorizacion/ |
| jue 3 dic | R1 | R5 | T11 · k8s/keda/ |
| jue 3 dic | R2 | R6 | T24 · Sección en la memoria |
| jue 3 dic | R7 | R6 | T73 · Sección en la memoria |
| vie 4 dic | R1 | R5 | T12 · Flujos activos en el n8n del clúster |
| vie 4 dic | R3 | R6 | T33 · Sección en la memoria |
| vie 4 dic | R4 | R6 | T44 · Sección en la memoria |
| sáb 5 dic | R1 | R6, R8 | T13 · docs/notas-tecnicas.md (final) |
| dom 6 dic | R4 | R1 | T42 · pruebas/evidencias/backups/ |
| dom 6 dic | R4 | R1 | T43 · README.md y docs/runbook.md |
| lun 7 dic | R5 | R1 | T53 · pruebas/resultados.md y pruebas/evidencias/ |
| lun 7 dic | R8 | R1 | T82 · Presentación completa |
| mar 8 dic | R1 | R8 | T15 · Comentarios en la presentación |
| mar 8 dic | R5 | R6 | T55 · Sección en la memoria |
| mié 9 dic | R5 | R6, R8 | T54 · Vídeo de demo en la carpeta de Teams |
| jue 10 dic | R6 | R1, R7 | T63 · Memoria completa (versión de revisión) |
| vie 11 dic | R1 | R6 | T16 · Comentarios en la memoria |
| vie 11 dic | R1 | R6 | T17 · Etiqueta v1.0 y entregables/scripts.zip |
| vie 11 dic | R7 | R6 | T75 · Memoria revisada |
| vie 11 dic | R8 | R6 | T83 · Vídeo de presentación en la carpeta de Teams |
| vie 11 dic | R8 | R6 | T84 · entregables/presentacion.pdf |
| sáb 12 dic | R6 | R8 | T64 · Entrega en EV |

## Calendario por hitos

### H1 · Arranque (hasta el lun 16 nov)

- **T01** (R1) Crear el repositorio, la estructura y el tablero · antes del vie 13 nov
- **T02** (R1) Reunión de arranque y asignación de roles · antes del sáb 14 nov
- **T03** (R1) Entorno local de desarrollo para el equipo · antes del lun 16 nov
- **T20** (R2) Crear el bot, el grupo de Telegram y el calendario de entregas · antes del lun 16 nov
- **T60** (R6) Plantilla y documento maestro de la memoria · antes del lun 16 nov

### H2 · Construcción (hasta el lun 30 nov)

- **T30** (R3) Preparar el entorno y explorar las métricas · antes del jue 19 nov
- **T40** (R4) Rol base de Ansible · antes del vie 20 nov
- **T70** (R7) Introducción y objetivos · antes del vie 20 nov
- **T04** (R1) Rol de Ansible para instalar K3s en alta disponibilidad · antes del dom 22 nov
- **T05** (R1) Verificar las MVs del Proxmox y preparar el inventario · antes del dom 22 nov
- **T50** (R5) Plan de pruebas · antes del dom 22 nov
- **T21** (R2) Flujo receptor por polling y comando /entregas · antes del lun 23 nov
- **T06** (R1) Desplegar el clúster K3s y Longhorn en el Proxmox · antes del mié 25 nov
- **T71** (R7) Estado del arte: plataformas de automatización · antes del mié 25 nov
- **T80** (R8) Estructura y estilo de la presentación · antes del mié 25 nov
- **T31** (R3) Dashboards de Grafana · antes del jue 26 nov
- **T07** (R1) Notas técnicas para la memoria (borrador) · antes del vie 27 nov
- **T08** (R1) PostgreSQL en alta disponibilidad y Redis · antes del sáb 28 nov
- **T22** (R2) Comandos /resumen y /estado · antes del sáb 28 nov
- **T51** (R5) Script de carga con k6 · antes del dom 29 nov
- **T72** (R7) Estado del arte: infraestructura y automatización · antes del dom 29 nov
- **T23** (R2) Flujo de carga y comando /estres; entregar flujos · antes del lun 30 nov
- **T32** (R3) Reglas de alertas y avisos a Telegram · antes del lun 30 nov
- **T41** (R4) Copias de seguridad y procedimiento de restauración · antes del lun 30 nov

### H3 · Integración y pruebas (hasta el lun 7 dic)

- **T09** (R1) n8n en modo cola en el clúster · antes del mar 1 dic
- **T52** (R5) Guion de la demo · antes del mié 2 dic
- **T61** (R6) Secciones de arquitectura y herramientas · antes del mié 2 dic
- **T10** (R1) Monitorización en el clúster y acceso gráfico · antes del jue 3 dic
- **T11** (R1) Escalado automático con KEDA · antes del jue 3 dic
- **T24** (R2) Sección de la memoria: servicio y caso de uso · antes del jue 3 dic
- **T73** (R7) Relación con la teoría y las prácticas · antes del jue 3 dic
- **T12** (R1) Integrar los flujos del bot en el clúster · antes del vie 4 dic
- **T33** (R3) Sección de la memoria: monitorización · antes del vie 4 dic
- **T44** (R4) Sección de la memoria: scripts y mantenimiento · antes del vie 4 dic
- **T13** (R1) Notas técnicas para la memoria (versión final) · antes del sáb 5 dic
- **T42** (R4) Prueba de restauración en el clúster · antes del dom 6 dic
- **T43** (R4) README del repositorio y manual de operación · antes del dom 6 dic
- **T14** (R1) Sesión explicativa para todo el grupo · antes del lun 7 dic
- **T34** (R3) Capturas de los dashboards en el clúster real · antes del lun 7 dic
- **T53** (R5) Sesión de pruebas y recogida de evidencias · antes del lun 7 dic
- **T82** (R8) Diapositivas completas · antes del lun 7 dic

### H4 · Entrega (hasta el dom 13 dic)

- **T15** (R1) Revisión técnica de las diapositivas · antes del mar 8 dic
- **T55** (R5) Sección de la memoria: resultados de las pruebas · antes del mar 8 dic
- **T54** (R5) Grabar y editar el vídeo de demostración · antes del mié 9 dic
- **T62** (R6) Alta disponibilidad, escalado y conclusiones · antes del mié 9 dic
- **T74** (R7) Bibliografía · antes del mié 9 dic
- **T63** (R6) Integrar y maquetar la memoria · antes del jue 10 dic
- **T81** (R8) Banco de preguntas para la defensa · antes del jue 10 dic
- **T16** (R1) Revisión técnica de la memoria · antes del vie 11 dic
- **T17** (R1) Versión final del repositorio · antes del vie 11 dic
- **T75** (R7) Revisión de estilo y de plagio · antes del vie 11 dic
- **T83** (R8) Vídeo de presentación · antes del vie 11 dic
- **T84** (R8) Presentación final en PDF · antes del vie 11 dic
- **T64** (R6) Exportar y entregar en Enseñanza Virtual · antes del sáb 12 dic

### H5 · Defensa (hasta el jue 17 dic)

- **T85** (R8) Ensayo de la defensa con todo el grupo · antes del mié 16 dic
