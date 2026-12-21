# 05 · Plan de desarrollo

> No se fijan fechas: el calendario real todavía no se conoce. El plan se expresa en **semanas relativas** (S0 = arranque). Cuando haya calendario, se sustituyen S0…S9 por fechas y se revisa el alcance en el hito **M2** (con datos reales de velocidad y de esfuerzo). Las tablas con marcadores `GENERATED` proceden de [`source/project.json`](source/project.json).

## 1. Fases

<!-- BEGIN GENERATED:phases -->
| Fase | Nombre | Semanas relativas | Objetivo | Hito |
|---|---|---|---|---|
| F0 | Fundamentos y contratos | S0 | Documentación, contratos, JSON Schemas, fixtures y estructura del repositorio. | M0 |
| F1 | Desarrollo independiente | S1–S2 | Cada integrante construye su servicio contra fixtures y contratos. | M1 |
| F2 | Integración por pares | S3–S4 | Se sustituyen los mocks por salidas reales: VID→CV y CV→ANA con un vídeo real corto. | M2 |
| F3 | MVP integrado | S5–S6 | Pipeline completo con mesas configuradas y dashboard sobre un vídeo real. | M3 |
| F4 | Ground truth y evaluación | S6–S8 | Anotación, experimentos obligatorios y registro de resultados. | M4 |
| F5 | Mejoras y ampliaciones | S7–S8 | Mejoras recomendadas y, si hay margen, ampliaciones opcionales. | M5 |
| F6 | Cierre | S8–S9 | Memoria, demo, congelación del código y reproducibilidad. | M6 |
<!-- END GENERATED:phases -->

## 2. Hitos

<!-- BEGIN GENERATED:milestones -->
| Hito | Título | Fin de | Criterios de salida |
|---|---|---|---|
| M0 | Base documental y contratos | S0 | ☐ Documentación y esquemas revisados por los tres<br>☐ Fixtures S01–S12 validan<br>☐ Cada integrante tiene su rama y su guion de trabajo |
| M1 | Servicios independientes | S2 | ☐ VID-01 genera C1 válidos<br>☐ CV-03 produce C3 válido sobre un MP4 cualquiera<br>☐ ANA procesa S01–S04 y produce C5 válido<br>☐ Dashboard muestra un fixture |
| M2 | Primera integración | S4 | ☐ Vídeo real corto procesado VID→CV→ANA<br>☐ Estimaciones de esfuerzo revisadas<br>☐ Decisión sobre la fuente de vídeo real confirmada |
| M3 | MVP funcional | S6 | ☐ Vídeo real con mesas configuradas analizado de extremo a extremo<br>☐ Dashboard con vídeo, estados y estadísticas<br>☐ Todas las tareas mvp de las fases 1–3 completadas |
| M4 | Evaluación obligatoria | S8 | ☐ Ground truth anotado según protocolo<br>☐ Experimentos E1–E5 registrados con las plantillas<br>☐ Limitaciones observadas documentadas |
| M5 | Mejoras decididas | S8 | ☐ Cada mejora recomendada evaluada, integrada o descartada con motivo |
| M6 | Entrega | S9 | ☐ Memoria y presentación<br>☐ Entorno reproducible desde cero<br>☐ Rama principal congelada y etiquetada |
<!-- END GENERATED:milestones -->

## 3. Planificación y tareas paralelizables

### 3.1 Cronograma por tarea

