# 02 · Arquitectura

La organización prevista es deliberadamente sencilla:

```text
vídeo → procesamiento de vídeo → detección/seguimiento → análisis de ocupación
                              video                    vision
                                                        analytics
```

## Módulos

- `services/video`: entrada y preparación del vídeo.
- `services/vision`: detección y, si se considera necesario, seguimiento.
- `services/analytics`: asociación persona-mesa y estimación de ocupación.

Los tres directorios son paquetes esqueleto. Ningún módulo tiene todavía
dependencias funcionales con otro. No se dispone de un pipeline unificado,
API, base de datos, dashboard o sistema de ficheros compartidos formalizado.

## Principio de diseño

Se evitará una arquitectura de servicios compleja. Si varias etapas pueden
ejecutarse en un único proceso y flujo sencillo, se hará así. Los límites
entre módulos se introducirán solo cuando aporten claridad o permitan
desarrollo independiente.
