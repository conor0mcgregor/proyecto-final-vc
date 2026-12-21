# 02 · Arquitectura

## 1. Visión general

Tres **servicios Python independientes** y un **dashboard**. No son microservicios distribuidos: cada servicio es un paquete con una CLI propia. Se comunican **solo por ficheros** descritos por contratos (JSON Schema). Lo único que comparten es el paquete `contracts/` (esquemas, validador y base temporal).

```
                      contracts/  (esquemas JSON · validate.py · timebase.py · schema_v1.sql)
                           │  compartido por los tres, solo contratos
 ┌────────────────────┐    │    ┌────────────────────┐        ┌─────────────────────────┐      ┌───────────────┐
 │ Video Processing   │    │    │ Computer Vision    │        │ Occupancy & Analytics   │      │  Dashboard    │
 │ Service  (INT1)    │────┼───►│ Service  (INT2)    │───────►│ Service  (INT3)         │─────►│  (INT1)       │
 │ ingesta · preproc. │ C1 │    │ YOLO · ByteTrack   │  C3    │ asociación · FSM ·      │ C5-9 │ solo lee      │
 │ editor de mesas ·GT│    │    │ evaluador          │        │ sesiones · stats · SQL  │      │ contratos     │
 └─────┬──────────────┘    │    └────────────────────┘        └───────────▲─────────────┘      └───────────────┘
       │  C2 tables.json ──┼───────────────────────────────────────────────┘
       └──  C8 ground truth (offline, evaluación)
```

Flujo lógico: **Vídeo real → Procesamiento de vídeo → Detección y seguimiento → Análisis de ocupación → Persistencia y estadísticas → Dashboard**.

## 2. Responsabilidades y revisión crítica del reparto

El planteamiento inicial del grupo proponía este reparto: INT1 = vídeo y preprocesado; INT2 = detección y seguimiento; INT3 = asociación, estados, estadísticas, SQLite **y** dashboard y exportación.

**Análisis.** El tercer servicio concentraba la lógica más densa (asociación, máquina de estados, sesiones, estadísticas), la persistencia **y** toda la interfaz, además de la evaluación de ocupación; el primero, en cambio, quedaba con una carga ligera (leer vídeo y aplicar filtros). Además, algunas responsabilidades estaban mal situadas:

| Responsabilidad | Original | Final | Motivo |
|---|---|---|---|
| Dashboard y exportación | INT3 | **INT1** | Es presentación pura: solo lee contratos. Quita ~35 h al servicio más pesado y se desarrolla desde el primer día con fixtures |
| Configuración visual de mesas (editor) | INT3 | **INT1** | Es una herramienta OpenCV de interacción con el fotograma, afín al servicio de vídeo; produce el contrato C2 |
| Ground truth y guía de anotación | repartido | **INT1** (herramientas) | Las herramientas de anotación consumen vídeo y producen C8 |
| Generación de vídeo con detecciones | INT2 | **INT2** (solo cajas e IDs) | El dibujo de mesas y estados pasa al dashboard para que Vision no dependa de la salida de Analytics (D-11) |
| Conteo de personas visibles | INT2 | **INT3** (derivado) | Es `len(detecciones)` filtradas: derivarlo en Analytics evita dos fuentes de verdad; INT2 valida su exactitud en la evaluación |
| Evaluación de detección/seguimiento y del pipeline de extremo a extremo | sin dueño claro | **INT2** | Conoce el detector y el formato C3 |
| Baseline clásico (movimiento) | — | **INT1 (opcional)** | Aporta la comparación «clásico vs aprendizaje profundo» y contenido de visión clásica a INT1 |
| Fixtures y contratos | — | **INT3** | Es el mayor consumidor de datos; mantiene la verdad de los escenarios |

