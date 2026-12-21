#!/usr/bin/env python
"""Generador determinista de fixtures simulados de RestaurantVision.

Produce, para cada escenario de ``SCENARIOS``, un directorio con ficheros que
cumplen los contratos de ``contracts/``:

    video_metadata.json        (C1)  metadatos de un vídeo inexistente (sintético)
    tables.json                (C2)  geometría de 4 mesas
    detections.jsonl           (C3)  detecciones simuladas con ruido, pérdidas y fantasmas
    detections.manifest.json   (C4)
    ground_truth_tables.json   (C8)  verdad por construcción del escenario
    occupancy.jsonl            (C5)  MOCK de la salida de Analytics (ver advertencia)
    sessions.jsonl             (C6)  MOCK
    stats.json                 (C7)  MOCK
    expected.json                    aserciones de alto nivel para los tests de Analytics

ADVERTENCIA: occupancy/sessions/stats son MOCKS derivados con un modelo de
referencia deliberadamente simple. Sirven para desarrollar el dashboard y las
pruebas de contrato; NO son la implementación de Analytics ni su especificación
algorítmica. Analytics se valida contra ``expected.json`` y ground_truth, con
tolerancias, nunca byte a byte contra estos mocks.

Uso (solo biblioteca estándar + el paquete ``contracts``)::

    python data/fixtures/generate_fixtures.py            # regenera todo
    python data/fixtures/generate_fixtures.py S03_group_table
"""

from __future__ import annotations

import json
import math
import random
import sys
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from contracts.timebase import analysed_frame_ids, frame_to_timestamp_ms  # noqa: E402

# ------------------------------------------------------------------ parámetros globales
FPS = 25
STRIDE = 5
W, H = 1280, 720
STEP_MS = int(round(1000 * STRIDE / FPS))  # 200 ms entre fotogramas analizados
SCHEMA = "1.0"
GENERATED_AT = "2026-01-01T00:00:00Z"  # fijo para que la generación sea reproducible
SPEED = 0.10  # velocidad de paseo en unidades normalizadas / s
INF = 10**12

# Parámetros del MODELO DE REFERENCIA de los mocks (no son los de Analytics).
MOCK_T_OCC_MS = 5_000
MOCK_T_FREE_MS = 10_000
MOCK_T_COUNT_MS = 3_000
MOCK_CONF = 0.5
MOCK_SPEED_MAX = 0.012  # desplazamiento máx. del ancla entre fotogramas analizados para considerar "quieto"
MOCK_GAP_MS = 2_000  # huecos de detección más cortos que esto no cambian el estado
PEAK_MIN_DURATION_MS = 1_800_000
BIN_MS = 10_000

ENTRANCE = (0.90, 0.97)

# ------------------------------------------------------------------ geometría
TABLE_CENTER = {1: (0.22, 0.40), 2: (0.50, 0.40), 3: (0.22, 0.70), 4: (0.55, 0.72)}
TABLE_SCALE = {1: 0.8, 2: 0.8, 3: 1.0, 4: 1.0}


def _clip(v: float) -> float:
    return max(0.0, min(1.0, v))


def table_polygon(tid: int) -> list[list[float]]:
    cx, cy = TABLE_CENTER[tid]
    s = TABLE_SCALE[tid]
    hw, hh = 0.07 * s, 0.04 * s
    return [
        [cx - hw * 0.9, cy - hh], [cx + hw * 0.9, cy - hh],
        [cx + hw, cy + hh], [cx - hw, cy + hh],
    ]


def seat_anchor(tid: int, seat: int) -> tuple[float, float]:
    """Punto donde cae el punto inferior central de la bbox de una persona sentada."""
    cx, cy = TABLE_CENTER[tid]
    s = TABLE_SCALE[tid]
    hw, hh = 0.07 * s, 0.04 * s
    return {
        1: (cx - hw - 0.03 * s, cy + 0.03 * s),
        2: (cx + hw + 0.03 * s, cy + 0.03 * s),
        3: (cx, cy - 0.005),
        4: (cx, cy + hh + 0.07 * s),
    }[seat]


def seat_zone(tid: int, seat: int) -> list[list[float]]:
    ax, ay = seat_anchor(tid, seat)
    s = TABLE_SCALE[tid]
    hx, hy = 0.035 * s, 0.04 * s
    return [[_clip(ax - hx), _clip(ay - hy)], [_clip(ax + hx), _clip(ay - hy)],
            [_clip(ax + hx), _clip(ay + hy)], [_clip(ax - hx), _clip(ay + hy)]]


