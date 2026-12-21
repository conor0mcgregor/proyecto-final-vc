# 07 · Entorno de desarrollo

El entorno Conda está definido en `environment.yml` e incluye Python,
pytest, OpenCV y Ultralytics.

## Creación

```powershell
conda env create -f environment.yml
conda activate VC_PF
```

## Pruebas

```powershell
pytest
```

La configuración de pytest busca pruebas dentro de `services/` y añade sus
directorios `src` al camino de importación.

Las dependencias adicionales se añadirán únicamente cuando exista código que
las necesite. No deben mantenerse paquetes de módulos eliminados, como
dashboard o validación de contratos, si no se usan.
