# 08 · Riesgos y decisiones

> Las tablas de riesgos, decisiones y decisiones pendientes se **generan** desde [`source/project.json`](source/project.json). Las secciones de limitaciones y privacidad son texto fijo. Una decisión «pendiente» (P-xx) es una hipótesis de trabajo que **todavía no se ha validado**: la columna «Cómo se valida» dice con qué experimento o dato se cerrará.

## 1. Riesgos

Probabilidad e impacto son estimaciones cualitativas del grupo (baja / media / alta), no medidas. El responsable vigila el riesgo y propone la mitigación; no tiene por qué ejecutarla solo.

<!-- BEGIN GENERATED:risks -->
| ID | Riesgo | Área | Prob. | Impacto | Responsable | Mitigación |
|---|---|---|---|---|---|---|
| R-01 | No se consigue un vídeo real con derechos de uso claros | Datos | alta | alto | INT1 | Empezar SHR-03 en la semana 1; abrir varias vías en paralelo (grabación propia con autorización por escrito, permiso del titular, licencia abierta verificada). Mientras tanto desarrollar con fixtures y con cualquier vídeo con personas para VID/CV. |
| R-02 | Cámara con perspectiva o resolución que dificulta ver a las personas sentadas (ocluidas por mesas) | Datos | media | alto | INT2 | Definir criterios de aceptación del vídeo (SHR-03); medir recall por condición (E8); ajustar tamaño de entrada y umbral; aceptar y documentar limitaciones. |
| R-03 | El detector preentrenado rinde peor con personas sentadas desde arriba | Técnico | media | medio | INT2 | E3 con varios modelos y tamaños; considerar ajuste fino (CV-11); el MVP exige medir y documentar, no un valor concreto. |
| R-04 | Cambios de ID del seguimiento tras oclusiones rompen la lógica por identidad | Técnico | alta | medio | INT3 | Analytics decide por presencia espacial y permanencia, no por identidad; los track_id se tratan como efímeros (fixture S07). |
| R-05 | Camareros y clientes no se pueden distinguir de forma fiable | Técnico | alta | medio | INT3 | Filtro de permanencia y movimiento + zonas de exclusión (ANA-02); heurísticas (ANA-09); no afirmar separación; medir y documentar errores (fixture S11). |
| R-06 | Sobreajuste de parámetros a un único vídeo | Evaluación | alta | alto | INT3 | Ventanas de calibración y de validación separadas (SHR-04, ANA-08); informar de la limitación de generalización. |
| R-07 | Los contratos cambian y rompen la integración | Integración | media | alto | INT3 | Procedimiento de cambio en documentation/03 §10; tests/contracts en cada PR; versionado MAJOR.MINOR. |
| R-08 | Reparto de carga inexacto: alguna parte resulta mayor de lo estimado | Planificación | media | medio | INT1 | Revisión de estimaciones en M2; las tareas recomendadas y opcionales se recortan primero; reasignar tareas dentro de la misma fase. |
| R-09 | Rendimiento insuficiente en CPU para vídeos largos | Técnico | media | medio | INT2 | frame_stride, modelo pequeño, tamaño de entrada reducido, procesar ventanas; medir en E3. |
| R-10 | Entorno VC_PF no reproducible (versiones de PyTorch, paquetes de OpenCV duplicados) | Entorno | media | medio | INT3 | environment.yml con una sola variante de OpenCV; environment.lock.txt tras la primera instalación válida; verificación en una máquina limpia (SHR-01). |
| R-11 | Anotar ground truth consume más tiempo del previsto | Evaluación | alta | alto | INT1 | Pre-anotación asistida (CV-08), ventanas pequeñas bien elegidas, herramientas de teclado (VID-04), empezar en cuanto exista el primer vídeo real. |
| R-12 | Privacidad: imágenes de personas identificables circulan en el repositorio o en herramientas externas | Privacidad | media | alto | INT1 | .gitignore de vídeos e imágenes; anotar con herramientas locales; anonimización en exportaciones; fichas de datos (SHR-03). |
| R-13 | Definiciones ambiguas (ausencia temporal, mesa con restos) desalinean el GT con el algoritmo | Evaluación | media | medio | INT1 | Guía de anotación con casos S07, S11, S12; campo uncertain en C8; segundo anotador y κ. |
| R-14 | No existe el enunciado oficial en el repositorio y puede haber requisitos no contemplados | Académico | media | alto | INT3 | Obtener el enunciado y criterios de evaluación y contrastarlos en la primera semana (decisión P-07). |
<!-- END GENERATED:risks -->