def tables_config(video_id: str) -> dict:
    return {
        "schema_version": SCHEMA,
        "video_id": video_id,
        "reference_frame": {"frame_id": 0, "width": W, "height": H, "image_path": None},
        "tables": [
            {
                "table_id": tid,
                "label": f"Mesa {tid}",
                "capacity": 4,
                "table_polygon": [[round(x, 4), round(y, 4)] for x, y in table_polygon(tid)],
                "seat_zones": [
                    {"seat_id": k, "polygon": [[round(x, 4), round(y, 4)] for x, y in seat_zone(tid, k)]}
                    for k in (1, 2, 3, 4)
                ],
            }
            for tid in TABLE_CENTER
        ],
        "exclusion_zones": [
            {"zone_id": 1, "kind": "entrance", "polygon": [[0.82, 0.88], [1.0, 0.88], [1.0, 1.0], [0.82, 1.0]]},
            {"zone_id": 2, "kind": "staff_area", "polygon": [[0.78, 0.18], [1.0, 0.18], [1.0, 0.45], [0.78, 0.45]]},
        ],
        "created_by": "fixture_generator",
    }


def point_in_polygon(x: float, y: float, poly: list[list[float]]) -> bool:
    inside = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            inside = not inside
    return inside


def person_height(y_bottom: float) -> float:
    """Altura normalizada de una persona de pie cuyo punto inferior está en y."""
    return 0.17 + 0.30 * (y_bottom - 0.35)


# ------------------------------------------------------------------ modelo de escenario
@dataclass
class Person:
    pid: int
    path: list[tuple[float, float, float]]  # (t_ms, x, y) del punto inferior central
    sit_windows: list[tuple[float, float]] = field(default_factory=list)  # tramos sentado (t_ini, t_fin)
    table: int | None = None
    seat: int | None = None
    visible_from: float = 0
    visible_to: float = INF
    hidden: list[tuple[float, float]] = field(default_factory=list)  # oclusión: no se detecta
    dropout: float = 0.0  # probabilidad de pérdida aleatoria por fotograma
    id_switches: list[tuple[float, int]] = field(default_factory=list)  # (t_ms, nuevo track_id)

    def track_id(self, t: float) -> int:
        tid = self.pid
        for t0, new in sorted(self.id_switches):
            if t >= t0:
                tid = new
        return tid

    def position(self, t: float) -> tuple[float, float]:
        p = self.path
        if t <= p[0][0]:
            return p[0][1], p[0][2]
        for (t0, x0, y0), (t1, x1, y1) in zip(p, p[1:]):
            if t <= t1:
                a = 0.0 if t1 == t0 else (t - t0) / (t1 - t0)
                return x0 + a * (x1 - x0), y0 + a * (y1 - y0)
        return p[-1][1], p[-1][2]

    def height_factor(self, t: float) -> float:
        """1.0 de pie/caminando, 0.78 sentado (con transición de 1 s)."""
        f = 1.0
        for a, b in self.sit_windows:
            ramp_in = max(0.0, min(1.0, (t - (a - 1000)) / 1000))
            ramp_out = max(0.0, min(1.0, (t - b) / 1000)) if b < INF else 0.0
            f = min(f, 1.0 - 0.22 * ramp_in * (1.0 - ramp_out))
        return f

    def is_seated(self, t: float) -> bool:
        return any(a <= t < b for a, b in self.sit_windows)


def _walk(points: list[tuple[float, float]], t0: float, speed: float = SPEED,
          pauses: dict[int, float] | None = None) -> list[tuple[float, float, float]]:
    path = [(t0, *points[0])]
    t = t0
    if pauses and 0 in pauses:
        t += pauses[0]
        path.append((t, *points[0]))
    for i in range(1, len(points)):
        d = math.dist(points[i - 1], points[i])
        t += d / speed * 1000
        path.append((t, *points[i]))
        if pauses and i in pauses:
            t += pauses[i]
            path.append((t, *points[i]))
    return path


def sitter(pid: int, table: int, seat: int, sit_ms: float, leave_ms: float | None = None, **kw) -> Person:
    """Cliente que llega (o ya está sentado si sit_ms == 0) y opcionalmente se va."""
    ax, ay = seat_anchor(table, seat)
    if sit_ms > 0:
        d = math.dist(ENTRANCE, (ax, ay))
        path = [(sit_ms - d / SPEED * 1000, *ENTRANCE), (sit_ms, ax, ay)]
        vis_from = max(0.0, sit_ms - d / SPEED * 1000)
    else:
        path, vis_from = [(0, ax, ay)], 0.0
    vis_to = INF
    if leave_ms is not None:
        d = math.dist((ax, ay), ENTRANCE)
        path += [(leave_ms, ax, ay), (leave_ms + d / SPEED * 1000, *ENTRANCE)]
        vis_to = leave_ms + d / SPEED * 1000
    return Person(pid, path, sit_windows=[(sit_ms, leave_ms if leave_ms is not None else INF)],
                  table=table, seat=seat, visible_from=vis_from, visible_to=vis_to, **kw)


