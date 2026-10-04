# ADR-0001: aplicación de escritorio modular para Windows

- Estado: aceptada como línea base inicial.
- Fecha: 3 de octubre de 2026.

## Contexto

TypeLess necesita capturar entradas globales de teclado, mostrar estados visibles, almacenar fragmentos localmente y reinsertarlos en otra aplicación. Un navegador no proporciona de forma segura y portable esas capacidades. El alcance académico ya delimita Windows, VS Code y Bloc de notas.

## Decisión

Se desarrollará una aplicación de escritorio Python organizada en capas:

1. Dominio: estados, fragmentos y reglas sin dependencias externas.
2. Aplicación: casos de uso y coordinación.
3. Puertos: contratos para captura, filtros, repositorio, hotkeys e inyección.
4. Adaptadores: integración con Windows, persistencia y UI.

La interfaz prevista es PySide6. La captura inicial se evaluará con `pynput`, encapsulada detrás de un adaptador. SQLite almacenará metadatos y contenido protegido con DPAPI. No habrá servicio web ni sincronización remota en el MVP.

## Consecuencias

- Las reglas principales pueden probarse sin generar entradas reales.
- Los detalles de Windows no contaminan el dominio.
- Los callbacks del sistema operativo deben publicar eventos breves en una cola.
- Las pruebas automáticas usarán dobles para captura e inyección.
- Las pruebas reales de teclado requerirán una sesión interactiva de Windows.
- Cambiar una biblioteca de integración no obliga a reescribir los casos de uso.

