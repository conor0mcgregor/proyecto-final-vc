# 00 · Resumen del proyecto

> **RestaurantVision** — Sistema inteligente de análisis de ocupación y actividad de restaurantes mediante visión por computador.
> Versión de la documentación: 0.1 (fase de planificación). Contratos: 1.0.

## 1. Introducción

RestaurantVision convierte una grabación de vídeo de un restaurante real —cámara fija y elevada que ve varias mesas, clientes y zonas de tránsito— en **información estructurada y medible**: qué personas hay, qué mesas están ocupadas, durante cuánto tiempo, con cuántos clientes y cómo evoluciona la ocupación.

El proyecto se organiza como **tres servicios Python independientes** (vídeo, visión, analítica) más un dashboard, que se comunican exclusivamente mediante **contratos de datos** (JSON, JSONL, SQLite y un fichero de vídeo) validados con JSON Schema. Esa decisión permite que tres personas trabajen en paralelo sin esperar unas a otras.

## 2. Contexto académico

Trabajo final de la asignatura **Visión por Computador (VC)**, 4.º curso del Grado en Ingeniería Informática (ULPGC), realizado por un grupo de tres estudiantes.

- El objetivo académico es demostrar que se aplican técnicas de visión por computador para resolver un problema real: procesamiento de imágenes, detección de objetos, seguimiento, análisis espacial y temporal y extracción de información útil.
- **No se busca** ejecutar un YOLO preentrenado y enseñar cajas. Se busca un sistema completo, **evaluado con datos anotados** y con las limitaciones documentadas.

> **Aviso sobre los requisitos académicos.** Al preparar este plan se inspeccionó el repositorio (vacío salvo la configuración del IDE) y la carpeta hermana de la asignatura (temas de teoría en PDF y las prácticas P1–P5). **No se encontró el enunciado ni los criterios de evaluación del trabajo final.** Los PDF de teoría no pudieron leerse en el entorno de trabajo, por lo que no se ha derivado ningún requisito de ellos. Este plan no inventa requisitos académicos: la decisión **P-07** (documento 08) recoge que deben contrastarse con el enunciado oficial y con el profesorado en la primera semana.

## 3. Problema

Un restaurante genera mucha información visual que nadie cuantifica: cuántas mesas están realmente ocupadas, cuánto dura cada ocupación, cuántos clientes hay por mesa, cuándo se llena el local. Medirlo a mano es costoso y subjetivo.

Hacerlo automáticamente con vídeo es difícil por motivos concretos:

- **Oclusiones**: las mesas, sillas y otras personas tapan a los clientes sentados.
- **Perspectiva**: desde una cámara elevada las personas sentadas ocupan pocos píxeles y se parecen a las de pie.
- **Ruido temporal**: una detección aislada o una pérdida de dos segundos no deben cambiar el estado de una mesa.
- **Ambigüedad de roles**: un camarero parado junto a una mesa se parece a un cliente.
- **Validez estadística**: un vídeo de pocos minutos no permite hablar de «horas punta».

## 4. Motivación

- Es un problema real, con datos reales y sin respuesta trivial.
- Obliga a combinar varias áreas de la asignatura: preprocesado clásico, detección, seguimiento, geometría, razonamiento temporal y evaluación.
- Permite medir decisiones técnicas (¿ayuda el preprocesado?, ¿qué estrategia de asociación es mejor?, ¿cuánto tiempo hay que esperar para confirmar una ocupación?) en lugar de asumirlas.
- Se respeta la privacidad: el objetivo es la **ocupación del local**, no identificar a los clientes.

## 5. Solución propuesta

```
Vídeo real ─► Procesamiento de vídeo ─► Detección y seguimiento ─► Análisis de ocupación ─► Persistencia y estadísticas ─► Dashboard
  (MP4)        INT1 · VID-xx              INT2 · CV-xx               INT3 · ANA-xx              INT3 · ANA-05/06              INT1 · DSH-xx
```

1. **Video Processing Service (INT1)** valida el vídeo, fija la base temporal, aplica preprocesado clásico si se demuestra útil y provee las herramientas de configuración de mesas y de anotación.
2. **Computer Vision Service (INT2)** detecta personas con YOLO, las sigue con ByteTrack y exporta `detections.jsonl` con un manifest de procedencia.
3. **Occupancy & Analytics Service (INT3)** asocia personas a mesas con criterio espacial y temporal, decide libre/ocupada con una máquina de estados, registra sesiones, calcula estadísticas y las persiste en SQLite.
4. **Dashboard (INT1)** lee los contratos y presenta vídeo analizado, estados, estadísticas, histórico y exportaciones.

La arquitectura detallada está en [02_Arquitectura.md](02_Arquitectura.md) y los contratos en [03_Contratos_Interfaces.md](03_Contratos_Interfaces.md).

## 6. Objetivos

**Objetivo general.** Construir y evaluar un sistema que, a partir de un vídeo real de restaurante, determine la ocupación de cada mesa y calcule estadísticas válidas en tiempo de vídeo.

**Objetivos específicos.**

1. Definir contratos de datos que permitan el desarrollo en paralelo y la sustitución de datos simulados por reales sin cambiar código.
2. Detectar y seguir personas y medir su rendimiento (precisión, recall, F1, error de conteo, FPS).
3. Asociar personas a mesas y estabilizar la decisión con confirmación temporal configurable.
4. Registrar sesiones de ocupación tratando correctamente las que empiezan antes o terminan después del vídeo.
5. Evaluar con ground truth anotado a mano y comparar al menos: con/sin preprocesado, dos modelos, dos estrategias de asociación y detección instantánea frente a confirmación temporal.
6. Documentar con honestidad las limitaciones (cámara, oclusiones, camareros, tamaño de la muestra).