El resultado ronda **135 h de MVP por integrante** (diferencia inferior al 4 %), véase [04_Reparto_Trabajo.md](04_Reparto_Trabajo.md). Cada integrante conserva una contribución técnica relevante para VC: INT1 (preprocesado clásico y su evaluación, herramientas de geometría y anotación), INT2 (detección, seguimiento, oclusiones, pose y evaluación), INT3 (geometría, asociación espacial/temporal, máquina de estados, estadísticas y experimentos).

## 3. Flujo de datos y disposición de ficheros

Cada grabación tiene un `video_id` (`^[a-z0-9][a-z0-9_-]{2,63}$`) y un directorio de trabajo. Los **nombres de fichero son parte del contrato**:

```
data/videos/<video_id>.mp4                  (NO versionado)         entrada
data/configs/<video_id>/tables.json         (versionado)  C2        INT1 (editor)
data/outputs/<video_id>/                    (NO versionado)
   video_metadata.json                                    C1        INT1  ingest
   prepared.mp4                                           (ref. en C1)  INT1  prepare   [opcional]
   detections.jsonl                                       C3        INT2  vision run
   detections.manifest.json                               C4        INT2
   occupancy.jsonl                                        C5        INT3  analyze
   sessions.jsonl                                         C6        INT3
   stats.json                                             C7        INT3
   debug_detections.mp4                                   —         INT2  render
data/outputs/analytics.sqlite               (NO versionado) C9      INT3  (histórico de todas las grabaciones)
data/ground_truth/<video_id>/…              (ver .gitignore)  C8 + COCO     SHR-04
data/fixtures/S*/…                          (versionado)  los mismos nombres, simulados
```

Los fixtures usan **los mismos nombres de fichero** que las salidas reales: sustituir un mock por un dato real es mover un fichero, no tocar código.

**Vídeo y fotogramas.** No se extraen los fotogramas a imágenes sueltas (una hora a 25 FPS son 90 000 imágenes y datos personales duplicados). Vision lee el vídeo secuencialmente y procesa solo los fotogramas indicados en C1. Si hay preprocesado, VID-02 produce **un único** `prepared.mp4` que **conserva FPS y numeración de fotogramas**; solo cambian los píxeles. Solo se exportan imágenes para anotar o depurar.

## 4. Componentes

