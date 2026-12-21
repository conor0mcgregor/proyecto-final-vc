# 03 · Contratos e interfaces

Este documento es la **referencia vinculante** entre los tres servicios. Los esquemas ejecutables están en [`contracts/schemas/`](../contracts/schemas/); si este texto y un esquema se contradicen, hay un error que se corrige por el procedimiento del §10.

## 1. Principios

1. **Solo ficheros.** Los servicios intercambian ficheros con nombre y formato fijos. Nadie importa clases de otro servicio.
2. **Productor único.** Cada contrato tiene un único servicio que lo escribe (tabla del §5). Los demás solo lo leen.
3. **Validar a la entrada y a la salida.** Cada servicio valida lo que lee y lo que escribe con `contracts.validate`.
4. **Lector tolerante, escritor estricto.** Un lector ignora campos desconocidos que no necesite; un escritor produce exactamente el esquema vigente.
5. **Los mocks son datos reales con otro origen.** Los fixtures usan los mismos nombres y esquemas que las salidas reales.
6. **Tiempo de vídeo.** Ningún contrato contiene tiempos de procesamiento (excepto la procedencia en el manifest C4).

## 2. Convenciones

### 2.1 Tipos y unidades

| Concepto | Tipo | Unidad / rango |
|---|---|---|
| Tiempo (`timestamp_ms`, `start_ms`, `duration_ms`…) | entero ≥ 0 | milisegundos de **vídeo** desde el fotograma 0 del vídeo origen |
| `frame_id` | entero ≥ 0 | índice base 0 en el vídeo **origen** |
| Coordenadas (`bbox`, `polygon`, keypoints) | número | fracción **[0, 1]** del ancho (x) o alto (y) del fotograma completo |
| `confidence`, `ratio` | número | [0, 1] |
| `fps` | número > 0 | fotogramas por segundo nominales (CFR) |
| Rutas (`*_path`, `path`) | cadena | relativas a la raíz del repositorio, separador `/`, sin unidad de disco |
| Fechas (`created_at`, `recording_start_iso`) | cadena | ISO 8601 con zona horaria |

### 2.2 Sistema de coordenadas

Origen **arriba-izquierda**; `x` crece hacia la derecha; `y` crece hacia abajo. Una caja es `[x_min, y_min, x_max, y_max]` con `x_min < x_max` e `y_min < y_max`. Un polígono es una lista de `[x, y]` en orden, **sin repetir** el primer vértice al final. El punto ancla recomendado de una persona es `((x_min + x_max)/2, y_max)`.

### 2.3 Identificadores

| Id | Formato | Notas |
|---|---|---|
| `video_id` | `^[a-z0-9][a-z0-9_-]{2,63}$` | también nombre del directorio de salidas |
| `table_id` | entero ≥ 1 | único en `tables.json`; estable mientras viva la configuración |
| `seat_id` | entero ≥ 1 | único dentro de su mesa |
| `zone_id` | entero ≥ 1 | único en `exclusion_zones` |
| `track_id` | entero ≥ 1 | ver §2.4 |
| `session_id` | `<video_id>-T<mesa>-S<n>` | `n` desde 1 por mesa |

### 2.4 Alcance y duración de los `track_id`

- Son **temporales**: válidos solo **dentro de una ejecución** de Vision sobre un `video_id`. No sobreviven entre ejecuciones ni entre vídeos y **no identifican personas reales**.
- Son ≥ 1, **no se reutilizan** dentro de una ejecución y no se repiten dentro de un fotograma.
- Un mismo individuo puede tener **varios** `track_id` (cambio de ID tras una oclusión larga; fixture S07). Analytics **no** puede asumir que un id equivale a una persona.
- `track_id = null` significa «detección sin seguimiento» (p. ej. detector clásico o `tracker = null`).

### 2.5 Fotogramas sin detecciones, omitidos y erróneos