<!-- BEGIN GENERATED:schedule -->
| Tarea | Resp. | Prioridad | S1 | S2 | S3 | S4 | S5 | S6 | S7 | S8 | S9 | Depende de |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ANA-01 | INT3 | MVP | ■ |  |  |  |  |  |  |  |  | SHR-01 |
| ANA-02 | INT3 | MVP | ■ | ■ | ■ |  |  |  |  |  |  | ANA-01 |
| ANA-07 | INT3 | MVP | ■ | ■ |  |  |  |  |  |  |  | SHR-01 |
| CV-01 | INT2 | MVP | ■ |  |  |  |  |  |  |  |  | SHR-01 |
| CV-02 | INT2 | MVP | ■ | ■ |  |  |  |  |  |  |  | CV-01 |
| DSH-01 | INT1 | MVP | ■ | ■ |  |  |  |  |  |  |  | SHR-01 |
| SHR-01 | INT3 | MVP | ■ | ■ | ■ | ■ | ■ | ■ | ■ | ■ | ■ | — |
| SHR-03 | INT1 | MVP | ■ | ■ | ■ |  |  |  |  |  |  | — |
| VID-01 | INT1 | MVP | ■ |  |  |  |  |  |  |  |  | — |
| ANA-03 | INT3 | MVP |  | ■ | ■ | ■ |  |  |  |  |  | ANA-02 |
| CV-03 | INT2 | MVP |  | ■ | ■ |  |  |  |  |  |  | CV-02 |
| VID-02 | INT1 | MVP |  | ■ | ■ | ■ |  |  |  |  |  | VID-01 |
| VID-03 | INT1 | MVP |  | ■ | ■ | ■ |  |  |  |  |  | VID-01 |
| ANA-04 | INT3 | MVP |  |  | ■ | ■ |  |  |  |  |  | ANA-03 |
| CV-04 | INT2 | MVP |  |  | ■ | ■ |  |  |  |  |  | CV-03 |
| CV-05 | INT2 | MVP |  |  | ■ | ■ |  |  |  |  |  | CV-03 |
| DSH-02 | INT1 | MVP |  |  | ■ | ■ | ■ |  |  |  |  | DSH-01, VID-03 |
| SHR-02 | INT2 | MVP |  |  | ■ | ■ | ■ |  |  |  |  | CV-03, ANA-06, VID-01 |
| ANA-05 | INT3 | MVP |  |  |  | ■ | ■ |  |  |  |  | ANA-04 |
| CV-06 | INT2 | MVP |  |  |  | ■ | ■ | ■ |  |  |  | CV-03, SHR-04 |
| CV-08 | INT2 | MVP |  |  |  | ■ | ■ |  |  |  |  | CV-02, VID-04 |
| DSH-03 | INT1 | MVP |  |  |  | ■ | ■ | ■ |  |  |  | DSH-01 |
| SHR-04 | INT1 | MVP |  |  |  | ■ | ■ | ■ | ■ |  |  | SHR-03, VID-04 |
| VID-04 | INT1 | MVP |  |  |  | ■ | ■ | ■ |  |  |  | VID-01, SHR-03 |
| ANA-06 | INT3 | MVP |  |  |  |  | ■ | ■ |  |  |  | ANA-05 |
| ANA-08 | INT3 | MVP |  |  |  |  |  | ■ | ■ | ■ |  | ANA-06, SHR-04 |
| CV-07 | INT2 | MVP |  |  |  |  |  | ■ | ■ |  |  | CV-06 |
| CV-09 | INT2 | Recomendada |  |  |  |  |  | ■ | ■ | ■ |  | CV-03, SHR-04 |
| DSH-04 | INT1 | Recomendada |  |  |  |  |  | ■ | ■ |  |  | ANA-06 |
| VID-07 | INT1 | MVP |  |  |  |  |  | ■ | ■ |  |  | VID-02, CV-06, SHR-04 |
| ANA-09 | INT3 | Recomendada |  |  |  |  |  |  | ■ | ■ |  | ANA-02 |
| VID-06 | INT1 | Recomendada |  |  |  |  |  |  | ■ | ■ |  | CV-03 |
| VID-08 | INT1 | Opcional |  |  |  |  |  |  | ■ | ■ |  | VID-01, CV-06 |
| ANA-10 | INT3 | Recomendada |  |  |  |  |  |  |  | ■ |  | ANA-02, CV-09 |
| ANA-11 | INT3 | Opcional |  |  |  |  |  |  |  | ■ | ■ | VID-03 |
| CV-10 | INT2 | Opcional |  |  |  |  |  |  |  | ■ |  | CV-06 |
| CV-11 | INT2 | Opcional |  |  |  |  |  |  |  | ■ | ■ | CV-08 |
| DSH-05 | INT1 | Recomendada |  |  |  |  |  |  |  | ■ |  | DSH-03 |
| SHR-05 | INT3 | MVP |  |  |  |  |  |  |  | ■ | ■ | ANA-08, CV-07, VID-07 |
<!-- END GENERATED:schedule -->

