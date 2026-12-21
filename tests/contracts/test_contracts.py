"""Pruebas de contrato: los esquemas son válidos, los fixtures los cumplen y los
validadores rechazan datos incorrectos. Deben pasar SIEMPRE en la rama principal."""

from __future__ import annotations

import copy
import json
import sqlite3
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator

from contracts import timebase
from contracts.validate import (
    FILENAMES,
    KINDS,
    SCHEMA_DIR,
    validate_directory,
    validate_document,
    validate_file,
)

ROOT = Path(__file__).resolve().parents[2]
FIXTURES = sorted(p for p in (ROOT / "data" / "fixtures").glob("S*") if p.is_dir())


def _jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def _load(scenario: str, name: str):
    path = next(p for p in FIXTURES if p.name.startswith(scenario)) / name
    return _jsonl(path) if name.endswith(".jsonl") else json.loads(path.read_text(encoding="utf-8"))


# ---------------------------------------------------------------- esquemas
@pytest.mark.parametrize("path", sorted(SCHEMA_DIR.glob("*.schema.json")), ids=lambda p: p.name)
def test_schema_is_valid_draft_2020_12(path: Path):
    Draft202012Validator.check_schema(json.loads(path.read_text(encoding="utf-8")))


def test_every_kind_has_a_schema_and_a_filename():
    assert {v[0] for v in KINDS.values()} <= {p.name for p in SCHEMA_DIR.glob("*.schema.json")}
    assert set(FILENAMES.values()) == set(KINDS)


# ---------------------------------------------------------------- fixtures
def test_there_are_fixtures():
    assert len(FIXTURES) >= 12


@pytest.mark.parametrize("fixture", FIXTURES, ids=lambda p: p.name)
def test_fixture_directory_satisfies_all_contracts(fixture: Path):
    results = validate_directory(fixture)
    bad = {name: errs for name, errs in results.items() if errs}
    assert not bad, bad
    assert len(results) >= 8


@pytest.mark.parametrize("fixture", FIXTURES, ids=lambda p: p.name)
def test_mock_sessions_agree_with_expected_within_tolerance(fixture: Path):
    """Garantiza que los mocks del dashboard son coherentes con la verdad del escenario."""
    expected = json.loads((fixture / "expected.json").read_text(encoding="utf-8"))
    tol = expected["tolerance_ms"]
    sessions = _jsonl(fixture / "sessions.jsonl")
    assert {s["table_id"] for s in sessions} == {e["table_id"] for e in expected["expected_sessions"]}
    for exp in expected["expected_sessions"]:
        match = [s for s in sessions if s["table_id"] == exp["table_id"]]
        assert len(match) == 1
        s = match[0]
        assert abs(s["start_ms"] - exp["start_ms"]) <= tol
        assert abs(s["end_ms"] - exp["end_ms"]) <= tol
        assert s["start_censored"] == exp["start_censored"]
        assert s["end_censored"] == exp["end_censored"]
        assert s["people"]["max"] == exp["max_people"]


def test_detections_cover_every_analysed_frame_including_empty_ones():
    records = _load("S01", "detections.jsonl")
    assert records and all(r["detections"] == [] for r in records)
    meta = _load("S01", "video_metadata.json")
    n = len(list(timebase.analysed_frame_ids(meta["source"]["frame_count"], meta["analysis"]["frame_stride"])))
    assert len(records) == n


def test_error_frames_are_not_evidence_of_absence():
    det = _load("S08", "detections.jsonl")
    occ = _load("S08", "occupancy.jsonl")
    err = {r["frame_id"] for r in det if r["frame_status"] == "error"}
    assert err == {500, 505}
    assert {r["frame_id"] for r in occ if r.get("evidence") == "no_data"} == err


# ---------------------------------------------------------------- reglas negativas
def _first_with_detection(records):
    return next(r for r in records if r["detections"])


def test_rejects_bbox_out_of_range():
    recs = copy.deepcopy(_load("S02", "detections.jsonl"))
    _first_with_detection(recs)["detections"][0]["bbox"][2] = 1.2
    assert validate_document("detections", recs)