| Situación | Representación en `detections.jsonl` |
|---|---|
| Fotograma analizado, sin personas | Registro con `"detections": []` y `frame_status = "ok"` — **es evidencia de ausencia** |
| Fotograma **omitido** por `frame_stride` o fuera del segmento | **No aparece** — no es evidencia de nada |
| Fotograma que no pudo decodificarse o procesarse | Registro con `frame_status = "error"` y `detections = []` — **no es evidencia de ausencia**; Analytics congela estados |

Un `detections.jsonl` completo contiene **exactamente** los `frame_id` de `analysed_frame_ids()` (§3.2). El validador lo comprueba con `--metadata`.

## 3. Tiempo

### 3.1 Fórmula única

```
timestamp_ms = floor(frame_id · 1000 / fps + 0.5)         (contracts/timebase.py · frame_to_timestamp_ms)
```

Se usa `floor(x + 0.5)` (no `round`) para que sea idéntico en cualquier lenguaje. `fps` es el **nominal del origen** (C1 `source.fps`). Se asume FPS **constante**; VID-01 lo comprueba (`fps_is_constant`) y, si no lo es, VID-02 genera un flujo normalizado a CFR (`stream_kind = "prepared"`).

### 3.2 Fotogramas analizados

Se analizan los `f` con `start_frame ≤ f ≤ end_frame` y `(f − start_frame) mod frame_stride = 0` (`end_frame = null` → hasta el último). Cada fotograma analizado **representa el intervalo** `[ts, ts + Δ)` con `Δ = round(frame_stride·1000/fps)`. La **ventana de análisis** de Analytics es `[ts del primero, ts del último + Δ)`.

### 3.3 Flujo de análisis y vídeo preparado

C1 distingue el **origen** (`source`, referencia de numeración y de tiempo) del **flujo de análisis** (`analysis.stream_path`):

- `stream_kind = "original"`: Vision lee el vídeo origen.
- `stream_kind = "prepared"`: Vision lee `prepared.mp4`, que **debe** tener el **mismo nº de fotogramas y FPS** que el origen y el mismo aspect ratio (sin recortar, sin letterbox, sin rotar). Puede tener otra resolución (`analysis.width/height`).

Por eso `frame_id` y `timestamp_ms` significan lo mismo en los dos casos y las cajas normalizadas no cambian al redimensionar.

### 3.4 Horas reales

El contrato solo contiene tiempo de vídeo. La hora real de inicio, si se conoce, está en `recording.recording_start_iso`. Sin ella, **no se etiquetan horas punta** (§7.6).

## 4. Transformaciones de resolución y coordenadas

| De → a | Fórmula |
|---|---|
| normalizado → píxeles (flujo de ancho `W`, alto `H`) | `x_px = x · W`, `y_px = y · H` |
| píxeles → normalizado | `x = x_px / W`, `y = y_px / H` (recortar a [0, 1]) |
| YOLO `xyxy` (px) → C3 | `[x1/W, y1/H, x2/W, y2/H]` con `W×H` del fotograma que **entró al detector** (antes de cualquier *letterbox* interno) |
| Vídeo preparado ↔ origen | Idénticas: la normalización no depende de la resolución |

`tables.json` incluye `reference_frame` (`frame_id`, `width`, `height`) solo para el editor y para interpretar la imagen de referencia; los polígonos son normalizados y valen para cualquier resolución del mismo aspect ratio.

## 5. Resumen de contratos