### 3.2 Qué puede hacerse a la vez

<!-- BEGIN GENERATED:parallel -->
| Semana | Integrante 1 | Integrante 2 | Integrante 3 |
|---|---|---|---|
| S1 | VID-01, DSH-01, SHR-03 | CV-01, CV-02 | ANA-01, ANA-02, ANA-07, SHR-01 |
| S2 | VID-02, VID-03, DSH-01, SHR-03 | CV-02, CV-03 | ANA-02, ANA-03, ANA-07, SHR-01 |
| S3 | VID-02, VID-03, DSH-02, SHR-03 | CV-03, CV-04, CV-05, SHR-02 | ANA-02, ANA-03, ANA-04, SHR-01 |
| S4 | VID-02, VID-03, VID-04, DSH-02, DSH-03, SHR-04 | CV-04, CV-05, CV-08, CV-06, SHR-02 | ANA-03, ANA-04, ANA-05, SHR-01 |
| S5 | VID-04, DSH-02, DSH-03, SHR-04 | CV-08, CV-06, SHR-02 | ANA-05, ANA-06, SHR-01 |
| S6 | VID-04, VID-07, DSH-03, DSH-04, SHR-04 | CV-06, CV-07, CV-09 | ANA-06, ANA-08, SHR-01 |
| S7 | VID-07, VID-06, VID-08, DSH-04, SHR-04 | CV-07, CV-09 | ANA-08, ANA-09, SHR-01 |
| S8 | VID-06, VID-08, DSH-05 | CV-09, CV-10, CV-11 | ANA-08, ANA-09, ANA-10, ANA-11, SHR-01, SHR-05 |
| S9 | — | CV-11 | ANA-11, SHR-01, SHR-05 |
<!-- END GENERATED:parallel -->

## 4. Camino crítico

El camino crítico no es técnico sino **de datos**:

1. **SHR-03** (conseguir un vídeo real con derechos claros) → **VID-04** (muestreo, GT de mesas y guía de anotación; el editor de mesas es VID-03) → **SHR-04** (anotación del ground truth) → **E1–E5** (evaluación) → **SHR-05** (memoria).
2. Cuanto antes se consiga un vídeo real, antes se pueden ajustar los parámetros de ANA-03 (máquina de estados) con datos reales en lugar de con mocks.

Consecuencias:

- SHR-03 empieza en **S1**, en paralelo con todo lo demás, y tiene un responsable principal (INT1).
- Mientras no haya vídeo real, VID y CV trabajan con **cualquier vídeo con personas** y ANA con los fixtures: ninguna tarea de F1 queda bloqueada.
- Si en M2 no hay vídeo real autorizado, se activa el plan de contingencia (§10, caso 1).

Segundo camino, técnico: **SHR-01** (esquemas y validador, ya presentes en el repositorio) → **CV-03** (detección + seguimiento a C3) → **SHR-02** (pipeline de extremo a extremo). Si CV-03 se retrasa, ANA sigue con los fixtures y no se bloquea; solo se retrasa la integración de M2.

## 5. Orden de integración

La integración es **por pares** y siempre contra los contratos, nunca contra el código del otro:

