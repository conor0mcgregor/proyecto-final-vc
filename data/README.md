# data/

| Carpeta | Contenido | Se versiona | Propietario |
|---|---|---|---|
| `videos/` | Vídeos reales y `FICHAS.md` | Solo `FICHAS.md` | INT1 |
| `samples/` | Clips o fotogramas pequeños de ejemplo sin personas identificables | No (salvo `README.md`) | INT1 |
| `configs/` | `tables.json` de cada grabación real (`configs/<video_id>/`) | Sí | INT1 |
| `fixtures/` | Escenarios simulados S01–S12 y su generador | Sí | INT3 |
| `outputs/` | Salidas generadas, una carpeta por `video_id` | No | Todos |
| `ground_truth/` | Anotaciones de ground truth (si contienen imágenes, no se versionan) | Parcial | Todos |

Reglas de privacidad y exclusión: [documentation/08 §5](../documentation/08_Riesgos_Decisiones.md) y `.gitignore`.
