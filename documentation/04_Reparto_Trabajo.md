# 04 · Reparto del trabajo

> Los nombres son provisionales: **Integrante 1, 2 y 3**. Las secciones 2–5 de este documento se **generan** desde [`source/project.json`](source/project.json) (la misma fuente que alimenta el HTML interactivo): no se editan a mano. Para cambiar una tarea, se edita el JSON y se ejecuta `python documentation/tools/build_docs.py`.

## 1. Criterio de reparto

1. **Un propietario por directorio y por contrato.** Cada servicio, y cada fichero de contrato, tiene un único productor. Esto evita conflictos de Git y ambigüedad.
2. **Independencia desde el primer día.** Cada integrante tiene una primera tarea que **no depende de nadie** (fixtures o cualquier MP4).
3. **Carga equilibrada por horas, no por número de tareas.** El reparto inicial propuesto dejaba a la analítica con la lógica más densa, la persistencia **y** la interfaz. Se corrigió moviendo el dashboard, el editor de mesas y las herramientas de anotación al servicio de vídeo, y la evaluación de visión y el pipeline de extremo a extremo a visión (véase el análisis en [02_Arquitectura.md](02_Arquitectura.md) §2).
4. **Todos hacen visión por computador.** Preprocesado clásico y su evaluación y baseline de movimiento (INT1); detección, seguimiento, oclusiones y pose (INT2); geometría, asociación y razonamiento temporal (INT3).
5. **Lo compartido tiene responsable principal.** Contratos, pipeline de extremo a extremo, vídeos reales, anotación y memoria final (sección 5).

Nomenclatura de tareas: `VID-xx` (servicio de vídeo), `DSH-xx` (dashboard) → Integrante 1 · `CV-xx` → Integrante 2 · `ANA-xx` → Integrante 3 · `SHR-xx` → tareas compartidas, con responsable principal.

Unidad de esfuerzo: **horas-persona orientativas**; se revisan en el hito M2. Si la dedicación real es menor que la prevista, se recorta de abajo arriba (opcionales → recomendadas); véase el plan de contingencia en [05](05_Plan_Desarrollo.md) §10.

## 2. Carga de trabajo

<!-- BEGIN GENERATED:workload -->
| Integrante | MVP (h) | Recomendadas (h) | Opcionales (h) | MVP + recomendadas (h) | Total (h) | De ellas en tareas compartidas (h) |
|---|---|---|---|---|---|---|
| Integrante 1 | 135 | 24 | 18 | 159 | 177 | 28 |
| Integrante 2 | 138 | 24 | 32 | 162 | 194 | 31 |
| Integrante 3 | 134 | 22 | 18 | 156 | 174 | 24 |

| Integrante (solo MVP) | Implementación | Investigación | Pruebas | Documentación | Integración | Evaluación | Total |
|---|---|---|---|---|---|---|---|
| Integrante 1 | 50 | 19 | 15 | 24 | 11 | 16 | 135 |
| Integrante 2 | 49 | 18 | 20 | 19 | 6 | 26 | 138 |
| Integrante 3 | 54 | 14 | 25 | 21 | 5 | 15 | 134 |

_Diferencia entre el integrante con más y con menos carga MVP: 4 h (2.9 % de la media). Las estimaciones son orientativas, no compromisos: se revisarán en el hito M2 con datos reales de avance._
<!-- END GENERATED:workload -->

## 3. Matriz de responsabilidades

<!-- BEGIN GENERATED:matrix -->
| Tarea | Título | Prioridad | Integrante 1 | Integrante 2 | Integrante 3 |
|---|---|---|---|---|---|
| VID-01 | Ingesta, validación y metadatos de vídeo | MVP | **R** |  |  |
| VID-02 | Preprocesado clásico y vídeo preparado | MVP | **R** |  |  |
| VID-03 | Editor de mesas (herramienta OpenCV) | MVP | **R** |  |  |
| VID-04 | Ground truth de mesas, muestreo y guía de anotación | MVP | **R** |  |  |
| VID-07 | Experimento E2: influencia del preprocesado en la detección | MVP | **R** |  |  |
| VID-06 | Anonimización de vídeos exportados | Recomendada | **R** |  |  |
| VID-08 | Baseline clásico: detección de movimiento | Opcional | **R** |  |  |
| DSH-01 | Esqueleto del dashboard y capa de lectura de contratos | MVP | **R** |  |  |
| DSH-02 | Vista de vídeo, mesas y ocupación en el tiempo | MVP | **R** |  |  |
| DSH-03 | Estadísticas y gráficas temporales | MVP | **R** |  |  |
| DSH-04 | Histórico y exportación de resultados | Recomendada | **R** |  |  |
| DSH-05 | Pulido de UX y accesibilidad | Recomendada | **R** |  |  |
| CV-01 | Lectura del flujo de análisis y CLI del servicio | MVP |  | **R** |  |
| CV-02 | Detector YOLO de personas | MVP |  | **R** |  |
| CV-03 | Seguimiento ByteTrack y escritura de C3/C4 | MVP |  | **R** |  |
| CV-04 | Oclusiones, pérdidas e identificadores | MVP |  | **R** |  |
| CV-05 | Render de depuración de detecciones | MVP |  | **R** |  |
| CV-08 | Pre-anotación asistida de cajas de personas (COCO) | MVP |  | **R** |  |
| CV-06 | Evaluador de detección y seguimiento | MVP |  | **R** |  |
| CV-07 | Benchmark de rendimiento y comparación de modelos (E3) | MVP |  | **R** |  |
| CV-09 | Pose y clasificación sentado/de pie | Recomendada |  | **R** |  |
| CV-10 | Robustez ante oclusión e iluminación (E8) | Opcional |  | **R** |  |
| CV-11 | Ajuste fino con datos propios (E9) | Opcional |  | **R** |  |
| ANA-01 | Geometría y configuración de mesas | MVP |  |  | **R** |
| ANA-02 | Asociación persona-mesa | MVP |  |  | **R** |
| ANA-03 | Máquina de estados de mesa y recuento estabilizado | MVP |  |  | **R** |
| ANA-04 | Sesiones de ocupación | MVP |  |  | **R** |
| ANA-05 | Estadísticas y series temporales | MVP |  |  | **R** |
| ANA-06 | Persistencia SQLite y CLI de análisis | MVP |  |  | **R** |
| ANA-07 | Mantenimiento de fixtures y casos de borde | MVP |  |  | **R** |
| ANA-08 | Evaluación de ocupación y experimentos E4/E5 | MVP |  |  | **R** |
| ANA-09 | Heurísticas de personal y tránsito | Recomendada |  |  | **R** |
| ANA-10 | Asociación asistida por pose | Recomendada |  |  | **R** |
| ANA-11 | Detección automática de mesas (ampliación) | Opcional |  |  | **R** |
| SHR-01 | Contratos, repositorio y entorno VC_PF | MVP | C | C | **R** |
| SHR-02 | Pipeline de extremo a extremo y pruebas de integración | MVP | C | **R** | C |
| SHR-03 | Vídeos reales: adquisición, autorización y ficha de datos | MVP | **R** | C | C |
| SHR-04 | Anotación manual del ground truth | MVP | **R** | C | C |
| SHR-05 | Memoria final, presentación y demo | MVP | C | C | **R** |

**R** = responsable principal · **C** = contribuye con trabajo estimado.
<!-- END GENERATED:matrix -->

## 4. Tareas compartidas y responsable principal

<!-- BEGIN GENERATED:shared -->
| Tarea compartida | Título | Responsable principal | Reparto de esfuerzo |
|---|---|---|---|
| SHR-01 | Contratos, repositorio y entorno VC_PF | Integrante 3 | INT1: 2 h, INT2: 1 h, INT3: 5 h |
| SHR-02 | Pipeline de extremo a extremo y pruebas de integración | Integrante 2 | INT1: 2 h, INT2: 13 h, INT3: 2 h |
| SHR-03 | Vídeos reales: adquisición, autorización y ficha de datos | Integrante 1 | INT1: 8 h, INT2: 1 h, INT3: 1 h |
| SHR-04 | Anotación manual del ground truth | Integrante 1 | INT1: 8 h, INT2: 8 h, INT3: 8 h |
| SHR-05 | Memoria final, presentación y demo | Integrante 3 | INT1: 8 h, INT2: 8 h, INT3: 8 h |
<!-- END GENERATED:shared -->

