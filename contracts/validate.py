"""Validación de contratos RestaurantVision (esquema JSON + reglas semánticas).

Uso desde la raíz del repositorio::

    python -m contracts.validate detections data/outputs/mi_video/detections.jsonl
    python -m contracts.validate detections detections.jsonl --metadata video_metadata.json
    python -m contracts.validate --dir data/fixtures/S02_one_client

Uso como librería (permitido a los tres servicios)::

    from contracts.validate import validate_file
    errors = validate_file("detections", path, metadata=meta_dict)
    if errors: ...

Los esquemas JSON comprueban forma y tipos; las reglas semánticas (orden de
cajas, monotonía de timestamps, coherencia entre campos…) se comprueban aquí.
Esta utilidad es parte del CONTRATO: no contiene lógica de negocio.
Dependencias: ``jsonschema>=4.18`` (trae ``referencing``).
"""

from __future__ import annotations

import argparse
import json
import sys
from functools import lru_cache
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator
from referencing import Registry, Resource

from contracts.timebase import analysed_frame_ids, frame_to_timestamp_ms

SCHEMA_DIR = Path(__file__).resolve().parent / "schemas"

#: kind -> (fichero de esquema, formato en disco)
KINDS: dict[str, tuple[str, str]] = {
    "video_metadata": ("video_metadata.schema.json", "json"),
    "tables_config": ("tables_config.schema.json", "json"),
    "detections": ("detections_frame.schema.json", "jsonl"),
    "detections_manifest": ("detections_manifest.schema.json", "json"),
    "occupancy": ("occupancy_frame.schema.json", "jsonl"),
    "sessions": ("session.schema.json", "jsonl"),
    "stats": ("stats.schema.json", "json"),
    "ground_truth_tables": ("ground_truth_tables.schema.json", "json"),
}

#: nombre de fichero convencional -> kind (para --dir)
FILENAMES: dict[str, str] = {
    "video_metadata.json": "video_metadata",
    "tables.json": "tables_config",
    "detections.jsonl": "detections",
    "detections.manifest.json": "detections_manifest",
    "occupancy.jsonl": "occupancy",
    "sessions.jsonl": "sessions",
    "stats.json": "stats",
    "ground_truth_tables.json": "ground_truth_tables",
}

OCCUPIED_STATUSES = ("occupied", "possible_release")


# --------------------------------------------------------------------------- esquemas
@lru_cache(maxsize=1)
def _registry() -> Registry:
    registry: Registry = Registry()
    for path in sorted(SCHEMA_DIR.glob("*.schema.json")):
        contents = json.loads(path.read_text(encoding="utf-8"))
        registry = registry.with_resource(contents["$id"], Resource.from_contents(contents))
    return registry


@lru_cache(maxsize=None)
def _validator(kind: str) -> Draft202012Validator:
    if kind not in KINDS:
        raise KeyError(f"contrato desconocido: {kind!r}. Válidos: {sorted(KINDS)}")
    schema = json.loads((SCHEMA_DIR / KINDS[kind][0]).read_text(encoding="utf-8"))
    return Draft202012Validator(schema, registry=_registry())


def schema_errors(kind: str, doc: Any) -> list[str]:
    """Errores de forma/tipos según el JSON Schema (lista vacía = válido)."""
    out = []
    for err in sorted(_validator(kind).iter_errors(doc), key=lambda e: list(e.absolute_path)):
        where = "/".join(str(p) for p in err.absolute_path) or "<raíz>"
        out.append(f"{where}: {err.message}")
    return out


# --------------------------------------------------------------------------- utilidades
def _area(poly: list[list[float]]) -> float:
    s = 0.0
    for i, (x1, y1) in enumerate(poly):
        x2, y2 = poly[(i + 1) % len(poly)]
        s += x1 * y2 - x2 * y1
    return abs(s) / 2.0


def _read_jsonl(path: Path) -> list[Any]:
    records = []
    with path.open(encoding="utf-8") as fh:
        for n, line in enumerate(fh, 1):
            line = line.strip()
            if not line:
                continue
            try:
                records.append(json.loads(line))
            except json.JSONDecodeError as exc:
                raise ValueError(f"{path.name}:{n}: JSON inválido ({exc})") from exc
    return records


