# RestaurantVision

Sistema de análisis de **ocupación y actividad de un restaurante** mediante visión por computador. Trabajo final de *Visión por Computador* (4.º, Grado en Ingeniería Informática, ULPGC). Grupo de tres integrantes.

A partir de una grabación real de una cámara fija, el sistema detecta y sigue a las personas, las asocia a mesas configuradas, decide con confirmación temporal si cada mesa está libre u ocupada, registra sesiones de ocupación y calcula estadísticas en **tiempo de vídeo**, que se consultan en un dashboard.

> **Estado: fase de planificación.** Existen la documentación, los contratos (esquemas JSON y validador), los escenarios simulados (fixtures) y el diagrama interactivo. **No hay todavía lógica de negocio, ni modelos, ni dashboard funcional.** No se dispone aún de un vídeo real autorizado ni se ha recibido el enunciado oficial de la asignatura (decisión pendiente P-07).

## Empieza aquí

1. Abre [`documentation/arquitectura_y_reparto.html`](documentation/arquitectura_y_reparto.html) en el navegador (funciona sin conexión): arquitectura, reparto, contratos, plan y repositorio, con filtros.
2. Lee, por este orden, [00 Resumen](documentation/00_Resumen_Proyecto.md) → [02 Arquitectura](documentation/02_Arquitectura.md) → [03 Contratos](documentation/03_Contratos_Interfaces.md) → [04 Reparto](documentation/04_Reparto_Trabajo.md) (tu sección).
3. Prepara el entorno ([07](documentation/07_Entorno_Desarrollo.md)):

```powershell
conda env update -n VC_PF -f environment.yml --prune
```

```powershell
conda activate VC_PF
```

4. Comprueba que todo funciona:

```powershell
pytest tests/contracts
```

5. Crea tu rama (`feat/<id-tarea>-<descripcion>`) y empieza por tu **primera tarea independiente** (columna «Orden recomendado» en [04](documentation/04_Reparto_Trabajo.md)).

## Arquitectura en una imagen

```
 Vídeo real ─► Video Processing ─► Computer Vision ─► Occupancy & Analytics ─► Dashboard
 (MP4)          INT1 · VID           INT2 · CV           INT3 · ANA              INT1 · DSH
                  │ C1 metadatos        │ C3/C4 detecciones    │ C5 ocupación · C6 sesiones
                  │ C2 mesas (editor)   │                      │ C7 estadísticas · C9 SQLite
```

Tres servicios Python independientes **sin dependencias entre sí**: solo se comunican mediante ficheros definidos en `contracts/` (JSON, JSONL, SQLite) y un vídeo. Sin Docker, sin servidores. Detalle en [02](documentation/02_Arquitectura.md) y [03](documentation/03_Contratos_Interfaces.md).

## Quién hace qué

| Integrante | Servicio | Directorios propios |
|---|---|---|
| **Integrante 1** | Video Processing + Dashboard + herramientas de anotación | `services/video/`, `dashboard/`, `data/videos`, `data/configs` |
| **Integrante 2** | Computer Vision (YOLO + ByteTrack) + evaluación de detección + pipeline | `services/vision/`, `scripts/` |
| **Integrante 3** | Occupancy & Analytics + custodia de contratos y fixtures | `services/analytics/`, `contracts/`, `data/fixtures/` |

Reparto detallado, tareas, estimaciones y criterios de aceptación: [04_Reparto_Trabajo.md](documentation/04_Reparto_Trabajo.md). Los nombres son provisionales.

## Comandos útiles

```powershell
python -m contracts.validate --dir data/fixtures/S02_one_client
```

```powershell
python data/fixtures/generate_fixtures.py
```

```powershell
python documentation/tools/build_docs.py
```

```powershell
python documentation/tools/build_docs.py --check
```

- `contracts.validate` valida un conjunto de ficheros contra los esquemas y las reglas semánticas.
- `generate_fixtures.py` regenera los 12 escenarios de prueba (determinista).
- `build_docs.py` regenera los bloques `GENERATED` de los Markdown y el HTML desde `documentation/source/project.json`; **no se editan a mano** esos bloques.

## Estructura del repositorio

<!-- BEGIN GENERATED:repo_tree -->
- `.github` [compartido] — Plantilla de PR y CODEOWNERS (a completar con los usuarios de GitHub)
  - `PULL_REQUEST_TEMPLATE.md` [compartido] — Lista de comprobación del PR
  - `CODEOWNERS` [compartido] — Revisores obligatorios por directorio (placeholders)
- `contracts` [INT3] — Contratos: esquemas JSON, validador, base temporal y esquema SQLite. Cambios con aprobación de los tres
  - `schemas` [INT3] — Un JSON Schema por contrato (C1–C8) y common.schema.json
  - `schema_v1.sql` [INT3] — Contrato C9: esquema SQLite
  - `validate.py` [INT3] — Validación (esquema + reglas semánticas) y CLI
  - `timebase.py` [INT3] — Fórmula única fotograma → milisegundos