<!-- BEGIN GENERATED:contracts -->
| ID | Contrato | Fichero | Formato | Productor | Consumidores | Esquema |
|---|---|---|---|---|---|---|
| C1 | VideoMetadata | `video_metadata.json` | JSON | VID (INT1) | CV, ANA, DASH | `contracts/schemas/video_metadata.schema.json` |
| C2 | TablesConfig | `tables.json` | JSON | VID (INT1) | ANA, DASH | `contracts/schemas/tables_config.schema.json` |
| C3 | DetectionsFrame | `detections.jsonl` | JSONL (1 línea por fotograma analizado) | CV (INT2) | ANA, DASH, evaluadores | `contracts/schemas/detections_frame.schema.json` |
| C4 | DetectionsManifest | `detections.manifest.json` | JSON | CV (INT2) | DASH, evaluadores | `contracts/schemas/detections_manifest.schema.json` |
| C5 | OccupancyFrame | `occupancy.jsonl` | JSONL (1 línea por fotograma analizado) | ANA (INT3) | DASH, evaluadores | `contracts/schemas/occupancy_frame.schema.json` |
| C6 | OccupancySession | `sessions.jsonl` | JSONL (1 línea por sesión) | ANA (INT3) | DASH, evaluadores | `contracts/schemas/session.schema.json` |
| C7 | Stats | `stats.json` | JSON | ANA (INT3) | DASH | `contracts/schemas/stats.schema.json` |
| C8 | GroundTruthTables | `ground_truth_tables.json` | JSON | GT (INT1) | ANA (evaluación) | `contracts/schemas/ground_truth_tables.schema.json` |
| C9 | AnalyticsSQLite | `analytics.sqlite` | SQLite (esquema v1) | ANA (INT3) | DASH | `contracts/sqlite/schema_v1.sql` |
<!-- END GENERATED:contracts -->

Los nombres de fichero se mantienen también en `data/fixtures/<escenario>/`. El vídeo preparado (`prepared.mp4`) se referencia desde C1 y no es un contrato aparte.

## 6. Contratos en detalle, con ejemplos reales

Los ejemplos son **extractos de los fixtures** de `data/fixtures/` (se regeneran con el script de documentación, por lo que siempre validan). Las reglas semánticas que **no** pueden expresarse en JSON Schema están en `contracts/validate.py`:

| Contrato | Reglas semánticas comprobadas |
|---|---|
| C1 | `fps_is_constant=false` ⇒ `prepared`; `start ≤ end < frame_count`; duración coherente con `frame_count/fps`; mismo aspect ratio |
| C2 | `table_id` y `seat_id` únicos; polígonos no degenerados; `seat_zones ≤ capacity` |
| C3 | cajas con `min < max`; `track_id` únicos por fotograma; `frame_id` y `timestamp_ms` estrictamente crecientes; `error` ⇒ sin detecciones; con C1: timestamps y fotogramas = muestreo declarado |
| C5 | `free` ⇒ 0 clientes y sin sesión; `occupied` ⇒ ≥ 1 cliente y sesión; un track en una sola mesa; contadores del restaurante coherentes; mismos fotogramas que C3 |
| C6 | `duration = end − start`; sin solapes por mesa; timeline ordenada y dentro de la sesión; `max` = máximo de la timeline |
| C7 | ventana, bins contiguos, ids únicos; `peak_analysis` coherente |
| C8 | intervalos sin solape; `free` ⇒ 0 personas |

<!-- BEGIN GENERATED:contract_examples -->
### C1 · VideoMetadata — `video_metadata.json`

Describe el vídeo origen y el flujo de fotogramas que Vision debe analizar (original o preparado, con stride y segmento).

Campos principales:

- video_id
- source{path, fps, frame_count, width, height, duration_ms, fps_is_constant}
- analysis{stream_path, stream_kind, frame_stride, start_frame, end_frame, preprocessing}
- recording{recording_start_iso}
- provenance{rights_basis}

Ejemplo (extracto real de `data/fixtures/S03_group_table/video_metadata.json`):