| Paso | Integración | Qué se comprueba | Hito |
|---|---|---|---|
| 1 | Fixtures ↔ validador | Todos los ficheros de `data/fixtures/` validan con `contracts.validate` | M0 |
| 2 | VID → CV | La C1 real producida por `ingest` es aceptada por Vision; el C3 resultante valida contra C1 | M2 |
| 3 | CV → ANA | El C3 real, con ruido real, es aceptado por Analytics; C5–C7 validan | M2 |
| 4 | ANA → Dashboard | El dashboard muestra una salida real igual que un fixture | M3 |
| 5 | Extremo a extremo | `scripts/run_pipeline.py` sobre un vídeo real corto, luego completo | M3 |
| 6 | Evaluación | Evaluadores de CV y de ANA contra el ground truth | M4 |

Regla de integración: **una integración nueva por PR**, con el comando que la reproduce en la descripción. Si una integración falla, se arregla en el lado que incumple el contrato; si el contrato era ambiguo, se aplica el procedimiento de cambio de [03](03_Contratos_Interfaces.md) §10.

## 6. Git y organización del repositorio

### 6.1 Ramas

- `master` es la rama principal. Siempre debe pasar `pytest tests/contracts` y los tests de cada servicio. **Nadie hace push directo.**
- Ramas de trabajo cortas, una por tarea o grupo pequeño de tareas, con el patrón `<tipo>/<id-tarea>-<descripcion-corta>`: `feat/cv-03-detector-bytetrack`, `fix/ana-04-gap-tolerance`, `docs/shr-05-memoria`.
- Una rama vive **como máximo una semana**. Si dura más, se divide o se integra en `master` lo que ya funcione y esté detrás de un contrato.
- Los fixtures y los esquemas se tocan solo en ramas `contracts/…` (ver §6.5).
- Se etiqueta `v0.1-m1`, `v0.2-m2`… en cada hito; la entrega final es `v1.0`.

### 6.2 Commits

Conventional Commits en español o inglés (se elige uno y se mantiene), con alcance:

```
feat(cv): detector YOLO11 con filtrado por clase persona
fix(ana): la ventana de análisis termina en last_ts + Δ
test(contracts): caso negativo para bbox invertida
docs(plan): actualizar hito M2
```

Alcances: `vid`, `cv`, `ana`, `dash`, `contracts`, `docs`, `ci`. Tipos: `feat`, `fix`, `test`, `docs`, `refactor`, `chore`. Commits pequeños y que pasen los tests de su área.

### 6.3 Pull requests y revisión

- Todo cambio entra por PR a `master`, con la plantilla de [`.github/PULL_REQUEST_TEMPLATE.md`](../.github/PULL_REQUEST_TEMPLATE.md).
- **Un revisor como mínimo.** El revisor es el dueño del directorio si el PR lo toca, y el consumidor del contrato si el PR toca un contrato (véase `CODEOWNERS`).
- Se revisa: ¿cumple el contrato?, ¿hay tests?, ¿toca ficheros de otro propietario?, ¿los parámetros están en configuración y no incrustados?
- Se hace *squash merge* para mantener una historia lineal.
- El PR describe **cómo reproducir** lo que afirma (comando y fixture o vídeo usado). No se aceptan afirmaciones de rendimiento sin cifras ni método.

### 6.4 Propiedad de ficheros (evita conflictos)

| Zona | Propietario | Se puede tocar sin permiso |
|---|---|---|
| `services/video/`, `dashboard/` | INT1 | No |
| `services/vision/` | INT2 | No |
| `services/analytics/`, `data/fixtures/` | INT3 | No |
| `contracts/` | INT3 (custodia) | Solo por el procedimiento de §6.5 |
| `documentation/source/`, `documentation/*.md` | Todos, por sección; `project.json` lo edita quien cambie su tarea | Sí, con PR |
| `tests/contracts/` | INT3 | No |
| `tests/integration/`, `scripts/` | INT2 (`run_pipeline.py`) | No |

