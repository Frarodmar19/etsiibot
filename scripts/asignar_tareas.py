import json
import subprocess
import sys
from pathlib import Path

raiz = Path(__file__).resolve().parent.parent
tareas = json.loads((raiz / "planificacion" / "tareas.json").read_text(encoding="utf-8"))["tareas"]
usuarios = json.loads((raiz / "planificacion" / "usuarios.json").read_text(encoding="utf-8"))
estado = json.loads((raiz / ".tablero-estado.json").read_text(encoding="utf-8"))
repo = sys.argv[1]

for t in tareas:
    usuario = usuarios.get(t["rol"])
    issue = estado["issues"].get(t["id"])
    if not usuario or not issue:
        continue
    r = subprocess.run(
        ["gh", "issue", "edit", str(issue["number"]), "--repo", repo, "--add-assignee", usuario],
        capture_output=True, text=True, encoding="utf-8",
    )
    print(f"{t['id']} → {usuario}: {'ok' if r.returncode == 0 else r.stderr.strip()}")
