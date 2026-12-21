# services/

Tres servicios Python **independientes**. Cada uno vive en su directorio, tiene su propio `src/`, `tests/` y `requirements.txt`, y pertenece a un único integrante.

| Servicio | Paquete | Integrante | Tareas |
|---|---|---|---|
| `video/` | `vc_video` | 1 | VID-xx |
| `vision/` | `vc_vision` | 2 | CV-xx |
| `analytics/` | `vc_analytics` | 3 | ANA-xx |

Reglas ([documentation/02 §4](../documentation/02_Arquitectura.md)):

1. Un servicio **nunca importa** a otro. Solo comparten `contracts/` (esquemas, validador, base temporal).
2. Se comunican únicamente mediante ficheros de contrato en rutas explícitas.
3. Cada servicio expone un CLI (`python -m vc_<servicio> …`) y códigos de salida estándar.
4. Los tests de un servicio no necesitan a los demás; usan `data/fixtures/`.

Estado: solo está creado el esqueleto. La implementación empieza con las primeras tareas de la fase F1 de [05](../documentation/05_Plan_Desarrollo.md).