def walker(pid: int, points: list[tuple[float, float]], t0_ms: float, speed: float = SPEED,
           pauses: dict[int, float] | None = None, **kw) -> Person:
    path = _walk(points, t0_ms, speed, pauses)
    return Person(pid, path, visible_from=t0_ms, visible_to=path[-1][0], **kw)


@dataclass
class Scenario:
    sid: str
    description: str
    duration_s: int
    seed: int
    persons: list[Person]
    difficulty: str = "easy"
    ghosts: list[tuple[float, float, tuple[float, float], float]] = field(default_factory=list)  # (t0,t1,(x,y),conf)
    error_frames: set[int] = field(default_factory=set)  # frame_id con frame_status=error
    with_posture: bool = False
    notes: list[str] = field(default_factory=list)


def build_scenarios() -> list[Scenario]:
    S: list[Scenario] = []
    S.append(Scenario("S01_empty_restaurant", "Restaurante vacío: no debe haber ocupación ni sesiones.", 45, 101, []))

    S.append(Scenario("S02_one_client", "Un cliente entra, se sienta en la mesa 1 y se marcha.", 90, 102,
                      [sitter(1, 1, 1, 10_000, 70_000)]))

    S.append(Scenario(
        "S03_group_table", "Grupo de 4 en la mesa 2; llegan escalonados y uno se va antes (4→3).", 100, 103,
        [sitter(1, 2, 1, 8_000), sitter(2, 2, 2, 11_000), sitter(3, 2, 3, 14_000),
         sitter(4, 2, 4, 17_000, leave_ms=75_000)],
        notes=["El número de clientes cambia 1→2→3→4→3 durante una única sesión."]))

    S.append(Scenario(
        "S04_several_tables_occupied", "Varias mesas ocupadas a la vez (2, 3 y 1 clientes); la mesa 4 libre.", 120, 104,
        [sitter(1, 1, 1, 0), sitter(2, 1, 2, 0),
         sitter(3, 2, 1, 6_000), sitter(4, 2, 2, 8_000), sitter(5, 2, 3, 9_000),
         sitter(6, 3, 4, 15_000)],
        notes=["Mesas 1 y 2 ya ocupadas/casi desde el principio: la mesa 1 es una sesión con start_censored."]))

    S.append(Scenario(
        "S05_passersby_near_tables", "Tres personas caminan junto a las mesas sin sentarse: no debe haber ocupación.", 60, 105,
        [walker(1, [(0.04, 0.50), (0.96, 0.50)], 4_000, speed=0.07),
         walker(2, [(0.22, 0.92), (0.22, 0.55)], 10_000, speed=0.07),
         walker(3, [(0.60, 0.58), (0.35, 0.60), (0.04, 0.58)], 20_000, speed=0.06)],
        difficulty="medium",
        notes=["Cada persona permanece 1-3 s dentro de zonas de asiento."]))

    S.append(Scenario(
        "S06_person_enters_and_leaves", "Una persona entra, se sienta en la mesa 3 y sale. Incluye postura estimada.", 90, 106,
        [sitter(1, 3, 2, 15_000, 62_000)], with_posture=True))

    S.append(Scenario(
        "S07_temporary_occlusion", "Mesa 1 con 2 clientes; uno queda ocluido 8 s y su track cambia de ID al reaparecer.", 80, 107,
        [sitter(1, 1, 1, 0),
         sitter(2, 1, 2, 0, hidden=[(30_000, 38_000)], id_switches=[(38_000, 20)])],
        difficulty="medium",
        notes=["La mesa no debe liberarse. raw_people_count baja a 1 durante la oclusión; el track_id 2 pasa a 20."]))

    S.append(Scenario(
        "S08_detection_dropouts_and_ghosts",
        "Mesa 2 con 1 cliente y 30 % de pérdidas aleatorias; falsos positivos aislados en la mesa 3; 2 fotogramas con error.",
        80, 108,
        [sitter(1, 2, 1, 0, dropout=0.30)],
        difficulty="hard",
        ghosts=[(20_000, 20_400, (0.22, 0.70), 0.42), (41_000, 41_200, (0.19, 0.725), 0.38),
                (55_000, 55_600, (0.22, 0.695), 0.47)],
        error_frames={500, 505},
        notes=["Los fantasmas (conf 0.38-0.47) están por debajo del umbral habitual 0.5 y duran <1 s.",
               "Los fotogramas 500 y 505 tienen frame_status=error: no son evidencia de ausencia."]))

    S.append(Scenario("S09_table_free_to_occupied", "La mesa 4 está libre y pasa a ocupada por 2 clientes (sesión sin fin dentro del vídeo).", 80, 109,
                      [sitter(1, 4, 1, 30_000), sitter(2, 4, 2, 33_000)]))

    S.append(Scenario("S10_table_occupied_to_free", "La mesa 1 está ocupada al inicio (sesión que empieza antes del vídeo) y queda libre.", 80, 110,
                      [sitter(1, 1, 1, 0, 50_000), sitter(2, 1, 2, 0, 52_000)]))

    S.append(Scenario(
        "S11_waiter_service_route",
        "Un camarero hace una ronda deteniéndose 4 s junto a las mesas vacías 2 y 3 y pasando por la 1 (2 clientes).", 100, 111,
        [sitter(1, 1, 1, 0), sitter(2, 1, 2, 0),
         walker(3, [(0.86, 0.30), (0.585, 0.43), (0.30, 0.72), (0.22, 0.66), (0.10, 0.50), (0.86, 0.30)], 10_000,
                speed=0.12, pauses={1: 4_000, 2: 4_000})],
        difficulty="hard",
        notes=["CASO DIFÍCIL conocido: un camarero parado ~4 s junto a una mesa vacía se parece a un cliente.",
               "Con una confirmación de ocupación ≥ 5 s las mesas 2 y 3 no deben ocuparse; el margen es pequeño y es un buen caso para evaluar el filtro de personas en tránsito."]))

    S.append(Scenario(
        "S12_temporary_stand_up", "Mesa 3 con 2 clientes; uno se levanta y se ausenta ~30 s y vuelve (el número baja 2→1→2).", 100, 112,
        [sitter(1, 3, 1, 0),
         Person(2, [(0, *seat_anchor(3, 2)), (35_000, *seat_anchor(3, 2)), (38_000, 0.40, 0.80), (62_000, 0.40, 0.80),
                    (65_000, *seat_anchor(3, 2))],
                sit_windows=[(0, 35_000), (65_000, INF)], table=3, seat=2)],
        with_posture=True, difficulty="medium",
        notes=["La mesa no debe cerrarse: 1 cliente sigue sentado. Truth: 2 clientes, 1 cliente (35-65 s), 2 clientes."]))
    return S