```json
{
  "schema_version": "1.0",
  "video_id": "s03_group_table",
  "source": {
    "path": "data/videos/s03_group_table.mp4",
    "fps": 25,
    "frame_count": 2500,
    "width": 1280,
    "height": 720,
    "duration_ms": 100000,
    "fps_is_constant": true,
    "codec": null,
    "sha256": null
  },
  "analysis": {
    "stream_path": "data/videos/s03_group_table.mp4",
    "stream_kind": "original",
    "frame_stride": 5,
    "start_frame": 0,
    "end_frame": null,
    "preprocessing": {
      "profile_id": null,
      "steps": []
    }
  },
  "recording": {
    "camera_fixed": true,
    "recording_start_iso": null,
    "notes": "Vídeo inexistente: fixture simulado."
  },
  "provenance": {
    "rights_basis": "synthetic_fixture",
    "licence": null,
    "source_url": null,
    "contains_identifiable_people": false
  },
  "created_at": "2026-01-01T00:00:00Z",
  "created_by": "fixture_generator"
}
```

### C2 · TablesConfig — `tables.json`

Geometría de mesas definida una vez sobre un fotograma de referencia: superficie, zonas de asiento y zonas de exclusión.

Campos principales:

- reference_frame{frame_id, width, height}
- tables[]{table_id, capacity, table_polygon, seat_zones[], association_margin}
- exclusion_zones[]{zone_id, kind, polygon}

Ejemplo (extracto real de `data/fixtures/S03_group_table/tables.json`):

```json
{
  "schema_version": "1.0",
  "video_id": "s03_group_table",
  "reference_frame": {
    "frame_id": 0,
    "width": 1280,
    "height": 720,
    "image_path": null
  },
  "tables": [
    {
      "table_id": 1,
      "label": "Mesa 1",
      "capacity": 4,
      "table_polygon": [
        [0.1696, 0.368],
        [0.2704, 0.368],
        [0.276, 0.432],
        [0.164, 0.432]
      ],
      "seat_zones": [
        {
          "seat_id": 1,
          "polygon": [
            [0.112, 0.392],
            [0.168, 0.392],
            [0.168, 0.456],
            [0.112, 0.456]
          ]
        }
      ]
    }
  ],
  "exclusion_zones": [
    {
      "zone_id": 1,
      "kind": "entrance",
      "polygon": [
        [0.82, 0.88],
        [1.0, 0.88],
        [1.0, 1.0],
        [0.82, 1.0]
      ]
    }
  ],
  "created_by": "fixture_generator"
}
```

### C3 · DetectionsFrame — `detections.jsonl`

Detecciones y tracks por fotograma analizado, incluidos los vacíos y los fotogramas con error. Cajas normalizadas [x_min, y_min, x_max, y_max].

Campos principales:

- frame_id
- timestamp_ms
- frame_status (ok|error)
- detections[]{track_id|null, class, confidence, bbox}
- posture/keypoints opcionales
- interpolated opcional

Ejemplo (extracto real de `data/fixtures/S03_group_table/detections.jsonl`):

```json
{
  "schema_version": "1.0",
  "video_id": "s03_group_table",
  "frame_id": 120,
  "timestamp_ms": 4800,
  "frame_status": "ok",
  "detections": [
    {
      "track_id": 1,
      "class": "person",
      "confidence": 0.827,
      "bbox": [
        0.6002,
        0.3993,
        0.6567,
        "… (+1)"
      ]
    },
    {
      "track_id": 2,
      "class": "person",
      "confidence": 0.832,
      "bbox": [
        0.8586,
        0.6024,
        0.9337,
        "… (+1)"
      ]
    }
  ]
}
```

### C4 · DetectionsManifest — `detections.manifest.json`

Procedencia y parámetros de una ejecución de detección y seguimiento.

Campos principales:

- producer{name, version}
- model{name, task}
- tracker{name, params}|null
- parameters{confidence_threshold, frame_stride…}
- run{analysed_frames, error_frames, tiempos}
- input{metadata_path}

Ejemplo (extracto real de `data/fixtures/S03_group_table/detections.manifest.json`):