def test_rejects_bbox_with_swapped_corners():
    recs = copy.deepcopy(_load("S02", "detections.jsonl"))
    d = _first_with_detection(recs)["detections"][0]
    d["bbox"][0], d["bbox"][2] = d["bbox"][2], d["bbox"][0]
    assert any("orden inválido" in e for e in validate_document("detections", recs))


def test_rejects_other_class_and_non_positive_track_id():
    recs = copy.deepcopy(_load("S02", "detections.jsonl"))
    _first_with_detection(recs)["detections"][0]["class"] = "dog"
    assert validate_document("detections", recs)
    recs = copy.deepcopy(_load("S02", "detections.jsonl"))
    _first_with_detection(recs)["detections"][0]["track_id"] = 0
    assert validate_document("detections", recs)


def test_rejects_duplicate_track_id_in_one_frame():
    recs = copy.deepcopy(_load("S03", "detections.jsonl"))
    rec = next(r for r in recs if len(r["detections"]) >= 2)
    rec["detections"][1]["track_id"] = rec["detections"][0]["track_id"]
    assert any("repetido" in e for e in validate_document("detections", recs))


def test_rejects_non_monotonic_timestamps():
    recs = copy.deepcopy(_load("S02", "detections.jsonl"))
    recs[5]["timestamp_ms"] = recs[3]["timestamp_ms"]
    assert any("timestamp" in e for e in validate_document("detections", recs))


def test_rejects_missing_required_field_and_unknown_field():
    recs = copy.deepcopy(_load("S02", "detections.jsonl"))
    del recs[0]["frame_status"]
    assert validate_document("detections", recs)
    recs = copy.deepcopy(_load("S02", "detections.jsonl"))
    recs[0]["extra"] = 1
    assert validate_document("detections", recs)


def test_rejects_incompatible_major_version():
    meta = copy.deepcopy(_load("S02", "video_metadata.json"))
    meta["schema_version"] = "2.0"
    assert validate_document("video_metadata", meta)


def test_timestamp_must_match_frame_and_fps():
    meta = _load("S02", "video_metadata.json")
    recs = copy.deepcopy(_load("S02", "detections.jsonl"))
    recs[2]["timestamp_ms"] += 7
    assert any("timestamp_ms incoherente" in e for e in validate_document("detections", recs, meta))


def test_skipped_frames_must_follow_declared_stride():
    meta = _load("S02", "video_metadata.json")
    recs = copy.deepcopy(_load("S02", "detections.jsonl"))
    del recs[10]
    assert any("muestreo declarado" in e for e in validate_document("detections", recs, meta))


def test_tables_config_rejects_degenerate_polygon_and_duplicate_ids():
    cfg = copy.deepcopy(_load("S01", "tables.json"))
    cfg["tables"][0]["table_polygon"] = [[0.1, 0.1], [0.2, 0.2], [0.3, 0.3]]
    assert any("degenerado" in e for e in validate_document("tables_config", cfg))
    cfg = copy.deepcopy(_load("S01", "tables.json"))
    cfg["tables"][1]["table_id"] = cfg["tables"][0]["table_id"]
    assert any("duplicados" in e for e in validate_document("tables_config", cfg))


def test_occupancy_state_rules():
    recs = copy.deepcopy(_load("S02", "occupancy.jsonl"))
    rec = next(r for r in recs if r["tables"][0]["status"] == "occupied")
    rec["tables"][0]["session_id"] = None
    assert any("session_id" in e for e in validate_document("occupancy", recs))
    recs = copy.deepcopy(_load("S02", "occupancy.jsonl"))
    recs[0]["tables"][0]["people_count"] = 2  # 'free' con clientes
    assert any("free" in e for e in validate_document("occupancy", recs))


def test_occupancy_track_cannot_belong_to_two_tables():
    recs = copy.deepcopy(_load("S04", "occupancy.jsonl"))
    rec = next(r for r in recs if r["tables"][0]["track_ids"])
    rec["tables"][1]["track_ids"] = list(rec["tables"][0]["track_ids"])
    assert any("asignado a mesas" in e for e in validate_document("occupancy", recs))