<!-- BEGIN GENERATED:components -->
| Componente | Responsable | Entradas | Salidas | Tareas | Descripción |
|---|---|---|---|---|---|
| Vídeo real (MP4) | — | — | MP4 | SHR-03 | Grabación autorizada de un restaurante con cámara fija. No se versiona. |
| Ingesta y metadatos | INT1 | MP4 | C1 video_metadata.json | VID-01 | Valida el vídeo, comprueba FPS constante y genera video_metadata.json. |
| Preprocesado clásico | INT1 | MP4; perfil | prepared.mp4 (opcional) | VID-02, VID-07 | CLAHE, gamma, denoise y redimensionado. Genera prepared.mp4 con la misma numeración de fotogramas. Solo se usa si E2 demuestra mejora. |
| Editor de mesas | INT1 | Fotograma de referencia | C2 tables.json | VID-03 | Define una vez los polígonos de mesas, asientos y zonas de exclusión sobre un fotograma de referencia. |
| Ground truth de mesas | INT1 | MP4 | C8 ground_truth_tables.json | VID-04, SHR-04 | Muestreo de fotogramas y herramienta de anotación de estados y recuentos. Uso offline. |
| Anonimización · baseline clásico | INT1 | C3; MP4 | MP4 anonimizado; C3 alternativo | VID-06, VID-08 | Pixelado de exportaciones (recomendada) y detector clásico de movimiento (opcional). |
| Detector YOLO | INT2 | C1; Flujo de fotogramas | Cajas + confianza | CV-01, CV-02 | Detecta la clase persona y normaliza las cajas. |
| Seguimiento ByteTrack + escritor | INT2 | Cajas | C3 detections.jsonl; C4 manifest | CV-03, CV-04 | Asigna track_id, trata pérdidas y escribe detections.jsonl y su manifest de forma atómica. |
| Pose y postura | INT2 | Fotogramas | posture, keypoints | CV-09 | Investigación con YOLO-Pose para distinguir sentado de de pie. Campos posture/keypoints opcionales en C3. |
| Render de depuración | INT2 | C1; C3 | MP4 con cajas | CV-05 | Vídeo con cajas, IDs y confianza para inspeccionar ejecuciones. |
| Evaluación y benchmark | INT2 | C3; GT COCO | Informes CSV/JSON | CV-06, CV-07, CV-08 | P/R/F1, MAE de conteo, ID switches, FPS; comparación de modelos y de preprocesado. |
| Geometría y asociación persona→mesa | INT3 | C1; C2; C3 | Personas por mesa y fotograma | ANA-01, ANA-02 | Punto ancla, zonas de asiento, permanencia, filtro de tránsito y zonas de exclusión. |
| Máquina de estados de mesa | INT3 | Personas por mesa | C5 occupancy.jsonl | ANA-03 | Libre · posible ocupación · ocupada · posible liberación, con confirmación temporal y recuento estable. |
| Sesiones y estadísticas | INT3 | Estados | C6 sessions.jsonl; C7 stats.json | ANA-04, ANA-05 | Sesiones con censura, series temporales y estadísticas con salvaguardas. |
| Persistencia SQLite | INT3 | C5; C6; C7 | C9 analytics.sqlite | ANA-06 | analytics.sqlite con histórico por ejecución y vistas de lectura. |
| Evaluación de ocupación | INT3 | C5; C6; C8 | Informes | ANA-08 | Exactitud de estado, error de recuento y de sesión; experimentos E4 y E5. |
| Capa de lectura de contratos | INT1 | C1; C2; C3; C5; C6; C7; C9 | Datos validados | DSH-01 | Loaders con caché que validan los contratos y muestran errores legibles. |
| Vídeo, mesas y ocupación | INT1 | Datos validados | Vista | DSH-02 | Vídeo original y analizado, mesas por estado, personas por mesa y línea temporal. |
| Estadísticas y gráficas | INT1 | Datos validados | Vista | DSH-03 | KPIs, series, distribución y sesiones. No recalcula métricas. |
| Histórico y exportación | INT1 | C9 | Ficheros exportados | DSH-04, DSH-05 | Comparación entre ejecuciones y exportación a CSV, JSON y PNG. |
<!-- END GENERATED:components -->

## 5. Dependencias e interfaces

### 5.1 Reglas de dependencia

| Desde ↓ puede importar → | `contracts` | `vc_video` | `vc_vision` | `vc_analytics` | `vc_dashboard` |
|---|:-:|:-:|:-:|:-:|:-:|
| `vc_video` | ✔ | — | ✘ | ✘ | ✘ |
| `vc_vision` | ✔ | ✘ | — | ✘ | ✘ |
| `vc_analytics` | ✔ | ✘ | ✘ | — | ✘ |
| `vc_dashboard` | ✔ | ✘ | ✘ | ✘ | — |

Un servicio **nunca** importa a otro. Se prueba en `tests/` con una comprobación de imports (tarea SHR-01).

### 5.2 Interfaz de cada servicio

Cada servicio se invoca como módulo, lee y escribe rutas explícitas y devuelve un código de salida (véase [03](03_Contratos_Interfaces.md) §8):

```text
python -m vc_video     ingest  <video> --video-id <id> [--frame-stride N] [--start-frame N] [--end-frame N]
python -m vc_video     prepare --metadata <video_metadata.json> --profile <perfil>
python -m vc_video     table-editor --metadata <video_metadata.json> --out data/configs/<id>/tables.json
python -m vc_vision    run     --metadata <video_metadata.json> --out data/outputs/<id> [--model yolo11n.pt]
python -m vc_analytics analyze --metadata … --tables … --detections … --out data/outputs/<id> [--config analytics.yml]
streamlit run dashboard/app.py
```

