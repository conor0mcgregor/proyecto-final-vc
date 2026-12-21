# 06 · Evaluación experimental

> **Este documento no contiene resultados.** Define cómo se medirá el sistema y deja plantillas **vacías**. Todo valor que aparezca en una plantilla debe proceder de una ejecución del grupo, con el comando y los datos que la reproducen. Los umbrales y tiempos de [02 §7.3](02_Arquitectura.md) son hipótesis iniciales, no resultados.

## 1. Metodología

1. **Ground truth antes que opiniones.** Cada decisión técnica (modelo, preprocesado, estrategia de asociación, tiempos de confirmación) se justifica con una medición sobre datos anotados a mano, no con una impresión visual.
2. **Dos ventanas separadas por vídeo.** Se anotan al menos dos tramos disjuntos del vídeo real:
   - **Calibración**: se usa para elegir parámetros (umbrales, tiempos, modelo).
   - **Validación**: se usa **una sola vez** por decisión para informar del resultado. No se ajusta nada mirando la validación.
   Si solo hay un vídeo, las ventanas son tramos distintos del mismo; se declara que no generaliza a otros locales.
3. **Un cambio cada vez.** En cada experimento solo varía el factor estudiado; el resto se mantiene fijo y queda registrado (modelo, versión, `imgsz`, `frame_stride`, semilla, hash del commit).
4. **Tiempo del vídeo.** Las métricas de ocupación se calculan en tiempo de vídeo (`timestamp_ms`), nunca en tiempo de ejecución.
5. **Intervalos y tamaños de muestra.** Se informa del número de fotogramas, de eventos y de mesas sobre los que se calcula cada métrica. Con muestras pequeñas se dice explícitamente que la cifra es **indicativa**.
6. **Reproducibilidad.** Cada experimento es un script o cuaderno que lee ficheros de contrato y escribe una tabla CSV en `data/outputs/<video_id>/experiments/`; la plantilla de resultados se rellena a partir de ese CSV.
7. **Mocks no son datos.** Los fixtures sirven para probar el código, no para evaluar el sistema. Ningún resultado de evaluación puede calcularse sobre ellos.

## 2. Preparación de datos

| Paso | Qué se hace | Responsable | Tarea |
|---|---|---|---|
| 1 | Elegir el vídeo real y registrar su ficha (origen, permiso, licencia, resolución, FPS, duración, hash) | INT1 | SHR-03 |
| 2 | Verificar que se puede usar y que la privacidad está cubierta (§7) | INT1 | SHR-03 |
| 3 | Seleccionar ventanas de calibración y validación; deben incluir momentos tranquilos y con mucha actividad | INT1 + INT3 | SHR-04 |
| 4 | Anotar cajas de personas en fotogramas muestreados (formato COCO) | INT2 (pre-anotación) + todos | CV-08, SHR-04 |
| 5 | Anotar estado y número de personas por mesa cada 5 s (C8) | INT1 + INT3 | VID-04/SHR-04 |
| 6 | Anotar sesiones (inicio y fin por mesa) | INT3 | SHR-04 |
| 7 | Validar el GT con `contracts.validate` y revisar un 10 % cruzado entre anotadores | Todos | SHR-04 |

El GT que contenga imágenes con personas **no se versiona** (§7). Se versionan solo los metadatos y un hash.

## 3. Ground truth: protocolo de anotación

La guía de anotación detallada será `documentation/guia_anotacion.md` (entregable de VID-04). Reglas mínimas:

**Cajas de personas (COCO).** Una caja por persona visible, ajustada al cuerpo visible; se anotan también personas parcialmente ocluidas si se ve al menos ~30 % del cuerpo (umbral inicial, se ajusta tras el piloto); se ignoran reflejos y fotografías. Muestreo: un fotograma cada *N* segundos (N a decidir tras el piloto), más fotogramas de situaciones difíciles.

**Estado de mesa (C8).** Cada 5 s de vídeo, por mesa: `free | occupied` y `people_count`. Una mesa está **ocupada** si hay al menos un cliente sentado o claramente asociado a ella (comida, bolso, abrigo sin persona no cuenta, salvo regla acordada y documentada). Camareros en tránsito no cuentan. Los casos dudosos se marcan `uncertain` y se **excluyen** de la métrica en lugar de forzar un valor.

**Sesiones.** Inicio = primer instante en que el cliente se sienta; fin = último instante en que la mesa está ocupada. Las sesiones que empiezan antes o terminan después de la ventana se marcan censuradas.

**Calidad.** Dos anotadores sobre un 10 % de las muestras; se calcula el acuerdo (porcentaje de coincidencias y *kappa* de Cohen para estado de mesa) y se resuelven discrepancias por consenso. Se registra el acuerdo.

**Lo que no se anota:** identidades. No se anotan rostros ni atributos personales.

## 4. Métricas

### 4.1 Detección y seguimiento (CV-06)

