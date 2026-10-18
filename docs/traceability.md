# Matriz de trazabilidad técnica

Auditoría inicial: 18 de octubre de 2026. Base ejecutada: 62 pruebas en Windows,
Python 3.12.14. La confirmación manual del usuario se registra en etapa 2;
no representa aprobación académica de los orientadores.

Las rutas de implementación son relativas a `src/typeless`; las de prueba son
relativas a `tests`. «Aprobado» se refiere al alcance indicado de la prueba.

| Requisito | Implementación | Prueba | Resultado | Evidencia | Pendiente |
|---|---|---|---|---|---|
| RF-01 | `application/controller.py`, inicio explícito | `test_application.py`, `test_ui_smoke.py` | Aprobado en flujo normal | Etapas 1 y 2 | Robustecer arranque fallido EST-01 |
| RF-02 | Sesión inicial inactiva; listener bajo demanda | `test_session.py`, `test_ui_smoke.py` | Aprobado en inicio normal | Etapa 1 | Cierre y recuperación EST-02/03 |
| RF-03 | Etiquetas y bandeja | `test_ui_smoke.py` | Aprobado con Qt controlado | Etapa 1 | Snapshots atrasados EST-07 |
| RF-04 | Adaptador pynput y buffer lógico | `test_session.py`, `test_pynput_adapters.py` | Aprobado para entradas admitidas | Etapa 1 | No reconstruye selecciones, pegado ni autocompletado |
| RF-05 | Detención y revisión | `test_application.py`, `test_ui_smoke.py` | Aprobado en flujo normal | Etapa 1 | Drenaje y liberación EST-01/03 |
| RF-06 | Sesión y revisión editable | `test_session.py`, `test_application.py` | Aprobado para buffer lógico | Etapa 1 | Líneas visuales y tabs variables fuera de alcance |
| RF-07 | Biblioteca, SQLite y DPAPI | `test_secure_storage.py` | Aprobado con DPAPI real | Etapa 2 | Ampliar fallos transaccionales EST-09 |
| RF-08 | Biblioteca y vista previa | `test_library_ui.py` | Aprobado con UI controlada | Etapa 2 | Repetición manual con bitácora |
| RF-09 | Diálogo de edición, filtrado y guardado | `test_library_ui.py`, `test_secure_storage.py` | Aprobado en flujo normal | Etapa 2 | Diálogo ante cambio de estado EST-08 |
| RF-10 | Borrado confirmado | `test_library_ui.py`, `test_library_application.py` | Aprobado | Etapa 2 | Repetición manual con bitácora |
| RF-11 | Solo F8 fijo | Sin prueba de asociación configurable | Pendiente | Auditoría fase 0 | Modelo, persistencia, UI y migración |
| RF-12 | `adapters/windows_hotkey.py` | `test_windows_hotkey.py` | Parcial: F8 | Etapas 1 y 2 | Combinaciones por fragmento |
| RF-13 | Recuperación del fragmento seleccionado | `test_library_application.py` | Parcial: selección de biblioteca | Etapa 2 | Recuperar por atajo independiente de la selección |
| RF-14 | RichEdit para Bloc de notas; Unicode para otros | `test_windows_text.py`; reporte manual | Aprobado dentro de límites declarados | Etapas 1 y 2 | Protocolo de foco y repetición por aplicación |
| RF-15 | Filtro sobre título y texto antes de escribir | `test_sensitive_filter.py`, `test_secure_storage.py` | Aprobado para patrones iniciales | Etapa 2 | No garantiza detección de todo dato sensible |
| RF-16 | Rechazo sin escritura y buffer descartado | `test_library_application.py`, `test_library_ui.py` | Aprobado | Etapa 2 | Mantener regresión al ampliar biblioteca |
| RF-17 | Patrones locales fijos | Sin administrador de patrones | Pendiente, fuera del MVP | Línea base | No ampliar para esta revisión |
| RF-18 | Confirmación explícita de Control Total | `test_ui_smoke.py` | Aprobado con UI controlada | Etapa 2 | Repetición manual registrada |
| RF-19 | Omisión de filtro por una captura/edición | `test_library_application.py`, `test_secure_storage.py` | Aprobado | Etapa 2 | Mantener cifrado obligatorio |
| RF-20 | Etiqueta de modo durante captura y revisión | `test_ui_smoke.py`, `test_library_application.py` | Aprobado parcialmente en UI | Etapa 2 | Aserción visual específica del modo en revisión |
| RF-21 | Revisión previa editable | `test_application.py`, `test_library_ui.py` | Aprobado | Etapas 1 y 2 | No implica corrección automática del código |
| RF-22 | Conflicto nativo solo de F8 | `test_windows_hotkey.py` | Pendiente para combinaciones propias | Auditoría fase 0 | Normalización, duplicados y combinaciones inválidas |
| RF-23 | Flag inyectado descartado; estado INYECTANDO | `test_pynput_adapters.py`, `test_session.py` | Aprobado en límites de prueba | Etapa 1 | Eventos tardíos y ciclos concurrentes EST-03/05 |
| RF-24 | Confirmación de borrado en UI | `test_library_ui.py` | Implementado aunque no obligatorio en MVP | Etapa 2 | Probar cancelación de la confirmación |
| RF-25 | Avisos por categorías | `test_library_ui.py`, `test_secure_storage.py` | Aprobado sin coincidencias en aviso | Etapa 2 | Revisión de todos los caminos de error |
| RF-26 | Cancelación con descarte | `test_session.py`, `test_application.py` | Aprobado en flujo normal | Etapa 1 | Limpieza tras fallos EST-02 |
| RNF-01 | Inactividad y Flujo Seguro por defecto | `test_session.py`, `test_library_application.py` | Aprobado en flujo normal | Etapas 1 y 2 | Recuperación y cierre seguros |
| RNF-02 | Procesamiento local y adaptadores sin red | Inspección de código y pruebas locales | Implementado; sin llamadas remotas en flujo de datos | ADR-0001/0002 | Mantener ese alcance |
| RNF-03 | BLOB DPAPI; título y texto cifrados | `test_secure_storage.py` | Aprobado con DPAPI real | Etapa 2 | Metadatos siguen visibles |
| RNF-04 | Claves gestionadas por Windows | Inspección DPAPI y prueba real | Implementado | ADR-0002 | No protege frente a sesión comprometida |
| RNF-05 | Persistencia exacta; identificación dentro del payload | `test_secure_storage.py` | Aprobado para ida/vuelta y registros alterados | Etapa 2 | Prueba de rollback EST-09 |
| RNF-06 | Windows, Bloc de notas y VS Code | Dobles de adaptadores y confirmación del usuario | Parcial: falta bitácora por caso/aplicación | Etapas 1 y 2 | Repetición reproducible de compatibilidad |
| RNF-07 | Etiqueta actualizada desde acciones Qt | `scripts/measure_capture_latency.py` | Parcial: sin tiempo de pintura visible | Etapa 1, alcance corregido | Medición desde clic real hasta pantalla |
| RNF-08 | 100 ciclos CRUD | `test_secure_storage.py` | Parcial: biblioteca | Etapa 2 | Cien ciclos de aplicación y ensayo manual externo |
| RNF-09 | Estados, controles y avisos visibles | `test_ui_smoke.py`, `test_library_ui.py` | Parcial: flujo normal | Etapas 1 y 2 | Transiciones de error y callbacks atrasados |
| RNF-10 | Dominio, aplicación, adaptadores e interfaz separados | Inspección de organización/importaciones | Implementado | ADR-0001 | Evitar reescritura al ampliar atajos |
| RNF-11 | Errores genéricos y sin logging de contenido | `test_privacy.py`, inspección `src` | Parcial: fronteras cubiertas | Etapas 1 y 2 | Excepciones de callbacks y fallos de ciclo de vida |
| RNF-12 | Error controlado para payload o versión ilegible | `test_secure_storage.py` | Aprobado en repositorio; no obligatorio en MVP | Etapa 2 | Recuperación UI y preservación de archivos |

## Próximas evidencias

Las correcciones de estabilidad se vincularán a los IDs EST del seguimiento
técnico. Las pruebas nuevas deben distinguir adaptadores simulados, DPAPI real
y aplicaciones externas. Los ensayos de productividad y la aprobación académica
continúan pendientes.
