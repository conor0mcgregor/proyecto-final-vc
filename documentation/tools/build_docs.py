#!/usr/bin/env python
"""Genera los bloques de los Markdown y el HTML interactivo a partir de UNA fuente estructurada.

Fuente de verdad:
    documentation/source/project.json   tareas, reparto, riesgos, decisiones, contratos, planificación…
    documentation/source/status.json    estado de cada tarea
    data/fixtures/*                     ejemplos reales de contratos y lista de escenarios

Salidas:
    * Los bloques delimitados por
          <!-- BEGIN GENERATED:nombre -->  …  <!-- END GENERATED:nombre -->
      dentro de los Markdown (NO se editan a mano: se sobrescriben).
    * documentation/arquitectura_y_reparto.html (autónomo, sin red).

Uso (solo biblioteca estándar):
    python documentation/tools/build_docs.py            # regenera
    python documentation/tools/build_docs.py --check    # falla (exit 1) si algo está desactualizado
"""

from __future__ import annotations

import argparse
import copy
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOC = ROOT / "documentation"
SRC = DOC / "source"
TEMPLATE = DOC / "tools" / "html_template.html"
HTML_OUT = DOC / "arquitectura_y_reparto.html"
FIXTURES = ROOT / "data" / "fixtures"

#: Markdown que contienen bloques generados
MD_TARGETS = [
    DOC / "00_Resumen_Proyecto.md",
    DOC / "01_Requisitos.md",
    DOC / "02_Arquitectura.md",
    DOC / "03_Contratos_Interfaces.md",
    DOC / "04_Reparto_Trabajo.md",
    DOC / "05_Plan_Desarrollo.md",
    DOC / "08_Riesgos_Decisiones.md",
    ROOT / "data" / "fixtures" / "README.md",
    ROOT / "README.md",
]

PRIORITY_LABEL = {"mvp": "MVP", "recommended": "Recomendada", "optional": "Opcional"}
STATUS_LABEL = {"pending": "Pendiente", "in_progress": "En curso", "done": "Hecha"}
CATS = ["impl", "research", "tests", "docs", "integration", "evaluation"]


# --------------------------------------------------------------------------- carga y validación
def load() -> dict:
    data = json.loads((SRC / "project.json").read_text(encoding="utf-8"))
    status = json.loads((SRC / "status.json").read_text(encoding="utf-8"))
    for t in data["tasks"]:
        t["status"] = status.get(t["id"], "pending")
        t["effort_members"] = task_effort_by_member(t)
        t["effort_total"] = sum(sum(e.values()) for e in t["effort_members"].values())
    check_integrity(data, status)
    return data


def task_effort_by_member(task: dict) -> dict[str, dict[str, int]]:
    if "effort_by_member" in task:
        return {m: {c: e.get(c, 0) for c in CATS} for m, e in task["effort_by_member"].items()}
    return {task["owner"]: {c: task["effort"].get(c, 0) for c in CATS}}


def check_integrity(d: dict, status: dict) -> None:
    errs: list[str] = []
    tids = {t["id"] for t in d["tasks"]}
    mids = {m["id"] for m in d["members"]}
    if len(tids) != len(d["tasks"]):
        errs.append("ids de tarea duplicados")
    for t in d["tasks"]:
        if t["owner"] not in mids:
            errs.append(f"{t['id']}: owner desconocido")
        for dep in t["depends_on"]:
            if dep not in tids:
                errs.append(f"{t['id']}: depende de {dep} (no existe)")
        if t["priority"] not in PRIORITY_LABEL:
            errs.append(f"{t['id']}: prioridad inválida")
        if t["status"] not in STATUS_LABEL:
            errs.append(f"{t['id']}: estado inválido {t['status']}")
        if not (t["span"][0] <= t["span"][1]):
            errs.append(f"{t['id']}: span inválido")
        if t["phase"] not in {p["id"] for p in d["phases"]}:
            errs.append(f"{t['id']}: fase desconocida")
    for k in status:
        if not k.startswith("_") and k not in tids:
            errs.append(f"status.json: tarea desconocida {k}")
    for r in d["requirements"]:
        for x in r["tasks"]:
            if x not in tids:
                errs.append(f"{r['id']}: tarea {x} no existe")
    for m in d["members"]:
        own = {t["id"] for t in d["tasks"] if t["owner"] == m["id"]}
        if not own <= set(m["order"]):
            errs.append(f"{m['id']}: order no incluye {sorted(own - set(m['order']))}")
        if any(x not in tids for x in m["order"]):
            errs.append(f"{m['id']}: order con tareas desconocidas")
    cids = {c["id"] for c in d["components"]}
    for e in d["edges"]:
        if e["from"] not in cids or e["to"] not in cids:
            errs.append(f"edge {e['from']}→{e['to']} desconocido")
    for c in d["components"]:
        for x in c["tasks"]:
            if x not in tids:
                errs.append(f"componente {c['id']}: tarea {x} no existe")
    contract_ids = {c["id"] for c in d["contracts"]}
    for fe in d["flow_edges"]:
        if fe["contract"] not in contract_ids:
            errs.append(f"flow_edge con contrato desconocido {fe['contract']}")
    if errs:
        raise SystemExit("project.json inconsistente:\n  - " + "\n  - ".join(errs))