## 2. Decisiones arquitectónicas tomadas

Decisiones **ya adoptadas** porque no dependen de datos que aún no tenemos. Cualquier cambio se discute y se registra en este mismo documento.

<!-- BEGIN GENERATED:decisions -->
| ID | Decisión | Qué se decide | Alternativas consideradas | Justificación |
|---|---|---|---|---|
| D-01 | Servicios Python independientes que se comunican por ficheros | Tres servicios con CLI propia, sin servidores ni colas; el intercambio es por ficheros JSON/JSONL, SQLite y un vídeo. | Microservicios HTTP con Docker; librerías con llamadas directas entre clases. | Máxima independencia con mínima complejidad. Las llamadas directas acoplan implementaciones; HTTP/Docker no aportan nada a un trabajo universitario. |
| D-02 | JSON, JSONL, SQLite y esquemas JSON como contratos | JSONL para series por fotograma (se puede leer en streaming), JSON para documentos, SQLite para el histórico. | CSV, Parquet, base de datos servidor. | Legibles, versionables en pruebas, validables con JSON Schema y sin dependencias nuevas. |
| D-03 | Coordenadas normalizadas en [0,1] | Origen arriba-izquierda, x a la derecha, y hacia abajo, respecto al fotograma completo. | Píxeles absolutos. | Invariantes a redimensionados del preprocesado; los polígonos de mesa valen para cualquier resolución. |
| D-04 | frame_id referido al vídeo origen; el flujo de análisis conserva la numeración | El vídeo preparado mantiene FPS y nº de fotogramas; el muestreo es frame_stride. Timestamp = floor(frame_id·1000/fps + 0.5). | Renumerar fotogramas en el vídeo preparado; guardar un índice por fotograma. | Una sola fórmula de tiempo, sin ficheros de mapeo, y trazabilidad directa al vídeo original. |
| D-05 | No se extraen los fotogramas a imágenes sueltas | Se lee el vídeo secuencialmente; solo se exportan imágenes para anotar o depurar. | Carpeta de JPG por vídeo. | Un vídeo de 1 h a 25 FPS son 90 000 imágenes; la lectura secuencial es suficiente y no duplica almacenamiento ni datos personales. |
| D-06 | Mesas configuradas manualmente sobre cámara fija | Polígonos definidos una vez en un editor y guardados en tables.json. La detección automática es ampliación. | Detectar mesas con YOLO en cada fotograma. | Más robusto, trivial de evaluar y no añade un modelo al MVP. |
| D-07 | Estrategia inicial de asociación: punto inferior central + zona de asiento + permanencia | Intercambiable; se evalúan alternativas en E4 y se documenta la elección final. | Centro de la caja, IoU con zona, distancia a asientos, pose. | Simple, explicable y compatible con cámara elevada: el punto inferior aproxima dónde está la persona en el suelo. |
| D-08 | Máquina de estados de cuatro estados con retrodatación | libre · posible ocupación · ocupada · posible liberación; el inicio/fin de sesión se fecha en la primera/última evidencia. | Umbral instantáneo; ventana deslizante con voto mayoritario. | Evita cambios por detecciones aisladas sin falsear la duración de las sesiones. |
| D-09 | El dashboard solo lee contratos | No recalcula estadísticas ni lee clases internas de ningún servicio. | Importar los módulos de Analytics. | Evita acoplamiento y la divergencia entre cifras de la interfaz y las de la memoria. |
| D-10 | Detección y seguimiento con Ultralytics: YOLO11 + ByteTrack | Modelo y variante final se deciden en E3. ByteTrack porque la cámara es fija y no necesita compensación de movimiento ni re-identificación. | BoT-SORT (usado en la práctica 4), DeepSORT, RT-DETR. | Ya conocido por el equipo, ligero y suficiente. Re-ID es innecesario y aumenta riesgos de privacidad. |
| D-11 | Renderizado de vídeo analizado repartido: depuración en Vision, vista final en el dashboard | CV-05 dibuja cajas e IDs (solo C1+C3). El dashboard dibuja las mesas y los estados (C2+C5). | Un renderizador único que dependa de los tres contratos. | Evita que Vision dependa de la salida de Analytics y que Analytics dependa de OpenCV para dibujar. |
<!-- END GENERATED:decisions -->

