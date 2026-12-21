# 07 · Entorno de desarrollo

> Entorno único para los tres servicios: **Anaconda, entorno `VC_PF`, Python 3.11**, como en las prácticas de la asignatura. No hay Docker ni servidores. Los comandos están en PowerShell (Windows), que es el entorno del grupo; en Linux/macOS cambian solo las rutas.

## 1. Estado actual (comprobado)

- El entorno `VC_PF` existe y contiene Python 3.11 con solo `pip`, `setuptools` y `wheel`: **está vacío de dependencias del proyecto**. Hay que instalar `environment.yml` (§3).
- Las prácticas usaron `ultralytics`, `torch` y `opencv-python` en otro entorno; no se reutiliza para evitar mezclar versiones.
- No se ha fijado todavía el hardware (P-10): si hay GPU NVIDIA se instala PyTorch con CUDA; si no, CPU (§4).

## 2. Dependencias

| Paquete | Para qué | Quién lo usa |
|---|---|---|
| `python=3.11` | Intérprete | Todos |
| `numpy`, `pandas` | Cálculo y tablas | Todos |
| `opencv-python` | Vídeo y preprocesado, editor de mesas, render | INT1, INT2 |
| `ultralytics` (trae `torch`) | YOLO11, ByteTrack | INT2 |
| `jsonschema`, `referencing` | Validación de contratos | Todos |
| `streamlit`, `plotly` | Dashboard | INT1 |
| `matplotlib` | Figuras de la memoria | Todos |
| `pytest` | Pruebas | Todos |
| `jupyter` | Experimentación | Todos |

Reglas:

- **Una sola variante de OpenCV**: `opencv-python`. No instalar `opencv-python-headless` ni `opencv-contrib-python` en el mismo entorno (se pisan mutuamente; el entorno de las prácticas tiene los tres y da problemas). Si se necesita `cv2.ximgproc` u otros módulos *contrib*, se discute y se cambia para todos.
- `environment.yml` es la fuente de verdad. Los `requirements.txt` de cada servicio documentan **qué necesita cada servicio** (sirven para ver acoplamientos y para ejecutar un servicio aislado), no para crear entornos distintos.
- Un servicio no puede importar paquetes que no figuren en su `requirements.txt`. Los servicios no se importan entre sí.
- Las versiones se fijan con rango en `environment.yml` y exactas en `environment.lock.txt` (§7).

## 3. Instalación

Desde la raíz del repositorio, en *Anaconda Prompt* o PowerShell con `conda` disponible:

```powershell
conda env update -n VC_PF -f environment.yml --prune
```

```powershell
conda activate VC_PF
```

Instalar los paquetes del repositorio no es necesario: `pyproject.toml` configura `pytest` con las rutas (`pythonpath`) de cada servicio. Fuera de `pytest`, los CLI se ejecutan con `python -m` desde la raíz del repositorio; `contracts` se encuentra solo, y para los paquetes de servicio se añade su `src` a `PYTHONPATH` en esa sesión (o, mejor, se ejecuta `python -m` con la variable puesta solo para tu servicio):

```powershell
python -m contracts.validate --dir data/fixtures/S02_one_client
```

```powershell
$env:PYTHONPATH = "services/vision/src"; python -m vc_vision run --help
```

Cada servicio solo necesita su propio `src` en `PYTHONPATH`; si alguno necesita el de otro, es un fallo de diseño (véase [02](02_Arquitectura.md) §4).

Si la creación desde cero falla (`VC_PF` no existe):

```powershell
conda env create -n VC_PF -f environment.yml
```

Comprobar la instalación:

```powershell
python -c "import cv2, numpy, pandas, jsonschema, ultralytics; print(cv2.__version__, numpy.__version__)"
```

## 4. PyTorch: CPU o GPU

`environment.yml` instala la variante por defecto de `ultralytics`/`torch` (suficiente para CPU). Para GPU NVIDIA:

1. Comprobar el controlador con `nvidia-smi`.
2. Instalar `torch` con la variante CUDA indicada en la página oficial de PyTorch **dentro de `VC_PF`**, después del `environment.yml`.
3. Verificar:

```powershell
python -c "import torch; print(torch.__version__, torch.cuda.is_available())"
```

Cualquier opción debe registrarse en la ficha de ejecución de cada experimento ([06](06_Evaluacion_Experimental.md) §9.1). Los resultados de FPS **no son comparables** entre equipos distintos.

## 5. Ejecución independiente de cada servicio