`documentation/source/status.json` (estado de las tareas) es el único fichero que los tres tocan con frecuencia; es un objeto plano `{"TAREA": "estado"}` y se resuelve el conflicto línea a línea.

### 6.5 Cambios en contratos

Cambiar un contrato es lo más caro del proyecto. Procedimiento (detalle en [03](03_Contratos_Interfaces.md) §10):

1. Abrir un *issue* con la etiqueta `contract` explicando qué no basta y qué se propone.
2. Acordar el cambio con productor y consumidores (mensaje en el issue, no reunión).
3. Un solo PR `contracts/…` que cambia, **a la vez**, el esquema, el validador, los fixtures afectados y la documentación 03.
4. Cambio compatible (campo opcional nuevo) → sube MINOR. Cambio incompatible → sube MAJOR y se avisa en el PR.
5. Tras el *merge*, cada servicio actualiza su rama con `master` antes de seguir.

### 6.6 Convenciones

- Python: `snake_case`; clases `PascalCase`; módulos pequeños; tipado en las interfaces públicas; `ruff` o `flake8` opcionales, no obligatorios.
- Ficheros de datos: `<video_id>` en minúsculas con guiones bajos (`restaurant_001`).
- Los parámetros experimentales viven en ficheros de configuración YAML o JSON, no en el código.
- Semilla fija en cualquier experimento aleatorio y registro de la versión del modelo.

### 6.7 Qué no se versiona

Vídeos, fotogramas con personas, modelos (`*.pt`, `*.onnx`), `data/outputs/`, imágenes de ground truth, entornos y cachés. Solo se versionan los **fixtures sintéticos** (unos 5,6 MB), los esquemas, el código y la documentación. Cada vídeo real tiene una ficha en `data/videos/FICHAS.md` (origen, licencia o permiso, duración, resolución, hash) que **sí** se versiona; el vídeo no. Detalle en [07](07_Entorno_Desarrollo.md).

## 7. Sustitución de mocks por componentes reales

Cada servicio se desarrolla contra mocks que **cumplen el mismo contrato** que la salida real; por eso sustituir es cambiar ficheros, no código.

| Quien consume | Mock que usa al principio | Producido por (real) | Cómo se sustituye | Cómo se comprueba |
|---|---|---|---|---|
| INT1 · dashboard | `data/fixtures/*/occupancy.jsonl`, `sessions.jsonl`, `stats.json` | Analytics (ANA-06) | La salida real se escribe en `data/outputs/<video_id>/` con los mismos nombres; el selector del dashboard la lista | `python -m contracts.validate --dir data/outputs/<video_id>` y abrir el dashboard |
| INT1 · overlay de mesas | `tables.json` de un fixture | Editor de mesas (VID-03) | Mismo esquema C2 | Validar C2 y comprobar visualmente sobre el fotograma |
| INT2 · Vision | `video_metadata.json` escrito a mano | `ingest` (VID-01) | Se pasa la C1 real al CLI de Vision | Validar C1; ejecutar CV-03 y validar C3 contra esa C1 |
| INT2 · evaluador | GT COCO diminuto generado en tests | Anotación real (SHR-04) | Mismo formato COCO | Test del evaluador con el GT real sobre pocos fotogramas |
| INT3 · Analytics | `detections.jsonl` de los fixtures (con ruido, pérdidas, oclusiones) | Vision (CV-03) | Se pasa el C3 real a `analytics run` | Validar C3 con su C4; comparar la forma con el fixture más parecido |
| INT3 · evaluador | `ground_truth_tables.json` de fixture | Anotación real (SHR-04) | Mismo esquema C8 | `contracts.validate ground_truth` y evaluación |
| Todos · pipeline | Cada paso con sus fixtures | `scripts/run_pipeline.py` (SHR-02) | Encadena los tres CLI sobre un vídeo | `pytest tests/integration` |

Procedimiento común de sustitución (idéntico al que muestra el HTML):

