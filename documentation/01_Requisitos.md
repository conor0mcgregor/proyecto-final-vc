# 01 · Requisitos

## 1. Requisitos funcionales

Cada requisito indica su prioridad y las tareas del [reparto](04_Reparto_Trabajo.md) que lo implementan (trazabilidad requisito → tarea).

<!-- BEGIN GENERATED:requirements -->
| ID | Requisito funcional | Prioridad | Tareas |
|---|---|---|---|
| RF-01 | Cargar y validar un vídeo y rechazar entradas inválidas con error claro | MVP | VID-01 |
| RF-02 | Extraer metadatos (resolución, FPS, duración, nº de fotogramas) y fijar una base temporal en tiempo de vídeo | MVP | VID-01 |
| RF-03 | Muestrear fotogramas (frame_stride) y analizar un segmento configurable | MVP | VID-01, CV-01 |
| RF-04 | Aplicar preprocesado configurable y evaluar su efecto antes de adoptarlo | MVP | VID-02, VID-07 |
| RF-05 | Configurar mesas con polígonos (superficie, zonas de asiento y exclusión) con identificador único | MVP | VID-03, ANA-01 |
| RF-06 | Detectar personas con bounding box y confianza | MVP | CV-02 |
| RF-07 | Seguir personas con identificadores entre fotogramas | MVP | CV-03 |
| RF-08 | Gestionar oclusiones, pérdidas y errores de detección sin cambios espurios de estado | MVP | CV-04, ANA-03 |
| RF-09 | Contabilizar las personas visibles por fotograma | MVP | ANA-05 |
| RF-10 | Asociar personas a mesas con criterio espacial y temporal y sin contar personas en tránsito | MVP | ANA-02 |
| RF-11 | Decidir mesa libre/ocupada con máquina de estados y confirmación temporal configurable | MVP | ANA-03 |
| RF-12 | Contar clientes por mesa con recuento estabilizado | MVP | ANA-03 |
| RF-13 | Registrar sesiones de ocupación, incluidas las que empiezan antes o terminan después del vídeo | MVP | ANA-04 |
| RF-14 | Calcular estadísticas: mesas totales/ocupadas/libres, % ocupación, personas visibles, media por mesa ocupada, tiempos y media de ocupación, sesiones, rotación y distribución de clientes | MVP | ANA-05 |
| RF-15 | Calcular estadísticas en tiempo de vídeo y no presentar horas punta sin duración ni información temporal suficientes | MVP | ANA-05, DSH-03 |
| RF-16 | Persistir resultados e histórico en SQLite | MVP | ANA-06 |
| RF-17 | Dashboard: seleccionar grabación y consultar el vídeo original y el analizado | MVP | DSH-01, DSH-02 |
| RF-18 | Dashboard: ver detecciones, IDs, mesas libres/ocupadas y personas por mesa | MVP | DSH-02, CV-05 |
| RF-19 | Dashboard: estadísticas generales y gráficas temporales | MVP | DSH-03 |
| RF-20 | Consultar históricos y exportar resultados | Recomendada | DSH-04 |
| RF-21 | Evaluar el sistema con datos anotados manualmente (detección, conteo, estado de mesa, sesiones) | MVP | VID-04, CV-06, ANA-08, SHR-04 |
| RF-22 | Investigar la distinción sentado/de pie | Recomendada | CV-09, ANA-10 |
| RF-23 | Anonimizar los vídeos exportados | Recomendada | VID-06 |
| RF-24 | Reducir falsos clientes por personal de sala sin afirmar una separación perfecta | Recomendada | ANA-02, ANA-09 |
| RF-25 | Proponer mesas automáticamente (ampliación) | Opcional | ANA-11 |
| RF-26 | Cada servicio se ejecuta de forma independiente con datos de ejemplo | MVP | ANA-07, CV-01, VID-01, DSH-01 |
| RF-27 | Validar automáticamente todos los contratos | MVP | SHR-01 |
<!-- END GENERATED:requirements -->

## 2. Requisitos no funcionales