```json
{
  "schema_version": "1.0",
  "video_id": "s03_group_table",
  "producer": {
    "name": "fixture_generator",
    "version": "1.0"
  },
  "model": {
    "name": "synthetic",
    "task": "synthetic",
    "weights_sha256": null
  },
  "tracker": {
    "name": "synthetic_ids",
    "params": {}
  },
  "parameters": {
    "confidence_threshold": 0.25,
    "frame_stride": 5,
    "start_frame": 0,
    "end_frame": null
  },
  "run": {
    "analysed_frames": 500,
    "error_frames": 0,
    "started_at": "2026-01-01T00:00:00Z",
    "finished_at": "2026-01-01T00:00:00Z",
    "processing_fps": null
  },
  "input": {
    "metadata_path": "data/fixtures/s03_group_table/video_metadata.json",
    "metadata_sha256": null
  }
}
```

### C5 · OccupancyFrame — `occupancy.jsonl`

Estado de cada mesa y resumen del restaurante en cada fotograma analizado. Mismos frame_id y timestamp_ms que C3.

Campos principales:

- evidence (ok|no_data)
- restaurant{people_visible, people_at_tables, tables_occupied, occupancy_ratio…}
- tables[]{table_id, status, people_count, raw_people_count, track_ids, session_id}

Ejemplo (extracto real de `data/fixtures/S03_group_table/occupancy.jsonl`):

```json
{
  "schema_version": "1.0",
  "video_id": "s03_group_table",
  "frame_id": 505,
  "timestamp_ms": 20200,
  "evidence": "ok",
  "restaurant": {
    "people_visible": 4,
    "people_at_tables": 4,
    "people_unassigned": 0,
    "tables_total": 4,
    "tables_occupied": 1,
    "occupancy_ratio": 0.25
  },
  "tables": [
    {
      "table_id": 2,
      "status": "occupied",
      "people_count": 4,
      "raw_people_count": 4,
      "track_ids": [
        1,
        2,
        3,
        "… (+1)"
      ],
      "session_id": "s03_group_table-T2-S1"
    },
    {
      "…": "otras mesas"
    }
  ]
}
```

### C6 · OccupancySession — `sessions.jsonl`

Periodos continuos de ocupación confirmada con censura en los extremos y timeline de recuentos.

Campos principales:

- session_id
- table_id
- start_ms
- end_ms
- duration_ms
- start_censored
- end_censored
- people{max, mean, timeline[]}

Ejemplo (extracto real de `data/fixtures/S03_group_table/sessions.jsonl`):

```json
{
  "schema_version": "1.0",
  "video_id": "s03_group_table",
  "session_id": "s03_group_table-T2-S1",
  "table_id": 2,
  "start_ms": 8200,
  "end_ms": 100000,
  "duration_ms": 91800,
  "start_censored": false,
  "end_censored": true,
  "people": {
    "max": 4,
    "mean": 3.501,
    "timeline": [
      {
        "timestamp_ms": 8200,
        "count": 2
      },
      {
        "timestamp_ms": 20200,
        "count": 4
      },
      {
        "timestamp_ms": 78200,
        "count": 3
      }
    ]
  },
  "track_ids": [
    1,
    2,
    3,
    "… (+1)"
  ]
}
```

### C7 · Stats — `stats.json`

Estadísticas en tiempo de vídeo con salvaguardas y avisos (caveats).

Campos principales:

- analysis_window
- restaurant{…}
- tables[]{…}
- timeseries{bin_ms, bins[]}
- distribution
- peak_analysis{available, reason}
- caveats[]

Ejemplo (extracto real de `data/fixtures/S04_several_tables_occupied/stats.json`):