# ------------------------------------------------------------------ simulación de detecciones
def person_bbox(p: Person, t: float, rng: random.Random) -> tuple[list[float], tuple[float, float]]:
    x, y = p.position(t)
    x += rng.gauss(0, 0.002)
    y += rng.gauss(0, 0.002)
    h = person_height(y) * p.height_factor(t)
    w = 0.214 * person_height(y)  # el ancho no depende de estar sentado
    w *= 1.0 if p.height_factor(t) > 0.9 else 1.05
    return [_clip(x - w / 2), _clip(y - h), _clip(x + w / 2), _clip(y)], (x, y)


def simulate(sc: Scenario, video_id: str, frame_count: int) -> list[dict]:
    rng = random.Random(sc.seed)
    records = []
    for fid in analysed_frame_ids(frame_count, STRIDE, 0, None):
        t = frame_to_timestamp_ms(fid, FPS)
        rec = {"schema_version": SCHEMA, "video_id": video_id, "frame_id": fid, "timestamp_ms": t,
               "frame_status": "ok", "detections": []}
        if fid in sc.error_frames:
            rec["frame_status"] = "error"
            records.append(rec)
            continue
        for p in sc.persons:
            if not (p.visible_from <= t <= p.visible_to):
                continue
            if any(a <= t < b for a, b in p.hidden) or (t > 0 and rng.random() < p.dropout):
                continue
            box, (x, y) = person_bbox(p, t, rng)
            if box[2] - box[0] < 0.005 or box[3] - box[1] < 0.01:
                continue
            seated_far = p.is_seated(t) and p.seat == 3
            conf = max(0.5, min(0.99, rng.gauss(0.80 if seated_far else 0.87, 0.06)))
            det = {"track_id": p.track_id(t), "class": "person", "confidence": round(conf, 3),
                   "bbox": [round(v, 4) for v in box]}
            if sc.with_posture:
                seated = p.height_factor(t) < 0.9
                det["posture"] = "sitting" if seated else "standing"
                det["posture_confidence"] = round(max(0.5, min(0.99, rng.gauss(0.85, 0.07))), 3)
            rec["detections"].append(det)
        for i, (g0, g1, (gx, gy), gc) in enumerate(sc.ghosts):
            if g0 <= t < g1:
                h = person_height(gy) * 0.78
                w = 0.214 * person_height(gy)
                rec["detections"].append({
                    "track_id": 900 + i, "class": "person", "confidence": gc,
                    "bbox": [round(_clip(gx - w / 2), 4), round(_clip(gy - h), 4), round(_clip(gx + w / 2), 4), round(_clip(gy), 4)]})
        records.append(rec)
    return records


