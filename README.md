# RestaurantVision

Proyecto académico de Visión por Computador para analizar, a partir de vídeo,
la ocupación de mesas en un restaurante.

## Estado actual

El repositorio está en fase inicial. La estructura existente contiene:

- paquetes Python vacíos para los módulos `video`, `vision` y `analytics`;
- sus directorios de dependencias y pruebas;
- documentación técnica del proyecto.

Todavía no existen pipeline, modelos, contratos de datos, datos/fixtures,
dashboard ni pruebas funcionales.

## Estructura

```text
services/
  video/       esqueleto del procesamiento de vídeo
  vision/      esqueleto de detección y seguimiento
  analytics/   esqueleto de análisis y estadísticas
documentation/ documentación del proyecto
```

## Objetivo previsto

Procesar una grabación de cámara fija y obtener una estimación de qué mesas
están libres o ocupadas. La implementación concreta deberá decidirse conforme
avance el proyecto; no se considera cerrado ningún pipeline específico.

## Entorno

```powershell
conda env create -f environment.yml
conda activate VC_PF
```

Las dependencias de prueba se pueden ejecutar con:

```powershell
pytest
```

## Documentación

- [Resumen](documentation/00_Resumen_Proyecto.md)
- [Requisitos](documentation/01_Requisitos.md)
- [Arquitectura](documentation/02_Arquitectura.md)
- [Interfaz y datos](documentation/03_Contratos_Interfaces.md)
- [Reparto](documentation/04_Reparto_Trabajo.md)
- [Plan](documentation/05_Plan_Desarrollo.md)
- [Evaluación](documentation/06_Evaluacion_Experimental.md)
- [Entorno](documentation/07_Entorno_Desarrollo.md)
- [Riesgos y decisiones](documentation/08_Riesgos_Decisiones.md)