# --------------------------------------------------------------------------- semántica por contrato
def _check_video_metadata(doc: dict) -> list[str]:
    e: list[str] = []
    src, an = doc["source"], doc["analysis"]
    if not src["fps_is_constant"] and an["stream_kind"] == "original":
        e.append("source.fps_is_constant=false exige analysis.stream_kind='prepared' (vídeo normalizado a CFR)")
    if an["start_frame"] >= src["frame_count"]:
        e.append("analysis.start_frame fuera de rango")
    if an["end_frame"] is not None:
        if an["end_frame"] < an["start_frame"]:
            e.append("analysis.end_frame < analysis.start_frame")
        if an["end_frame"] >= src["frame_count"]:
            e.append("analysis.end_frame >= source.frame_count")
    expected = src["frame_count"] * 1000.0 / src["fps"]
    if abs(src["duration_ms"] - expected) > 1000.0 / src["fps"] + 1:
        e.append(f"source.duration_ms ({src['duration_ms']}) incoherente con frame_count/fps (~{expected:.0f})")
    if "width" in an and "height" in an:
        a_src, a_str = src["width"] / src["height"], an["width"] / an["height"]
        if abs(a_src - a_str) / a_src > 0.01:
            e.append("el flujo de análisis cambia el aspect ratio (no se permite recortar ni deformar)")
    return e


def _check_tables_config(doc: dict) -> list[str]:
    e: list[str] = []
    ids = [t["table_id"] for t in doc["tables"]]
    if len(ids) != len(set(ids)):
        e.append("table_id duplicados")
    for t in doc["tables"]:
        tid = t["table_id"]
        if _area(t["table_polygon"]) <= 1e-6:
            e.append(f"mesa {tid}: table_polygon degenerado (área ~ 0)")
        seats = t.get("seat_zones", [])
        sids = [s["seat_id"] for s in seats]
        if len(sids) != len(set(sids)):
            e.append(f"mesa {tid}: seat_id duplicados")
        if len(seats) > t["capacity"]:
            e.append(f"mesa {tid}: más seat_zones ({len(seats)}) que capacity ({t['capacity']})")
        for s in seats:
            if _area(s["polygon"]) <= 1e-6:
                e.append(f"mesa {tid} asiento {s['seat_id']}: polígono degenerado")
    zids = [z["zone_id"] for z in doc.get("exclusion_zones", [])]
    if len(zids) != len(set(zids)):
        e.append("zone_id duplicados en exclusion_zones")
    return e


def _check_monotonic(records: list[dict], label: str) -> list[str]:
    e: list[str] = []
    for prev, cur in zip(records, records[1:]):
        if cur["frame_id"] <= prev["frame_id"]:
            e.append(f"{label}: frame_id no creciente ({prev['frame_id']} -> {cur['frame_id']})")
            break
        if cur["timestamp_ms"] <= prev["timestamp_ms"]:
            e.append(f"{label}: timestamp_ms no creciente en frame {cur['frame_id']}")
            break
    return e


def _check_detections(records: list[dict], metadata: dict | None) -> list[str]:
    e: list[str] = _check_monotonic(records, "detections")
    for r in records:
        fid = r["frame_id"]
        if r["frame_status"] == "error" and r["detections"]:
            e.append(f"frame {fid}: frame_status='error' con detecciones")
        seen: set[int] = set()
        for d in r["detections"]:
            x1, y1, x2, y2 = d["bbox"]
            if not (x1 < x2 and y1 < y2):
                e.append(f"frame {fid}: bbox con orden inválido {d['bbox']}")
            tid = d["track_id"]
            if tid is not None:
                if tid in seen:
                    e.append(f"frame {fid}: track_id {tid} repetido en el mismo fotograma")
                seen.add(tid)
    if len({r["video_id"] for r in records}) > 1:
        e.append("detections: mezcla de video_id")
    if metadata is not None:
        e += _check_against_metadata(records, metadata, "detections")
    return e


def _check_against_metadata(records: list[dict], metadata: dict, label: str) -> list[str]:
    e: list[str] = []
    fps = metadata["source"]["fps"]
    an = metadata["analysis"]
    expected = list(
        analysed_frame_ids(metadata["source"]["frame_count"], an["frame_stride"], an["start_frame"], an["end_frame"])
    )
    got = [r["frame_id"] for r in records]
    if records and records[0]["video_id"] != metadata["video_id"]:
        e.append(f"{label}: video_id difiere del de los metadatos")
    if got != expected:
        missing = len(set(expected) - set(got))
        extra = len(set(got) - set(expected))
        e.append(f"{label}: los fotogramas no coinciden con el muestreo declarado (faltan {missing}, sobran {extra})")
    for r in records:
        if r["timestamp_ms"] != frame_to_timestamp_ms(r["frame_id"], fps):
            e.append(f"{label}: timestamp_ms incoherente con frame_id/fps en frame {r['frame_id']}")
            break
    return e