# ------------------------------------------------------------------ verdad (GT) por construcción
def truth_count(sc: Scenario, tid: int, t: float) -> int:
    return sum(1 for p in sc.persons if p.table == tid and p.is_seated(t))


def ground_truth(sc: Scenario, video_id: str, last_ts: int) -> dict:
    tables = []
    for tid in TABLE_CENTER:
        cuts = {0, last_ts}
        for p in sc.persons:
            if p.table == tid:
                for win in p.sit_windows:
                    for c in win:
                        if 0 < c < last_ts:
                            cuts.add(int(round(c)))
        cuts_sorted = sorted(cuts)
        intervals: list[dict] = []
        for a, b in zip(cuts_sorted, cuts_sorted[1:]):
            n = truth_count(sc, tid, (a + b) / 2)
            item = {"start_ms": a, "end_ms": b, "state": "occupied" if n else "free", "people_count": n}
            if intervals and intervals[-1]["people_count"] == n:
                intervals[-1]["end_ms"] = b
            else:
                intervals.append(item)
        tables.append({"table_id": tid, "intervals": intervals})
    samples = []
    for t in range(0, last_ts, 5_000):
        n = sum(1 for p in sc.persons if p.visible_from <= t <= p.visible_to)
        samples.append({"timestamp_ms": t, "count": n})
    return {
        "schema_version": SCHEMA, "video_id": video_id,
        "annotation": {"protocol_version": "fixture-1", "annotators": ["fixture_generator"],
                       "origin": "synthetic_fixture",
                       "notes": "Verdad conocida por construcción del escenario simulado."},
        "windows": [{"start_ms": 0, "end_ms": last_ts}],
        "tables": tables, "people_visible_samples": samples,
    }


def expected_checks(sc: Scenario, gt: dict, last_ts: int) -> dict:
    sessions = []
    free_all = []
    for t in gt["tables"]:
        occ = [i for i in t["intervals"] if i["state"] == "occupied"]
        if not occ:
            free_all.append(t["table_id"])
            continue
        start, end = occ[0]["start_ms"], occ[-1]["end_ms"]
        # fusiona huecos "occupied" separados por menos que la gracia del escenario (ausencia temporal)
        sessions.append({
            "table_id": t["table_id"], "start_ms": start, "end_ms": end,
            "start_censored": start == 0, "end_censored": end >= last_ts,
            "max_people": max(i["people_count"] for i in occ)})
    return {
        "scenario": sc.sid, "description": sc.description, "difficulty": sc.difficulty,
        "tolerance_ms": 15_000,
        "tolerance_note": "Analytics confirma con retraso: comparar inicio/fin de sesión con esta tolerancia.",
        "expected_sessions": sessions, "tables_free_throughout": free_all, "notes": sc.notes,
    }