<!-- BEGIN GENERATED:nonfunctional -->
| ID | Requisito | Descripción |
|---|---|---|
| RNF-01 | Reproducibilidad | Entorno VC_PF reproducible, semillas fijadas y manifest con versión de modelo, parámetros y hash de entradas. |
| RNF-02 | Modularidad e independencia | Ningún servicio importa código de otro. Solo comparten el paquete contracts. Se comunican por ficheros conformes a los esquemas. |
| RNF-03 | Rendimiento | Se medirá FPS de procesamiento y tiempo total (E3). No se fija un objetivo antes de conocer el hardware del equipo y el vídeo real. |
| RNF-04 | Privacidad | Sin reconocimiento facial; identificadores de seguimiento temporales; resultados agregados preferentes; vídeos e imágenes con personas no se versionan. |
| RNF-05 | Mantenibilidad | Código con docstrings y pruebas; funciones puras para la lógica; parámetros en configuración, no en constantes. |
| RNF-06 | Portabilidad | Funcionar en Windows y Linux; rutas relativas con «/» en los contratos. |
| RNF-07 | Usabilidad | Dashboard claro, con avisos visibles de las limitaciones de cada cifra. |
| RNF-08 | Robustez ante entradas | Entradas inválidas producen errores explícitos con código de salida del contrato, nunca resultados silenciosamente erróneos. |
| RNF-09 | Trazabilidad | Toda salida enlaza con la ejecución que la produjo (manifest, config_digest, run_id). |
<!-- END GENERATED:nonfunctional -->

## 3. Restricciones

- **Datos reales**: el sistema se evalúa con grabaciones de restaurantes **reales** (no generadas por IA ni simuladas). Los fixtures simulados solo sirven para desarrollar y probar el código.
- **Cámara fija**: las mesas se configuran una vez por grabación. Si la cámara se mueve, la configuración deja de valer.
- **Sin enunciado oficial en el repositorio**: los requisitos académicos están pendientes de contrastar (decisión P-07). No se asume ninguno.
- **Sin vídeos disponibles todavía**: el diseño no puede depender de un vídeo concreto (riesgo R-01).
- **Tres personas**, con una dedicación semanal y un calendario aún desconocidos (P-08).
- **Entorno**: Python 3.11 en el entorno Anaconda `VC_PF`; Windows y Linux deben funcionar.
- **Complejidad**: sin Docker, servidores, colas ni infraestructura distribuida.
- **Privacidad**: sin reconocimiento facial; los vídeos e imágenes con personas no se versionan.
- **Tiempo de vídeo**: todas las estadísticas usan el tiempo del vídeo, nunca el tiempo de procesamiento.

## 4. Criterios de aceptación

### 4.1 Del sistema (MVP)

| # | Criterio | Cómo se comprueba |
|---|---|---|
| A-01 | Un vídeo real recorre el pipeline completo con un solo comando y todos los ficheros intermedios validan contra los esquemas | `scripts/run_pipeline.py` + `python -m contracts.validate --dir data/outputs/<video_id>` |
| A-02 | Las mesas de la grabación están configuradas con el editor y el `tables.json` valida | Editor (VID-03) + validador |
| A-03 | Una detección aislada o una pérdida corta no cambian el estado de una mesa | Fixtures S07, S08 y tests de la máquina de estados |
| A-04 | Las sesiones que empiezan antes o terminan después del vídeo se marcan como censuradas y no entran en las medias de duración | Fixtures S09, S10, S04; tests de estadísticas |
| A-05 | Con una ventana corta no se muestran periodos de mayor/menor ocupación | Fixture S02 (`peak_analysis.available = false`) y dashboard |
| A-06 | El dashboard muestra vídeo analizado, estados por mesa, personas por mesa, estadísticas y gráficas temporales, sin recalcular métricas | Revisión manual con fixtures y con el vídeo real |
| A-07 | Existe una evaluación con ground truth anotado que cubre detección, conteo, estado de mesa y sesiones | Experimentos E1–E5 registrados en el documento 06 |
| A-08 | Cada servicio se ejecuta y se prueba por separado con datos de ejemplo | `pytest services/<svc>/tests` |
| A-09 | El entorno `VC_PF` se reconstruye desde cero con `environment.yml` | Procedimiento del documento 07 |
| A-10 | Ningún vídeo, imagen con personas ni modelo está en el repositorio | `git ls-files` y `.gitignore` |

### 4.2 De cada tarea

Cada tarea del reparto tiene sus propios criterios de aceptación en [04_Reparto_Trabajo.md](04_Reparto_Trabajo.md). Una tarea está **terminada** según la definición de terminado de [05_Plan_Desarrollo.md](05_Plan_Desarrollo.md) §9.

## 5. Priorización de funcionalidades

### 5.1 Clasificación (MoSCoW adaptada)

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

### 5.2 Tareas por prioridad