def test_sessions_rules():
    sessions = copy.deepcopy(_load("S04", "sessions.jsonl"))
    sessions[0]["duration_ms"] += 1
    assert any("duration_ms" in e for e in validate_document("sessions", sessions))


def test_stats_peak_rules():
    stats = copy.deepcopy(_load("S02", "stats.json"))
    assert stats["peak_analysis"]["available"] is False
    stats["peak_analysis"]["available"] = True
    assert validate_document("stats", stats)


def test_ground_truth_rules():
    gt = copy.deepcopy(_load("S03", "ground_truth_tables.json"))
    gt["tables"][1]["intervals"][0]["end_ms"] = 10**9  # solapa con el siguiente
    assert validate_document("ground_truth_tables", gt)


def test_validate_file_reports_unreadable_input(tmp_path: Path):
    bad = tmp_path / "detections.jsonl"
    bad.write_text("{not json}\n", encoding="utf-8")
    errs = validate_file("detections", bad)
    assert errs and "JSON inválido" in errs[0]


# ---------------------------------------------------------------- base temporal
def test_timebase_rounding_is_half_up_and_language_independent():
    assert timebase.frame_to_timestamp_ms(0, 25) == 0
    assert timebase.frame_to_timestamp_ms(120, 25) == 4800
    assert timebase.frame_to_timestamp_ms(1, 30000 / 1001) == 33  # 33.37 ms
    assert timebase.frame_to_timestamp_ms(1, 8) == 125
    assert timebase.frame_to_timestamp_ms(1, 16) == 63  # 62.5 -> 63 (round() de Python daría 62)


def test_analysed_frame_ids_respects_stride_segment_and_end():
    assert list(timebase.analysed_frame_ids(100, 25)) == [0, 25, 50, 75]
    assert list(timebase.analysed_frame_ids(100, 10, start_frame=5, end_frame=30)) == [5, 15, 25]
    assert list(timebase.analysed_frame_ids(10, 3, end_frame=999)) == [0, 3, 6, 9]


# ---------------------------------------------------------------- SQLite
def test_sqlite_schema_executes_and_views_work():
    ddl = (ROOT / "contracts" / "sqlite" / "schema_v1.sql").read_text(encoding="utf-8")
    con = sqlite3.connect(":memory:")
    con.executescript(ddl)
    con.executescript(ddl)  # idempotente
    con.execute("INSERT INTO videos VALUES ('v_001', 25, 1280, 720, 60000, NULL, '2026-01-01T00:00:00Z')")
    con.execute("INSERT INTO runs (video_id, created_at, analytics_version, config_json, config_digest, window_start_ms, window_end_ms) "
                "VALUES ('v_001', '2026-01-01T00:00:00Z', '0.1', '{}', 'abc', 0, 60000)")
    con.execute("INSERT INTO sessions VALUES (1, 'v_001-T1-S1', 1, 1000, 31000, 30000, 0, 0, 2, 1.5)")
    con.execute("INSERT INTO sessions VALUES (1, 'v_001-T1-S2', 1, 40000, 60000, 20000, 0, 1, 2, 2.0)")
    con.execute("INSERT INTO occupancy_samples VALUES (1, 1, 0, 0, 'free', 0, 0)")
    con.execute("INSERT INTO occupancy_samples VALUES (1, 1, 5, 200, 'occupied', 1, 1)")
    row = con.execute("SELECT sessions_total, sessions_completed, mean_completed_duration_ms FROM v_run_summary").fetchone()
    assert row == (2, 1, 30000.0)
    assert con.execute("SELECT occupancy_ratio FROM v_table_occupancy").fetchone()[0] == 0.5
    with pytest.raises(sqlite3.IntegrityError):
        con.execute("INSERT INTO sessions VALUES (1, 'x', 1, 0, 10, 99, 0, 0, 1, 1.0)")  # duration_ms incoherente