# --------------------------------------------------------------------------- agregados
def workload(d: dict) -> dict:
    """Esfuerzo por integrante: por prioridad y por categoría."""
    out = {}
    for m in d["members"]:
        mid = m["id"]
        by_prio = {p: 0 for p in PRIORITY_LABEL}
        by_cat = {c: 0 for c in CATS}
        by_cat_mvp = {c: 0 for c in CATS}
        shared = 0
        for t in d["tasks"]:
            e = t["effort_members"].get(mid)
            if not e:
                continue
            h = sum(e.values())
            by_prio[t["priority"]] += h
            for c in CATS:
                by_cat[c] += e[c]
                if t["priority"] == "mvp":
                    by_cat_mvp[c] += e[c]
            if t.get("shared"):
                shared += h
        out[mid] = {"by_priority": by_prio, "by_category": by_cat, "by_category_mvp": by_cat_mvp,
                    "shared": shared, "mvp": by_prio["mvp"],
                    "mvp_rec": by_prio["mvp"] + by_prio["recommended"], "total": sum(by_prio.values())}
    return out


def fixture_list() -> list[dict]:
    rows = []
    for p in sorted(FIXTURES.glob("S*")):
        f = p / "expected.json"
        if f.exists():
            e = json.loads(f.read_text(encoding="utf-8"))
            rows.append({"id": p.name, "description": e["description"], "difficulty": e["difficulty"],
                         "sessions": len(e["expected_sessions"]), "notes": e["notes"]})
    return rows


# --------------------------------------------------------------------------- ejemplos de contratos
def shorten(obj, max_list: int = 2):
    if isinstance(obj, list):
        items = [shorten(x, max_list) for x in obj[:max_list]]
        if len(obj) > max_list:
            items.append(f"… (+{len(obj) - max_list})")
        return items
    if isinstance(obj, dict):
        return {k: shorten(v, max_list) for k, v in obj.items()}
    return obj


def pretty(obj) -> str:
    """JSON con sangría pero con las listas de números en una sola línea."""
    text = json.dumps(obj, indent=2, ensure_ascii=False)
    return re.sub(r"\[\s*((?:-?[0-9.]+(?:e-?[0-9]+)?,?\s*)+)\]",
                  lambda m: "[" + re.sub(r"\s+", " ", m.group(1).strip()) + "]", text)


def _jsonl(path: Path) -> list[dict]:
    return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()]


def load_example(spec: dict) -> str:
    rel, pick = spec["file"], spec["pick"]
    path = FIXTURES / rel if not rel.startswith("contracts/") else ROOT / rel
    if rel.endswith(".sql"):
        text = path.read_text(encoding="utf-8")
        m = re.search(r"CREATE TABLE IF NOT EXISTS sessions \(.*?\) WITHOUT ROWID;", text, re.S)
        return m.group(0) if m else text[:600]
    if rel.endswith(".jsonl"):
        recs = _jsonl(path)
        if pick == "detections_ge2":
            rec = next(r for r in recs if len(r["detections"]) >= 2)
        elif pick == "occupied":
            rec = max((r for r in recs if any(t["status"] == "occupied" for t in r["tables"])),
                      key=lambda r: sum(t["people_count"] for t in r["tables"]))
            rec = copy.deepcopy(rec)
            rec["tables"] = [t for t in rec["tables"] if t["status"] != "free"][:2] + [{"…": "otras mesas"}]
        else:
            rec = recs[0]
        return pretty(shorten(rec, 3))
    doc = json.loads(path.read_text(encoding="utf-8"))
    if pick == "tables_first":
        doc = copy.deepcopy(doc)
        doc["tables"] = doc["tables"][:1]
        doc["tables"][0]["seat_zones"] = doc["tables"][0]["seat_zones"][:1]
        doc["exclusion_zones"] = doc["exclusion_zones"][:1]
        return pretty(shorten(doc, 4))
    if pick == "stats_trim":
        doc = copy.deepcopy(doc)
        doc["timeseries"]["bins"] = doc["timeseries"]["bins"][:2]
        doc["tables"] = doc["tables"][:1]
        return pretty(shorten(doc, 2))
    if pick == "gt_trim":
        doc = copy.deepcopy(doc)
        doc["tables"] = doc["tables"][1:2]
        doc["people_visible_samples"] = doc["people_visible_samples"][:3]
        return pretty(shorten(doc, 4))
    return pretty(shorten(doc, 4))