# ------------------------------------------------------------------ MOCK de salidas de Analytics
def mock_analytics(sc: Scenario, video_id: str, det: list[dict], last_ts: int) -> tuple[list[dict], list[dict], dict]:
    zones = {tid: [seat_zone(tid, k) for k in (1, 2, 3, 4)] for tid in TABLE_CENTER}
    state = {tid: {"status": "free", "since": None, "cur": 0, "cand": 0, "cand_since": None,
                   "session": None, "n_sessions": 0, "zero_since": None} for tid in TABLE_CENTER}
    occ_records: list[dict] = []
    sessions: list[dict] = []
    prev: dict | None = None
    first_ts = det[0]["timestamp_ms"]
    last_pos: dict[int, tuple[float, float]] = {}

    def close(tid: int, end_ms: int, end_censored: bool) -> None:
        s = state[tid]["session"]
        s["end_ms"], s["end_censored"] = end_ms, end_censored
        s["duration_ms"] = end_ms - s["start_ms"]
        tl = s["people"]["timeline"]
        total = 0.0
        for i, p in enumerate(tl):
            nxt = tl[i + 1]["timestamp_ms"] if i + 1 < len(tl) else end_ms
            total += p["count"] * max(0, nxt - p["timestamp_ms"])
        s["people"]["mean"] = round(total / s["duration_ms"], 3) if s["duration_ms"] else float(tl[0]["count"])
        s["people"]["max"] = max(p["count"] for p in tl)
        s["track_ids"] = sorted(s["track_ids"])
        sessions.append(s)
        state[tid]["session"] = None

    for rec in det:
        t = rec["timestamp_ms"]
        if rec["frame_status"] == "error" and prev is not None:
            frozen = json.loads(json.dumps(prev))
            frozen.update({"frame_id": rec["frame_id"], "timestamp_ms": t, "evidence": "no_data"})
            occ_records.append(frozen)
            prev = frozen
            continue
        visible = [d for d in rec["detections"] if d["confidence"] >= MOCK_CONF]
        assigned: dict[int, list[dict]] = {tid: [] for tid in TABLE_CENTER}
        new_pos: dict[int, tuple[float, float]] = {}
        for d in visible:
            x1, y1, x2, y2 = d["bbox"]
            ax, ay = (x1 + x2) / 2, y2
            tk = d["track_id"]
            if tk is not None:
                new_pos[tk] = (ax, ay)
                if tk in last_pos and math.dist(last_pos[tk], (ax, ay)) > MOCK_SPEED_MAX:
                    continue  # persona en movimiento: no cuenta como cliente
            for tid, zs in zones.items():
                if any(point_in_polygon(ax, ay, z) for z in zs):
                    assigned[tid].append(d)
                    break
        last_pos = new_pos
        tables_out = []
        for tid in TABLE_CENTER:
            s = state[tid]
            raw = len(assigned[tid])
            # --- recuento estabilizado (candidato debe persistir MOCK_T_COUNT_MS)
            if raw != s["cand"]:
                s["cand"], s["cand_since"] = raw, t
            confirmed_change = s["cand"] != s["cur"] and t - s["cand_since"] >= MOCK_T_COUNT_MS
            # --- máquina de estados (los huecos < MOCK_GAP_MS se ignoran)
            if raw > 0:
                s["zero_since"] = None
            elif s["zero_since"] is None:
                s["zero_since"] = t
            gap = raw == 0 and t - s["zero_since"] >= MOCK_GAP_MS
            st = s["status"]
            if st == "free" and raw > 0:
                s["status"], s["since"] = "possible_occupancy", t
            elif st == "possible_occupancy":
                if gap:
                    s["status"], s["since"] = "free", None
                elif raw > 0 and t - s["since"] >= MOCK_T_OCC_MS:
                    s["n_sessions"] += 1
                    start_cens = s["since"] == first_ts
                    s["cur"] = max(1, raw)
                    s["session"] = {
                        "schema_version": SCHEMA, "video_id": video_id,
                        "session_id": f"{video_id}-T{tid}-S{s['n_sessions']}", "table_id": tid,
                        "start_ms": s["since"], "end_ms": s["since"], "duration_ms": 0,
                        "start_censored": start_cens, "end_censored": False,
                        "people": {"max": s["cur"], "mean": float(s["cur"]),
                                   "timeline": [{"timestamp_ms": s["since"], "count": s["cur"]}]},
                        "track_ids": []}
                    s["status"] = "occupied"
            elif st == "occupied":
                if gap:
                    s["status"], s["since"] = "possible_release", s["zero_since"]
                elif confirmed_change and s["cand"] >= 1:
                    s["cur"] = s["cand"]
                    s["session"]["people"]["timeline"].append({"timestamp_ms": t, "count": s["cur"]})
            elif st == "possible_release":
                if raw > 0:
                    s["status"], s["since"] = "occupied", None
                elif t - s["since"] >= MOCK_T_FREE_MS:
                    close(tid, s["since"], False)
                    s["status"], s["since"], s["cur"] = "free", None, 0
            if s["session"] is not None:
                s["session"]["track_ids"] = sorted(set(s["session"]["track_ids"]) |
                                                   {d["track_id"] for d in assigned[tid] if d["track_id"]})
            tables_out.append({
                "table_id": tid, "status": s["status"],
                "people_count": s["cur"] if s["status"] == "occupied" else 0,
                "raw_people_count": raw,
                "track_ids": sorted(d["track_id"] for d in assigned[tid] if d["track_id"] is not None),
                "session_id": s["session"]["session_id"] if s["session"] is not None else None})
        n_occ = sum(1 for tb in tables_out if tb["status"] in ("occupied", "possible_release"))
        at_tables = sum(len(tb["track_ids"]) for tb in tables_out if tb["status"] in ("occupied", "possible_release"))
        out = {"schema_version": SCHEMA, "video_id": video_id, "frame_id": rec["frame_id"], "timestamp_ms": t,
               "evidence": "ok",
               "restaurant": {"people_visible": len(visible), "people_at_tables": at_tables,
                              "people_unassigned": max(0, len(visible) - at_tables),
                              "tables_total": len(tables_out), "tables_occupied": n_occ,
                              "occupancy_ratio": round(n_occ / len(tables_out), 4)},
               "tables": tables_out}
        occ_records.append(out)
        prev = out

    for tid, s in state.items():
        if s["session"] is not None:  # sesión abierta al terminar la ventana
            close(tid, last_ts, True)
    sessions.sort(key=lambda x: (x["table_id"], x["start_ms"]))
    return occ_records, sessions, mock_stats(video_id, occ_records, sessions, last_ts)