Cada tarea compartida tiene **un único responsable principal** que decide cuándo está terminada; los demás contribuyen con el esfuerzo indicado. Ante un desacuerdo decide el responsable principal.

## 5. Detalle por integrante

<!-- BEGIN GENERATED:members -->
## Integrante 1 — Video Processing Service + Dashboard

**Rol**: Datos de vídeo, herramientas de configuración/anotación y dashboard · **Color en el HTML**: `#4C8DF6`

### Objetivos
- Garantizar que cualquier vídeo compatible entra al sistema con metadatos y base temporal correctos.
- Medir si el preprocesado clásico mejora la detección y conservar solo lo que aporte una mejora medible.
- Proveer las herramientas de configuración (mesas) y de ground truth que desbloquean al resto.
- Entregar un dashboard limpio que solo lee contratos y presenta los resultados.

### Responsabilidades
- Ingesta, validación y metadatos del vídeo (C1) y gestión de timestamps.
- Preprocesado clásico y generación del vídeo preparado con numeración de fotogramas intacta.
- Editor de mesas (C2), herramientas de anotación de estados de mesa (C8) y guía de anotación.
- Dashboard Streamlit: lectura de contratos, visualización, histórico y exportación.
- Adquisición y ficha de los vídeos reales (con autorización) y anonimización de exportaciones.
- Baseline clásico de movimiento (opcional) para la comparación clásico vs aprendizaje profundo.

### Tecnologías
Python, OpenCV, NumPy, Streamlit, Plotly, Pandas, Pytest

### Directorios y archivos de los que es propietario
- `services/video/`
- `dashboard/`
- `data/configs/`
- `data/samples/`
- `data/videos/FICHAS.md`
- `notebooks/video/`
- `tests/docs/`

### Entradas
- Vídeos reales o de prueba (MP4)
- detections.jsonl (C3) para la anonimización y las anclas del editor
- Contratos C5–C7 y C9 para el dashboard

### Salidas
- video_metadata.json (C1)
- prepared.mp4 (opcional)
- tables.json (C2)
- ground_truth_tables.json (C8)
- Dashboard y exportaciones

### Dependencias
- Para su trabajo inicial no depende de nadie: usa cualquier MP4 y los fixtures.
- El dashboard consume C3, C5, C6, C7 y C9 (fixtures hasta que existan los reales).
- VID-07 necesita el evaluador de INT2 (CV-06) y el ground truth (SHR-04).

### Datos simulados necesarios
- Cualquier MP4 corto con personas (p. ej. el de la práctica P4 si se tiene) para VID-01/02.
- data/fixtures/S*/ (tables, detections, occupancy, sessions, stats) para el dashboard y el editor.
- Vídeo sintético creado con cv2.VideoWriter en los tests.

### Pruebas que debe implementar
- Metadatos válidos y base temporal (CFR, fotogramas, duración) sobre vídeos sintéticos.
- Invariantes del vídeo preparado: mismo nº de fotogramas, FPS y aspect ratio.
- Round-trip del editor de mesas (píxeles↔normalizado) y validación de polígonos.
- Dashboard: loaders validan con contracts y degradan con mensajes claros si falta un fichero.

### Entregables
- services/video/ con CLI (ingest, prepare, table-editor, gt-tool)
- Guía de anotación v1 (documentation/guia_anotacion.md) y ficha de cada vídeo
- dashboard/ ejecutable con `streamlit run dashboard/app.py`
- Informe del experimento E2 (preprocesado)

### Criterios de aceptación
- Todo MP4 compatible produce un video_metadata.json que pasa contracts.validate.
- El editor guarda un tables.json válido sobre un fotograma real.
- El dashboard funciona con cualquier fixture S01–S12 sin tocar código.
- El experimento E2 está registrado con la plantilla de documentation/06.

### Estimación de esfuerzo (orientativa)
| Categoría | Implementación | Investigación | Pruebas | Documentación | Integración | Evaluación | Total |
|---|---|---|---|---|---|---|---|
| Todas las tareas (h) | 72 | 24 | 21 | 28 | 12 | 20 | 177 |
| Solo MVP (h) | 50 | 19 | 15 | 24 | 11 | 16 | 135 |

### Orden recomendado de implementación
VID-01 → DSH-01 → VID-02 → VID-03 → SHR-03 → DSH-02 → VID-04 → DSH-03 → SHR-04 → VID-07 → VID-06 → DSH-04 → DSH-05 → VID-08

_Primero lo que desbloquea a otros (metadatos, esqueleto del dashboard) y el vídeo real; el editor de mesas y las herramientas de GT antes de que se necesiten en las fases 3–4._

### Riesgos técnicos
- Streamlit no es ideal para reproducir vídeo fluido: usar fotogramas renderizados y slider de tiempo.
- Vídeo VFR (fps variable) que rompa la base temporal: detectarlo y normalizar.
- Dedicar demasiado tiempo a pulir la interfaz antes de tener datos reales.

### Tareas de Integrante 1 (14 propias)

#### VID-01 · Ingesta, validación y metadatos de vídeo
_MVP · fase F1 · semanas S1–S1 · 13 h en total (impl: 7, research: 2, tests: 3, docs: 1)_

Leer un vídeo, validarlo y generar video_metadata.json (C1) con la base temporal y el bloque de análisis.

- **Subtareas**
  1. Lector con OpenCV: resolución, FPS, nº de fotogramas, duración y códec.
  2. Comprobación de FPS constante (CFR) y marca fps_is_constant; si no es CFR, planificar normalización (VID-02).
  3. Generar C1 con analysis.frame_stride, start_frame y end_frame configurables.
  4. CLI `python -m vc_video ingest <video> --video-id <id>` y códigos de salida del contrato.
  5. Errores controlados: archivo ilegible, 0 fotogramas, rotación.
- **Tecnologías**: OpenCV; contracts.validate; Python
- **Entregables**: services/video/src/vc_video/ingest.py; CLI de ingesta; Metadatos de al menos dos vídeos de prueba
- **Pruebas**: Vídeo sintético (cv2.VideoWriter) → metadatos válidos; Archivo corrupto → error con código 2; fps_is_constant detecta timestamps irregulares
- **Criterios de aceptación**: Cualquier MP4 compatible produce C1 que pasa contracts.validate; Sin decodificar todo el vídeo salvo en la comprobación CFR opcional
- **Depende de**: nada (puede empezar ya)

#### VID-02 · Preprocesado clásico y vídeo preparado
_MVP · fase F2 · semanas S2–S4 · 14 h en total (impl: 7, research: 3, tests: 2, docs: 1, integration: 1)_

Pipeline configurable de operaciones clásicas y generación opcional de prepared.mp4 conservando la numeración de fotogramas.

- **Subtareas**
  1. Operaciones: redimensionado sin recorte, gamma, CLAHE sobre luminancia (LAB), reducción de ruido (gaussiano, bilateral, fastNlMeans).
  2. Perfiles declarativos con profile_id y lista de pasos (se copian a C1.analysis.preprocessing).
  3. Escritor de prepared.mp4 con el mismo FPS y nº de fotogramas que el origen; actualiza C1 (stream_kind=prepared).
  4. Normalización a CFR cuando fps_is_constant=false.
  5. Métricas objetivas antes/después (brillo, contraste, nitidez Laplaciana) para la memoria.