Los nombres son el **contrato de uso**; su implementación es libre. `scripts/run_pipeline.py` (SHR-02) los encadena.

### 5.3 Orden de dependencia real

```
VID-01 ─► (VID-02) ─► CV-01…CV-03 ─► ANA-01…ANA-06 ─► DSH-02/03
   └────► VID-03 (tables.json) ──────────────┘
```

Pero **ninguna flecha bloquea el desarrollo**: cada extremo se sustituye por fixtures (documento 05 §7).

## 6. Identificación de mesas y asociación persona-mesa

### 6.1 Identificación de mesas

**Decisión (D-06)**: la cámara es fija, así que las mesas se definen **una vez** con polígonos sobre un fotograma de referencia y se guardan en `tables.json` (C2). La detección automática con YOLO es una **ampliación** (ANA-11), no un requisito del MVP.

Un polígono que solo cubra la **superficie** de la mesa no basta: una persona sentada tiene los pies, y a menudo la parte inferior de su caja, **fuera** de la mesa, más cerca de la cámara. Por eso cada mesa tiene tres elementos:

- `table_polygon`: la superficie física (para dibujar y para saber el tamaño relativo).
- `seat_zones[]`: zonas donde cae el **punto ancla** de una persona sentada en cada asiento (se ajustan con el editor viendo las anclas de detecciones reales).
- `association_margin`: si no hay zonas de asiento, el polígono de la mesa se **dilata** esa fracción.
- `exclusion_zones[]` (globales): pasillos, zona de camareros, entrada: nadie allí cuenta como cliente de una mesa.

### 6.2 Estrategias de asociación evaluadas

| # | Estrategia | Idea | Ventajas | Inconvenientes | Estado |
|---|---|---|---|---|---|
| A | **Punto inferior central** de la caja ∈ zona de asiento | La base de la caja aproxima dónde pisa la persona | Simple, explicable; funciona con cámara elevada | Falla si los pies están ocluidos por la mesa (comensal del lado lejano) | **Inicial (D-07)** |
| B | Centro de la caja | Menos sensible a cajas truncadas por oclusión inferior | Robusto a pies ocultos | Mezcla vecinos en mesas pegadas; depende de la altura de la persona | Alternativa en E4 |
| C | Intersección caja ∩ zona (IoU o fracción del área de la caja) | Usa toda la caja | Tolera errores de posición | Una persona de pie junto a la mesa solapa igual que una sentada | Alternativa en E4 |
| D | Distancia a los asientos | Asignar al asiento más cercano bajo un umbral | Da asiento concreto; desempate natural | Necesita calibrar distancias en perspectiva | Desempate dentro de A |
| E | Keypoints de pose (cadera) | La cadera está cerca del asiento | Útil para distinguir sentado/de pie | Requiere pose fiable (P-05) y más cómputo | Recomendada (ANA-10) |
| F | Permanencia temporal | El track debe permanecer ≥ T_asignación en la zona | Elimina personas en tránsito y detecciones aisladas | Retrasa la asignación | **Incluida en la estrategia inicial** |
| G | Espacial + temporal combinadas | A + D + F + filtro de movimiento + histéresis | Mejor equilibrio | Más parámetros que calibrar | **Estrategia inicial** |

**Estrategia inicial (D-07).** Para cada fotograma y cada detección con confianza ≥ `min_confidence` y fuera de las zonas de exclusión: calcular el punto ancla (A); si cae en la zona de asiento de una mesa (o en el polígono dilatado) es **candidata** a esa mesa (desempate por distancia, con histéresis para no oscilar entre mesas contiguas). Un track se **asigna** a una mesa solo después de permanecer candidato al menos `dwell_assign_ms` y mientras su ancla se mueva menos que `max_anchor_speed`. Un track que se desplaza rápido es una persona en tránsito y no cuenta.