def mock_stats(video_id: str, occ: list[dict], sessions: list[dict], last_ts: int) -> dict:
    n = len(occ)
    tids = sorted({t["table_id"] for r in occ for t in r["tables"]})
    per_table = []
    all_counts: list[int] = []
    people_time: dict[int, int] = {}
    for tid in tids:
        occ_frames = [r for r in occ if any(t["table_id"] == tid and t["status"] in ("occupied", "possible_release")
                                             for t in r["tables"])]
        ss = [s for s in sessions if s["table_id"] == tid]
        done = [s for s in ss if not s["start_censored"] and not s["end_censored"]]
        counts = [t["people_count"] for r in occ for t in r["tables"]
                  if t["table_id"] == tid and t["status"] == "occupied"]
        all_counts += counts
        for c in counts:
            people_time[c] = people_time.get(c, 0) + STEP_MS
        per_table.append({
            "table_id": tid, "occupied_time_ms": len(occ_frames) * STEP_MS,
            "occupancy_ratio": round(len(occ_frames) / n, 4), "sessions_count": len(ss),
            "sessions_completed": len(done),
            "mean_session_duration_ms": round(sum(s["duration_ms"] for s in done) / len(done), 1) if done else None,
            "mean_people_when_occupied": round(sum(counts) / len(counts), 3) if counts else None,
            "max_people": max((s["people"]["max"] for s in ss), default=0)})
    done_all = [s for s in sessions if not s["start_censored"] and not s["end_censored"]]
    bins = []
    for b0 in range(0, last_ts, BIN_MS):
        b1 = min(b0 + BIN_MS, last_ts)
        rows = [r for r in occ if b0 <= r["timestamp_ms"] < b1] or occ[-1:]
        tot = rows[0]["restaurant"]["tables_total"] or 1
        mo = sum(r["restaurant"]["tables_occupied"] for r in rows) / len(rows)
        bins.append({"start_ms": b0, "end_ms": b1, "tables_occupied_mean": round(mo, 3),
                     "occupancy_ratio": round(mo / tot, 4),
                     "people_visible_mean": round(sum(r["restaurant"]["people_visible"] for r in rows) / len(rows), 3)})
    window = last_ts - occ[0]["timestamp_ms"]
    caveats = [f"La ventana de análisis dura {window / 1000:.0f} s (< {PEAK_MIN_DURATION_MS // 60000} min): "
               "no se informan periodos de mayor/menor ocupación.",
               "Fixture simulado: los valores son un MOCK para desarrollar la interfaz."]
    if any(s["start_censored"] for s in sessions):
        caveats.append("Hay sesiones que empiezan antes del vídeo: su duración es una cota inferior.")
    if any(s["end_censored"] for s in sessions):
        caveats.append("Hay sesiones que continúan al terminar el vídeo: su duración es una cota inferior.")
    return {
        "schema_version": SCHEMA, "video_id": video_id,
        "analysis_window": {"start_ms": occ[0]["timestamp_ms"], "end_ms": last_ts, "duration_ms": window},
        "restaurant": {
            "tables_total": len(tids),
            "mean_occupancy_ratio": round(sum(r["restaurant"]["occupancy_ratio"] for r in occ) / n, 4),
            "max_people_visible": max(r["restaurant"]["people_visible"] for r in occ),
            "mean_people_visible": round(sum(r["restaurant"]["people_visible"] for r in occ) / n, 3),
            "sessions_total": len(sessions), "sessions_completed": len(done_all),
            "mean_session_duration_ms": round(sum(s["duration_ms"] for s in done_all) / len(done_all), 1) if done_all else None,
            "mean_people_per_occupied_table": round(sum(all_counts) / len(all_counts), 3) if all_counts else None,
            "turnover_sessions_per_table": round(len(done_all) / len(tids), 3)},
        "tables": per_table,
        "timeseries": {"bin_ms": BIN_MS, "bins": bins},
        "distribution": {"people_per_table_time": [{"people": k, "time_ms": v} for k, v in sorted(people_time.items()) if k >= 1]},
        "peak_analysis": {"available": False,
                          "reason": f"Ventana de {window / 1000:.0f} s < mínimo de {PEAK_MIN_DURATION_MS // 1000} s.",
                          "clock_time_available": False, "min_duration_ms": PEAK_MIN_DURATION_MS,
                          "highest": None, "lowest": None},
        "caveats": caveats, "generated_by": "fixture_generator (MOCK)", "config_digest": None}