```json
{
  "schema_version": "1.0",
  "video_id": "s04_several_tables_occupied",
  "analysis_window": {
    "start_ms": 0,
    "end_ms": 120000,
    "duration_ms": 120000
  },
  "restaurant": {
    "tables_total": 4,
    "mean_occupancy_ratio": 0.6742,
    "max_people_visible": 6,
    "mean_people_visible": 5.9,
    "sessions_total": 3,
    "sessions_completed": 0,
    "mean_session_duration_ms": null,
    "mean_people_per_occupied_table": 2.028,
    "turnover_sessions_per_table": 0.0
  },
  "tables": [
    {
      "table_id": 1,
      "occupied_time_ms": 115000,
      "occupancy_ratio": 0.9583,
      "sessions_count": 1,
      "sessions_completed": 0,
      "mean_session_duration_ms": null,
      "mean_people_when_occupied": 2.0,
      "max_people": 2
    }
  ],
  "timeseries": {
    "bin_ms": 10000,
    "bins": [
      {
        "start_ms": 0,
        "end_ms": 10000,
        "tables_occupied_mean": 0.5,
        "occupancy_ratio": 0.125,
        "people_visible_mean": 4.8
      },
      {
        "start_ms": 10000,
        "end_ms": 20000,
        "tables_occupied_mean": 1.88,
        "occupancy_ratio": 0.47,
        "people_visible_mean": 6.0
      }
    ]
  },
  "distribution": {
    "people_per_table_time": [
      {
        "people": 1,
        "time_ms": 99800
      },
      {
        "people": 2,
        "time_ms": 115000
      },
      "… (+1)"
    ]
  },
  "peak_analysis": {
    "available": false,
    "reason": "Ventana de 120 s < mínimo de 1800 s.",
    "clock_time_available": false,
    "min_duration_ms": 1800000,
    "highest": null,
    "lowest": null
  },
  "caveats": [
    "La ventana de análisis dura 120 s (< 30 min): no se informan periodos de mayor/menor ocupación.",
    "Fixture simulado: los valores son un MOCK para desarrollar la interfaz.",
    "… (+2)"
  ],
  "generated_by": "fixture_generator (MOCK)",
  "config_digest": null
}
```

### C8 · GroundTruthTables — `ground_truth_tables.json`

Verdad anotada por humanos: intervalos de estado y recuento por mesa y muestras de personas visibles.

Campos principales:

- annotation{protocol_version, annotators}
- windows[]
- tables[]{table_id, intervals[]{start_ms, end_ms, state, people_count}}
- people_visible_samples[]

Ejemplo (extracto real de `data/fixtures/S03_group_table/ground_truth_tables.json`):

```json
{
  "schema_version": "1.0",
  "video_id": "s03_group_table",
  "annotation": {
    "protocol_version": "fixture-1",
    "annotators": [
      "fixture_generator"
    ],
    "origin": "synthetic_fixture",
    "notes": "Verdad conocida por construcción del escenario simulado."
  },
  "windows": [
    {
      "start_ms": 0,
      "end_ms": 100000
    }
  ],
  "tables": [
    {
      "table_id": 2,
      "intervals": [
        {
          "start_ms": 0,
          "end_ms": 8000,
          "state": "free",
          "people_count": 0
        },
        {
          "start_ms": 8000,
          "end_ms": 11000,
          "state": "occupied",
          "people_count": 1
        },
        {
          "start_ms": 11000,
          "end_ms": 14000,
          "state": "occupied",
          "people_count": 2
        },
        {
          "start_ms": 14000,
          "end_ms": 17000,
          "state": "occupied",
          "people_count": 3
        },
        "… (+2)"
      ]
    }
  ],
  "people_visible_samples": [
    {
      "timestamp_ms": 0,
      "count": 0
    },
    {
      "timestamp_ms": 5000,
      "count": 2
    },
    {
      "timestamp_ms": 10000,
      "count": 3
    }
  ]
}
```

### C9 · AnalyticsSQLite — `analytics.sqlite`

Histórico por ejecución. Solo ANA escribe; el dashboard lee mediante las vistas v_*.

Campos principales:

