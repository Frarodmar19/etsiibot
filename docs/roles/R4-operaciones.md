# R4 · Operaciones

**Dedicación estimada:** unas 17,5 horas entre el 13 de noviembre y el 6 de diciembre (unas 4 horas por semana).

Te encargas de tres cosas que en una empresa haría el equipo de operaciones:

1. **Preparar las máquinas** con Ansible, para que estén listas antes de instalar el clúster.
2. **Copias de seguridad** y cómo restaurarlas.
3. **El manual** para desplegar y operar el sistema.

Cubre parte de los criterios **M8 (automatización)** y **M11 (resiliencia)**, y la sección de mantenimiento de la memoria. Tu primera tarea (T40) está en la cadena crítica: R1 la necesita para montar el clúster.

---

## Tus tareas

| ID | Tarea | Inicio | Antes de | Horas | Necesitas | Te esperan |
|---|---|---|---|---|---|---|
| T40 | Rol base de Ansible | 13 nov | **20 nov** | 5 | T02 | **R1 (T06)**, T44 |
| T41 | Copias de seguridad y procedimiento de restauración | 20 nov | **30 nov** | 5 | T03 (R1) | T42, T44 |
| T44 | Sección de la memoria: scripts y mantenimiento | 30 nov | **4 dic** | 2,5 | T40, T41 | R6 (T63) |
| T42 | Prueba de restauración en el clúster (con R1) | 2 dic | **6 dic** | 2 | T09 (R1), T41 | R1 (T17) |
| T43 | README del repositorio y manual de operación | 1 dic | **6 dic** | 3 | T09 (R1) | R1 (T17) |

**Con quién te coordinas:**
- **R1:** te da el `Vagrantfile` y el entorno local (T03), revisa tus *pull requests*, usa tu rol base en T06 y hace contigo la prueba de restauración (T42).
- **R3:** tu manual enlazará cada alerta suya con qué hacer cuando salta.
- **R5:** la prueba de restauración (T42) es una de las del plan de pruebas; comparte con él o con ella las capturas y tiempos.
- **R6:** recibe tu sección de la memoria (T44).

---

## Antes de empezar

1. Lee [proyecto.md](../proyecto.md), sobre todo las secciones 4, 5 y 12.
2. Instala:
   - **Docker Desktop** (para T41).
   - **VirtualBox** y **Vagrant** (para probar T40). Vagrant crea máquinas virtuales a partir de un fichero de texto.
   - **Visual Studio Code** con la extensión *YAML*: Ansible y Kubernetes se escriben en YAML, y un espacio mal puesto rompe todo.