## 3. Decisiones pendientes de validación

Valores o elecciones que se **proponen** pero no se dan por buenas hasta tener datos. Hasta entonces, el sistema las trata como parámetros configurables.

<!-- BEGIN GENERATED:pending -->
| ID | Decisión pendiente | Alternativas | Por qué está pendiente | Cómo se validará |
|---|---|---|---|---|
| P-01 | Modelo YOLO definitivo (n/s/m) y tamaño de entrada | yolo11n, yolo11s, yolo11m; imgsz 640 y 960. | Depende del hardware y del vídeo real. | E3 sobre las ventanas de validación; decidir por F1 y velocidad. |
| P-02 | Estrategia final de asociación persona-mesa | Punto inferior central, centro, IoU con zona, distancia a asientos, pose. | Depende de la perspectiva real de la cámara. | E4 con las ventanas de validación. |
| P-03 | Tiempos de confirmación de la máquina de estados | Valores iniciales propuestos en documentation/02 §7 (no validados). | Son hipótesis iniciales; el vídeo real puede requerir otros. | E5: barrido y elección en calibración; confirmar en validación. |
| P-04 | ¿El preprocesado mejora la detección? | Ninguno, CLAHE, gamma, denoise, combinación. | No se asume mejora: se mide. | E2 con VID-07. |
| P-05 | ¿Es viable distinguir sentado/de pie con la cámara disponible? | Pose con reglas geométricas; proporciones de la caja; no distinguir. | Depende del ángulo y la resolución. | CV-09 con medición sobre fotogramas anotados. |
| P-06 | Herramienta de anotación de cajas | Label Studio local, CVAT local, script propio con OpenCV. | No enviar imágenes a servicios externos. | Probar en 20 fotogramas (CV-08) y elegir. |
| P-07 | Requisitos y criterios de evaluación oficiales de la asignatura | — | El enunciado no está en el repositorio; no se han inventado requisitos. | Contrastar este plan con el enunciado y con el profesorado en la semana 1. |
| P-08 | Calendario real y dedicación semanal | — | Las semanas del plan son relativas. | Fijar fechas de entrega y horas semanales; recalcular el plan en M0. |
| P-09 | Fuente del vídeo real | Grabación propia autorizada; permiso del titular; licencia abierta verificada. | No se asume que haya vídeos disponibles. | SHR-03: ficha con derechos antes de usarlo. |
| P-10 | Hardware disponible (GPU o solo CPU) | CPU; GPU NVIDIA con CUDA. | Condiciona modelo, stride y duración de los experimentos. | Medir en E3 en las máquinas del equipo. |
| P-11 | Duración mínima para informar de periodos de mayor/menor ocupación | 30 min (valor inicial) u otra según el vídeo real. | Depende de la duración del vídeo conseguido. | Fijar en M2 una vez conocida la duración del vídeo real. |
<!-- END GENERATED:pending -->

## 4. Limitaciones conocidas

Estas limitaciones se asumen **desde el diseño**; deben confirmarse o refinarse con los experimentos de [06](06_Evaluacion_Experimental.md).