- `services` [compartido] — Un directorio por servicio; cada uno pertenece a un único integrante
  - `video` [INT1] — Video Processing Service
    - `vc_video` [INT1] — Paquete del servicio (ingesta, preprocesado, editor de mesas, GT) (se creará)
    - `tests` [INT1] — Pruebas del servicio
    - `requirements.txt` [INT1] — Dependencias propias
  - `vision` [INT2] — Computer Vision Service
    - `vc_vision` [INT2] — Paquete del servicio (detector, tracker, escritor, evaluador) (se creará)
    - `tests` [INT2] — Pruebas del servicio
    - `requirements.txt` [INT2] — Dependencias propias
  - `analytics` [INT3] — Occupancy & Analytics Service
    - `vc_analytics` [INT3] — Paquete del servicio (geometría, asociación, FSM, sesiones, stats, SQLite) (se creará)
    - `tests` [INT3] — Pruebas del servicio
    - `requirements.txt` [INT3] — Dependencias propias
- `dashboard` [INT1] — Dashboard Streamlit (solo lee contratos)
  - `app.py` [INT1] — Punto de entrada de Streamlit (se creará)
  - `vc_dashboard` [INT1] — Loaders y componentes (se creará)
  - `requirements.txt` [INT1] — Dependencias propias
- `data` [compartido] — Datos. Solo fixtures, configuraciones y fichas se versionan
  - `videos` [INT1] — Vídeos reales (NO versionados). FICHAS.md sí
  - `samples` [INT1] — Clips y fotogramas de ejemplo pequeños (sin personas identificables)
  - `configs` [INT1] — tables.json de cada grabación real (versionados)
  - `fixtures` [INT3] — Escenarios simulados S01–S12 con salidas mock y generador
  - `outputs` [compartido] — Salidas generadas por <video_id> (NO versionadas)
  - `ground_truth` [compartido] — Anotaciones; solo se versionan las que no contengan imágenes (se creará)
  - `models` [INT2] — Pesos de modelos (NO versionados) (se creará)
- `notebooks` [compartido] — Experimentación; un subdirectorio por integrante
  - `video` [INT1] — Notebooks de INT1 (se creará)
  - `vision` [INT2] — Notebooks de INT2 (se creará)
  - `analytics` [INT3] — Notebooks de INT3 (se creará)
- `scripts` [INT2] — Utilidades de extremo a extremo (run_pipeline.py)
  - `run_pipeline.py` [INT2] — Encadena los servicios mediante sus CLIs (se creará)
- `tests` [compartido] — Pruebas transversales
  - `contracts` [INT3] — Pruebas de contrato (esquemas, fixtures, reglas)
  - `integration` [INT2] — Pruebas de integración entre servicios
  - `docs` [INT1] — Comprueba que HTML y Markdown están sincronizados con project.json
- `documentation` [compartido] — Documentación. Los bloques generados no se editan a mano
  - `project.json` [compartido] — Fuente estructurada única (tareas, riesgos, contratos…)
  - `status.json` [compartido] — Estado de cada tarea (cada uno edita solo las suyas)
  - `build_docs.py` [compartido] — Genera el HTML y los bloques de los Markdown
  - `arquitectura_y_reparto.html` [compartido] — Herramienta visual autónoma (generada)
- `environment.yml` [INT3] — Entorno Conda VC_PF
- `pyproject.toml` [INT3] — Configuración de pytest (rutas de importación)
- `README.md` [compartido] — Punto de entrada del proyecto
- `.gitignore` [compartido] — Exclusiones: vídeos, modelos, salidas, entornos
<!-- END GENERATED:repo_tree -->

## Documentación

| Documento | Contenido |
|---|---|
| [00_Resumen_Proyecto](documentation/00_Resumen_Proyecto.md) | Introducción, problema, solución, alcance |
| [01_Requisitos](documentation/01_Requisitos.md) | Requisitos funcionales y no funcionales, criterios de aceptación |
| [02_Arquitectura](documentation/02_Arquitectura.md) | Servicios, flujo de datos, decisiones |
| [03_Contratos_Interfaces](documentation/03_Contratos_Interfaces.md) | Contratos C1–C9, coordenadas, tiempo, errores, versionado |
| [04_Reparto_Trabajo](documentation/04_Reparto_Trabajo.md) | Tareas por integrante, matriz, carga |
| [05_Plan_Desarrollo](documentation/05_Plan_Desarrollo.md) | Fases, hitos, Git, pruebas, contingencia |
| [06_Evaluacion_Experimental](documentation/06_Evaluacion_Experimental.md) | Métricas, ground truth, experimentos, plantillas |
| [07_Entorno_Desarrollo](documentation/07_Entorno_Desarrollo.md) | Entorno `VC_PF`, instalación, ejecución |
| [08_Riesgos_Decisiones](documentation/08_Riesgos_Decisiones.md) | Riesgos, decisiones, limitaciones, privacidad |

## Privacidad

Solo se usan vídeos con autorización o licencia verificada. No hay reconocimiento facial; los identificadores de seguimiento son temporales. Los vídeos, las imágenes con personas y los modelos **no se suben** al repositorio. Detalle en [08 §5](documentation/08_Riesgos_Decisiones.md).

## Aviso sobre los fixtures

Los ficheros `occupancy.jsonl`, `sessions.jsonl` y `stats.json` de `data/fixtures/` son **mocks** producidos por un modelo de referencia muy simple. Sirven para desarrollar y probar contratos, no son resultados del sistema. Ver [`data/fixtures/README.md`](data/fixtures/README.md).