1. Validar la salida real con `python -m contracts.validate --dir data/outputs/<video_id>`.
2. Colocarla donde se espera, con los mismos nombres de fichero que los fixtures.
3. Ejecutar `pytest tests/contracts tests/integration`.
4. Comparar con el fixture más parecido: se revisan diferencias de **forma**, no de valores.
5. Anotar en el PR qué mock se sustituyó y qué se comprobó.

> **Los datos de ocupación de los fixtures son mocks**: los produce un modelo de referencia muy simple dentro del generador, no el algoritmo de ANA-04. Sirven para comprobar formas y flujos; los valores correctos los define `expected.json` y, después, el ground truth real.

## 8. Estrategia de pruebas

| Nivel | Qué prueba | Dónde | Quién | Cuándo corre |
|---|---|---|---|---|
| Contrato | Los esquemas son válidos, los fixtures validan, casos negativos fallan, reglas semánticas, base temporal, DDL SQLite | `tests/contracts/` | INT3 | En cada PR |
| Unitario | Lógica de cada servicio con entradas mínimas | `services/*/tests/` | Cada dueño | En cada PR de su área |
| Escenario | Analytics sobre S01–S12 comparada con `expected.json` (tolerancia configurable) | `services/analytics/tests/` | INT3 | En cada PR de ANA |
| Integración | Cadena VID→CV→ANA sobre un vídeo sintético corto | `tests/integration/` | INT2 | Desde M2, `-m integration` |
| Documentación | `build_docs.py --check`; rutas del árbol existen; servicios no se importan entre sí | `tests/docs/` | Todos | En cada PR |
| Lentas | Vídeos largos, modelos pesados | marcador `slow` | Cada dueño | Manual |

Principios:

- Los tests unitarios **no descargan modelos ni requieren GPU**; lo que necesita YOLO va marcado `slow`.
- Los vídeos de prueba se **sintetizan** con `cv2.VideoWriter` dentro del test; no se versionan.
- Una prueba de contrato nueva acompaña a cada regla semántica nueva.
- Ningún servicio importa a otro: el test de documentación lo comprueba.

## 9. Definición de terminado

**De una tarea:**

1. Cumple sus criterios de aceptación de [04](04_Reparto_Trabajo.md).
2. Sus tests pasan en local y en el PR; no baja la cobertura de contratos.
3. Sus salidas validan con `contracts.validate`.
4. Los parámetros están en configuración y documentados.
5. El PR está revisado y fusionado; `status.json` actualizado.
6. Si cambia un contrato o un comportamiento observable, la documentación está actualizada y `build_docs.py --check` pasa.

**Del MVP (hito M3):** las 11 funcionalidades obligatorias de [01](01_Requisitos.md) se demuestran con un vídeo real: carga, configuración de mesas, detección, seguimiento, asociación, estados, conteo por mesa, sesiones, estadísticas, visualización y evaluación contra ground truth anotado a mano.

**Del proyecto (hito M6):** MVP evaluado (E1–E5 con resultados registrados), limitaciones documentadas con los errores observados, entorno reproducible desde cero, privacidad cubierta (SHR-03), rama `master` etiquetada.

## 10. Plan de contingencia

