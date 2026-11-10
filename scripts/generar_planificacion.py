import json
import datetime as dt
from collections import defaultdict
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
DATOS = RAIZ / "planificacion" / "tareas.json"
SALIDA = RAIZ / "docs" / "planificacion.md"

MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]
DIAS = ["lun", "mar", "mié", "jue", "vie", "sáb", "dom"]


def fecha(s):
    return dt.date.fromisoformat(s)


def corta(s):
    f = fecha(s)
    return f"{DIAS[f.weekday()]} {f.day} {MESES[f.month - 1]}"


def horas(x):
    return f"{x:g} h"


def main():
    datos = json.loads(DATOS.read_text(encoding="utf-8"))
    roles = datos["roles"]
    tareas = datos["tareas"]
    hitos = datos["hitos"]
    por_id = {t["id"]: t for t in tareas}
    sucesoras = defaultdict(list)
    for t in tareas:
        for d in t["depende"]:
            sucesoras[d].append(t["id"])

    def enlace_guia(r):
        return r["guia"].removeprefix("docs/")

    def ref(tid):
        t = por_id[tid]
        return f"{tid} ({t['rol']})"

    def hito_de(t):
        for h in hitos:
            if fecha(t["limite"]) <= fecha(h["fecha"]):
                return h["titulo"]
        return hitos[-1]["titulo"]

    critica = []
    actual = "T64"
    while actual:
        critica.append(actual)
        deps = por_id[actual]["depende"]
        actual = max(deps, key=lambda d: (por_id[d]["limite"], por_id[d]["esfuerzo"])) if deps else None
    critica.reverse()

    inicio_global = min(fecha(t["inicio"]) for t in tareas)
    fin_entrega = fecha("2026-12-12")
    semanas = ((fin_entrega - inicio_global).days + 1) / 7

    o = []
    w = o.append
    w("# Planificación del proyecto")
    w("")
    w("> Este documento se genera automáticamente desde `planificacion/tareas.json` con `python scripts/generar_planificacion.py`. "
      "No lo edites a mano: cambia el JSON y vuelve a generarlo. El seguimiento del día a día (qué está hecho y qué no) se lleva en el **tablero de GitHub Projects**.")
    w("")
    w("## Cómo leer las fechas")
    w("")
    w("- **Inicio orientativo:** cuándo conviene empezar. No es obligatorio; si lo que necesitas ya está listo antes, puedes adelantarte.")
    w("- **Antes de:** fecha límite de la tarea. Ya incluye margen: todas las tareas terminan bastante antes de que sean imprescindibles, para poder corregir errores sin agobios.")
    w("- **Horas:** esfuerzo estimado en total, no por día. Fuera del núcleo técnico, cada rol queda en unas 3-4 horas por semana.")
    w("- **Necesita:** tareas de otros que tienen que estar hechas (o al menos avanzadas) para poder terminar la tuya.")
    w("- **La necesitan:** quién está esperando a que termines. Si te vas a retrasar, avísales en el issue cuanto antes.")
    w("")
    w("Si una tarea de la que dependes se retrasa, empieza por la parte que no depende de ella y comenta en su issue. Nunca te quedes parado sin decir nada.")
    w("")
    w("## Fechas clave")
    w("")
    w("| Fecha | Qué pasa |")
    w("|---|---|")
    claves = [(h["fecha"], f"Fin de **{h['titulo']}**") for h in hitos[:3]]
    claves += [
        ("2026-12-12", "**Entrega interna:** todo subido a EV, un día antes del plazo"),
        ("2026-12-13", "**H4 · Entrega:** plazo oficial en Enseñanza Virtual (23:59)"),
        ("2026-12-17", "**H5 · Defensa:** hora de teoría, 10 minutos por grupo"),
    ]
    for f, texto in sorted(claves):
        w(f"| {corta(f)} | {texto} |")
    w("")
    w("## Carga de trabajo por rol")
    w("")
    w(f"Calculada sobre unas {semanas:.1f} semanas de trabajo (del {corta(str(inicio_global))} al {corta(str(fin_entrega))}).")
    w("")
    w("| Rol | Tareas | Horas totales | Media por semana |")
    w("|---|---|---|---|")
    for rid, r in roles.items():
        ts = [t for t in tareas if t["rol"] == rid]
        total = sum(t["esfuerzo"] for t in ts)
        w(f"| [{rid} · {r['nombre']}]({enlace_guia(r)}) | {len(ts)} | {horas(total)} | {total / semanas:.1f} h |")
    w("")
    w("## Diagrama de Gantt")
    w("")
    w("```mermaid")
    w("gantt")
    w("    title ETSIIBot · planificación")
    w("    dateFormat YYYY-MM-DD")
    w("    axisFormat %d/%m")
    for rid, r in roles.items():
        w(f"    section {rid} {r['nombre']}")
        for t in [t for t in tareas if t["rol"] == rid]:
            nombre = t["titulo"].replace(":", " ·").replace("#", "")
            if len(nombre) > 48:
                nombre = nombre[:46].rstrip() + "…"
            fin = fecha(t["limite"]) + dt.timedelta(days=1)
            w(f"    {t['id']} {nombre} :{t['id'].lower()}, {t['inicio']}, {fin.isoformat()}")
    w("    section Hitos")
    w("    Entrega EV :milestone, m1, 2026-12-13, 0d")
    w("    Defensa :milestone, m2, 2026-12-17, 0d")
    w("```")
    w("")
    w("## Cadena crítica")
    w("")
    w("Estas tareas van encadenadas hasta la entrega: si una se retrasa, empuja a todas las siguientes. Son las que más hay que vigilar.")
    w("")
    w(" → ".join(f"**{tid}** ({por_id[tid]['rol']})" for tid in critica))
    w("")
    w("## Tareas por rol")
    w("")
    for rid, r in roles.items():
        w(f"### {rid} · {r['nombre']}")
        w("")
        w(f"Guía detallada: [{r['guia']}]({enlace_guia(r)})")
        w("")
        w("| ID | Tarea | Inicio orientativo | Antes de | Horas | Necesita | La necesitan |")
        w("|---|---|---|---|---|---|---|")
        for t in [t for t in tareas if t["rol"] == rid]:
            nec = ", ".join(ref(d) for d in t["depende"]) or "—"
            suc = ", ".join(ref(s) for s in sucesoras[t["id"]]) or "—"
            w(f"| {t['id']} | {t['titulo']} | {corta(t['inicio'])} | **{corta(t['limite'])}** | {horas(t['esfuerzo'])} | {nec} | {suc} |")
        w("")
    w("## Entregas entre roles")
    w("")
    w("Qué le pasa cada rol a otro, y cuándo. Es la parte que más coordinación necesita.")
    w("")
    w("| Cuándo (antes de) | De | Para | Qué |")
    w("|---|---|---|---|")
    filas = []
    for t in tareas:
        destinos = sorted({por_id[s]["rol"] for s in sucesoras[t["id"]]} - {t["rol"]})
        if destinos:
            filas.append((t["limite"], t["rol"], ", ".join(destinos), f"{t['id']} · {t['entregable']}"))
    for lim, de, para, que in sorted(filas):
        w(f"| {corta(lim)} | {de} | {para} | {que} |")
    w("")
    w("## Calendario por hitos")
    w("")
    for h in hitos:
        ts = [t for t in tareas if hito_de(t) == h["titulo"]]
        if not ts:
            continue
        w(f"### {h['titulo']} (hasta el {corta(h['fecha'])})")
        w("")
        for t in sorted(ts, key=lambda x: (x["limite"], x["id"])):
            w(f"- **{t['id']}** ({t['rol']}) {t['titulo']} · antes del {corta(t['limite'])}")
        w("")
    SALIDA.write_text("\n".join(o), encoding="utf-8")
    print(f"Generado {SALIDA.relative_to(RAIZ)}")


if __name__ == "__main__":
    main()