- **Tecnologías**: OpenCV; NumPy
- **Entregables**: services/video/src/vc_video/preprocess.py; Perfiles en services/video/profiles/; Vídeos preparados de ventanas de evaluación
- **Pruebas**: Invariantes: frame_count, fps y aspect ratio; Perfil «none» no genera copia; Operaciones idempotentes y deterministas
- **Criterios de aceptación**: El vídeo preparado cumple el invariante de numeración y valida en C1; Cada perfil es reproducible desde su definición
- **Depende de**: VID-01

#### VID-03 · Editor de mesas (herramienta OpenCV)
_MVP · fase F2 · semanas S2–S4 · 16 h en total (impl: 9, research: 2, tests: 3, docs: 1, integration: 1)_

Herramienta para definir una sola vez, sobre un fotograma de referencia, las mesas, sus zonas de asiento y las zonas de exclusión, y guardar tables.json (C2).

- **Subtareas**
  1. Extraer un fotograma de referencia (el usuario elige uno sin personas) y guardar su frame_id.
  2. GUI de polígonos: superficie de mesa, zonas de asiento y zonas de exclusión; mover/borrar vértices.
  3. Guardado normalizado y validado con contracts (C2).
  4. Vista previa con anclas de detections.jsonl para ajustar las zonas de asiento (sin depender del servicio de visión).
  5. Modo no interactivo `render` que pinta tables.json sobre una imagen (para tests y dashboard).
- **Tecnologías**: OpenCV (highgui); NumPy; contracts.validate
- **Entregables**: services/video/src/vc_video/table_editor.py; tables.json de cada vídeo real en data/configs/<video_id>/; Guía de uso de 1 página
- **Pruebas**: Conversión píxeles↔normalizado (round-trip); Validación de polígonos degenerados; Render determinista sobre una imagen de prueba
- **Criterios de aceptación**: Se configura una grabación real en menos de 10 minutos; El tables.json resultante valida y lo carga Analytics sin cambios
- **Depende de**: VID-01

#### VID-04 · Ground truth de mesas, muestreo y guía de anotación
_MVP · fase F3 · semanas S4–S6 · 15 h en total (impl: 6, research: 3, tests: 1, docs: 3, evaluation: 2)_

Protocolo y herramientas para anotar estados de mesa y recuentos, y para muestrear fotogramas a anotar.

- **Subtareas**
  1. Guía de anotación v1: definición de ocupada, cliente, ausencia temporal, camarero e incertidumbre.
  2. Muestreador estratificado de fotogramas (cada N s + casos difíciles) con exportación y manifest.
  3. Herramienta de anotación por teclado de estados y recuentos por mesa → ground_truth_tables.json (C8).
  4. Acuerdo entre anotadores (Cohen κ sobre estados muestreados) si dos personas anotan la misma ventana.
- **Tecnologías**: OpenCV; Python; contracts.validate
- **Entregables**: services/video/src/vc_video/gt_tool.py; documentation/guia_anotacion.md; Ventanas muestreadas
- **Pruebas**: Muestreo reproducible con semilla; La salida valida contra C8; Intervalos contiguos y sin solapes
- **Criterios de aceptación**: Una ventana de 5 minutos se anota en un tiempo razonable y valida; La guía resuelve los casos S07, S11 y S12 sin ambigüedad
- **Depende de**: VID-01, SHR-03

#### VID-07 · Experimento E2: influencia del preprocesado en la detección
_MVP · fase F4 · semanas S6–S7 · 14 h en total (impl: 2, research: 2, tests: 1, docs: 3, evaluation: 6)_

Medir con el evaluador de INT2 si el preprocesado mejora la detección y decidir el perfil por defecto.

- **Subtareas**
  1. Definir 3–5 perfiles (ninguno, CLAHE, gamma, denoise, combinación).
  2. Generar las variantes de las ventanas anotadas y lanzar vision sobre cada una.
  3. Ejecutar CV-06 y reunir P/R/F1 y MAE de conteo por variante.
  4. Tabla comparativa y decisión: perfil por defecto o «sin preprocesado».
- **Tecnologías**: OpenCV; Pandas; Matplotlib
- **Entregables**: Notebook o script reproducible; Sección E2 de documentation/06 con la plantilla rellenada
- **Pruebas**: El script de experimento es determinista con la misma semilla
- **Criterios de aceptación**: La decisión sobre el preprocesado se justifica con números propios; Si no hay mejora medible se documenta y se desactiva el preprocesado
- **Depende de**: VID-02, CV-06, SHR-04

#### VID-06 · Anonimización de vídeos exportados
_Recomendada · fase F5 · semanas S7–S8 · 8 h en total (impl: 4, research: 2, tests: 1, docs: 1)_

Pixelar o desenfocar personas (o su zona de cabeza) en los vídeos exportados a partir de detections.jsonl.

- **Subtareas**
  1. Anonimizar región de cabeza o persona completa según parámetro.
  2. Integrar la anonimización en las exportaciones del dashboard.
  3. Revisión visual de que no se reconoce a nadie en el resultado.
- **Tecnologías**: OpenCV
- **Entregables**: services/video/src/vc_video/anonymize.py
- **Pruebas**: La región anonimizada cambia y el resto del fotograma no
- **Criterios de aceptación**: Un vídeo exportado con anonimización activada no permite reconocer rostros
- **Depende de**: CV-03

#### VID-08 · Baseline clásico: detección de movimiento
_Opcional · fase F5 · semanas S7–S8 · 18 h en total (impl: 8, research: 3, tests: 2, docs: 1, evaluation: 4)_

Sustracción de fondo (MOG2/KNN) como productor alternativo de C3 para comparar métodos clásicos con YOLO.

- **Subtareas**
  1. Sustracción de fondo con morfología y componentes conexos → cajas de persona.
  2. Escribir detections.jsonl conforme a C3 con track_id nulo y manifest task=classical.
  3. Evaluar con el evaluador de CV-06 y discutir límites (personas sentadas inmóviles se funden con el fondo).
- **Tecnologías**: OpenCV; NumPy
- **Entregables**: services/video/src/vc_video/baseline_motion.py; Sección E7 de documentation/06
- **Pruebas**: La salida valida contra C3
- **Criterios de aceptación**: Se dispone de una comparación cuantitativa clásico vs YOLO sobre las mismas ventanas
- **Depende de**: VID-01, CV-06

#### DSH-01 · Esqueleto del dashboard y capa de lectura de contratos
_MVP · fase F1 · semanas S1–S2 · 11 h en total (impl: 5, research: 2, tests: 2, docs: 1, integration: 1)_

Aplicación Streamlit multipágina con selector de grabación y loaders que validan los contratos.

- **Subtareas**
  1. Estructura de páginas y tema claro/oscuro.
  2. Selector de grabación que escanea data/outputs y data/fixtures.
  3. Loaders con caché que validan con contracts y devuelven mensajes de error legibles.
  4. Modo demo con los fixtures.
- **Tecnologías**: Streamlit; Pandas; contracts.validate
- **Entregables**: dashboard/app.py; dashboard/src/vc_dashboard/loaders.py
- **Pruebas**: Loaders con fixtures válidos y con ficheros ausentes o corruptos
- **Criterios de aceptación**: `streamlit run dashboard/app.py` abre y lista los fixtures sin errores
- **Depende de**: SHR-01

#### DSH-02 · Vista de vídeo, mesas y ocupación en el tiempo
_MVP · fase F3 · semanas S3–S5 · 12 h en total (impl: 7, research: 1, tests: 1, docs: 1, integration: 2)_

Visualizar el vídeo original y el analizado con cajas, IDs y mesas coloreadas por estado, y la línea temporal por mesa.

- **Subtareas**
  1. Slider de tiempo y renderizado del fotograma seleccionado (original y analizado lado a lado).
  2. Superponer cajas, IDs y polígonos de mesa coloreados por estado con nº de clientes.
  3. Línea temporal por mesa con las sesiones (estilo Gantt).
  4. Exportar el vídeo analizado de una ventana a MP4.