- **Coincidencia**: una predicción coincide con una caja GT si IoU ≥ 0,5 (también se informa a 0,5:0,95 si se usa un evaluador COCO). Asignación húngara uno a uno.
- **Precisión** = TP / (TP + FP); **Recall** = TP / (TP + FN); **F1** = 2·P·R / (P + R).
- **MAE de conteo** = media de |personas predichas − personas GT| por fotograma anotado; se informa también del sesgo (media con signo).
- **Seguimiento**: número de *cambios de identidad* (ID switches) y fragmentación de trayectorias sobre un tramo anotado con IDs; si no se anotan identidades, solo se informa de la duración media de las trayectorias y del número de trayectorias por persona (aproximación). **MOTA/IDF1** solo si se anotan trayectorias; es opcional.
- **Rendimiento**: FPS de procesamiento (mediana y percentil 5), tiempo total, uso de memoria; con modelo, `imgsz`, hardware y `frame_stride` registrados.

### 4.2 Ocupación (ANA-08)

Se evalúa sobre las muestras GT de C8 (cada 5 s) y sobre las sesiones.

- **Exactitud de estado de mesa** = muestras con estado correcto / muestras válidas. Se informa también de precisión, recall y F1 de la clase *ocupada* y de la matriz de confusión; con clases desequilibradas, la exactitud sola engaña.
- **Error de conteo por mesa**: MAE de `people_count` frente a GT, solo en muestras con la mesa ocupada, y distribución del error (0, ±1, ±2 o más).
- **Sesiones**: *emparejamiento* de sesiones predichas y GT por solapamiento temporal ≥ 50 % de la menor; se informa de sesiones detectadas, perdidas y falsas; **error de inicio**, **error de fin** y **error de duración** (media y mediana, en segundos) sobre sesiones emparejadas **no censuradas**.
- **Cambios incorrectos de estado**: transiciones `free ↔ occupied` predichas que no corresponden a ninguna transición GT (a ±`tolerancia`, valor a fijar y documentar; propuesta inicial 10 s), por mesa y hora de vídeo. Mide la estabilidad (*flicker*).
- **Latencia de decisión**: retraso medio entre el evento real y la confirmación, informativo (con retro-datado, el inicio de sesión no sufre este retraso, pero sí la información «en vivo»).

### 4.3 Robustez

Se estratifica, no se inventa: se etiquetan fotogramas o intervalos como *ocluido*, *poca luz*, *contraluz*, *aglomerado*, etc., y se calcula la misma métrica por estrato. Solo se informa de los estratos que realmente existen en el vídeo disponible; si no hay variación de iluminación, **se declara que no se ha podido evaluar**.

### 4.4 Estadísticas agregadas

Se compara cada estadística de C7 (ocupación media, duración media, número de sesiones, rotación) con la calculada a partir del GT con las **mismas definiciones** de [03 §7](03_Contratos_Interfaces.md). No se evalúan «horas punta» si la ventana no cumple el mínimo de P-11.

## 5. Experimentos

Las columnas «Variable» y «Qué se decide» son las del plan; los resultados, cuando existan, van en §8.

| Id | Prioridad | Pregunta | Variable | Se mide con | Qué se decide | Tarea |
|---|---|---|---|---|---|---|
| **E1** | Obligatorio | ¿Cuál es la línea base de YOLO + ByteTrack sin preprocesado? | Ninguna (referencia) | P/R/F1, MAE de conteo, FPS | Punto de partida para las demás comparativas | CV-06 |
| **E2** | Obligatorio | ¿Mejora el preprocesado la detección? | Ninguno, CLAHE, gamma, reducción de ruido, combinación | Δ P/R/F1 y Δ FPS frente a E1 | Activar o no el preprocesado (P-04) | VID-07 |
| **E3** | Obligatorio | ¿Qué modelo y tamaño de entrada? | `yolo11n/s/m`; `imgsz` 640/960 | F1 frente a FPS | Modelo definitivo (P-01) | CV-07 |
| **E4** | Obligatorio | ¿Qué estrategia de asociación persona–mesa? | A: punto inferior central; B: centro; C: IoU con zona; D: distancia a asiento | Exactitud de estado, error de conteo por mesa | Estrategia (P-02) | ANA-08 |
| **E5** | Obligatorio | ¿Detección instantánea o confirmación temporal? ¿Qué tiempos? | Instantáneo vs FSM; `t_occupy_confirm`, `t_release_confirm`, `gap_tolerance` | Cambios incorrectos, error de duración, latencia | Tiempos (P-03) | ANA-08 |
| E6 | Recomendado | ¿Es viable distinguir sentado/de pie con pose? | Modelo de pose, reglas geométricas | Exactitud sobre muestras anotadas | Viabilidad (P-05); uso en asociación | CV-09, ANA-10 |
| E7 | Opcional | ¿Qué aporta un baseline clásico (movimiento) frente al aprendizaje profundo? | Sustracción de fondo + contornos vs YOLO | P/R/F1 por ventana | Solo comparación; **no** es un competidor del sistema | VID-08 |
| E8 | Opcional | ¿Cuánto degradan la oclusión y la iluminación? | Estratos de §4.3 | Métricas por estrato | Limitaciones documentadas | CV-10 |
| E9 | Opcional | ¿Mejora el ajuste fino con datos propios? | Modelo base vs ajustado | F1 en validación | Solo si hay GT suficiente y sin fuga | CV-11 |

