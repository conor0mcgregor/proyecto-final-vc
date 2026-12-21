-- Contrato C9 · Esquema SQLite de Analytics (analytics.sqlite), versión 1.
-- Productor: Occupancy & Analytics Service (INT3), único que ESCRIBE.
-- Consumidores: Dashboard (INT1), solo LECTURA y preferentemente a través de las vistas v_*.
-- Los cambios requieren migración documentada y aprobación de INT1 e INT3.
-- Todos los tiempos son milisegundos de VÍDEO (nunca tiempo de procesamiento).

PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS schema_info (
    key   TEXT PRIMARY KEY,
    value TEXT NOT NULL
);
INSERT OR IGNORE INTO schema_info (key, value) VALUES ('schema_version', '1.0');

CREATE TABLE IF NOT EXISTS videos (
    video_id             TEXT PRIMARY KEY,
    fps                  REAL    NOT NULL CHECK (fps > 0),
    width                INTEGER NOT NULL,
    height               INTEGER NOT NULL,
    duration_ms          INTEGER NOT NULL CHECK (duration_ms >= 0),
    recording_start_iso  TEXT,                -- NULL si no se conoce la hora real
    registered_at        TEXT NOT NULL        -- ISO 8601, momento del registro (no tiempo de vídeo)
);

-- Una ejecución de Analytics sobre un vídeo con una configuración concreta.
CREATE TABLE IF NOT EXISTS runs (
    run_id               INTEGER PRIMARY KEY AUTOINCREMENT,
    video_id             TEXT    NOT NULL REFERENCES videos(video_id) ON DELETE CASCADE,
    created_at           TEXT    NOT NULL,
    analytics_version    TEXT    NOT NULL,
    config_json          TEXT    NOT NULL,    -- parámetros de asociación y máquina de estados
    config_digest        TEXT    NOT NULL,
    detections_manifest_sha256 TEXT,
    window_start_ms      INTEGER NOT NULL,
    window_end_ms        INTEGER NOT NULL CHECK (window_end_ms >= window_start_ms),
    label                TEXT                 -- etiqueta libre de experimento, p. ej. "assoc=bottom_center,t_occ=5s"
);
CREATE INDEX IF NOT EXISTS idx_runs_video ON runs(video_id);

CREATE TABLE IF NOT EXISTS tables_cfg (
    run_id    INTEGER NOT NULL REFERENCES runs(run_id) ON DELETE CASCADE,
    table_id  INTEGER NOT NULL,
    label     TEXT,
    capacity  INTEGER NOT NULL CHECK (capacity >= 1),
    PRIMARY KEY (run_id, table_id)
);

-- Una fila por mesa y fotograma analizado (equivale a occupancy.jsonl).
CREATE TABLE IF NOT EXISTS occupancy_samples (
    run_id           INTEGER NOT NULL REFERENCES runs(run_id) ON DELETE CASCADE,
    table_id         INTEGER NOT NULL,
    frame_id         INTEGER NOT NULL,
    timestamp_ms     INTEGER NOT NULL CHECK (timestamp_ms >= 0),
    status           TEXT    NOT NULL CHECK (status IN ('free','possible_occupancy','occupied','possible_release')),
    people_count     INTEGER NOT NULL CHECK (people_count >= 0),
    raw_people_count INTEGER NOT NULL CHECK (raw_people_count >= 0),
    PRIMARY KEY (run_id, table_id, frame_id)
) WITHOUT ROWID;
CREATE INDEX IF NOT EXISTS idx_samples_time ON occupancy_samples(run_id, timestamp_ms);

-- Una fila por frame de restaurante (equivale a restaurant{} de occupancy.jsonl).
CREATE TABLE IF NOT EXISTS restaurant_samples (
    run_id            INTEGER NOT NULL REFERENCES runs(run_id) ON DELETE CASCADE,
    frame_id          INTEGER NOT NULL,
    timestamp_ms      INTEGER NOT NULL,
    people_visible    INTEGER NOT NULL CHECK (people_visible >= 0),
    people_at_tables  INTEGER NOT NULL CHECK (people_at_tables >= 0),
    tables_occupied   INTEGER NOT NULL CHECK (tables_occupied >= 0),
    tables_total      INTEGER NOT NULL CHECK (tables_total >= 0),
    PRIMARY KEY (run_id, frame_id)
) WITHOUT ROWID;

CREATE TABLE IF NOT EXISTS sessions (
    run_id          INTEGER NOT NULL REFERENCES runs(run_id) ON DELETE CASCADE,
    session_id      TEXT    NOT NULL,
    table_id        INTEGER NOT NULL,
    start_ms        INTEGER NOT NULL,
    end_ms          INTEGER NOT NULL,
    duration_ms     INTEGER NOT NULL CHECK (duration_ms = end_ms - start_ms),
    start_censored  INTEGER NOT NULL CHECK (start_censored IN (0,1)),
    end_censored    INTEGER NOT NULL CHECK (end_censored IN (0,1)),
    people_max      INTEGER NOT NULL,
    people_mean     REAL    NOT NULL,
    PRIMARY KEY (run_id, session_id)
) WITHOUT ROWID;
CREATE INDEX IF NOT EXISTS idx_sessions_table ON sessions(run_id, table_id);

-- stats.json completo de la ejecución (fuente de verdad para el dashboard).
CREATE TABLE IF NOT EXISTS run_stats (
    run_id      INTEGER PRIMARY KEY REFERENCES runs(run_id) ON DELETE CASCADE,
    stats_json  TEXT NOT NULL
);

-- ---------------------------------------------------------------- Vistas de lectura (API del dashboard)

-- Resumen por ejecución. Las medias de duración usan solo sesiones sin censura.
CREATE VIEW IF NOT EXISTS v_run_summary AS
SELECT r.run_id,
       r.video_id,
       r.label,
       r.created_at,
       (r.window_end_ms - r.window_start_ms)                                   AS window_ms,
       COUNT(s.session_id)                                                     AS sessions_total,
       SUM(CASE WHEN s.start_censored = 0 AND s.end_censored = 0 THEN 1 ELSE 0 END) AS sessions_completed,
       AVG(CASE WHEN s.start_censored = 0 AND s.end_censored = 0 THEN s.duration_ms END) AS mean_completed_duration_ms
FROM runs r
LEFT JOIN sessions s ON s.run_id = r.run_id
GROUP BY r.run_id;

-- Tiempo ocupado por mesa (estado occupied o possible_release), contado en fotogramas analizados.
CREATE VIEW IF NOT EXISTS v_table_occupancy AS
SELECT run_id,
       table_id,
       COUNT(*)                                                                   AS samples,
       SUM(CASE WHEN status IN ('occupied','possible_release') THEN 1 ELSE 0 END) AS occupied_samples,
       1.0 * SUM(CASE WHEN status IN ('occupied','possible_release') THEN 1 ELSE 0 END) / COUNT(*) AS occupancy_ratio
FROM occupancy_samples
GROUP BY run_id, table_id;