- **Tecnologías**: Streamlit; OpenCV; Plotly
- **Entregables**: dashboard/pages/ con la vista de vídeo
- **Pruebas**: El renderizado de un fotograma con fixtures es determinista
- **Criterios de aceptación**: Se distinguen visualmente mesas libres y ocupadas y se ve el nº de personas por mesa
- **Depende de**: DSH-01, VID-03

#### DSH-03 · Estadísticas y gráficas temporales
_MVP · fase F3 · semanas S4–S6 · 12 h en total (impl: 7, tests: 2, docs: 1, integration: 2)_

Mostrar KPIs, series temporales, distribución de clientes y sesiones desde stats.json y sessions.jsonl, sin recalcular métricas.

- **Subtareas**
  1. KPIs generales y por mesa.
  2. Serie temporal de ocupación y de personas visibles.
  3. Distribución de clientes y tabla de sesiones con indicación de censura.
  4. Mostrar los avisos (caveats) y ocultar los picos si peak_analysis.available es false.
- **Tecnologías**: Plotly; Streamlit; Pandas
- **Entregables**: dashboard/pages/ con estadísticas
- **Pruebas**: Con S02 no se muestran periodos de pico; Las cifras mostradas coinciden con stats.json
- **Criterios de aceptación**: Toda cifra mostrada procede de un contrato; el dashboard no recalcula estadísticas
- **Depende de**: DSH-01

#### DSH-04 · Histórico y exportación de resultados
_Recomendada · fase F5 · semanas S6–S7 · 10 h en total (impl: 6, tests: 2, docs: 1, integration: 1)_

Comparar ejecuciones y grabaciones desde SQLite y exportar resultados.

- **Subtareas**
  1. Lectura de las vistas v_* de analytics.sqlite.
  2. Comparación entre ejecuciones (etiquetas de experimento) y entre grabaciones.
  3. Exportación a CSV y JSON; gráficas a PNG.
- **Tecnologías**: SQLite; Pandas; Plotly
- **Entregables**: Página de histórico; Exportadores
- **Pruebas**: Consultas sobre una base de pruebas construida con schema_v1.sql
- **Criterios de aceptación**: Se pueden comparar dos ejecuciones del mismo vídeo con distinta configuración
- **Depende de**: ANA-06

#### DSH-05 · Pulido de UX y accesibilidad
_Recomendada · fase F5 · semanas S8–S8 · 6 h en total (impl: 4, tests: 1, docs: 1)_

Revisión de usabilidad, contraste, textos de ayuda y avisos de limitaciones.

- **Subtareas**
  1. Revisión con los otros dos integrantes
  2. Textos de ayuda y limitaciones
  3. Contraste y colores no dependientes solo del tono
- **Tecnologías**: Streamlit
- **Entregables**: Dashboard revisado
- **Pruebas**: Smoke test de todas las páginas con fixtures
- **Criterios de aceptación**: Una persona ajena al proyecto entiende la pantalla principal sin explicación
- **Depende de**: DSH-03

#### SHR-03 · Vídeos reales: adquisición, autorización y ficha de datos
_MVP · fase F1 · semanas S1–S3 · 10 h en total (research: 4, docs: 3, integration: 1 para el responsable)_

Conseguir uno o varios vídeos de restaurantes reales con derechos de uso claros y documentarlos. Es el riesgo con mayor impacto del proyecto.

- **Subtareas**
  1. Definir los requisitos del vídeo (cámara fija y elevada, varias mesas, duración, resolución).
  2. Explorar vías: grabación propia con autorización por escrito, permiso del titular, o licencia abierta verificada vídeo a vídeo.
  3. Ficha por vídeo: origen, licencia o autorización, fecha, duración, resolución, personas identificables.
  4. Decidir qué se versiona (solo fichas y configuraciones) y qué no (los vídeos).
- **Tecnologías**: Documentación
- **Entregables**: data/videos/FICHAS.md; Al menos un vídeo real con derechos claros
- **Criterios de aceptación**: Existe una ficha completa por cada vídeo usado y ninguno se versiona en el repositorio
- **Depende de**: nada (puede empezar ya)

#### SHR-04 · Anotación manual del ground truth
_MVP · fase F4 · semanas S4–S7 · 24 h en total (evaluation: 8 para el responsable)_

Los tres anotan las ventanas definidas siguiendo la guía de VID-04: cajas de personas (INT2), estados y recuentos de mesa (INT3), y recuento de visibles (INT1).

- **Subtareas**
  1. Seleccionar ventanas de calibración y de validación.
  2. Anotar cajas en los fotogramas muestreados.
  3. Anotar estados y recuentos por mesa con la herramienta de VID-04.
  4. Segundo anotador sobre un subconjunto para medir el acuerdo (Cohen κ).
- **Tecnologías**: VID-04; CV-08
- **Entregables**: GT en data/ground_truth/<video_id>/ (ignorado si contiene imágenes)
- **Pruebas**: Validación automática de C8 y del COCO
- **Criterios de aceptación**: GT validado y con ventanas de calibración y de validación separadas
- **Depende de**: SHR-03, VID-04

#### Contribuciones de Integrante 1 a tareas de otros
- SHR-01 · Contratos, repositorio y entorno VC_PF (responsable: Integrante 3, 2 h)
- SHR-02 · Pipeline de extremo a extremo y pruebas de integración (responsable: Integrante 2, 2 h)
- SHR-05 · Memoria final, presentación y demo (responsable: Integrante 3, 8 h)

## Integrante 2 — Computer Vision Service

**Rol**: Detección, seguimiento y evaluación de visión · **Color en el HTML**: `#F2A33A`

### Objetivos
- Producir detecciones y tracks fiables y trazables (manifest) conformes a C3/C4.
- Cuantificar precisión, recall, errores de conteo y velocidad con un evaluador reutilizable.
- Responsabilizarse del pipeline de extremo a extremo y de las pruebas de integración.
- Investigar si la pose permite distinguir sentado de de pie.

### Responsabilidades
- Integración de YOLO (detección de la clase persona) y de ByteTrack.
- Gestión de confianza, oclusiones y pérdidas; política de identificadores.
- Exportación de detections.jsonl y detections.manifest.json (C3, C4).
- Evaluador de detección/seguimiento, benchmark de modelos y rendimiento.
- Pre-anotación asistida de cajas de personas y formato COCO.
- Render de depuración de detecciones y runner de extremo a extremo.

### Tecnologías
Python, Ultralytics YOLO, ByteTrack, OpenCV, NumPy, Pandas, Matplotlib, Pytest

### Directorios y archivos de los que es propietario
- `services/vision/`
- `scripts/`
- `tests/integration/`
- `notebooks/vision/`
- `data/models/ (ignorado)`

### Entradas
- video_metadata.json (C1) y el flujo de fotogramas que referencia
- Ground truth de cajas en COCO (SHR-04)

### Salidas
- detections.jsonl (C3)
- detections.manifest.json (C4)
- Vídeo de depuración con cajas
- Informes de evaluación (CSV/JSON)

### Dependencias
- Solo necesita un MP4 y un video_metadata.json escrito a mano (plantilla) hasta que VID-01 esté listo.
- CV-06 necesita ground truth de personas (SHR-04); para desarrollarlo usa un GT COCO diminuto de pruebas.
- SHR-02 integra a los tres servicios.

### Datos simulados necesarios
- Cualquier MP4 con personas y una plantilla de video_metadata.json.
- data/fixtures/S*/video_metadata.json como ejemplos de metadatos.
- GT COCO sintético de 3-5 fotogramas generado en los tests.

### Pruebas que debe implementar
- El escritor genera JSONL que pasa contracts.validate (con --metadata).
- Un fotograma sin personas produce un registro con detections vacío; un fallo de decodificación, frame_status=error.
- Los track_id nunca se repiten dentro de un fotograma ni se reutilizan tras expirar.
- Métricas del evaluador contra un caso calculado a mano (IoU, P/R/F1, MAE).

### Entregables
- services/vision/ con CLI `python -m vc_vision run`
- Evaluador y runner de experimentos E1 y E3, con tablas en documentation/06
- scripts/run_pipeline.py y tests/integration/
- Informe de pose y postura (si es viable)