3. Si no conoces Ansible, lee la introducción oficial: [Getting started with Ansible](https://docs.ansible.com/ansible/latest/getting_started/index.html) (unos 30 minutos).

### Conceptos que necesitas

- **Ansible:** describes en ficheros YAML cómo quieres que quede una máquina ("este paquete instalado", "este servicio arrancado") y Ansible se conecta y lo aplica.
- **Rol:** un conjunto de tareas reutilizable. Tú haces el rol `base`; R1, los de K3s.
- **Idempotencia:** ejecutar el rol dos veces debe dejar la máquina igual. La segunda ejecución tiene que decir `changed=0`. Es lo primero que se mira en un buen script de Ansible.
- **CronJob de Kubernetes:** una tarea que el clúster ejecuta según un horario, como el `cron` de Linux.
- **PVC (PersistentVolumeClaim):** un disco que se pide al clúster y sobrevive aunque el pod se borre.

---

## T40 · Rol base de Ansible

### Qué tiene que hacer

| # | Tarea | Por qué |
|---|---|---|
| 1 | Actualizar la caché de `apt` e instalar actualizaciones de seguridad | Partir de un sistema al día |
| 2 | Instalar paquetes: `curl`, `ca-certificates`, `git`, `vim`, `htop`, `jq`, `chrony`, `open-iscsi`, `nfs-common` | Utilidades básicas; los dos últimos son **requisitos de Longhorn** |
| 3 | Zona horaria `Europe/Madrid` | Logs y avisos con la hora correcta |
| 4 | Servicio `chrony` habilitado y arrancado | Relojes sincronizados: etcd y los certificados lo necesitan |
| 5 | Desactivar la swap: `swapoff -a` y quitar la línea de swap de `/etc/fstab` | Kubernetes no trabaja bien con swap |
| 6 | Servicio `iscsid` habilitado y arrancado, y el módulo `iscsi_tcp` cargado y persistente (`/etc/modules-load.d/iscsi.conf`) | Longhorn monta sus volúmenes por iSCSI |
| 7 | Evitar que `multipathd` capture los discos de Longhorn: en `/etc/multipath.conf`, `blacklist { devnode "^sd[a-z0-9]+" }` y reiniciar `multipathd` si existe | Problema conocido de Longhorn en Ubuntu |
| 8 | Añadir a `/etc/hosts` todos los nodos del inventario (`nodo-1` … `nodo-6` con sus IPs) | Que los nodos se encuentren por nombre |

### Estructura

```
ansible/roles/base/
├── defaults/main.yml    variables con valores por defecto (zona horaria, lista de paquetes)
├── tasks/main.yml       las tareas
└── handlers/main.yml    reinicios que solo se hacen si algo cambia (multipathd, chrony)
```

### Pautas

- Usa los módulos de Ansible, no comandos de shell, siempre que exista uno: `ansible.builtin.apt`, `ansible.builtin.service`, `community.general.timezone`, `community.general.modprobe`, `ansible.builtin.lineinfile`, `ansible.builtin.replace`, `ansible.builtin.template`.
- Si no queda más remedio que usar `ansible.builtin.command` (por ejemplo `swapoff -a`), pon `when:` o `changed_when:` para que no marque cambio en cada ejecución.
- Para `/etc/hosts`, recorre el inventario: `loop: "{{ groups['all'] }}"` y `hostvars[item].ansible_host`.
- Nombra cada tarea con una frase en castellano: `name: Instalar paquetes base`. Se leerá en la memoria y en la salida del playbook.
- Nada de contraseñas en el rol.

### Cómo probarlo

R1 deja en `local/Vagrantfile` una máquina `base-test` que instala Ansible dentro de la VM y ejecuta `ansible/pruebas-base.yml`. No necesitas Ansible en Windows.

```bash
cd local
vagrant up base-test          # crea la VM y aplica el rol la primera vez
vagrant provision base-test   # vuelve a aplicarlo: debe salir changed=0
vagrant ssh base-test         # entrar en la VM para comprobar
vagrant destroy base-test     # borrarla al terminar
```

Dentro de la VM, comprueba:

- `timedatectl`: zona `Europe/Madrid` y reloj sincronizado.
- `swapon --show`: sin salida.
- `systemctl status iscsid`: activo.
- `lsmod | grep iscsi`: aparece `iscsi_tcp`.

**Hecho cuando:** el rol se aplica sin errores, la segunda ejecución da `changed=0` y R1 aprueba el *pull request* (rama `T40-rol-base`). **No te pases del 20 de noviembre: R1 lo necesita para montar el clúster.**

---

## T41 · Copias de seguridad

### Qué se copia

| Qué | Cómo | Frecuencia | Se guarda |
|---|---|---|---|
| Base de datos de n8n (flujos, credenciales cifradas, historial) | `pg_dump` en formato personalizado (`-Fc`) | Diaria a las 3:00 | 7 días |
| Flujos de n8n en JSON | `n8n export:workflow --all --separate` | Diaria a las 3:30 | 7 días |

Las dos copias se guardan en un volumen de Longhorn (PVC `backups`, 5 Gi), que está replicado en varios nodos.

### Ficheros

```
backups/
├── pvc-backups.yaml          el disco donde se guardan las copias
├── cronjob-postgres.yaml     copia de la base de datos
├── cronjob-flujos.yaml       exportación de los flujos
└── restaurar.md              procedimiento de restauración
```

### `cronjob-postgres.yaml`

Puntos clave (no copies a ciegas: entiende cada línea):

- `schedule: "0 3 * * *"`, `concurrencyPolicy: Forbid`, `successfulJobsHistoryLimit: 3` y `failedJobsHistoryLimit: 3`.
- Contenedor con `postgres:16` (la misma versión mayor que use R1 en el clúster).
- Credenciales desde el secreto que crea CloudNativePG, `pg-n8n-app` (claves `username`, `password` y `dbname`), con `env` y `valueFrom.secretKeyRef`.
- Host: `pg-n8n-rw` (el servicio del primario).
- Comando:
  ```bash
  pg_dump -h pg-n8n-rw -U "$PGUSER" -d "$PGDATABASE" -Fc -f "/backups/postgres/n8n-$(date +%F-%H%M).dump"
  find /backups/postgres -name '*.dump' -mtime +7 -delete
  ```
- El PVC `backups` montado en `/backups`.
- `restartPolicy: OnFailure`.

Los nombres `pg-n8n-rw`, `pg-n8n-app` y el namespace `etsiibot` son los que usará R1. Si cambian, te lo dirá.

### `cronjob-flujos.yaml`

- Misma estructura, a las 3:30.
- Contenedor con la misma imagen y versión de n8n que el clúster.
- Necesita las mismas variables de base de datos y la misma `N8N_ENCRYPTION_KEY` que n8n: usa `envFrom` con el `ConfigMap n8n-config` y el `Secret n8n-secretos` de R1.
- Comando:
  ```bash
  n8n export:workflow --all --separate --output="/backups/flujos/$(date +%F)/"
  ```

### Cómo probarlo en local

Docker Compose no ejecuta CronJobs, así que prueba **los comandos** contra el entorno local:

```bash
docker compose exec postgres pg_dump -U n8n -d n8n -Fc -f /tmp/prueba.dump
docker compose exec n8n-main n8n export:workflow --all --separate --output=/tmp/flujos/
```

Y la restauración en una base de datos nueva:

```bash
docker compose exec postgres createdb -U n8n n8n_restaurada
docker compose exec postgres pg_restore -U n8n -d n8n_restaurada /tmp/prueba.dump
docker compose exec postgres psql -U n8n -d n8n_restaurada -c "select name from workflow_entity;"
```

**Opcional:** si quieres probar los CronJobs tal cual, instala [k3d](https://k3d.io) (K3s dentro de Docker) y crea un clúster de prueba con `k3d cluster create prueba`.

### `restaurar.md`

Procedimiento paso a paso para cuando hay que recuperar los datos:

1. **Ver qué copias hay:** crear un pod temporal que monte el PVC `backups` y listar `/backups/postgres` y `/backups/flujos`.
2. **Parar n8n**, para que nadie escriba mientras se restaura:
   ```bash
   kubectl scale deploy n8n-main n8n-webhook n8n-worker --replicas=0 -n etsiibot
   ```
   KEDA vuelve a subir los workers; R1 te dirá cómo pausarlo (anotación de pausa en el `ScaledObject`).
3. **Restaurar** con `pg_restore --clean --if-exists` contra `pg-n8n-rw`.
4. **Volver a arrancar n8n** y comprobar que están los flujos y que el bot responde.
5. **Restaurar solo los flujos** (sin tocar la base de datos): `n8n import:workflow --separate --input=<carpeta>`.
6. **Forzar una copia manual** (útil antes de un cambio arriesgado):
   ```bash
   kubectl create job --from=cronjob/backup-postgres backup-manual -n etsiibot
   ```

Incluye al final dos datos que irán a la memoria:

- **RPO** (cuántos datos se pueden perder como máximo): 24 horas, porque la copia es diaria.
- **RTO** (cuánto se tarda en recuperar): lo mediréis en T42.

**Hecho cuando:** copia y restauración funcionan en local y R1 aprueba el *pull request* (rama `T41-backups`).

---

## T42 · Prueba de restauración en el clúster

Con R1, en una sesión de una hora:

1. R1 despliega tus CronJobs.
2. Lanzáis una copia manual.
3. Simuláis un desastre: R1 borra un flujo.
4. Seguís **tu `restaurar.md` al pie de la letra** y cronometráis. Si algún paso no funciona o no se entiende, corrígelo en el documento.
5. Guardáis capturas en `pruebas/evidencias/backups/` y el tiempo total (el **RTO**) en `pruebas/resultados.md`.

---

## T43 · README y manual de operación

### `README.md` (raíz del repositorio)

Añade a lo que ya hay una sección **Despliegue** que permita a alguien que no ha participado montar todo desde cero:

1. Requisitos: MVs con Ubuntu 24.04, red entre ellas, salida a internet.
2. Preparar nodo-1: instalar Ansible y Git, clonar el repo, crear el `.env` a partir de `.env.example`.
3. Rellenar el inventario.
4. Ejecutar el playbook.
5. Comprobar que todo funciona.
6. Acceder a Grafana y al editor de n8n.

Pide a R1 los comandos exactos: tú los ordenas y los explicas.

### `docs/runbook.md`

Manual con las operaciones habituales. Cada una con: **cuándo**, **comandos** y **cómo comprobar que ha ido bien**.

| Operación |
|---|
| Ver el estado general (`kubectl get nodes`, `kubectl get pods -A`) |
| Ver los logs de un componente (`kubectl logs`) |
| Reiniciar un componente (`kubectl rollout restart`) |
| Escalar los workers a mano |
| Forzar una copia de seguridad |
| Restaurar una copia (enlace a `backups/restaurar.md`) |
| Comprobar el estado de PostgreSQL (`kubectl cnpg status`) |
| Qué hacer cuando salta cada alerta de R3: una entrada por alerta |

La última es la más valiosa: une la monitorización con el mantenimiento. Coge la lista de alertas de `monitorizacion/alertas/reglas.yml`.

**Hecho cuando:** R1 o R5 consiguen hacer una operación siguiendo solo el runbook.

---

## T44 · Sección de la memoria: scripts y mantenimiento

En el documento maestro de Teams:

**4.4 Scripts de automatización** (2-3 páginas):

1. Qué se automatiza y con qué (Ansible para las máquinas y K3s; Helm y manifiestos para las aplicaciones).
2. Estructura de la carpeta `ansible/` y qué hace cada rol.
3. Tu rol base explicado tarea a tarea, con un fragmento corto de código **como texto** (nunca como captura: el PDF debe ser legible por un lector automático).
4. Cómo se lanza todo y qué significa la idempotencia.

**7.2 Mantenimiento y copias de seguridad** (1,5-2 páginas):

1. Qué se copia, cuándo y dónde.
2. Procedimiento de restauración resumido.
3. RPO y RTO medidos.
4. Limitación: las copias están dentro del clúster; en producción se enviarían fuera (por ejemplo, a un almacenamiento S3).

---

## Problemas frecuentes

| Problema | Solución |
|---|---|
| Error de sintaxis en un YAML | Revisa la sangría: siempre espacios, nunca tabuladores. VS Code marca el error |
| La segunda ejecución sigue marcando `changed` | Alguna tarea de tipo `command` no tiene `changed_when` o `when` |
| `vagrant up` falla en Windows | Comprueba que la virtualización está activada en la BIOS y que no hay conflicto con Hyper-V |
| `pg_restore` da errores de "ya existe" | Usa `--clean --if-exists` o restaura en una base de datos vacía |

## Preguntas que te pueden hacer en la defensa

- ¿Qué hace exactamente el rol base y por qué cada cosa?
- ¿Qué significa que un playbook sea idempotente?
- ¿Cada cuánto se hacen copias y cuántos datos se podrían perder?
- ¿Cuánto se tarda en recuperar el sistema tras perder la base de datos?
- ¿Qué pasaría si se perdiera el servidor Proxmox entero?