# ------------------------------------------------------------------ escritura
def _dump(path: Path, obj: object) -> None:
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


def _dump_jsonl(path: Path, rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8", newline="\n") as fh:
        for r in rows:
            fh.write(json.dumps(r, separators=(",", ":"), ensure_ascii=False) + "\n")


def video_metadata(video_id: str, frame_count: int) -> dict:
    return {
        "schema_version": SCHEMA, "video_id": video_id,
        "source": {"path": f"data/videos/{video_id}.mp4", "fps": FPS, "frame_count": frame_count,
                   "width": W, "height": H, "duration_ms": int(round(frame_count * 1000 / FPS)),
                   "fps_is_constant": True, "codec": None, "sha256": None},
        "analysis": {"stream_path": f"data/videos/{video_id}.mp4", "stream_kind": "original",
                     "frame_stride": STRIDE, "start_frame": 0, "end_frame": None,
                     "preprocessing": {"profile_id": None, "steps": []}},
        "recording": {"camera_fixed": True, "recording_start_iso": None,
                      "notes": "Vídeo inexistente: fixture simulado."},
        "provenance": {"rights_basis": "synthetic_fixture", "licence": None, "source_url": None,
                       "contains_identifiable_people": False},
        "created_at": GENERATED_AT, "created_by": "fixture_generator"}


def manifest(video_id: str, n: int, errors: int) -> dict:
    return {
        "schema_version": SCHEMA, "video_id": video_id,
        "producer": {"name": "fixture_generator", "version": "1.0"},
        "model": {"name": "synthetic", "task": "synthetic", "weights_sha256": None},
        "tracker": {"name": "synthetic_ids", "params": {}},
        "parameters": {"confidence_threshold": 0.25, "frame_stride": STRIDE, "start_frame": 0, "end_frame": None},
        "run": {"analysed_frames": n, "error_frames": errors, "started_at": GENERATED_AT,
                "finished_at": GENERATED_AT, "processing_fps": None},
        "input": {"metadata_path": f"data/fixtures/{video_id}/video_metadata.json", "metadata_sha256": None}}


def generate(sc: Scenario, out_root: Path) -> None:
    video_id = sc.sid.lower()
    d = out_root / sc.sid
    d.mkdir(parents=True, exist_ok=True)
    frame_count = sc.duration_s * FPS
    det = simulate(sc, video_id, frame_count)
    # Cada fotograma analizado representa el intervalo [ts, ts + STEP_MS): la ventana termina al final del último.
    last_ts = det[-1]["timestamp_ms"] + STEP_MS
    gt = ground_truth(sc, video_id, last_ts)
    occ, sessions, stats = mock_analytics(sc, video_id, det, last_ts)

    meta = video_metadata(video_id, frame_count)
    meta["source"]["path"] = meta["analysis"]["stream_path"] = f"data/videos/{video_id}.mp4"
    _dump(d / "video_metadata.json", meta)
    _dump(d / "tables.json", tables_config(video_id))
    _dump_jsonl(d / "detections.jsonl", det)
    _dump(d / "detections.manifest.json", manifest(video_id, len(det), sum(r["frame_status"] == "error" for r in det)))
    _dump(d / "ground_truth_tables.json", gt)
    _dump_jsonl(d / "occupancy.jsonl", occ)
    _dump_jsonl(d / "sessions.jsonl", sessions)
    _dump(d / "stats.json", stats)
    _dump(d / "expected.json", expected_checks(sc, gt, last_ts))


def main(argv: list[str]) -> int:
    out_root = Path(__file__).resolve().parent
    wanted = set(argv)
    scenarios = [s for s in build_scenarios() if not wanted or s.sid in wanted]
    if not scenarios:
        print("Escenarios válidos:", ", ".join(s.sid for s in build_scenarios()))
        return 2
    for sc in scenarios:
        generate(sc, out_root)
        print(f"generado {sc.sid}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