**Mejoras posibles**: estrategia E con pose, aprendizaje de las zonas de asiento a partir de datos, ponderar la confianza, rastrear qué mesas visita un track para detectar personal de sala (ANA-09).

**Honestidad sobre los camareros.** Estas reglas **reducen** los falsos clientes (un camarero que pasa o se detiene unos segundos), pero **no se afirma** que se distingan camareros y clientes: un camarero que permanece largo rato junto a una mesa, o un cliente que se levanta y camina, se confundirán. Se medirá la tasa de error (E4, ANA-09) y se documentará como limitación. El fixture S11 reproduce el caso.

## 7. Ocupación temporal: máquina de estados y parámetros iniciales

### 7.1 Estados y transiciones

```
              evidencia ≥1 cliente                    evidencia sostenida ≥ t_occupy_confirm
   ┌──────┐ ────────────────────────► ┌────────────────────┐ ───────────────────────────► ┌──────────┐
   │ free │                           │ possible_occupancy │                               │ occupied │ ◄─┐
   └──────┘ ◄──────────────────────── └────────────────────┘                               └────┬─────┘   │ vuelve evidencia
      ▲        evidencia desaparece (> gap_tolerance)                                            │         │ antes de t_release_confirm
      │                                                                                          ▼         │
      │                        ausencia sostenida ≥ t_release_confirm                 ┌──────────────────┐ │
      └─────────────────────────────────────────────────────────────────────────────── │ possible_release │ ┘
                                                                                      └──────────────────┘
```

- `free` y `possible_occupancy` cuentan como **libre** en las estadísticas; `occupied` y `possible_release` cuentan como **ocupada** (hay sesión abierta).
- **Retrodatación**: al confirmar, la sesión **empieza** en el instante de la primera evidencia (entrada en `possible_occupancy`) y, al cerrar, **termina** en el instante de la última evidencia (entrada en `possible_release`). Como el análisis es *offline*, esperar mucho para confirmar la liberación **no degrada** la precisión del instante de fin; solo retrasa el estado «en vivo».
- **Hueco de detección** (`gap_tolerance_ms`): una pérdida más corta no se considera ausencia.
- **Fotograma con `frame_status=error`**: no es evidencia de nada; se congelan estados y contadores (`evidence = no_data`).

### 7.2 Recuento estabilizado

`raw_people_count` es el recuento instantáneo de tracks asignados. `people_count` solo cambia cuando el nuevo valor persiste `t_count_change_ms`. Evita que la oclusión de un comensal durante unos segundos rebaje el recuento.

### 7.3 Parámetros iniciales (hipótesis NO validadas)

> Son **valores de partida razonables** para empezar a programar. Se calibrarán con las ventanas de calibración y se confirmarán en validación (experimento E5, decisión P-03). Todos son parámetros de configuración, nunca constantes del código.

| Parámetro | Valor inicial | Qué controla |
|---|---|---|
| `min_confidence` (Analytics) | 0.5 | Umbral de confianza para considerar una persona |
| detector `conf` (Vision) | 0.25 | Umbral del detector: permisivo, Analytics filtra después |
| `dwell_assign_ms` | 2 000 | Permanencia mínima en la zona para asignar un track |
| `max_anchor_speed` | 0.06 (unid. normalizadas / s) | Por encima, persona en tránsito |
| `t_occupy_confirm_ms` | 5 000 | Evidencia continua para confirmar la ocupación |
| `t_release_confirm_ms` | 30 000 | Ausencia continua para confirmar la liberación (cubre ausencias breves: aseo, teléfono) |
| `gap_tolerance_ms` | 2 000 | Hueco de detección ignorado |
| `t_count_change_ms` | 3 000 | Persistencia para cambiar el recuento estabilizado |
| `bin_ms` (series) | 60 000 | Ancho de los intervalos de las series temporales |
| `min_duration_for_peaks_ms` | 1 800 000 (30 min) | Duración mínima de ventana para informar periodos de mayor/menor ocupación (P-11) |