Los CLI son los definidos en [02](02_Arquitectura.md) §5. Cada integrante necesita solo lo siguiente:

| Integrante | Necesita | Primer comando de comprobación |
|---|---|---|
| INT1 | Un MP4 cualquiera; fixtures para el dashboard | `pytest services/video` · `streamlit run dashboard/app.py` (cuando exista) |
| INT2 | Un MP4 con personas; la C1 escrita a mano o de un fixture | `pytest services/vision -m "not slow"` |
| INT3 | Fixtures S01–S12 | `pytest services/analytics tests/contracts` |

Pasos concretos de la primera sesión de cada uno están en la sección «Orden recomendado» de [04](04_Reparto_Trabajo.md). Ninguno necesita esperar a los demás.

Estructura de salida (todos los servicios escriben aquí, nunca en `data/fixtures/`):

```
data/outputs/<video_id>/
  video_metadata.json        # C1
  tables.json                # C2
  detections.jsonl           # C3
  detections.manifest.json   # C4
  occupancy.jsonl            # C5
  sessions.jsonl             # C6
  stats.json                 # C7
  analytics.sqlite           # C9
```

## 6. Pruebas

```powershell
pytest tests/contracts                    # contratos y fixtures (INT3, ~30 s)
```

```powershell
pytest services/video services/vision services/analytics -m "not slow"
```

```powershell
pytest tests/integration -m integration   # desde M2
```

```powershell
python documentation/tools/build_docs.py --check   # docs sincronizados con project.json
```

- `pyproject.toml` define `pythonpath`, `testpaths` y los marcadores `integration` y `slow`.
- Los tests no usan la red ni descargan modelos. Los que necesitan pesos de YOLO llevan `@pytest.mark.slow`.
- Un vídeo de prueba se genera dentro del test con `cv2.VideoWriter`.

## 7. Reproducibilidad

1. **Entorno**: `environment.yml` (rangos) + `environment.lock.txt` (versiones exactas). Se genera cuando el entorno ya funciona y **se actualiza solo con PR**:

```powershell
conda env export -n VC_PF --no-builds > environment.lock.txt
```

2. **Datos**: cada vídeo real tiene ficha y *hash* SHA-256 en `data/videos/FICHAS.md`; el vídeo no se versiona. Los fixtures se regeneran de forma determinista con `python data/fixtures/generate_fixtures.py`.
3. **Modelos**: los pesos (`*.pt`) no se versionan; se registra el nombre y la versión de `ultralytics` en cada experimento. Se descargan la primera vez que se ejecuta Vision.
4. **Parámetros**: viven en ficheros de configuración versionados; cada ejecución guarda en C4 (`detections.manifest.json`) el modelo, `imgsz`, `frame_stride`, umbrales y versión del esquema.
5. **Aleatoriedad**: semilla fija y registrada.
6. **Entrega**: antes de M6, crear el entorno **desde cero** en una máquina limpia y ejecutar el pipeline sobre un fixture y sobre el vídeo de demostración, según el `README.md` principal.

## 8. Qué no entra en el repositorio

Ver `.gitignore`: vídeos, imágenes con personas, modelos, `data/outputs/`, GT con imágenes, entornos y cachés, `.idea/workspace.xml`.

> **Aviso:** el repositorio ya versiona la carpeta `.idea/` (viene del *commit* inicial). No se ha modificado. Para dejar de versionar los ficheros personales del IDE se puede hacer, cuando el grupo lo decida, `git rm -r --cached .idea` seguido de un *commit*; el `.gitignore` ya la excluye para altas nuevas.

## 9. Problemas frecuentes

| Síntoma | Causa probable | Solución |
|---|---|---|
| `ModuleNotFoundError: contracts` | Se ejecuta fuera de la raíz del repositorio | Ejecutar desde la raíz o usar `pytest`, que ya configura `pythonpath` |
| `cv2` se comporta de forma rara o falla `imshow` | Varias variantes de OpenCV instaladas | `pip uninstall opencv-python-headless opencv-contrib-python` y reinstalar `opencv-python` |
| `ModuleNotFoundError: referencing` | `jsonschema` antiguo | `pip install -U "jsonschema>=4.18"` |
| YOLO muy lento | CPU | Subir `frame_stride`, usar `yolo11n`, reducir `imgsz`; ver P-01 y P-10 |
| Los tests de contrato tardan mucho | Validan los 12 escenarios | Normal (~30 s); usar `-k S02` para uno |