def _check_occupancy(records: list[dict], metadata: dict | None) -> list[str]:
    e: list[str] = _check_monotonic(records, "occupancy")
    for r in records:
        fid = r["frame_id"]
        owner: dict[int, int] = {}
        occupied = 0
        for t in r["tables"]:
            st, tid = t["status"], t["table_id"]
            if st in OCCUPIED_STATUSES:
                occupied += 1
            if st == "free" and (t["people_count"] != 0 or t["session_id"] is not None):
                e.append(f"frame {fid} mesa {tid}: 'free' exige people_count=0 y session_id=null")
            if st == "possible_occupancy" and (t["people_count"] != 0 or t["session_id"] is not None):
                e.append(f"frame {fid} mesa {tid}: 'possible_occupancy' aún no tiene cliente confirmado ni sesión")
            if st == "occupied" and (t["people_count"] < 1 or t["session_id"] is None):
                e.append(f"frame {fid} mesa {tid}: 'occupied' exige people_count>=1 y session_id")
            if st == "possible_release" and t["session_id"] is None:
                e.append(f"frame {fid} mesa {tid}: 'possible_release' mantiene la sesión abierta (session_id)")
            for trk in t["track_ids"]:
                if trk in owner:
                    e.append(f"frame {fid}: track {trk} asignado a mesas {owner[trk]} y {tid}")
                owner[trk] = tid
        rest = r["restaurant"]
        if rest["tables_total"] != len(r["tables"]):
            e.append(f"frame {fid}: restaurant.tables_total != nº de mesas")
        if rest["tables_occupied"] != occupied:
            e.append(f"frame {fid}: restaurant.tables_occupied incoherente con los estados")
        if rest["people_unassigned"] + rest["people_at_tables"] > rest["people_visible"]:
            e.append(f"frame {fid}: personas asignadas + sin asignar > visibles")
        if rest["tables_total"] and abs(rest["occupancy_ratio"] - occupied / rest["tables_total"]) > 1e-3:
            e.append(f"frame {fid}: occupancy_ratio incoherente")
    if metadata is not None:
        e += _check_against_metadata(records, metadata, "occupancy")
    return e


def _check_sessions(records: list[dict], _metadata: dict | None) -> list[str]:
    e: list[str] = []
    by_table: dict[int, list[dict]] = {}
    ids: set[str] = set()
    for s in records:
        sid = s["session_id"]
        if sid in ids:
            e.append(f"session_id duplicado: {sid}")
        ids.add(sid)
        if not sid.startswith(f"{s['video_id']}-T{s['table_id']}-S"):
            e.append(f"{sid}: session_id incoherente con video_id/table_id")
        if s["end_ms"] < s["start_ms"]:
            e.append(f"{sid}: end_ms < start_ms")
        if s["duration_ms"] != s["end_ms"] - s["start_ms"]:
            e.append(f"{sid}: duration_ms != end_ms - start_ms")
        tl = s["people"]["timeline"]
        if [p["timestamp_ms"] for p in tl] != sorted(p["timestamp_ms"] for p in tl):
            e.append(f"{sid}: timeline no ordenado")
        if tl and (tl[0]["timestamp_ms"] < s["start_ms"] or tl[-1]["timestamp_ms"] > s["end_ms"]):
            e.append(f"{sid}: timeline fuera de la sesión")
        if tl and s["people"]["max"] != max(p["count"] for p in tl):
            e.append(f"{sid}: people.max != máximo de la timeline")
        by_table.setdefault(s["table_id"], []).append(s)
    for tid, lst in by_table.items():
        lst.sort(key=lambda x: x["start_ms"])
        for a, b in zip(lst, lst[1:]):
            if b["start_ms"] < a["end_ms"]:
                e.append(f"mesa {tid}: sesiones solapadas {a['session_id']} y {b['session_id']}")
    return e


def _check_stats(doc: dict) -> list[str]:
    e: list[str] = []
    w = doc["analysis_window"]
    if w["duration_ms"] != w["end_ms"] - w["start_ms"]:
        e.append("analysis_window.duration_ms != end_ms - start_ms")
    bins = doc["timeseries"]["bins"]
    for a, b in zip(bins, bins[1:]):
        if b["start_ms"] != a["end_ms"]:
            e.append("timeseries.bins no contiguos")
            break
    ids = [t["table_id"] for t in doc["tables"]]
    if len(ids) != len(set(ids)):
        e.append("tables: table_id duplicados")
    if doc["restaurant"]["tables_total"] != len(doc["tables"]):
        e.append("restaurant.tables_total != nº de mesas")
    pk = doc["peak_analysis"]
    if not pk["available"] and (pk["highest"] is not None or pk["lowest"] is not None):
        e.append("peak_analysis.available=false pero hay periodos informados")
    if pk["available"] and (pk["highest"] is None or pk["lowest"] is None):
        e.append("peak_analysis.available=true pero faltan periodos")
    if pk["available"] and w["duration_ms"] < pk.get("min_duration_ms", 0):
        e.append("peak_analysis.available=true con ventana menor que min_duration_ms")
    return e