### Criterios de aceptación
- Para cualquier vídeo con metadatos válidos se generan C3 y C4 válidos y reproducibles (misma semilla/modelo, mismo resultado).
- El evaluador reproduce a mano un caso conocido y se ejecuta sobre las ventanas anotadas.
- El pipeline de extremo a extremo se ejecuta con un solo comando sobre un vídeo.

### Estimación de esfuerzo (orientativa)
| Categoría | Implementación | Investigación | Pruebas | Documentación | Integración | Evaluación | Total |
|---|---|---|---|---|---|---|---|
| Todas las tareas (h) | 65 | 32 | 22 | 25 | 6 | 44 | 194 |
| Solo MVP (h) | 49 | 18 | 20 | 19 | 6 | 26 | 138 |

### Orden recomendado de implementación
CV-01 → CV-02 → CV-03 → CV-05 → CV-04 → SHR-02 → CV-08 → CV-06 → CV-07 → SHR-04 → CV-09 → CV-10 → CV-11

_Producir C3 cuanto antes (desbloquea a INT3 con datos reales); el evaluador y los experimentos llegan cuando hay GT._

### Riesgos técnicos
- COCO rinde peor con personas sentadas, parcialmente ocluidas por mesas y vistas desde arriba.
- ByteTrack cambia de ID tras oclusiones largas: Analytics no debe depender de identidades.
- Rendimiento en CPU: ajustar tamaño de entrada, modelo y frame_stride.

### Tareas de Integrante 2 (12 propias)

#### CV-01 · Lectura del flujo de análisis y CLI del servicio
_MVP · fase F1 · semanas S1–S1 · 11 h en total (impl: 5, research: 1, tests: 3, docs: 1, integration: 1)_

Leer video_metadata.json y recorrer el flujo de fotogramas aplicando frame_stride y segmento con la base temporal del contrato.

- **Subtareas**
  1. Cargar y validar C1; rechazar versiones mayores incompatibles.
  2. Iterador de fotogramas del stream_path respetando start_frame, end_frame y frame_stride.
  3. Timestamps con contracts.timebase; registro de fotogramas ilegibles como frame_status=error.
  4. CLI `python -m vc_vision run --metadata ... --out ...`.
- **Tecnologías**: OpenCV; contracts.timebase
- **Entregables**: services/vision/src/vc_vision/frames.py; services/vision/src/vc_vision/cli.py
- **Pruebas**: Los fotogramas iterados coinciden con analysed_frame_ids; Un fotograma ilegible no aborta la ejecución
- **Criterios de aceptación**: Con un MP4 cualquiera y una plantilla de metadatos itera exactamente los fotogramas esperados
- **Depende de**: SHR-01

#### CV-02 · Detector YOLO de personas
_MVP · fase F1 · semanas S1–S2 · 12 h en total (impl: 6, research: 3, tests: 2, docs: 1)_

Integrar Ultralytics YOLO para detectar la clase persona y convertir a bbox normalizadas.

- **Subtareas**
  1. Carga de pesos desde data/models/ (no versionados) y configuración (tamaño de entrada, umbral, dispositivo).
  2. Filtrado de clase persona y normalización [x_min,y_min,x_max,y_max].
  3. Procesado por lotes opcional para aprovechar GPU.
  4. Semilla y registro de versiones para reproducibilidad.
- **Tecnologías**: Ultralytics YOLO; PyTorch
- **Entregables**: services/vision/src/vc_vision/detector.py
- **Pruebas**: Conversión de cajas con fotogramas de distinto tamaño; Un fotograma sin personas devuelve lista vacía
- **Criterios de aceptación**: Detecta personas en un vídeo de prueba y las cajas validan contra C3
- **Depende de**: CV-01

#### CV-03 · Seguimiento ByteTrack y escritura de C3/C4
_MVP · fase F1 · semanas S2–S3 · 17 h en total (impl: 8, research: 4, tests: 3, docs: 1, integration: 1)_

Asignar track_id con ByteTrack, escribir detections.jsonl y detections.manifest.json de forma atómica.

- **Subtareas**
  1. Configuración de ByteTrack (umbrales, track_buffer) en fichero versionado.
  2. Política de IDs: ≥1, únicos por ejecución, sin reutilización.
  3. Escritor JSONL con un registro por fotograma analizado, incluidos los vacíos y los de error.
  4. Escritura atómica (.tmp → rename) y manifest con parámetros y tiempos.
  5. Validación final con contracts antes de dar la ejecución por buena.
- **Tecnologías**: Ultralytics tracker; contracts.validate
- **Entregables**: services/vision/src/vc_vision/tracker.py; services/vision/src/vc_vision/writer.py
- **Pruebas**: La salida valida con --metadata; Escritura interrumpida no deja un detections.jsonl parcial; IDs no repetidos en un mismo fotograma
- **Criterios de aceptación**: Resultado reproducible: mismo vídeo y configuración dan el mismo C3
- **Depende de**: CV-02

#### CV-04 · Oclusiones, pérdidas e identificadores
_MVP · fase F2 · semanas S3–S4 · 13 h en total (impl: 4, research: 3, tests: 2, docs: 1, evaluation: 3)_

Ajustar y medir el comportamiento del seguimiento ante oclusiones y pérdidas; decidir si se interpolan huecos cortos.

- **Subtareas**
  1. Estudio de parámetros (track_buffer, umbrales) sobre ventanas con oclusiones.
  2. Medir cambios de ID (ID switches) y fragmentación de tracks.
  3. Decisión sobre interpolación de huecos cortos (interpolated=true) y registro de su efecto.
  4. Documentar el alcance de los track_id: no identifican personas ni sobreviven entre ejecuciones.
- **Tecnologías**: Ultralytics tracker; Pandas
- **Entregables**: Configuración del seguimiento justificada; Sección de oclusiones en documentation/06
- **Pruebas**: Con una secuencia sintética con hueco, la interpolación marca interpolated=true
- **Criterios de aceptación**: Los cambios de ID se miden y reportan; la configuración final está justificada con datos
- **Depende de**: CV-03

#### CV-05 · Render de depuración de detecciones
_MVP · fase F2 · semanas S3–S4 · 8 h en total (impl: 5, tests: 1, docs: 1, integration: 1)_

Generar un vídeo con cajas, track_id y confianza a partir de C1 y C3 para inspeccionar y depurar.

- **Subtareas**
  1. Dibujo de cajas e IDs con color estable por track
  2. Escritura de MP4 y de un fotograma suelto
  3. Anonimización opcional (hook para VID-06)
- **Tecnologías**: OpenCV
- **Entregables**: services/vision/src/vc_vision/render.py
- **Pruebas**: El número de cajas dibujadas coincide con detections
- **Criterios de aceptación**: Permite revisar visualmente cualquier ejecución sin depender de Analytics
- **Depende de**: CV-03

#### CV-08 · Pre-anotación asistida de cajas de personas (COCO)
_MVP · fase F3 · semanas S4–S5 · 9 h en total (impl: 4, research: 1, tests: 1, docs: 1, evaluation: 2)_

Reducir el coste de anotar cajas: pre-anotar con YOLO los fotogramas muestreados y exportar a COCO para su corrección.

- **Subtareas**
  1. Exportar fotogramas muestreados (VID-04) y pre-anotaciones en COCO.
  2. Probar en 20 fotogramas la herramienta de corrección (Label Studio local u otra) y decidir (P-06).
  3. Importar el COCO corregido y comprobar su integridad.
- **Tecnologías**: Python; COCO JSON; Label Studio local (a validar)
- **Entregables**: services/vision/src/vc_vision/coco_tools.py; Procedimiento documentado
- **Pruebas**: Round-trip COCO; Conversión de coordenadas absolutas↔normalizadas
- **Criterios de aceptación**: Se anotan 100 fotogramas con tiempo razonable y datos que no salen del equipo
- **Depende de**: CV-02, VID-04