Los fixtures usan valores más cortos para sus mocks (5 s / 10 s) porque los escenarios duran 45–120 s; por eso `expected.json` declara una tolerancia de 15 s.

### 7.4 Casos a gestionar

| Caso | Tratamiento | Fixture |
|---|---|---|
| Persona que pasa junto a la mesa | Permanencia + filtro de velocidad: no se asigna | S05 |
| Camarero parado unos segundos | No alcanza `t_occupy_confirm`; **limitación** si se queda más | S11 |
| Oclusión temporal de un cliente | `gap_tolerance` y recuento estabilizado; el track puede cambiar de ID | S07 |
| Detecciones intermitentes / falsos positivos | Umbral de confianza + `gap_tolerance` + confirmación | S08 |
| Cliente que se levanta temporalmente | Un cliente sigue sentado: la mesa no se cierra; el recuento baja y vuelve | S12 |
| Cambio del número de personas | Recuento estabilizado; `timeline` en la sesión | S03 |
| Sesión que empieza antes del vídeo | `start_censored = true`, inicio = comienzo de la ventana | S04, S10 |
| Sesión que continúa tras el vídeo | `end_censored = true`, fin = fin de la ventana | S02…S09 |

## 8. Decisiones arquitectónicas

Las decisiones, sus alternativas y su estado (tomada o pendiente de validar) se mantienen en [08_Riesgos_Decisiones.md](08_Riesgos_Decisiones.md). Resumen:

1. Servicios Python independientes que se comunican por ficheros (D-01).
2. JSON/JSONL/SQLite con JSON Schema como contratos (D-02).
3. Coordenadas normalizadas (D-03) y `frame_id` referido al vídeo origen con flujo de análisis que conserva la numeración (D-04).
4. Sin extracción de fotogramas a imágenes (D-05); mesas manuales (D-06).
5. Asociación inicial espacial + temporal (D-07) y máquina de 4 estados con retrodatación (D-08).
6. El dashboard solo lee contratos (D-09); Ultralytics YOLO11 + ByteTrack (D-10); renderizado repartido (D-11).

## 9. Justificación de tecnologías y alternativas

| Tecnología | Por qué | Alternativa considerada | Por qué no (ahora) |
|---|---|---|---|
| Python 3.11 / Conda `VC_PF` | Entorno ya usado en las prácticas | Poetry/venv | Conda gestiona PyTorch y OpenCV mejor en Windows; el equipo ya lo conoce |
| OpenCV | Lectura de vídeo, preprocesado y herramientas de dibujo | `imageio`, `PyAV` | OpenCV cubre las tres necesidades y se usa en la asignatura |
| Ultralytics YOLO11 | API sencilla, pesos preentrenados, tracking integrado, pose | Detectron2, RT-DETR | Más complejos de instalar; YOLO ya se usó en P4. Comparable en E3 |
| ByteTrack | Cámara fija: no necesita compensación de movimiento ni re-identificación | BoT-SORT, DeepSORT | BoT-SORT (P4) añade ReID/compensación que aquí sobra y la re-identificación aumenta riesgos de privacidad. Se puede comparar |
| SQLite | Histórico local sin servidor; en la biblioteca estándar | PostgreSQL | Servidor innecesario |
| JSON/JSONL + JSON Schema | Legible, validable, sin dependencias nuevas | Parquet, Protobuf | Complejidad sin beneficio a esta escala |
| Streamlit + Plotly | Dashboard rápido en Python, gráficas interactivas | Dash, Flask + JS | Más código para el mismo resultado |
| Pytest | Estándar, parametrización para fixtures | unittest | Menos expresivo |
| Dashboard como proceso aparte | Aislar presentación de cálculo | Integrado en Analytics | Acoplaría presentación y cálculo (D-09) |

**Qué se descartó explícitamente**: Docker, servidores HTTP/gRPC, colas de mensajes, bases de datos servidor, re-identificación de personas, reconocimiento facial.