def _check_ground_truth(doc: dict) -> list[str]:
    e: list[str] = []
    ids = [t["table_id"] for t in doc["tables"]]
    if len(ids) != len(set(ids)):
        e.append("table_id duplicados")
    for t in doc["tables"]:
        iv = sorted(t["intervals"], key=lambda x: x["start_ms"])
        for i in iv:
            if i["end_ms"] <= i["start_ms"]:
                e.append(f"mesa {t['table_id']}: intervalo vacío o invertido {i['start_ms']}-{i['end_ms']}")
            if i["state"] == "free" and i["people_count"] != 0:
                e.append(f"mesa {t['table_id']}: 'free' con people_count != 0")
            if i["state"] == "occupied" and i["people_count"] < 1:
                e.append(f"mesa {t['table_id']}: 'occupied' con people_count < 1")
        for a, b in zip(iv, iv[1:]):
            if b["start_ms"] < a["end_ms"]:
                e.append(f"mesa {t['table_id']}: intervalos solapados")
    return e


# --------------------------------------------------------------------------- API pública
def validate_document(kind: str, doc: Any, metadata: dict | None = None) -> list[str]:
    """Valida un documento ya cargado. Para kinds JSONL pasa la LISTA de registros."""
    if KINDS[kind][1] == "jsonl":
        errors: list[str] = []
        for i, rec in enumerate(doc):
            errors += [f"línea {i + 1}: {m}" for m in schema_errors(kind, rec)]
            if len(errors) > 50:
                return errors + ["… demasiados errores, se omite el resto"]
        if errors:
            return errors
    else:
        errors = schema_errors(kind, doc)
        if errors:
            return errors
    semantic = {
        "video_metadata": lambda: _check_video_metadata(doc),
        "tables_config": lambda: _check_tables_config(doc),
        "detections": lambda: _check_detections(doc, metadata),
        "occupancy": lambda: _check_occupancy(doc, metadata),
        "sessions": lambda: _check_sessions(doc, metadata),
        "stats": lambda: _check_stats(doc),
        "ground_truth_tables": lambda: _check_ground_truth(doc),
    }
    return semantic[kind]() if kind in semantic else []


def validate_file(kind: str, path: str | Path, metadata: dict | None = None) -> list[str]:
    """Valida un fichero en disco; devuelve la lista de errores (vacía = válido)."""
    path = Path(path)
    try:
        if KINDS[kind][1] == "jsonl":
            doc: Any = _read_jsonl(path)
        else:
            doc = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        return [f"no se pudo leer {path}: {exc}"]
    return validate_document(kind, doc, metadata)


def validate_directory(directory: str | Path) -> dict[str, list[str]]:
    """Valida todos los ficheros de contrato presentes en un directorio de grabación."""
    directory = Path(directory)
    metadata = None
    meta_path = directory / "video_metadata.json"
    if meta_path.exists():
        metadata = json.loads(meta_path.read_text(encoding="utf-8"))
    results: dict[str, list[str]] = {}
    for name, kind in FILENAMES.items():
        p = directory / name
        if p.exists():
            results[name] = validate_file(kind, p, metadata)
    det, occ = directory / "detections.jsonl", directory / "occupancy.jsonl"
    if det.exists() and occ.exists():
        d_ids = [r["frame_id"] for r in _read_jsonl(det)]
        o_ids = [r["frame_id"] for r in _read_jsonl(occ)]
        results["occupancy<->detections"] = [] if d_ids == o_ids else ["occupancy.jsonl no cubre los mismos fotogramas que detections.jsonl"]
    return results


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Valida ficheros de contrato RestaurantVision.")
    ap.add_argument("kind", nargs="?", choices=sorted(KINDS), help="tipo de contrato")
    ap.add_argument("path", nargs="?", help="fichero a validar")
    ap.add_argument("--metadata", help="video_metadata.json para comprobaciones cruzadas")
    ap.add_argument("--dir", help="validar todos los ficheros conocidos de un directorio")
    args = ap.parse_args(argv)

    if args.dir:
        results = validate_directory(args.dir)
        if not results:
            print(f"No se encontraron ficheros de contrato en {args.dir}")
            return 2
    elif args.kind and args.path:
        meta = json.loads(Path(args.metadata).read_text(encoding="utf-8")) if args.metadata else None
        results = {args.path: validate_file(args.kind, args.path, meta)}
    else:
        ap.error("indica 'kind path' o --dir")
        return 2

    bad = 0
    for name, errs in results.items():
        if errs:
            bad += 1
            print(f"[FALLO] {name}")
            for m in errs[:20]:
                print(f"   - {m}")
        else:
            print(f"[ OK  ] {name}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