- videos
- runs
- tables_cfg
- occupancy_samples
- restaurant_samples
- sessions
- run_stats
- v_run_summary
- v_table_occupancy

Ejemplo (extracto real de `data/fixtures/contracts/sqlite/schema_v1.sql`):

```sql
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
```
<!-- END GENERATED:contract_examples -->

### 6.1 Campos opcionales de C3: postura y pose

`posture` (`sitting` | `standing` | `unknown`), `posture_confidence`, `keypoints` (17 puntos COCO `[x, y, conf]`) e `interpolated` son **opcionales**. Un consumidor **no** puede exigirlos: si están ausentes, usa la estrategia por defecto. Solo se escriben si la tarea CV-09 demuestra que son fiables (P-05).

## 7. Definiciones formales de las estadísticas (`stats.json`)

Sea `N` el número de fotogramas analizados, `Δ` su duración nominal (§3.2) y `W` la ventana de análisis (`duration = N·Δ`). Una mesa está **ocupada** en un fotograma si su estado es `occupied` o `possible_release`.

| Magnitud | Definición |
|---|---|
| Mesas totales | número de mesas de `tables.json` |
| Mesas ocupadas / libres (en `f`) | `occupied(f)` = mesas ocupadas; `free(f) = total − occupied(f)` |
| % de ocupación (en `f`) | `occupied(f) / total` |
| `mean_occupancy_ratio` | media de `occupied(f)/total` sobre los `N` fotogramas |
| `people_visible` | detecciones con confianza ≥ `min_confidence` en `f`; `max` y media sobre `N` |
| `occupied_time_ms` (mesa) | `Δ ·` nº de fotogramas en que está ocupada |
| `occupancy_ratio` (mesa) | `occupied_time_ms / (N·Δ)` |
| `sessions_count` | sesiones que intersectan la ventana (incluye las censuradas) |
| `sessions_completed` | sesiones **sin censura en ningún extremo** |
| `mean_session_duration_ms` | media de `duration_ms` **solo** sobre sesiones completadas; `null` si no hay |
| `mean_people_when_occupied` (mesa) | media de `people_count` en los fotogramas con estado `occupied` |
| `mean_people_per_occupied_table` | igual, agregando todos los pares (mesa, fotograma) en estado `occupied` |
| `turnover_sessions_per_table` (rotación) | `sessions_completed / tables_total` en la ventana. Una tasa **por hora** solo se informa si `peak_analysis.available` |
| `distribution.people_per_table_time` | para cada `n ≥ 1`: `Δ ·` nº de pares (mesa, fotograma) `occupied` con `people_count = n` |
| `timeseries.bins` | para cada intervalo de `bin_ms`: media de `tables_occupied`, `occupancy_ratio` y `people_visible` de los fotogramas con `timestamp` en el intervalo |

### 7.1 Sesiones censuradas

Una sesión con `start_censored` (ya estaba ocupada al empezar la ventana) o `end_censored` (sigue al terminar) tiene una `duration_ms` **cota inferior**. Se cuenta como sesión pero **no entra** en `mean_session_duration_ms` ni en `sessions_completed`. Se avisa en `caveats`.

### 7.2 Periodos de mayor/menor ocupación y «horas punta»

- `peak_analysis.available = true` **solo si** `W ≥ min_duration_ms` (inicial: 30 min, decisión P-11).
- Si no, `highest = lowest = null`, `reason` explica por qué y el dashboard **no muestra** el análisis.
- `clock_time_available = true` solo si C1 trae `recording_start_iso`. Sin ella, los periodos son **relativos al vídeo** («min 12–24 del vídeo») y **nunca** se llaman «hora punta».
- Aun con ventana larga, un único vídeo no permite generalizar a otros días; el dashboard lo indica.

## 8. Gestión de errores

### 8.1 Códigos de salida de las CLIs