## 7. Alcance

<!-- BEGIN GENERATED:mvp_scope -->
**Obligatorias para el MVP**

- Cargar un vídeo real de restaurante y extraer sus metadatos
- Configurar las regiones de las mesas (polígonos)
- Detectar y seguir personas (YOLO + ByteTrack)
- Asociar personas a mesas con criterio espacial y temporal
- Estado libre/ocupada con confirmación temporal y recuento por mesa
- Sesiones de ocupación con censura
- Estadísticas básicas en tiempo de vídeo, con salvaguardas
- Dashboard con vídeo analizado, estados y estadísticas
- Evaluación con datos anotados manualmente (E1–E5)
- Contratos validados, fixtures y pruebas

**Mejoras recomendadas**

- Distinguir sentado/de pie con pose (CV-09, ANA-10)
- Heurísticas de personal y tránsito (ANA-09)
- Anonimización de exportaciones (VID-06)
- Histórico entre ejecuciones y exportación (DSH-04)
- Pulido de UX (DSH-05)

**Ampliaciones opcionales**

- Detección automática de mesas (ANA-11)
- Baseline clásico de movimiento (VID-08)
- Robustez por condiciones (CV-10)
- Ajuste fino del detector (CV-11)

**Fuera del alcance inicial**

- Reconocimiento facial o re-identificación de personas
- Procesamiento en tiempo real o en directo
- Varias cámaras o fusión entre cámaras
- Predicción de demanda o recomendaciones de personal
- Integración con TPV, reservas o sistemas del local
- Detectar platos, comida o limpieza de mesa
- Distinguir camareros y clientes de forma garantizada
- Docker, servidores HTTP, colas de mensajes o despliegue en la nube
- Horas punta reales sin duración ni hora de grabación suficientes
<!-- END GENERATED:mvp_scope -->

### Funcionalidades principales

<!-- BEGIN GENERATED:summary_features -->
- Ingesta de vídeo con metadatos y base temporal en tiempo de vídeo
- Preprocesado clásico configurable y evaluado (CLAHE, gamma, denoise)
- Detección de personas (YOLO) y seguimiento (ByteTrack) con manejo de pérdidas
- Editor de mesas por polígonos: superficie, zonas de asiento y zonas de exclusión
- Asociación persona-mesa espacial + temporal y máquina de estados de 4 estados
- Sesiones de ocupación con censura (empiezan antes / terminan después del vídeo)
- Estadísticas y series temporales con salvaguardas de validez
- Dashboard Streamlit con vídeo analizado, gráficas, histórico y exportación
- Evaluación con ground truth anotado y experimentos comparativos
<!-- END GENERATED:summary_features -->

## 8. Tecnologías

<!-- BEGIN GENERATED:summary_tech -->
| Tecnología | Uso en el proyecto |
|---|---|
| Python 3.11 | Lenguaje de todos los servicios |
| Anaconda · entorno VC_PF | Entorno reproducible compartido |
| OpenCV | Lectura de vídeo, preprocesado clásico, dibujo, herramientas de anotación |
| NumPy · Pandas | Cálculo numérico y tablas de resultados |
| Ultralytics YOLO (11) | Detección de personas y, opcionalmente, pose |
| ByteTrack (Ultralytics) | Seguimiento multi-objeto |
| SQLite | Persistencia e histórico (biblioteca estándar) |
| JSON / JSONL + JSON Schema | Contratos de datos entre servicios |
| Streamlit · Plotly | Dashboard y gráficas interactivas |
| Matplotlib | Figuras para la memoria |
| Pytest | Pruebas unitarias, de contrato e integración |
| Git · GitHub | Control de versiones, PRs y revisión |
| Jupyter | Experimentación (no es código de producción) |
<!-- END GENERATED:summary_tech -->

Las tecnologías son propuestas iniciales; las decisiones y alternativas están justificadas en [02_Arquitectura.md](02_Arquitectura.md) §9 y [08_Riesgos_Decisiones.md](08_Riesgos_Decisiones.md). No se introduce Docker, servidores HTTP ni colas de mensajes: no hay una necesidad técnica que lo justifique.

## 9. Cómo leer esta documentación

| Documento | Para qué |
|---|---|
| [01_Requisitos.md](01_Requisitos.md) | Qué debe hacer el sistema y cómo se acepta |
| [02_Arquitectura.md](02_Arquitectura.md) | Cómo está dividido y por qué |
| [03_Contratos_Interfaces.md](03_Contratos_Interfaces.md) | Formatos exactos entre servicios (**leer antes de programar**) |
| [04_Reparto_Trabajo.md](04_Reparto_Trabajo.md) | Qué hace cada integrante, tarea a tarea |
| [05_Plan_Desarrollo.md](05_Plan_Desarrollo.md) | Orden, hitos, ramas y pruebas |
| [06_Evaluacion_Experimental.md](06_Evaluacion_Experimental.md) | Cómo se mide y qué experimentos hay |
| [07_Entorno_Desarrollo.md](07_Entorno_Desarrollo.md) | Entorno `VC_PF` y ejecución |
| [08_Riesgos_Decisiones.md](08_Riesgos_Decisiones.md) | Riesgos, decisiones y privacidad |
| [arquitectura_y_reparto.html](arquitectura_y_reparto.html) | Versión visual e interactiva de todo lo anterior |
