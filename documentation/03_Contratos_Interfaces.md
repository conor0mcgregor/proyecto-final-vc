# 03 · Contratos e interfaces

No existen contratos de datos implementados en el repositorio actual:

- no hay esquemas JSON;
- no hay validador;
- no hay directorio `contracts`;
- no hay formatos JSON/JSONL/SQLite definidos;
- no hay CLI de los servicios.

Cuando se implemente la primera comunicación entre módulos se añadirá un
contrato mínimo para ese intercambio. Se evitarán catálogos extensos de
formatos que todavía no tengan un caso de uso real.

## Convención futura

Cada interfaz debería indicar:

1. la ruta o función de entrada;
2. la estructura mínima de la salida;
3. unidades de tiempo o coordenadas;
4. errores esperados;
5. una prueba pequeña reproducible.