| Código | Significado |
|---|---|
| 0 | Éxito. Salidas completas y válidas |
| 2 | Uso incorrecto o entrada inexistente (ruta, argumento) |
| 3 | Contrato de **entrada** inválido (esquema o regla semántica) |
| 4 | `schema_version` de entrada con MAJOR incompatible |
| 5 | Error de ejecución: **no queda ninguna salida parcial** |
| 6 | Terminó, pero `error_frames / analysed_frames` supera `max_error_ratio` (por defecto 0,05). La salida es válida pero se marca en `caveats` |

### 8.2 Reglas

- **Escritura atómica**: escribir en `*.tmp` y renombrar al terminar; así un consumidor nunca lee un fichero a medias.
- **Fallos por fotograma** (no decodifica, excepción del modelo en un fotograma): `frame_status = "error"`, se continúa.
- **Fallos globales** (modelo no carga, vídeo ilegible): código 5, mensaje claro, sin salida.
- **Entrada inválida**: el consumidor imprime los primeros errores del validador y sale con 3.
- Nunca se emite un valor inventado para tapar un error: se usa `null`, `frame_status = "error"` o `evidence = "no_data"`.

## 9. Versionado y compatibilidad

- `schema_version` es `MAJOR.MINOR` en **todos** los contratos (los esquemas actuales validan `1.x`).
- **MINOR**: añadir campos **opcionales** o valores nuevos de una enumeración que los lectores puedan ignorar. Compatible hacia atrás.
- **MAJOR**: cambiar el significado o eliminar/renombrar campos, o añadir campos obligatorios. Rompe compatibilidad.
- Un servicio rechaza (código 4) un MAJOR que no conoce y acepta cualquier MINOR del MAJOR que soporta.
- Mientras el repositorio sea único, los esquemas y los tres servicios se actualizan **en el mismo PR**; el versionado protege los **datos ya generados** (salidas guardadas, GT anotado).
- El esquema SQLite tiene su propia `schema_version` en la tabla `schema_info`.

## 10. Procedimiento de cambio de contrato

1. **Abrir un issue** que describa el cambio, el motivo y qué tareas afecta. Etiqueta `contract`.
2. **Clasificar** el cambio (MINOR o MAJOR) y pensar en los fixtures.
3. **Un único PR** que modifique: esquema(s), `contracts/validate.py` si procede, este documento, **los fixtures** (`generate_fixtures.py` y regenerar) y `tests/contracts/`.
4. **Aprobación de los tres** integrantes (los dos consumidores y el productor). Sin excepciones, incluso para MINOR.
5. **Fusionar** solo con `pytest tests/contracts` en verde; después, cada servicio adapta su código en su rama en cuanto fusiona.
6. **Avisar** en el canal del grupo y actualizar `schema_version` si procede.
7. Un contrato **MAJOR** exige además migrar o regenerar los datos guardados.

## 11. Estrategia de validación

| Qué | Dónde | Cuándo |
|---|---|---|
| Esquema JSON válido (Draft 2020-12) | `tests/contracts/test_contracts.py` | Cada PR |
| Todos los fixtures cumplen los contratos | ídem | Cada PR |
| Casos negativos (cajas fuera de rango, ids duplicados, timestamps incoherentes…) | ídem | Cada PR |
| Salida real de cada servicio | `python -m contracts.validate <kind> <fichero> --metadata …` o `--dir` | Al final de cada ejecución y en integración |
| Esquema SQLite | `test_sqlite_schema_executes_and_views_work` | Cada PR |
| Documentación sincronizada con `project.json` | `tests/docs/` | Cada PR |

```text
python -m contracts.validate --dir data/fixtures/S03_group_table
python -m contracts.validate detections data/outputs/mi_video/detections.jsonl --metadata data/outputs/mi_video/video_metadata.json
pytest tests/contracts
```

Los servicios validan **con la misma función** (`contracts.validate.validate_file`), no con copias propias.
