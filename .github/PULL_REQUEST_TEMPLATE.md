## Qué cambia

<!-- Una o dos frases. Tarea(s): VID-xx / CV-xx / ANA-xx / DSH-xx / SHR-xx -->

## Cómo reproducirlo

<!-- Comando exacto y fixture o vídeo usado. No se aceptan afirmaciones de rendimiento sin cifras ni método. -->

## Lista de comprobación

- [ ] Cumple los criterios de aceptación de la tarea (documentation/04).
- [ ] Tests nuevos o actualizados; `pytest` de mi área pasa.
- [ ] Las salidas validan: `python -m contracts.validate --dir <carpeta>`.
- [ ] No toco ficheros de otro propietario (o lo he acordado en el PR).
- [ ] No importo código de otro servicio.
- [ ] Parámetros en configuración, no incrustados.
- [ ] Sin vídeos, imágenes con personas, modelos ni datos generados en el commit.
- [ ] Si cambio un contrato: issue `contract` acordado, esquema + validador + fixtures + doc 03 en este mismo PR, y versión actualizada.
- [ ] Si cambio `project.json`: ejecutado `python documentation/tools/build_docs.py`.
- [ ] `status.json` actualizado si cierro una tarea.

## Mocks sustituidos (si aplica)

<!-- Qué mock se ha sustituido por qué salida real y qué se ha comprobado (documentation/05 §7). -->
