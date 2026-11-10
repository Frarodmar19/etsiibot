import argparse
import itertools
import json
import subprocess
import sys
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
DATOS = RAIZ / "planificacion" / "tareas.json"
ESTADO = RAIZ / ".tablero-estado.json"
MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]


class ErrorGh(Exception):
    pass


class Gh:
    def __init__(self, simulado, pausa):
        self.simulado = simulado
        self.pausa = pausa
        self.contador = itertools.count(1)

    def __call__(self, *args, entrada=None, escritura=False):
        if self.simulado:
            print("  gh", " ".join(args))
            return self._respuesta_simulada(args)
        r = subprocess.run(
            ["gh", *args],
            input=json.dumps(entrada) if entrada is not None else None,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        if escritura:
            time.sleep(self.pausa)
        if r.returncode != 0:
            raise ErrorGh(" ".join(x for x in (r.stderr.strip(), r.stdout.strip()) if x))
        salida = r.stdout.strip()
        if not salida:
            return None
        try:
            return json.loads(salida)
        except json.JSONDecodeError:
            return salida

    def _respuesta_simulada(self, args):
        n = next(self.contador)
        if args[:1] == ("api",) and args[1].endswith("/milestones") and "--method" not in args:
            return []
        if args[:1] == ("api",) and args[1].endswith("/issues"):
            return {"number": n, "id": 1000 + n, "html_url": f"https://github.com/simulado/issues/{n}"}
        if args[:1] == ("api",) and args[1].endswith("/milestones"):
            return {"number": n}
        if args[:2] == ("project", "create"):
            return {"number": 1, "id": "PVT_simulado", "url": "https://github.com/users/simulado/projects/1"}
        if args[:2] == ("project", "view"):
            return {"id": "PVT_simulado"}
        if args[:2] == ("project", "field-list"):
            return {"fields": self._campos_simulados()}
        if args[:2] == ("project", "item-add"):
            return {"id": f"PVTI_{n}"}
        return None

    def _campos_simulados(self):
        datos = json.loads(DATOS.read_text(encoding="utf-8"))
        roles = [{"id": f"OPT_{r}", "name": nombre_rol(r, d)} for r, d in datos["roles"].items()]
        return [
            {"id": "F_status", "name": "Status", "options": [{"id": "OPT_todo", "name": "Todo"}]},
            {"id": "F_rol", "name": "Rol", "options": roles},
            {"id": "F_inicio", "name": "Inicio"},
            {"id": "F_limite", "name": "Fecha límite"},
            {"id": "F_esfuerzo", "name": "Esfuerzo (h)"},
        ]


def nombre_rol(rid, rol):
    return f"{rid} · {rol['nombre']}"


def fecha_corta(iso):
    a, m, d = iso.split("-")
    return f"{int(d)} {MESES[int(m) - 1]}"


def orden_topologico(tareas):
    pendientes = {t["id"]: set(t["depende"]) for t in tareas}
    orden = []
    while pendientes:
        listas = sorted(t for t, deps in pendientes.items() if not deps)
        if not listas:
            raise SystemExit(f"Dependencias circulares entre: {', '.join(sorted(pendientes))}")
        for t in listas:
            orden.append(t)
            del pendientes[t]
        for deps in pendientes.values():
            deps.difference_update(listas)
    return orden


def cargar_estado():
    if ESTADO.exists():
        return json.loads(ESTADO.read_text(encoding="utf-8"))
    return {"issues": {}, "dependencias": [], "hitos": {}, "proyecto": None, "items": {}}


def guardar_estado(estado, simulado):
    if not simulado:
        ESTADO.write_text(json.dumps(estado, indent=2, ensure_ascii=False), encoding="utf-8")


def cuerpo_issue(t, datos, estado, repo):
    rol = datos["roles"][t["rol"]]
    por_id = {x["id"]: x for x in datos["tareas"]}
    lineas = [
        f"**Rol:** {nombre_rol(t['rol'], rol)}  ",
        f"**Inicio orientativo:** {fecha_corta(t['inicio'])} · **Antes de:** {fecha_corta(t['limite'])} · **Esfuerzo estimado:** {t['esfuerzo']:g} h",
        "",
        "### Qué hay que hacer",
        t["descripcion"],
        "",
        "### Hecho cuando",
        *[f"- [ ] {h}" for h in t["hecho"]],
        "",
        "### Entregable",
        t["entregable"],
        "",
        "### Depende de",
    ]
    if t["depende"]:
        for d in t["depende"]:
            dep = por_id[d]
            numero = estado["issues"].get(d, {}).get("number")
            enlace = f"#{numero}" if numero else d
            lineas.append(f"- {enlace} · {d} {dep['titulo']} ({dep['rol']})")
    else:
        lineas.append("Nada: se puede empezar ya.")
    lineas += [
        "",
        "### Guía detallada",
        f"[{rol['guia']}](https://github.com/{repo}/blob/main/{rol['guia']}) · apartado {t['id']}",
    ]
    return "\n".join(lineas)


def crear_etiquetas(gh, repo, datos):
    print("Etiquetas")
    etiquetas = [(nombre_rol(r, d), d["color"], f"Tareas del rol {r}") for r, d in datos["roles"].items()]
    etiquetas.append(("duda", "d876e3", "Pregunta general sobre el proyecto"))
    for nombre, color, descripcion in etiquetas:
        try:
            gh("api", f"repos/{repo}/labels", "--method", "POST", "--input", "-",
               entrada={"name": nombre, "color": color, "description": descripcion}, escritura=True)
        except ErrorGh as e:
            if "already_exists" not in str(e):
                raise


def crear_hitos(gh, repo, datos, estado):
    print("Hitos")
    existentes = {m["title"]: m["number"] for m in gh("api", f"repos/{repo}/milestones?state=all&per_page=100") or []}
    for h in datos["hitos"]:
        if h["id"] in estado["hitos"]:
            continue
        if h["titulo"] in existentes:
            estado["hitos"][h["id"]] = existentes[h["titulo"]]
            continue
        r = gh("api", f"repos/{repo}/milestones", "--method", "POST", "--input", "-",
               entrada={"title": h["titulo"], "due_on": f"{h['fecha']}T22:59:59Z"}, escritura=True)
        estado["hitos"][h["id"]] = r["number"]


def hito_de(t, datos):
    for h in datos["hitos"]:
        if t["limite"] <= h["fecha"]:
            return h["id"]
    return datos["hitos"][-1]["id"]


def crear_issues(gh, repo, datos, estado, usuarios, simulado):
    print("Issues")
    por_id = {t["id"]: t for t in datos["tareas"]}
    for tid in orden_topologico(datos["tareas"]):
        if tid in estado["issues"]:
            continue
        t = por_id[tid]
        carga = {
            "title": f"{tid} · {t['titulo']}",
            "body": cuerpo_issue(t, datos, estado, repo),
            "labels": [nombre_rol(t["rol"], datos["roles"][t["rol"]])],
            "milestone": estado["hitos"][hito_de(t, datos)],
        }
        if usuarios.get(t["rol"]):
            carga["assignees"] = [usuarios[t["rol"]]]
        r = gh("api", f"repos/{repo}/issues", "--method", "POST", "--input", "-", entrada=carga, escritura=True)
        estado["issues"][tid] = {"number": r["number"], "id": r["id"], "url": r["html_url"]}
        guardar_estado(estado, simulado)
        print(f"  #{r['number']} {tid}")


def crear_dependencias(gh, repo, datos, estado, simulado):
    print("Dependencias")
    hechas = set(estado["dependencias"])
    for t in datos["tareas"]:
        for d in t["depende"]:
            clave = f"{t['id']}<{d}"
            if clave in hechas:
                continue
            numero = estado["issues"][t["id"]]["number"]
            try:
                gh("api", f"repos/{repo}/issues/{numero}/dependencies/blocked_by", "--method", "POST",
                   "--input", "-", entrada={"issue_id": estado["issues"][d]["id"]}, escritura=True)
            except ErrorGh as e:
                if "already" not in str(e).lower():
                    print(f"  Aviso: no se pudo enlazar {t['id']} con {d}: {e}")
                    continue
            hechas.add(clave)
            estado["dependencias"] = sorted(hechas)
            guardar_estado(estado, simulado)


def asegurar_campos(gh, propietario, numero, datos):
    nombres_rol = [nombre_rol(r, d) for r, d in datos["roles"].items()]
    actuales = {c["name"] for c in gh("project", "field-list", str(numero), "--owner", propietario,
                                      "--format", "json", "--limit", "100")["fields"]}
    nuevos = [
        ("Rol", ["--data-type", "SINGLE_SELECT", "--single-select-options", ",".join(nombres_rol)]),
        ("Inicio", ["--data-type", "DATE"]),
        ("Fecha límite", ["--data-type", "DATE"]),
        ("Esfuerzo (h)", ["--data-type", "NUMBER"]),
    ]
    for nombre, opciones in nuevos:
        if nombre not in actuales:
            gh("project", "field-create", str(numero), "--owner", propietario, "--name", nombre, *opciones,
               escritura=True)
    return {c["name"]: c for c in gh("project", "field-list", str(numero), "--owner", propietario,
                                     "--format", "json", "--limit", "100")["fields"]}


def crear_proyecto(gh, repo, datos, estado, titulo, simulado):
    print("Proyecto")
    propietario = repo.split("/")[0]
    if not estado["proyecto"]:
        p = gh("project", "create", "--owner", propietario, "--title", titulo, "--format", "json", escritura=True)
        estado["proyecto"] = {"number": p["number"], "url": p["url"]}
        guardar_estado(estado, simulado)
        try:
            gh("project", "link", str(p["number"]), "--owner", propietario, "--repo", repo, escritura=True)
        except ErrorGh as e:
            print(f"  Aviso: no se pudo vincular el proyecto al repositorio: {e}")
    numero = estado["proyecto"]["number"]
    id_proyecto = gh("project", "view", str(numero), "--owner", propietario, "--format", "json")["id"]
    campos = asegurar_campos(gh, propietario, numero, datos)
    opciones_rol = {o["name"]: o["id"] for o in campos["Rol"]["options"]}
    opcion_todo = next((o["id"] for o in campos.get("Status", {}).get("options", []) if o["name"] == "Todo"), None)

    for t in datos["tareas"]:
        if estado["items"].get(t["id"], {}).get("completo"):
            continue
        item = estado["items"].get(t["id"], {}).get("id")
        if not item:
            item = gh("project", "item-add", str(numero), "--owner", propietario,
                      "--url", estado["issues"][t["id"]]["url"], "--format", "json", escritura=True)["id"]
            estado["items"][t["id"]] = {"id": item, "completo": False}
            guardar_estado(estado, simulado)
        base = ["project", "item-edit", "--id", item, "--project-id", id_proyecto]
        gh(*base, "--field-id", campos["Inicio"]["id"], "--date", t["inicio"], escritura=True)
        gh(*base, "--field-id", campos["Fecha límite"]["id"], "--date", t["limite"], escritura=True)
        gh(*base, "--field-id", campos["Esfuerzo (h)"]["id"], "--number", f"{t['esfuerzo']:g}", escritura=True)
        gh(*base, "--field-id", campos["Rol"]["id"], "--single-select-option-id",
           opciones_rol[nombre_rol(t["rol"], datos["roles"][t["rol"]])], escritura=True)
        if opcion_todo:
            gh(*base, "--field-id", campos["Status"]["id"], "--single-select-option-id", opcion_todo, escritura=True)
        estado["items"][t["id"]]["completo"] = True
        guardar_estado(estado, simulado)
        print(f"  {t['id']}")
    return estado["proyecto"]["url"]


def main():
    p = argparse.ArgumentParser(description="Crea etiquetas, hitos, issues, dependencias y el tablero del proyecto.")
    p.add_argument("--repo", required=True, help="propietario/repositorio, por ejemplo Froddes/etsiibot")
    p.add_argument("--usuarios", type=Path, help="JSON con el usuario de GitHub de cada rol")
    p.add_argument("--titulo", default="ETSIIBot · Seguimiento", help="título del proyecto de GitHub")
    p.add_argument("--sin-proyecto", action="store_true", help="no crear el proyecto, solo issues")
    p.add_argument("--dry-run", action="store_true", help="mostrar lo que haría sin tocar GitHub")
    p.add_argument("--pausa", type=float, default=1.0, help="segundos entre escrituras (límite de GitHub)")
    a = p.parse_args()

    datos = json.loads(DATOS.read_text(encoding="utf-8"))
    usuarios = json.loads(a.usuarios.read_text(encoding="utf-8")) if a.usuarios else {}
    estado = {"issues": {}, "dependencias": [], "hitos": {}, "proyecto": None, "items": {}} if a.dry_run else cargar_estado()
    gh = Gh(a.dry_run, a.pausa)

    if not a.dry_run:
        try:
            gh("auth", "status")
        except ErrorGh as e:
            sys.exit(f"La CLI de GitHub no tiene sesión iniciada: {e}\nEjecuta: gh auth login")

    try:
        crear_etiquetas(gh, a.repo, datos)
        crear_hitos(gh, a.repo, datos, estado)
        guardar_estado(estado, a.dry_run)
        crear_issues(gh, a.repo, datos, estado, usuarios, a.dry_run)
        crear_dependencias(gh, a.repo, datos, estado, a.dry_run)
        url = None
        if not a.sin_proyecto:
            url = crear_proyecto(gh, a.repo, datos, estado, a.titulo, a.dry_run)
    except ErrorGh as e:
        guardar_estado(estado, a.dry_run)
        msg = str(e)
        if "project" in msg.lower() and "scope" in msg.lower():
            msg += "\nFalta el permiso de proyectos. Ejecuta: gh auth refresh -s project"
        sys.exit(f"\nError: {msg}\nLo creado hasta ahora está guardado; vuelve a ejecutar el script para continuar.")

    print(f"\nListo: {len(estado['issues'])} issues y {len(estado['dependencias'])} dependencias.")
    if url:
        print(f"Proyecto: {url}")
        print("Crea a mano las vistas Tablero, Línea temporal, Mis tareas y Por rol (ver docs/roles/R1-nucleo-tecnico.md).")


if __name__ == "__main__":
    main()