#### CV-06 · Evaluador de detección y seguimiento
_MVP · fase F4 · semanas S4–S6 · 21 h en total (impl: 8, research: 3, tests: 3, docs: 2, evaluation: 5)_

Calcular precisión, recall, F1, error absoluto medio del conteo e ID switches frente al ground truth, y reproducir E1.

- **Subtareas**
  1. Emparejamiento por IoU (umbral 0.5 por defecto) y P/R/F1 sobre fotogramas anotados.
  2. Error absoluto medio del conteo de personas visibles.
  3. Métricas de seguimiento básicas (ID switches, fragmentación) sobre los tramos anotados.
  4. Informe CSV/JSON reutilizable por VID-07 y VID-08.
  5. Experimento E1: línea base YOLO + ByteTrack sin preprocesado.
- **Tecnologías**: Python; Pandas; NumPy
- **Entregables**: services/vision/src/vc_vision/evaluate.py; Sección E1 de documentation/06
- **Pruebas**: Caso calculado a mano con IoU, P/R/F1 y MAE; Casos límite: sin GT, sin predicciones
- **Criterios de aceptación**: Reproduce los valores calculados a mano y se ejecuta sobre las ventanas anotadas
- **Depende de**: CV-03, SHR-04

#### CV-07 · Benchmark de rendimiento y comparación de modelos (E3)
_MVP · fase F4 · semanas S6–S7 · 16 h en total (impl: 3, research: 2, tests: 1, docs: 2, evaluation: 8)_

Comparar tamaños de modelo y de entrada en precisión y velocidad.

- **Subtareas**
  1. Ejecutar al menos dos modelos (p. ej. n y s) con varios tamaños de entrada.
  2. Medir FPS de procesamiento y tiempo total sobre la misma máquina y ventana.
  3. Tabla precisión-velocidad y elección del modelo por defecto.
- **Tecnologías**: Ultralytics YOLO; Pandas; Matplotlib
- **Entregables**: Sección E3 de documentation/06; Gráfica precisión vs velocidad
- **Pruebas**: El script registra versión, dispositivo y semilla en la salida
- **Criterios de aceptación**: La elección del modelo se justifica con precisión y velocidad medidas por el grupo
- **Depende de**: CV-06

#### CV-09 · Pose y clasificación sentado/de pie
_Recomendada · fase F5 · semanas S6–S8 · 24 h en total (impl: 8, research: 8, tests: 2, docs: 2, evaluation: 4)_

Investigar con YOLO-Pose si se puede distinguir sentado de de pie y, si funciona, escribir posture en C3.

- **Subtareas**
  1. Probar YOLO-Pose y reglas geométricas (relación cadera-rodilla, proporciones de la caja).
  2. Medir acierto sobre fotogramas anotados con la postura.
  3. Escribir posture y keypoints opcionales en C3 solo si la medición lo justifica.
- **Tecnologías**: Ultralytics YOLO-Pose; NumPy
- **Entregables**: Informe de viabilidad con datos propios
- **Pruebas**: Reglas geométricas con keypoints sintéticos
- **Criterios de aceptación**: Conclusión basada en medición: viable / no viable con la cámara disponible
- **Depende de**: CV-03, SHR-04

#### CV-10 · Robustez ante oclusión e iluminación (E8)
_Opcional · fase F5 · semanas S8–S8 · 14 h en total (impl: 2, research: 2, docs: 2, evaluation: 8)_

Estratificar la evaluación por condiciones (oclusión, iluminación) usando etiquetas del GT.

- **Subtareas**
  1. Etiquetar ventanas por condición
  2. Reportar métricas por estrato
  3. Discusión de límites
- **Tecnologías**: Pandas; Matplotlib
- **Entregables**: Sección E8 de documentation/06
- **Pruebas**: Estratificación reproducible
- **Criterios de aceptación**: Tabla de métricas por condición con tamaño muestral indicado
- **Depende de**: CV-06

#### CV-11 · Ajuste fino con datos propios (E9)
_Opcional · fase F5 · semanas S8–S9 · 18 h en total (impl: 6, research: 4, docs: 2, evaluation: 6)_

Ajustar el detector con las cajas anotadas si el rendimiento base es insuficiente.

- **Subtareas**
  1. División entrenamiento/validación sin solapes temporales
  2. Entrenamiento con pocas épocas
  3. Comparar contra la línea base
- **Tecnologías**: Ultralytics; PyTorch
- **Entregables**: Sección E9 de documentation/06
- **Pruebas**: La división no mezcla fotogramas contiguos entre conjuntos
- **Criterios de aceptación**: Mejora o no mejora, medida con validación separada
- **Depende de**: CV-08

#### SHR-02 · Pipeline de extremo a extremo y pruebas de integración
_MVP · fase F2 · semanas S3–S5 · 17 h en total (impl: 6, tests: 4, integration: 3 para el responsable)_

scripts/run_pipeline.py que encadena los servicios mediante sus CLIs y pruebas de integración sobre un clip.

- **Subtareas**
  1. Script que ejecuta ingest → (prepare) → vision → analyze y valida cada contrato intermedio.
  2. Prueba de integración sobre un clip corto (marcada integration/slow).
  3. Matriz de sustitución de mocks por componentes reales (documentation/05 §7).
- **Tecnologías**: Python; subprocess; Pytest
- **Entregables**: scripts/run_pipeline.py; tests/integration/
- **Pruebas**: Pipeline completo sobre un clip: todos los contratos válidos
- **Criterios de aceptación**: Un solo comando procesa un vídeo y genera todas las salidas
- **Depende de**: CV-03, ANA-06, VID-01

#### Contribuciones de Integrante 2 a tareas de otros
- SHR-01 · Contratos, repositorio y entorno VC_PF (responsable: Integrante 3, 1 h)
- SHR-03 · Vídeos reales: adquisición, autorización y ficha de datos (responsable: Integrante 1, 1 h)
- SHR-04 · Anotación manual del ground truth (responsable: Integrante 1, 8 h)
- SHR-05 · Memoria final, presentación y demo (responsable: Integrante 3, 8 h)

## Integrante 3 — Occupancy & Analytics Service

**Rol**: Asociación, ocupación temporal y analítica · **Color en el HTML**: `#2FBF9A`

### Objetivos
- Transformar detecciones y geometría de mesas en estados, sesiones y estadísticas fiables.
- Hacer las decisiones estables frente a ruido, oclusiones y personas en tránsito.
- Custodiar los contratos y los fixtures para que los tres trabajen en paralelo.
- Evaluar objetivamente las decisiones de asociación y confirmación temporal.

### Responsabilidades
- Geometría de mesas y asociación persona-mesa (estrategias intercambiables).
- Máquina de estados de mesa con confirmación temporal y recuento estabilizado.
- Sesiones de ocupación con censura; estadísticas con salvaguardas; SQLite (C5–C7, C9).
- Mantenimiento de contracts/, fixtures y pruebas de contrato.
- Métricas y experimentos de ocupación (E4, E5).

### Tecnologías
Python, NumPy, Pandas, SQLite, jsonschema, Pytest, Matplotlib

### Directorios y archivos de los que es propietario
- `services/analytics/`
- `contracts/`
- `data/fixtures/`
- `tests/contracts/`
- `environment.yml`
- `pyproject.toml`
- `notebooks/analytics/`

### Entradas
- detections.jsonl (C3)
- tables.json (C2)
- video_metadata.json (C1)
- ground_truth_tables.json (C8)

### Salidas
- occupancy.jsonl (C5)
- sessions.jsonl (C6)
- stats.json (C7)
- analytics.sqlite (C9)
- Informes de evaluación de ocupación

### Dependencias
- No depende de YOLO ni del servicio de vídeo: trabaja con data/fixtures (escenarios S01–S12).
- ANA-08 necesita ground truth real (SHR-04) y las herramientas de INT1 para producirlo.
- ANA-10 usa la postura de CV-09 si existe (opcional).

