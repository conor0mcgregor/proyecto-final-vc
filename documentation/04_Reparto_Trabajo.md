# 04 · Reparto de trabajo

Asignación hecha al azar.

| | Oussama: datos y evaluación | Sergio: visión | Joel: analítica |
|---|---|---|---|
| Código | `services/video`: lectura, muestreo de fotogramas, marcado de mesas | `services/vision`: detección y seguimiento de personas | `services/analytics`: asociación persona-mesa, ocupación, estadísticas |
| Además | Organizar la grabación y calcular métricas | Comparar modelos y analizar oclusiones | Vídeo de salida con las mesas coloreadas |
| Memoria | Datos y evaluación | Detección y seguimiento | Método de ocupación y resultados |

Tareas comunes: grabar, anotar la verdad de referencia (un tercio cada uno),
preparar la presentación y revisar el código de otra persona.

## Intercambios entre módulos

| De → a | Datos |
|---|---|
| video → vision | fotograma e instante de tiempo |
| vision → analytics | instante, identificador de persona y caja |
| video → analytics | polígono de cada mesa |

El formato exacto se acuerda la primera semana.

## Coordinación

- cambios pequeños y revisables;
- una responsabilidad principal por módulo;
- contratos mínimos acordados antes de acoplar módulos;
- documentación actualizada con el código.