# --------------------------------------------------------------------------- generadores Markdown
def md_table(headers: list[str], rows: list[list[str]]) -> str:
    esc = lambda s: str(s).replace("|", "\\|").replace("\n", " ")
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join("---" for _ in headers) + "|"]
    out += ["| " + " | ".join(esc(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def bullets(items: list[str], code: bool = False) -> str:
    return "\n".join(f"- `{i}`" if code else f"- {i}" for i in items) if items else "- (ninguno)"


def member_name(d: dict, mid: str) -> str:
    return next(m["name"] for m in d["members"] if m["id"] == mid)


def g_summary_features(d):
    return bullets(d["summary"]["features"])


def g_summary_tech(d):
    return md_table(["Tecnología", "Uso en el proyecto"], [[t["name"], t["role"]] for t in d["summary"]["technologies"]])


def g_mvp_scope(d):
    m = d["mvp"]
    parts = [("Obligatorias para el MVP", m["must"]), ("Mejoras recomendadas", m["should"]),
             ("Ampliaciones opcionales", m["could"]), ("Fuera del alcance inicial", m["out"])]
    return "\n\n".join(f"**{t}**\n\n{bullets(i)}" for t, i in parts)


def g_requirements(d):
    rows = [[r["id"], r["title"], PRIORITY_LABEL[r["priority"]], ", ".join(r["tasks"])] for r in d["requirements"]]
    return md_table(["ID", "Requisito funcional", "Prioridad", "Tareas"], rows)


def g_nonfunctional(d):
    return md_table(["ID", "Requisito", "Descripción"], [[r["id"], r["title"], r["text"]] for r in d["nonfunctional"]])


def g_prioritization(d):
    rows = []
    for t in d["tasks"]:
        rows.append([t["id"], t["title"], member_name(d, t["owner"]), PRIORITY_LABEL[t["priority"]], t["phase"]])
    order = {"mvp": 0, "recommended": 1, "optional": 2}
    rows.sort(key=lambda r: (order[next(k for k, v in PRIORITY_LABEL.items() if v == r[3])], r[0]))
    return md_table(["Tarea", "Título", "Responsable", "Prioridad", "Fase"], rows)


def g_components(d):
    rows = []
    for c in d["components"]:
        owner = c["owner"] or "—"
        rows.append([c["label"], owner, "; ".join(c["inputs"]) or "—", "; ".join(c["outputs"]) or "—",
                     ", ".join(c["tasks"]) or "—", c["desc"]])
    return md_table(["Componente", "Responsable", "Entradas", "Salidas", "Tareas", "Descripción"], rows)


def g_contracts(d):
    rows = []
    for c in d["contracts"]:
        rows.append([c["id"], c["name"], f"`{c['file']}`", c["format"], f"{c['producer']} ({c['producer_owner']})",
                     ", ".join(c["consumers"]), f"`{c['schema']}`"])
    return md_table(["ID", "Contrato", "Fichero", "Formato", "Productor", "Consumidores", "Esquema"], rows)


def g_contract_examples(d):
    out = []
    for c in d["contracts"]:
        lang = "sql" if c["file"].endswith(".sqlite") else "json"
        out.append(f"### {c['id']} · {c['name']} — `{c['file']}`\n\n{c['desc']}\n\n"
                   f"Campos principales:\n\n{bullets(c['fields'])}\n\n"
                   f"Ejemplo (extracto real de `data/fixtures/{c['example']['file']}`):\n\n```{lang}\n{load_example(c['example'])}\n```")
    return "\n\n".join(out)


def effort_row(m: dict, w: dict) -> list[str]:
    return [m["name"]] + [str(w[m["id"]]["by_category"][c]) for c in CATS] + [str(w[m["id"]]["total"])]


def g_workload(d):
    w = workload(d)
    rows = []
    for m in d["members"]:
        x = w[m["id"]]
        rows.append([m["name"], str(x["mvp"]), str(x["by_priority"]["recommended"]), str(x["by_priority"]["optional"]),
                     str(x["mvp_rec"]), str(x["total"]), str(x["shared"])])
    tot = [sum(w[m["id"]][k] for m in d["members"]) for k in ("mvp",)]
    t1 = md_table(["Integrante", "MVP (h)", "Recomendadas (h)", "Opcionales (h)", "MVP + recomendadas (h)", "Total (h)", "De ellas en tareas compartidas (h)"], rows)
    cat_labels = {c["id"]: c["label"] for c in d["meta"]["categories"]}
    rows2 = [[m["name"]] + [str(w[m["id"]]["by_category_mvp"][c]) for c in CATS] + [str(w[m["id"]]["mvp"])] for m in d["members"]]
    t2 = md_table(["Integrante (solo MVP)"] + [cat_labels[c] for c in CATS] + ["Total"], rows2)
    mvps = [w[m["id"]]["mvp"] for m in d["members"]]
    spread = (max(mvps) - min(mvps)) / (sum(mvps) / len(mvps)) * 100
    note = (f"Diferencia entre el integrante con más y con menos carga MVP: {max(mvps) - min(mvps)} h "
            f"({spread:.1f} % de la media). {d['meta']['effort_disclaimer']}")
    return f"{t1}\n\n{t2}\n\n_{note}_"


def g_matrix(d):
    rows = []
    for t in d["tasks"]:
        cells = []
        for m in d["members"]:
            if t["owner"] == m["id"]:
                cells.append("**R**")
            elif m["id"] in t["effort_members"] and sum(t["effort_members"][m["id"]].values()) > 0:
                cells.append("C")
            else:
                cells.append("")
        rows.append([t["id"], t["title"], PRIORITY_LABEL[t["priority"]]] + cells)
    return md_table(["Tarea", "Título", "Prioridad"] + [m["name"] for m in d["members"]], rows) + \
        "\n\n**R** = responsable principal · **C** = contribuye con trabajo estimado."


def g_shared(d):
    rows = []
    for t in d["tasks"]:
        if not t.get("shared"):
            continue
        parts = ", ".join(f"{m}: {sum(e.values())} h" for m, e in sorted(t["effort_members"].items()))
        rows.append([t["id"], t["title"], member_name(d, t["owner"]), parts])
    return md_table(["Tarea compartida", "Título", "Responsable principal", "Reparto de esfuerzo"], rows)


def task_md(d: dict, t: dict) -> str:
    sub = "\n".join(f"  {i}. {s}" for i, s in enumerate(t["subtasks"], 1))
    eff = ", ".join(f"{c}: {t['effort_members'][t['owner']][c]}" for c in CATS if t["effort_members"][t["owner"]][c])
    lines = [f"#### {t['id']} · {t['title']}",
             f"_{PRIORITY_LABEL[t['priority']]} · fase {t['phase']} · semanas S{t['span'][0]}–S{t['span'][1]} · "
             f"{t['effort_total']} h en total{' (' + eff + ' para el responsable)' if t.get('shared') else ' (' + eff + ')'}_",
             "", t["summary"], "", "- **Subtareas**", sub]
    for label, key in (("Tecnologías", "tech"), ("Entregables", "deliverables"), ("Pruebas", "tests"),
                       ("Criterios de aceptación", "acceptance")):
        if t.get(key):
            lines.append(f"- **{label}**: " + "; ".join(t[key]))
    lines.append("- **Depende de**: " + (", ".join(t["depends_on"]) if t["depends_on"] else "nada (puede empezar ya)"))
    return "\n".join(lines)


def g_members(d):
    w = workload(d)
    cat_labels = {c["id"]: c["label"] for c in d["meta"]["categories"]}
    out = []
    for m in d["members"]:
        mine = [t for t in d["tasks"] if t["owner"] == m["id"]]
        shared_contrib = [t for t in d["tasks"] if t["owner"] != m["id"] and m["id"] in t["effort_members"]]
        x = w[m["id"]]
        eff = md_table(["Categoría"] + [cat_labels[c] for c in CATS] + ["Total"],
                       [["Todas las tareas (h)"] + [str(x["by_category"][c]) for c in CATS] + [str(x["total"])],
                        ["Solo MVP (h)"] + [str(x["by_category_mvp"][c]) for c in CATS] + [str(x["mvp"])]])
        out.append("\n".join([
            f"## {m['name']} — {m['service']}", "",
            f"**Rol**: {m['role']} · **Color en el HTML**: `{m['color']}`", "",
            "### Objetivos", bullets(m["objectives"]), "",
            "### Responsabilidades", bullets(m["responsibilities"]), "",
            "### Tecnologías", ", ".join(m["technologies"]), "",
            "### Directorios y archivos de los que es propietario", bullets(m["owns"], code=True), "",
            "### Entradas", bullets(m["inputs"]), "",
            "### Salidas", bullets(m["outputs"]), "",
            "### Dependencias", bullets(m["dependencies"]), "",
            "### Datos simulados necesarios", bullets(m["mock_data"]), "",
            "### Pruebas que debe implementar", bullets(m["tests"]), "",
            "### Entregables", bullets(m["deliverables"]), "",
            "### Criterios de aceptación", bullets(m["acceptance"]), "",
            "### Estimación de esfuerzo (orientativa)", eff, "",
            "### Orden recomendado de implementación",
            " → ".join(m["order"]), "", f"_{m['order_note']}_", "",
            "### Riesgos técnicos", bullets(m["risks"]), "",
            f"### Tareas de {m['name']} ({len(mine)} propias)", "",
            "\n\n".join(task_md(d, t) for t in mine), "",
            f"#### Contribuciones de {m['name']} a tareas de otros",
            bullets([f"{t['id']} · {t['title']} (responsable: {member_name(d, t['owner'])}, "
                     f"{sum(t['effort_members'][m['id']].values())} h)" for t in shared_contrib]), ""]))
    return "\n".join(out).rstrip()


def g_phases(d):
    return md_table(["Fase", "Nombre", "Semanas relativas", "Objetivo", "Hito"],
                    [[p["id"], p["name"], p["weeks"], p["goal"], p["milestone"]] for p in d["phases"]])


def g_milestones(d):
    rows = [[m["id"], m["title"], f"S{m['week']}" if m["week"] else "S0", "<br>".join(f"☐ {c}" for c in m["exit"])] for m in d["milestones"]]
    return md_table(["Hito", "Título", "Fin de", "Criterios de salida"], rows)


def g_schedule(d):
    weeks = list(range(1, 10))
    rows = []
    for t in sorted(d["tasks"], key=lambda t: (t["span"][0], t["id"])):
        bar = ["■" if t["span"][0] <= w <= t["span"][1] else "" for w in weeks]
        rows.append([t["id"], t["owner"], PRIORITY_LABEL[t["priority"]]] + bar + [", ".join(t["depends_on"]) or "—"])
    return md_table(["Tarea", "Resp.", "Prioridad"] + [f"S{w}" for w in weeks] + ["Depende de"], rows)


def g_parallel(d):
    out = []
    for w in range(1, 10):
        active = [t for t in d["tasks"] if t["span"][0] <= w <= t["span"][1]]
        if not active:
            continue
        per = {m["id"]: [t["id"] for t in active if t["owner"] == m["id"]] for m in d["members"]}
        out.append(f"| S{w} | " + " | ".join(", ".join(per[m["id"]]) or "—" for m in d["members"]) + " |")
    head = "| Semana | " + " | ".join(m["name"] for m in d["members"]) + " |\n|---|" + "---|" * len(d["members"])
    return head + "\n" + "\n".join(out)


def g_fixtures(d):
    rows = [[f"`{f['id']}`", f["description"], f["difficulty"], str(f["sessions"])] for f in fixture_list()]
    return md_table(["Escenario", "Qué representa", "Dificultad", "Sesiones esperadas"], rows)


def g_risks(d):
    return md_table(["ID", "Riesgo", "Área", "Prob.", "Impacto", "Responsable", "Mitigación"],
                    [[r["id"], r["title"], r["area"], r["prob"], r["impact"], r["owner"], r["mitigation"]] for r in d["risks"]])


def g_decisions(d):
    rows = [[x["id"], x["title"], x["decision"], x["alternatives"], x["rationale"]] for x in d["decisions"] if x["status"] == "decided"]
    return md_table(["ID", "Decisión", "Qué se decide", "Alternativas consideradas", "Justificación"], rows)


def g_pending(d):
    rows = [[x["id"], x["title"], x["alternatives"] or "—", x["rationale"], x["validation"]] for x in d["decisions"] if x["status"] == "pending"]
    return md_table(["ID", "Decisión pendiente", "Alternativas", "Por qué está pendiente", "Cómo se validará"], rows)


def g_repo_tree(d):
    lines: list[str] = []

    def walk(nodes, depth):
        for n in nodes:
            tag = {"INT1": "[INT1]", "INT2": "[INT2]", "INT3": "[INT3]"}.get(n["owner"], "[compartido]")
            plan = " (se creará)" if n.get("planned") else ""
            lines.append(f"{'  ' * depth}- `{n['path'].split('/')[-1]}` {tag} — {n['desc']}{plan}")
            walk(n.get("children", []), depth + 1)

    walk(d["repo_tree"], 0)
    return "\n".join(lines)


GENERATORS = {
    "summary_features": g_summary_features, "summary_tech": g_summary_tech, "mvp_scope": g_mvp_scope,
    "requirements": g_requirements, "nonfunctional": g_nonfunctional, "prioritization": g_prioritization,
    "components": g_components, "contracts": g_contracts, "contract_examples": g_contract_examples,
    "workload": g_workload, "matrix": g_matrix, "shared": g_shared, "members": g_members,
    "phases": g_phases, "milestones": g_milestones, "schedule": g_schedule, "parallel": g_parallel,
    "fixtures": g_fixtures, "risks": g_risks, "decisions": g_decisions, "pending": g_pending, "repo_tree": g_repo_tree,
}

BLOCK_RE = re.compile(r"(<!-- BEGIN GENERATED:(?P<name>[a-z_]+) -->)(?P<body>.*?)(<!-- END GENERATED:(?P=name) -->)", re.S)


def render_markdown(path: Path, d: dict) -> str:
    text = path.read_text(encoding="utf-8")

    def repl(m: re.Match) -> str:
        name = m.group("name")
        if name not in GENERATORS:
            raise SystemExit(f"{path.name}: bloque generado desconocido «{name}»")
        return m.group(1) + "\n" + GENERATORS[name](d).strip("\n") + "\n" + m.group(4)

    return BLOCK_RE.sub(repl, text)


# --------------------------------------------------------------------------- HTML
def build_html_data(d: dict) -> dict:
    w = workload(d)
    data = copy.deepcopy(d)
    for c in data["contracts"]:
        c["example_text"] = load_example(c["example"])
    for t in data["tasks"]:
        t["effort_members"] = {m: dict(e) for m, e in t["effort_members"].items()}
    data["workload"] = w
    data["fixtures"] = fixture_list()
    data["priority_label"] = PRIORITY_LABEL
    data["status_label"] = STATUS_LABEL
    return data


def render_html(d: dict) -> str:
    tpl = TEMPLATE.read_text(encoding="utf-8")
    payload = json.dumps(build_html_data(d), ensure_ascii=False, separators=(",", ":"))
    payload = payload.replace("</", "<\\/")  # evita cerrar el <script> por accidente
    if "/*__DATA__*/" not in tpl:
        raise SystemExit("la plantilla no contiene el marcador /*__DATA__*/")
    return tpl.replace("/*__DATA__*/", payload)


# --------------------------------------------------------------------------- principal
def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="no escribe; falla si algo está desactualizado")
    args = ap.parse_args()
    d = load()
    outputs: dict[Path, str] = {p: render_markdown(p, d) for p in MD_TARGETS if p.exists()}
    outputs[HTML_OUT] = render_html(d)
    stale = []
    for path, content in outputs.items():
        current = path.read_text(encoding="utf-8") if path.exists() else None
        if current != content:
            stale.append(path)
            if not args.check:
                path.write_text(content, encoding="utf-8", newline="\n")
    rel = lambda p: p.relative_to(ROOT).as_posix()
    if args.check:
        if stale:
            print("DESACTUALIZADO (ejecuta python documentation/tools/build_docs.py):\n  " + "\n  ".join(rel(p) for p in stale))
            return 1
        print("Documentación sincronizada con project.json")
        return 0
    print("Actualizados:" if stale else "Sin cambios.", *(rel(p) for p in stale), sep="\n  ")
    return 0


if __name__ == "__main__":
    sys.exit(main())