### Datos simulados necesarios
- data/fixtures/S01–S12: detections.jsonl + tables.json + video_metadata.json + expected.json.
- ground_truth_tables.json de los fixtures para probar el evaluador.
- Los occupancy/sessions/stats de los fixtures son MOCKS: no son el oráculo del algoritmo.

### Pruebas que debe implementar
- Geometría: punto en polígono, dilatación, bordes y polígonos cóncavos.
- Máquina de estados: tabla de transiciones con secuencias temporales controladas.
- Escenarios S01–S12: sesiones obtenidas dentro de la tolerancia de expected.json.
- Invariantes de salida: pasa contracts.validate y las reglas de estado/sesión.

### Entregables
- services/analytics/ con CLI `python -m vc_analytics analyze`
- Configuración de parámetros versionada (analytics.yml) con valores por defecto documentados
- Informe de los experimentos E4 y E5
- Mantenimiento de contracts/ y data/fixtures/

### Criterios de aceptación
- Los doce escenarios simulados cumplen sus aserciones con la configuración por defecto (o se documenta por qué no).
- Las salidas validan contra los esquemas y son deterministas.
- Las estadísticas usan solo tiempo de vídeo y no muestran periodos de pico si la ventana es corta.

### Estimación de esfuerzo (orientativa)
| Categoría | Implementación | Investigación | Pruebas | Documentación | Integración | Evaluación | Total |
|---|---|---|---|---|---|---|---|
| Todas las tareas (h) | 71 | 24 | 30 | 24 | 5 | 20 | 174 |
| Solo MVP (h) | 54 | 14 | 25 | 21 | 5 | 15 | 134 |

### Orden recomendado de implementación
SHR-01 → ANA-01 → ANA-07 → ANA-02 → ANA-03 → ANA-04 → ANA-05 → ANA-06 → SHR-02 → SHR-04 → ANA-08 → ANA-09 → ANA-10 → ANA-11 → SHR-05

_Geometría → asociación → máquina de estados → sesiones → estadísticas → persistencia: cada paso es testable con fixtures antes de tener vídeo real._

### Riesgos técnicos
- Es el servicio con más lógica: los parámetros pueden sobreajustarse a un único vídeo.
- Camareros y clientes son indistinguibles sin información extra: documentar como limitación.
- Definiciones ambiguas (ausencia temporal, mesa con restos) pueden desalinear el GT con el algoritmo.

### Tareas de Integrante 3 (13 propias)

#### ANA-01 · Geometría y configuración de mesas
_MVP · fase F1 · semanas S1–S1 · 10 h en total (impl: 5, research: 1, tests: 3, docs: 1)_

Cargar tables.json y ofrecer operaciones geométricas: punto en polígono, dilatación, zonas de asiento y de exclusión.

- **Subtareas**
  1. Loader de C2 con validación.
  2. Punto en polígono robusto y polígonos cóncavos; dilatación por association_margin.
  3. Conversión de normalizado a píxeles cuando haga falta.
  4. Consulta de pertenencia: mesa/asiento/zona de exclusión de un punto.
- **Tecnologías**: NumPy; OpenCV (pointPolygonTest) o implementación propia
- **Entregables**: services/analytics/src/vc_analytics/geometry.py
- **Pruebas**: Puntos en borde, dentro, fuera y en polígonos cóncavos; Dilatación no cambia el orden de vértices
- **Criterios de aceptación**: Carga tables.json de los 12 fixtures y responde consultas de pertenencia
- **Depende de**: SHR-01

#### ANA-02 · Asociación persona-mesa
_MVP · fase F1 · semanas S1–S3 · 18 h en total (impl: 9, research: 4, tests: 4, docs: 1)_

Asignar tracks a mesas con estrategias intercambiables, permanencia y filtro de personas en tránsito.

- **Subtareas**
  1. Interfaz de estrategia de punto ancla: punto inferior central (por defecto), centro, intersección con zona.
  2. Asignación a la zona de asiento/mesa; desempate por solapamiento o distancia, con histéresis.
  3. Permanencia: un track solo se asigna tras estar dentro un tiempo mínimo configurable.
  4. Filtro de movimiento: desplazamientos grandes del ancla ⇒ persona en tránsito, no cliente.
  5. Respetar zonas de exclusión y el umbral de confianza.
  6. Parámetros en un fichero de configuración versionado.
- **Tecnologías**: NumPy; Python
- **Entregables**: services/analytics/src/vc_analytics/association.py; analytics.yml con valores por defecto marcados como iniciales
- **Pruebas**: S02, S04: asignación correcta; S05: caminantes no se asignan; Tabla de casos por estrategia
- **Criterios de aceptación**: Con la configuración por defecto, los escenarios S02–S06 asignan correctamente
- **Depende de**: ANA-01

#### ANA-03 · Máquina de estados de mesa y recuento estabilizado
_MVP · fase F1 · semanas S2–S4 · 18 h en total (impl: 9, research: 2, tests: 5, docs: 2)_

Estados libre / posible ocupación / ocupada / posible liberación con confirmación temporal y recuento de clientes estable.

- **Subtareas**
  1. Tabla de transiciones con tiempos configurables en milisegundos de vídeo.
  2. Recuento estabilizado: un cambio debe persistir un tiempo mínimo.
  3. Tolerancia a huecos de detección y a fotogramas con error (congelar el estado).
  4. Retrodatación del inicio y fin de sesión a la primera/última evidencia.
  5. Estado inicial y final: manejo de mesas ocupadas al comenzar el vídeo.
- **Tecnologías**: Python (dataclasses, enum)
- **Entregables**: services/analytics/src/vc_analytics/fsm.py
- **Pruebas**: Tabla de secuencias: libre→ocupada, ocupada→libre, parpadeo, hueco corto, hueco largo; S07, S08, S09, S10, S12
- **Criterios de aceptación**: Una detección aislada nunca cambia el estado; los tiempos de confirmación son parámetros, no constantes
- **Depende de**: ANA-02

#### ANA-04 · Sesiones de ocupación
_MVP · fase F2 · semanas S3–S4 · 10 h en total (impl: 6, research: 1, tests: 2, docs: 1)_

Construir sesiones a partir de la máquina de estados, con timeline de recuentos y censura en los extremos.

- **Subtareas**
  1. Apertura y cierre de sesión con retrodatación.
  2. Timeline de cambios de recuento y media ponderada por tiempo.
  3. Censura: start_censored / end_censored y clamp a la ventana de análisis.
  4. Identificadores de sesión <video_id>-T<mesa>-S<n>.
- **Tecnologías**: Python
- **Entregables**: services/analytics/src/vc_analytics/sessions.py
- **Pruebas**: S03 (4→3), S09, S10, S12; Sin solapes por mesa; duration_ms = end_ms − start_ms
- **Criterios de aceptación**: sessions.jsonl valida y coincide con expected.json dentro de la tolerancia
- **Depende de**: ANA-03

#### ANA-05 · Estadísticas y series temporales
_MVP · fase F3 · semanas S4–S5 · 15 h en total (impl: 8, research: 2, tests: 3, docs: 2)_

Calcular stats.json con las definiciones formales del documento 03 y las salvaguardas de validez.

- **Subtareas**
  1. Ocupación media, tiempos por mesa, sesiones, rotación y distribución de clientes.
  2. Series temporales por bins y media/desviación de personas visibles.
  3. Salvaguarda de periodos de pico: solo con ventana suficiente; etiquetas horarias solo con recording_start_iso.
  4. Avisos (caveats) automáticos por censura y duración insuficiente.
  5. Todas las cifras en tiempo de vídeo.
- **Tecnologías**: NumPy; Pandas
- **Entregables**: services/analytics/src/vc_analytics/stats.py
- **Pruebas**: Casos calculados a mano; Con ventana corta peak_analysis.available=false; Sesiones censuradas excluidas de las medias de duración
- **Criterios de aceptación**: stats.json valida y las definiciones coinciden con documentation/03 §7
- **Depende de**: ANA-04