- **Perspectiva de la cámara.** Una cámara elevada y fija ve mal a las personas sentadas tras una mesa o un respaldo. Las cajas de personas pueden cortarse, y el punto de anclaje (centro inferior de la caja) puede no coincidir con la posición real de la silla.
- **Oclusiones.** Una persona oculta por otra, por una columna o por un mueble desaparece del detector. El diseño lo mitiga con tolerancia a huecos (`gap_tolerance`) y confirmación temporal, pero una oclusión larga puede cerrar una sesión de forma incorrecta.
- **Identificadores de seguimiento.** Los `track_id` pueden cambiar tras una oclusión o un hueco. Por eso la ocupación **no depende de que un mismo ID se mantenga**: se cuenta por presencia compatible, no por identidad.
- **Personas fuera del campo de visión.** El sistema solo conoce lo que entra en el encuadre. Una mesa parcialmente fuera de cuadro tiene un recuento poco fiable; se recomienda no incluirla en la evaluación o marcarla.
- **Camareros y clientes.** **No se afirma** que el sistema los distinga. La asociación espacial y temporal reduce errores (un camarero rara vez permanece sentado minutos junto a una mesa), pero un camarero que se detiene o un cliente que está de pie puede clasificarse mal. Las heurísticas de ANA-09 son una mejora a validar, no una capacidad.
- **Sentado o de pie.** Distinguirlo con una sola cámara cenital/elevada es una hipótesis (P-05); si la pose no es viable, se cuantificará y se documentará.
- **Mesas fijas y manuales.** Las mesas se definen una vez por polígonos y se asume que **no se mueven** durante el vídeo. Un cambio de distribución exige una nueva configuración.
- **Sesiones censuradas.** Las sesiones que empiezan antes del primer fotograma o terminan después del último se marcan como censuradas y se excluyen de la duración media; no se extrapolan.
- **Horas punta.** Solo se informa de periodos de mayor/menor ocupación si la ventana de análisis alcanza la duración mínima (P-11) y, para etiquetas de hora, si hay hora de inicio de grabación. En caso contrario, la salida lo dice.
- **Un solo local.** Si solo hay un vídeo, los resultados no generalizan a otros locales, cámaras o iluminaciones.
- **Rendimiento.** Depende del hardware (P-10); no se promete tiempo real.
- **Los fixtures no son realidad.** Son escenarios sintéticos para probar contratos y lógica; no demuestran que el sistema funcione con vídeo real.

## 5. Privacidad y consideraciones éticas

El objetivo es **analizar la ocupación del establecimiento, no identificar a sus clientes**.

| Aspecto | Decisión |
|---|---|
| Origen de los vídeos | Solo grabaciones reales **con autorización o licencia verificada**; se registra la ficha (origen, permiso, licencia, fecha) en `data/videos/FICHAS.md`. No se usan vídeos generados por IA ni escenas simuladas como datos de evaluación. |
| Reconocimiento facial | **No se hace** ni se hará. Ningún componente extrae, compara ni almacena características faciales. |
| Identificadores | Los `track_id` son **efímeros**, válidos solo dentro de una ejecución; no son identidades y no se reutilizan entre vídeos. |
| Datos almacenados | Preferentemente **agregados** (estados de mesa, recuentos, sesiones, estadísticas). Las cajas por fotograma se conservan solo en local como dato intermedio. |
| Imágenes | Los fotogramas con personas no se versionan en el repositorio. Los vídeos exportados para la memoria o la demo pasan por anonimización (VID-06). |
| Anonimización | Pixelado o difuminado de las cajas de personas, o de la región de cabeza estimada, en cualquier vídeo exportado fuera del equipo del grupo. |
| Herramientas externas | El GT con imágenes se anota con herramientas **locales**; no se suben fotogramas a servicios de terceros. |
| Retención | El material bruto se borra al terminar la asignatura salvo que la autorización indique otra cosa. |
| Minimización | No se anotan atributos personales (edad, sexo, etnia, ropa). |

Pendiente de confirmar con el titular del local y la asignatura: que el uso docente del vídeo está permitido, y qué se puede incluir en la memoria y en la presentación (P-09, SHR-03).

## 6. Estrategias de mitigación transversales

1. **Desarrollar contra contratos y fixtures** desde el primer día (reduce R-07 y R-08).
2. **Buscar el vídeo real en la semana 1** y desde varias vías a la vez (R-01).
3. **Anotar pronto y poco, y medir pronto** (R-06, R-11): un piloto de anotación de unos 20 fotogramas decide la herramienta y el protocolo antes de anotar el resto.
4. **Parámetros en configuración**, ajustados en calibración y evaluados en validación (R-06).
5. **Entorno único y bloqueado** con `environment.lock.txt` (R-10).
6. **Revisión de esfuerzo en M2** y recortes por prioridad (R-08), según el plan de contingencia de [05](05_Plan_Desarrollo.md) §10.
7. **Contactar con la asignatura en la semana 1** para obtener el enunciado oficial y criterios de evaluación (R-14, P-07).