| # | Situación | Señal de alerta | Respuesta |
|---|---|---|---|
| 1 | No hay vídeo real con derechos claros | En M2 sigue sin haberlo | Grabación propia autorizada por escrito en un local que lo permita, o vídeo con licencia abierta verificada; si ninguna es posible, **usar el mejor vídeo disponible con permiso docente expreso**, declararlo y acotar las conclusiones. No se sustituye por vídeo generado con IA. |
| 2 | El vídeo real es poco adecuado (ángulo, oclusiones, calidad) | Recall bajo en E1 en la ventana de calibración | Ajustar `imgsz`, modelo (P-01) y preprocesado; reducir el número de mesas evaluadas; documentar la limitación |
| 3 | CV-03 se retrasa | Sin C3 válido al final de F1 | ANA continúa con fixtures; INT1 ayuda con CV-05 (render) o con el baseline clásico; la integración M2 se aplaza, no se rediseña |
| 4 | La distancia entre INT1/INT2/INT3 en horas reales supera el 25 % | Revisión de esfuerzo en M2 | Reasignar tareas recomendadas (ver «Tareas compartidas») y recortar por abajo |
| 5 | La asociación espacial (estrategia A) es insuficiente | Error de conteo por mesa alto en E4 | Pasar a F (permanencia) y G (combinada) antes que a pose; pose solo si queda margen (CV-09) |
| 6 | El rendimiento no permite procesar el vídeo completo | FPS efectivos muy por debajo del necesario | Aumentar `frame_stride`; modelo más pequeño; procesar un tramo representativo y declararlo |
| 7 | Falta de tiempo en la fase final | M4 sin cerrar en S8 | Se recortan primero las **ampliaciones**, luego las **mejoras recomendadas**. Las tareas `mvp` y la evaluación E1–E5 no se tocan |
| 8 | Un integrante deja de estar disponible | Sin avances en dos semanas | Sus tareas `mvp` pasan al integrante con menos carga según la tabla de §3.2; sus contratos no cambian |
| 9 | Cambio de contrato a mitad de camino | Dos PRs de contratos abiertos | Se serializan: uno a la vez, el segundo se rebasa |
| 10 | Un componente de terceros falla (versión de ultralytics, ByteTrack) | Tests de integración rotos tras actualizar | Fijar versiones en `environment.lock.txt`; no actualizar dependencias en la fase final |

## 11. Fixtures y datos de ejemplo

<!-- BEGIN GENERATED:fixtures -->
| Escenario | Qué representa | Dificultad | Sesiones esperadas |
|---|---|---|---|
| `S01_empty_restaurant` | Restaurante vacío: no debe haber ocupación ni sesiones. | easy | 0 |
| `S02_one_client` | Un cliente entra, se sienta en la mesa 1 y se marcha. | easy | 1 |
| `S03_group_table` | Grupo de 4 en la mesa 2; llegan escalonados y uno se va antes (4→3). | easy | 1 |
| `S04_several_tables_occupied` | Varias mesas ocupadas a la vez (2, 3 y 1 clientes); la mesa 4 libre. | easy | 3 |
| `S05_passersby_near_tables` | Tres personas caminan junto a las mesas sin sentarse: no debe haber ocupación. | medium | 0 |
| `S06_person_enters_and_leaves` | Una persona entra, se sienta en la mesa 3 y sale. Incluye postura estimada. | easy | 1 |
| `S07_temporary_occlusion` | Mesa 1 con 2 clientes; uno queda ocluido 8 s y su track cambia de ID al reaparecer. | medium | 1 |
| `S08_detection_dropouts_and_ghosts` | Mesa 2 con 1 cliente y 30 % de pérdidas aleatorias; falsos positivos aislados en la mesa 3; 2 fotogramas con error. | hard | 1 |
| `S09_table_free_to_occupied` | La mesa 4 está libre y pasa a ocupada por 2 clientes (sesión sin fin dentro del vídeo). | easy | 1 |
| `S10_table_occupied_to_free` | La mesa 1 está ocupada al inicio (sesión que empieza antes del vídeo) y queda libre. | easy | 1 |
| `S11_waiter_service_route` | Un camarero hace una ronda deteniéndose 4 s junto a las mesas vacías 2 y 3 y pasando por la 1 (2 clientes). | hard | 1 |
| `S12_temporary_stand_up` | Mesa 3 con 2 clientes; uno se levanta y se ausenta ~30 s y vuelve (el número baja 2→1→2). | medium | 1 |
<!-- END GENERATED:fixtures -->

Regenerar con `python data/fixtures/generate_fixtures.py` (determinista) y validar con `python -m contracts.validate --dir data/fixtures/<escenario>`.