#### ANA-06 · Persistencia SQLite y CLI de análisis
_MVP · fase F3 · semanas S5–S6 · 11 h en total (impl: 6, tests: 2, docs: 1, integration: 2)_

Escribir en analytics.sqlite según contracts/sqlite/schema_v1.sql y orquestar el análisis con una CLI.

- **Subtareas**
  1. Escritor idempotente por run_id con la configuración y su hash.
  2. CLI `python -m vc_analytics analyze` que lee C1, C2, C3 y escribe C5, C6, C7 y C9.
  3. Escritura atómica de ficheros y códigos de salida del contrato.
  4. Migraciones: cambios del esquema solo mediante versión nueva.
- **Tecnologías**: sqlite3; Python
- **Entregables**: services/analytics/src/vc_analytics/store.py; services/analytics/src/vc_analytics/cli.py
- **Pruebas**: Ejecutar dos veces no duplica filas; Las vistas v_* devuelven lo esperado
- **Criterios de aceptación**: Con los 12 fixtures la CLI produce salidas válidas y deterministas
- **Depende de**: ANA-05

#### ANA-07 · Mantenimiento de fixtures y casos de borde
_MVP · fase F1 · semanas S1–S2 · 8 h en total (impl: 4, research: 1, tests: 2, docs: 1)_

Ampliar y mantener data/fixtures: nuevos escenarios, vídeos sintéticos y plantillas.

- **Subtareas**
  1. Revisar los escenarios S01–S12 con los otros integrantes y añadir los que falten.
  2. Fixture con fps no entero (29.97) y con frame_stride distinto.
  3. Documentar cómo regenerar y cómo sustituir fixtures por datos reales.
- **Tecnologías**: Python
- **Entregables**: data/fixtures/ ampliado; data/fixtures/README.md
- **Pruebas**: test_fixture_directory_satisfies_all_contracts incluye los nuevos escenarios
- **Criterios de aceptación**: Cada comportamiento descrito en documentation/03 tiene al menos un fixture
- **Depende de**: SHR-01

#### ANA-08 · Evaluación de ocupación y experimentos E4/E5
_MVP · fase F4 · semanas S6–S8 · 20 h en total (impl: 7, research: 2, tests: 2, docs: 2, evaluation: 7)_

Métricas de ocupación frente a C8 y experimentos sobre asociación y confirmación temporal.

- **Subtareas**
  1. Exactitud libre/ocupada por tiempo, error de recuento por mesa y error de inicio/fin/duración de sesión.
  2. Cambios de estado incorrectos por hora de vídeo.
  3. E4: comparar estrategias de punto ancla y de zona.
  4. E5: detección instantánea frente a confirmación temporal; barrido de los tiempos de confirmación.
  5. Separar ventanas de calibración y de validación para no sobreajustar.
- **Tecnologías**: Pandas; Matplotlib; NumPy
- **Entregables**: services/analytics/src/vc_analytics/evaluate.py; Secciones E4 y E5 de documentation/06
- **Pruebas**: Métricas sobre el GT de los fixtures con resultados conocidos
- **Criterios de aceptación**: Decisiones de asociación y de tiempos justificadas con números propios y ventanas separadas
- **Depende de**: ANA-06, SHR-04

#### ANA-09 · Heurísticas de personal y tránsito
_Recomendada · fase F5 · semanas S7–S8 · 14 h en total (impl: 5, research: 4, tests: 2, docs: 1, evaluation: 2)_

Reducir falsos clientes (camareros) con señales de permanencia, movimiento, visita a varias mesas y zonas de exclusión. No se afirma separación perfecta.

- **Subtareas**
  1. Señales: permanencia, nº de mesas visitadas por un track en una ventana, velocidad.
  2. Evaluar sobre S11 y sobre las ventanas reales anotadas con la etiqueta «personal» (si el GT la contiene).
  3. Informar de la tasa de errores resultante como limitación.
- **Tecnologías**: Python; Pandas
- **Entregables**: Módulo de heurísticas y sección en documentation/06
- **Pruebas**: S11 con y sin heurísticas
- **Criterios de aceptación**: Efecto medido; si no mejora de forma medible, se desactiva
- **Depende de**: ANA-02

#### ANA-10 · Asociación asistida por pose
_Recomendada · fase F5 · semanas S8–S8 · 8 h en total (impl: 4, research: 1, tests: 1, docs: 1, evaluation: 1)_

Usar posture/keypoints (si CV-09 los produce) como estrategia adicional de asociación.

- **Subtareas**
  1. Estrategia basada en cadera/pose
  2. Comparación con la estrategia por defecto en E4
- **Tecnologías**: NumPy
- **Entregables**: Estrategia adicional en association.py
- **Pruebas**: Escenarios S06 y S12 con posture
- **Criterios de aceptación**: Se evalúa y se adopta o se descarta con motivo
- **Depende de**: ANA-02, CV-09

#### ANA-11 · Detección automática de mesas (ampliación)
_Opcional · fase F5 · semanas S8–S9 · 18 h en total (impl: 8, research: 5, tests: 2, docs: 1, evaluation: 2)_

Proponer polígonos de mesa automáticamente para acelerar la configuración; el usuario los corrige en el editor.

- **Subtareas**
  1. Explorar detección con YOLO u otro modelo
  2. Exportar propuesta como tables.json editable
  3. Medir concordancia con la configuración manual
- **Tecnologías**: Ultralytics; OpenCV
- **Entregables**: Prototipo y comparación con la configuración manual
- **Pruebas**: La propuesta valida contra C2
- **Criterios de aceptación**: Concordancia medida; nunca sustituye a la configuración manual en el MVP
- **Depende de**: VID-03

#### SHR-01 · Contratos, repositorio y entorno VC_PF
_MVP · fase F1 · semanas S1–S9 · 8 h en total (tests: 2, docs: 2, integration: 1 para el responsable)_

Custodia de contracts/, control de cambios de contrato, entorno reproducible y flujo de PR. La línea base se entrega en la fase de planificación.

- **Subtareas**
  1. Aplicar el procedimiento de cambio de contrato (documentation/03 §10).
  2. Crear el entorno VC_PF desde environment.yml, generar environment.lock.txt y verificarlo en una máquina limpia.
  3. Activar protección de rama y plantilla de PR en GitHub.
  4. Revisar entre los tres los esquemas antes de empezar a implementar.
- **Tecnologías**: JSON Schema; Conda; Git
- **Entregables**: contracts/ estable; environment.lock.txt; Reglas de rama configuradas
- **Pruebas**: tests/contracts/ siempre en verde
- **Criterios de aceptación**: Los tres crean el entorno desde cero y pasan pytest tests/contracts
- **Depende de**: nada (puede empezar ya)

#### SHR-05 · Memoria final, presentación y demo
_MVP · fase F6 · semanas S8–S9 · 24 h en total (docs: 8 para el responsable)_

Cada integrante redacta la parte de su servicio y de sus experimentos; el responsable integra y revisa la coherencia.

- **Subtareas**
  1. Estructura de la memoria según el enunciado oficial (pendiente de obtener).
  2. Redacción por servicio y de limitaciones.
  3. Guion de demo con un vídeo real y los fixtures de casos difíciles.
- **Tecnologías**: Markdown / el formato que exija la asignatura
- **Entregables**: Memoria; Presentación; Demo ensayada
- **Criterios de aceptación**: Todos los resultados citados proceden de los registros de documentation/06
- **Depende de**: ANA-08, CV-07, VID-07

#### Contribuciones de Integrante 3 a tareas de otros
- SHR-02 · Pipeline de extremo a extremo y pruebas de integración (responsable: Integrante 2, 2 h)
- SHR-03 · Vídeos reales: adquisición, autorización y ficha de datos (responsable: Integrante 1, 1 h)
- SHR-04 · Anotación manual del ground truth (responsable: Integrante 1, 8 h)
<!-- END GENERATED:members -->