Reglas comunes:

- E2–E5 comparan **contra E1** con la misma ventana y el mismo GT.
- Las decisiones se toman en **calibración** y se informa en **validación**.
- Una mejora que no supera el ruido de medida (por ejemplo, la diferencia entre dos ejecuciones con semillas distintas, o un intervalo bootstrap) **no se considera mejora**.
- Comparación clásico vs aprendizaje profundo (E7) únicamente en detección de personas en movimiento; no se afirma superioridad general.

## 6. Comparativas previstas

Las comparativas pedidas en el planteamiento del grupo y el experimento que las cubre:

| Comparativa | Experimento |
|---|---|
| Imágenes originales vs preprocesadas | E2 |
| Distintos modelos YOLO | E3 |
| Estrategias de asociación persona–mesa | E4 |
| Detección instantánea vs confirmación temporal | E5 |
| Métodos clásicos vs aprendizaje profundo | E7 (opcional) |

## 7. Privacidad en la evaluación

- Solo se usan vídeos con permiso o licencia verificada (ficha en `data/videos/FICHAS.md`).
- El GT con imágenes se queda en local y fuera del repositorio.
- No se hace reconocimiento facial ni se anotan identidades; los `track_id` son efímeros.
- Las figuras de la memoria usan, si se ven personas, **caras difuminadas o recortadas** (VID-06 anonimiza los vídeos exportados).
- Se priorizan estadísticas agregadas sobre material visual.

## 8. Limitaciones de la evaluación

- Un único vídeo (o muy pocos) limita la generalización: los resultados describen ese local y esa cámara.
- Un GT pequeño produce intervalos de confianza amplios; se informa del tamaño.
- La anotación manual tiene errores y subjetividad (camarero vs cliente, mesa «ocupada» sin personas); se mide el acuerdo entre anotadores y los casos dudosos se excluyen y se cuentan.
- No se ha validado que se pueda distinguir camareros de clientes; si el sistema no lo logra, se documentan los falsos positivos que provoca.
- Los tiempos de confirmación se ajustan sobre la calibración; en validación pueden empeorar.
- El rendimiento depende del hardware (P-10); las cifras de FPS solo valen para el equipo en que se midieron.
- Las estadísticas de periodos de mayor/menor ocupación solo son válidas si la ventana cumple P-11.

## 9. Plantillas de resultados (vacías)

Copiar cada plantilla a la sección de resultados de la memoria o a `data/outputs/<video_id>/experiments/` y rellenarla **solo** con valores medidos.

### 9.1 Ficha de ejecución (obligatoria en cada experimento)

| Campo | Valor |
|---|---|
| Experimento | |
| Fecha de ejecución | |
| Commit | |
| Vídeo (`video_id`) y ventana (inicio–fin, ms) | |
| Ventana (calibración / validación) | |
| Hardware (CPU, GPU, RAM) | |
| Modelo y versión de ultralytics | |
| `imgsz`, `frame_stride`, `min_confidence` | |
| Preprocesado | |
| Semilla | |
| Comando | |
| Nº de fotogramas / eventos evaluados | |

### 9.2 Detección y seguimiento (E1, E2, E3)

| Variante | Precisión | Recall | F1 | MAE conteo | Sesgo conteo | FPS (mediana) | Observaciones |
|---|---|---|---|---|---|---|---|
| | | | | | | | |

### 9.3 Asociación y ocupación (E4)

| Estrategia | Exactitud estado | F1 «ocupada» | MAE personas/mesa | Sesiones detectadas / perdidas / falsas | Observaciones |
|---|---|---|---|---|---|
| | | | | | |

### 9.4 Temporalidad (E5)

| `t_occupy_confirm` | `t_release_confirm` | `gap_tolerance` | Cambios incorrectos / h de vídeo | Error medio de duración (s) | Error medio de inicio (s) | Error medio de fin (s) |
|---|---|---|---|---|---|---|
| | | | | | | |

### 9.5 Matriz de confusión de estado de mesa

| | Predicho libre | Predicho ocupada |
|---|---|---|
| **GT libre** | | |
| **GT ocupada** | | |

### 9.6 Robustez (E8)

| Estrato | Nº de muestras | Precisión | Recall | Exactitud de estado | Observaciones |
|---|---|---|---|---|---|
| | | | | | |

### 9.7 Registro de decisiones derivadas

| Decisión pendiente | Experimento | Resultado resumido | Decisión | Fecha | Quién |
|---|---|---|---|---|---|
| P-01 modelo | E3 | | | | |
| P-02 asociación | E4 | | | | |
| P-03 tiempos | E5 | | | | |
| P-04 preprocesado | E2 | | | | |
| P-05 sentado/de pie | E6 | | | | |
