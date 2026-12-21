# Fixtures de RestaurantVision

Escenarios **sintéticos** y deterministas para desarrollar sin depender de los demás servicios ni de un vídeo real. Los genera `generate_fixtures.py` (solo biblioteca estándar y `contracts`).

> ⚠️ **Todo lo que hay aquí es simulado.** `detections.jsonl` simula la salida de Vision (con ruido, huecos y fantasmas). `occupancy.jsonl`, `sessions.jsonl` y `stats.json` son **mocks** producidos por un modelo de referencia muy simple dentro del generador: **no son el algoritmo de Analytics** ni resultados de evaluación. La verdad de cada escenario es `expected.json`.

## Qué contiene cada escenario

| Fichero | Contrato | Simula la salida de |
|---|---|---|
| `video_metadata.json` | C1 | Video Processing |
| `tables.json` | C2 | Editor de mesas |
| `detections.jsonl`, `detections.manifest.json` | C3, C4 | Computer Vision |
| `occupancy.jsonl`, `sessions.jsonl`, `stats.json` | C5, C6, C7 | Analytics (**mock**) |
| `ground_truth_tables.json` | C8 | Anotación manual |
| `expected.json` | — | Resultado esperado del escenario (sesiones y recuentos) |

Parámetros comunes: 25 FPS, `frame_stride` 5 (una muestra cada 200 ms), 1280×720, 4 mesas de 4 asientos, zonas de exclusión «entrada» y «zona de personal».

## Escenarios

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

## Uso

Regenerar (determinista; produce los mismos bytes):

```powershell
python data/fixtures/generate_fixtures.py
```

Validar un escenario o todos:

```powershell
python -m contracts.validate --dir data/fixtures/S09_table_free_to_occupied
```

```powershell
pytest tests/contracts
```

## Cómo se sustituyen por datos reales

Los consumidores leen **ficheros que cumplen un contrato**, no conocen su origen. Para sustituir un mock:

1. Genera la salida real en `data/outputs/<video_id>/` con los mismos nombres de fichero.
2. Valida: `python -m contracts.validate --dir data/outputs/<video_id>`.
3. Apunta tu servicio o el dashboard a esa carpeta; no cambia ningún código.
4. Compara su forma con el fixture más parecido y anótalo en el PR.

Procedimiento completo: [05 §7](../../documentation/05_Plan_Desarrollo.md).

## Reglas de mantenimiento

- Propietario: Integrante 3 (ANA-07). Un cambio en el generador o en un fixture se hace con el procedimiento de cambio de contratos si afecta a un esquema.
- Un escenario nuevo exige: entrada en el generador, `expected.json`, validación y un test en `tests/contracts/`.
- No se añaden vídeos ni imágenes aquí. Total aproximado: 5,6 MB.
