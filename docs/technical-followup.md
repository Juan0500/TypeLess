# Seguimiento técnico del MVP

Auditoría inicial: 18 de octubre de 2026.

## Base inspeccionada

Rama `feat/secure-storage`, commit `2c2728f`. Se revisaron README, política de
seguridad, línea base, arquitectura, hoja de ruta, ambos ADR, evidencias de
etapas 1 y 2, los módulos de las cuatro capas y todas las pruebas existentes.
La suite base ejecutada en Windows con Python 3.12 contiene 62 pruebas.

Había cinco cambios pendientes del cierre interrumpido de etapa 2: README,
evidencia, hoja de ruta y las dos declaraciones de versión. El archivo del
autor `archivoDePrueba.txt` permanece fuera de Git y no se modifica.

## Diferencias documentales

- Al comenzar esta auditoría, `v0.2.0` figuraba como cerrada en archivos de
  trabajo pero no existían su commit ni tag. El último tag real era `v0.1.0`.
- El módulo declaraba `0.2.0`, pero la metadata instalada seguía en
  `0.2.0.dev0`; debe sincronizarse al cerrar la base.
- La confirmación manual del usuario es válida como reporte de funcionamiento;
  no aporta una bitácora separada por escenario, aplicación o repetición.
- T-05 demuestra el recorrido provisional con F8; no demuestra todavía RF-11
  ni RF-22, relativos a atajos configurables y duplicados.
- Las cifras de T-07 miden la actualización programática de la etiqueta Qt.
  El script no muestra la ventana ni mide el tiempo de pintura en pantalla;
  no basta para aprobar todo RNF-07 desde un clic humano.
- Los 100 ciclos existentes verifican CRUD y cifrado, no 100 recorridos de
  captura e inserción reales en aplicaciones externas.
- Las pruebas de privacidad cubren errores concretos y salidas estándar. No
  equivalen a una garantía exhaustiva sobre todas las excepciones o procesos.

## Hallazgos y prioridades

| ID | Prioridad | Hallazgo inicial | Verificación/corrección prevista |
|---|---|---|---|
| EST-01 | Alta | Inicio fallido del listener puede dejar el despachador esperando indefinidamente. | Regresión de arranque fallido y limpieza de listener/cola/hilo. |
| EST-02 | Alta | Cambiar a ERROR no garantiza detener un listener todavía activo. | Fallo de atajo durante captura; detener recursos antes de permitir recuperación. |
| EST-03 | Alta | Callbacks de sesiones anteriores y callbacks tras cierre carecen de invalidación. | Generaciones de captura, cierre idempotente y pruebas de eventos tardíos. |
| EST-04 | Alta | Un conflicto inicial de F8 no se vuelve a registrar al restablecer. | Recuperación explícita de servicios y regresión con conflicto transitorio. |
| EST-05 | Alta | El cierre y un error concurrente pueden invalidar el estado mientras termina una inserción. | Pruebas con sincronización por eventos; preservar ERROR y esperar la operación activa. |
| EST-06 | Media | El atajo puede activarse durante la pausa posterior a soltar F8, aun después de pedir su detención. | Espera interrumpible y comprobación antes de ejecutar el callback. |
| EST-07 | Media | Snapshots de distintos hilos pueden llegar desordenados a Qt. | Secuencia de revisiones y rechazo de estados visuales atrasados. |
| EST-08 | Media | Los cambios de estado durante un diálogo modal pueden dejar habilitada una acción de biblioteca ya inválida. | Manejo local de transiciones rechazadas en los controles afectados. |
| EST-09 | Media | Falta evidencia de rollback ante escritura SQLite rechazada. | Prueba de actualización fallida preservando el registro previo. |
| EST-10 | Pendiente de reproducción | El adaptador de Bloc de notas selecciona un editor visible, sin comprobar el foco específico en diálogos de búsqueda. | Protocolo manual de foco antes de alterar esta ruta ya validada. |

Cada corrección debe quedar vinculada a una prueba y un commit. Los atajos por
fragmento se implementarán después de resolver los hallazgos de prioridad alta,
con migración que preserve el esquema y los datos existentes.

## Preparación para revisión académica

La base permite una demostración guiada de captura, revisión, biblioteca
cifrada y reutilización por F8. La auditoría exige reforzar los caminos de error
y cierre antes de ampliar los atajos. La evaluación comparativa de productividad
no fue ejecutada y la aprobación académica de los requisitos sigue pendiente.