<!-- BEGIN GENERATED:prioritization -->
| Tarea | Título | Responsable | Prioridad | Fase |
|---|---|---|---|---|
| ANA-01 | Geometría y configuración de mesas | Integrante 3 | MVP | F1 |
| ANA-02 | Asociación persona-mesa | Integrante 3 | MVP | F1 |
| ANA-03 | Máquina de estados de mesa y recuento estabilizado | Integrante 3 | MVP | F1 |
| ANA-04 | Sesiones de ocupación | Integrante 3 | MVP | F2 |
| ANA-05 | Estadísticas y series temporales | Integrante 3 | MVP | F3 |
| ANA-06 | Persistencia SQLite y CLI de análisis | Integrante 3 | MVP | F3 |
| ANA-07 | Mantenimiento de fixtures y casos de borde | Integrante 3 | MVP | F1 |
| ANA-08 | Evaluación de ocupación y experimentos E4/E5 | Integrante 3 | MVP | F4 |
| CV-01 | Lectura del flujo de análisis y CLI del servicio | Integrante 2 | MVP | F1 |
| CV-02 | Detector YOLO de personas | Integrante 2 | MVP | F1 |
| CV-03 | Seguimiento ByteTrack y escritura de C3/C4 | Integrante 2 | MVP | F1 |
| CV-04 | Oclusiones, pérdidas e identificadores | Integrante 2 | MVP | F2 |
| CV-05 | Render de depuración de detecciones | Integrante 2 | MVP | F2 |
| CV-06 | Evaluador de detección y seguimiento | Integrante 2 | MVP | F4 |
| CV-07 | Benchmark de rendimiento y comparación de modelos (E3) | Integrante 2 | MVP | F4 |
| CV-08 | Pre-anotación asistida de cajas de personas (COCO) | Integrante 2 | MVP | F3 |
| DSH-01 | Esqueleto del dashboard y capa de lectura de contratos | Integrante 1 | MVP | F1 |
| DSH-02 | Vista de vídeo, mesas y ocupación en el tiempo | Integrante 1 | MVP | F3 |
| DSH-03 | Estadísticas y gráficas temporales | Integrante 1 | MVP | F3 |
| SHR-01 | Contratos, repositorio y entorno VC_PF | Integrante 3 | MVP | F1 |
| SHR-02 | Pipeline de extremo a extremo y pruebas de integración | Integrante 2 | MVP | F2 |
| SHR-03 | Vídeos reales: adquisición, autorización y ficha de datos | Integrante 1 | MVP | F1 |
| SHR-04 | Anotación manual del ground truth | Integrante 1 | MVP | F4 |
| SHR-05 | Memoria final, presentación y demo | Integrante 3 | MVP | F6 |
| VID-01 | Ingesta, validación y metadatos de vídeo | Integrante 1 | MVP | F1 |
| VID-02 | Preprocesado clásico y vídeo preparado | Integrante 1 | MVP | F2 |
| VID-03 | Editor de mesas (herramienta OpenCV) | Integrante 1 | MVP | F2 |
| VID-04 | Ground truth de mesas, muestreo y guía de anotación | Integrante 1 | MVP | F3 |
| VID-07 | Experimento E2: influencia del preprocesado en la detección | Integrante 1 | MVP | F4 |
| ANA-09 | Heurísticas de personal y tránsito | Integrante 3 | Recomendada | F5 |
| ANA-10 | Asociación asistida por pose | Integrante 3 | Recomendada | F5 |
| CV-09 | Pose y clasificación sentado/de pie | Integrante 2 | Recomendada | F5 |
| DSH-04 | Histórico y exportación de resultados | Integrante 1 | Recomendada | F5 |
| DSH-05 | Pulido de UX y accesibilidad | Integrante 1 | Recomendada | F5 |
| VID-06 | Anonimización de vídeos exportados | Integrante 1 | Recomendada | F5 |
| ANA-11 | Detección automática de mesas (ampliación) | Integrante 3 | Opcional | F5 |
| CV-10 | Robustez ante oclusión e iluminación (E8) | Integrante 2 | Opcional | F5 |
| CV-11 | Ajuste fino con datos propios (E9) | Integrante 2 | Opcional | F5 |
| VID-08 | Baseline clásico: detección de movimiento | Integrante 1 | Opcional | F5 |
<!-- END GENERATED:prioritization -->

Regla de recorte: si falta tiempo se recorta **de abajo arriba** (opcionales → recomendadas); las obligatorias no se tocan. Véase el plan de contingencia en [05_Plan_Desarrollo.md](05_Plan_Desarrollo.md) §10.
