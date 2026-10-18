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

## Resultado de estabilización — 18 de octubre

La base quedó preservada en `e31140b`, tag `v0.2.0`, publicado en el repositorio
privado. Las correcciones posteriores se desarrollan en
`fix/lifecycle-stability`, versión `0.2.1.dev0`. No se sustituyó la base SQLite
del usuario ni se modificó el adaptador de inserción `windows_text.py`.

| Hallazgo | Estado técnico | Regresión/evidencia |
|---|---|---|
| EST-01 | Corregido para los fallos de arranque y detención ensayados | `CaptureLifecycleTests`; 20 ciclos nativos Windows sin guardar entradas |
| EST-02 | Corregido: error invalida sesión y solicita liberar captura | `test_capture_error_stops_listener`, `test_failed_cleanup_keeps_error_until_resources_are_released` |
| EST-03 | Corregido: generaciones y rechazo de operaciones al cerrar | Callbacks viejos de aplicación/adaptador, cierre idempotente y arranque concurrente en `test_lifecycle.py` |
| EST-04 | Corregido: restablecer vuelve a registrar F8 si los servicios estaban solicitados | `test_reset_retries_failed_hotkey_registration` |
| EST-05 | Corregido en los casos concurrentes ensayados | Espera de inserción, preservación de ERROR y bloqueo de restablecimiento durante inserción |
| EST-06 | Corregido: espera posterior a F8 cancelable | `test_stop_interrupts_release_delay_without_activation` |
| EST-07 | Corregido: UI descarta revisiones antiguas | `test_older_snapshot_cannot_restore_discarded_review` |
| EST-08 | Corregido: suspensión de nuevas inserciones y transiciones rechazadas sin escapar de Qt | `test_insertion_is_suspended_during_modal_operations`, `test_dialog_handles_state_change_before_save` |
| EST-09 | Verificado: actualización rechazada no altera el fragmento previo | `test_rejected_sqlite_update_preserves_previous_fragment`, SQLite/DPAPI reales |
| EST-10 | Pendiente de reproducción manual | No se modificó la ruta estable de Bloc de notas; ensayar foco en editor/búsqueda |

Otras regresiones: un modo inválido ya no se interpreta como Control Total;
se prueban la cancelación del borrado, un consumidor de snapshots que falla,
un registro nativo que lanza una excepción y un cierre que necesita reintento.

Resultado local: **90 pruebas aprobadas**, Python 3.12.14 en Windows. Incluye
100 ciclos de aplicación con captura e inserción simuladas, además de los 100
ciclos CRUD con SQLite/DPAPI reales ya existentes. Son ensayos distintos;
ninguno equivale a 100 inserciones reales en Bloc de notas o VS Code.

CI remota del commit de código `633e54a`: 90 pruebas aprobadas tanto con Python
3.12 como con 3.14 sobre Windows, [ejecución 39163198757](https://github.com/Juan0500/TypeLess/actions/runs/39163198757).
La versión instalada y el módulo se sincronizaron en `0.2.1.dev0`.

Detalle, comandos, riesgos y tareas restantes:
[evidencia de fase 1](evidence/phase-1-stability.md).

## Preparación para revisión académica

La base permite una demostración guiada de captura, revisión, biblioteca
cifrada y reutilización por F8. Se reforzaron los caminos de error y cierre;
antes de presentar esta rama debe repetirse el recorrido manual en ambas
aplicaciones. La evaluación comparativa de productividad no fue ejecutada y
la aprobación académica de los requisitos sigue pendiente.
