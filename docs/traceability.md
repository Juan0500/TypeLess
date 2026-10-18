# Matriz de trazabilidad técnica

Auditoría inicial: 18 de octubre de 2026. Base ejecutada: 62 pruebas en Windows,
Python 3.12.14. La confirmación manual del usuario se registra en etapa 2;
no representa aprobación académica de los orientadores.

Actualización de fase 1, misma fecha: 90 pruebas locales aprobadas y 20 ciclos
nativos de inicio/detención del listener. La evidencia está en
[`phase-1-stability.md`](evidence/phase-1-stability.md). No se repitió todavía
el ensayo externo en Bloc de notas/VS Code después de las correcciones.
La CI de Windows también aprobó las 90 pruebas con Python 3.12 y 3.14 en
el commit de código `633e54a`.

Las rutas de implementación son relativas a `src/typeless`; las de prueba son
relativas a `tests`. «Aprobado» se refiere al alcance indicado de la prueba.

| Requisito | Implementación | Prueba | Resultado | Evidencia | Pendiente |
|---|---|---|---|---|---|
| RF-01 | `application/controller.py`, inicio explícito y limpieza de arranque | `test_application.py`, `test_ui_smoke.py`, `test_lifecycle.py` | Aprobado en casos ensayados | Etapas 1/2 y fase 1 | Repetición externa tras cambios |
| RF-02 | Sesión inicial inactiva; listener bajo demanda y cierre protegido | `test_session.py`, `test_ui_smoke.py`, `test_lifecycle.py` | Aprobado: inicio, recuperación y cierre ensayados | Fase 1, EST-02/03 | No garantiza cancelar un driver bloqueado |
| RF-03 | Etiquetas y bandeja; revisiones crecientes | `test_ui_smoke.py`, `test_library_ui.py` | Aprobado con Qt controlado, incluyendo snapshot atrasado | Etapa 1 y fase 1 | Verificación visual real |
| RF-04 | Adaptador pynput y buffer lógico | `test_session.py`, `test_pynput_adapters.py` | Aprobado para entradas admitidas | Etapa 1 | No reconstruye selecciones, pegado ni autocompletado |
| RF-05 | Detención, drenaje de cola y revisión | `test_application.py`, `test_ui_smoke.py`, `test_lifecycle.py` | Aprobado para eventos aceptados antes de detener | Etapa 1 y fase 1 | Comprobar exactitud externa |
| RF-06 | Sesión y revisión editable | `test_session.py`, `test_application.py` | Aprobado para buffer lógico | Etapa 1 | Líneas visuales y tabs variables fuera de alcance |
| RF-07 | Biblioteca, SQLite y DPAPI | `test_secure_storage.py` | Aprobado con DPAPI real y rechazo de actualización | Etapa 2 y fase 1 | No es un ensayo de pérdida de energía |
| RF-08 | Biblioteca y vista previa | `test_library_ui.py` | Aprobado con UI controlada | Etapa 2 | Repetición manual con bitácora |
| RF-09 | Diálogo de edición, filtrado y guardado; suspensión de atajo | `test_library_ui.py`, `test_secure_storage.py`, `test_lifecycle.py` | Aprobado en flujo normal y cambio de estado ensayado | Etapa 2 y fase 1 | Repetición manual con bitácora |
| RF-10 | Borrado confirmado | `test_library_ui.py`, `test_library_application.py` | Aprobado | Etapa 2 | Repetición manual con bitácora |
| RF-11 | Solo F8 fijo | Sin prueba de asociación configurable | Pendiente | Auditoría fase 0 | Modelo, persistencia, UI y migración |
| RF-12 | `adapters/windows_hotkey.py`, recuperación tras conflicto | `test_windows_hotkey.py`, `test_lifecycle.py` | Parcial: F8 y fallos controlados | Etapas 1/2 y fase 1 | Combinaciones por fragmento |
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
| RF-23 | Flag inyectado descartado; estado INYECTANDO y callbacks invalidados | `test_pynput_adapters.py`, `test_session.py`, `test_lifecycle.py` | Aprobado en límites de prueba, incluidos eventos tardíos | Etapa 1 y fase 1 | Repetición externa de no recaptura |
| RF-24 | Confirmación de borrado en UI | `test_library_ui.py` | Aprobado para confirmación y cancelación | Etapa 2 y fase 1 | No obligatorio en MVP |
| RF-25 | Avisos por categorías | `test_library_ui.py`, `test_secure_storage.py` | Aprobado sin coincidencias en aviso | Etapa 2 | Revisión de todos los caminos de error |
| RF-26 | Cancelación con descarte e invalidación de generación | `test_session.py`, `test_application.py`, `test_lifecycle.py` | Aprobado en flujo normal y callbacks tardíos | Etapa 1 y fase 1 | Preservar en futuras ampliaciones |
| RNF-01 | Inactividad y Flujo Seguro por defecto; validación de modo | `test_session.py`, `test_library_application.py`, `test_lifecycle.py`, `test_secure_storage.py` | Aprobado en recuperación/cierre y rechazo de modo inválido ensayados | Etapas 1/2 y fase 1 | Verificación manual posterior |
| RNF-02 | Procesamiento local y adaptadores sin red | Inspección de código y pruebas locales | Implementado; sin llamadas remotas en flujo de datos | ADR-0001/0002 | Mantener ese alcance |
| RNF-03 | BLOB DPAPI; título y texto cifrados | `test_secure_storage.py` | Aprobado con DPAPI real | Etapa 2 | Metadatos siguen visibles |
| RNF-04 | Claves gestionadas por Windows | Inspección DPAPI y prueba real | Implementado | ADR-0002 | No protege frente a sesión comprometida |
| RNF-05 | Persistencia exacta; identificación dentro del payload y transacciones | `test_secure_storage.py` | Aprobado: ida/vuelta, alteración y rechazo de escritura | Etapa 2 y fase 1 | No demuestra recuperación tras corte eléctrico |
| RNF-06 | Windows, Bloc de notas y VS Code | Dobles de adaptadores y confirmación del usuario | Parcial: falta bitácora por caso/aplicación | Etapas 1 y 2 | Repetición reproducible de compatibilidad |
| RNF-07 | Etiqueta actualizada desde acciones Qt | `scripts/measure_capture_latency.py` | Parcial: sin tiempo de pintura visible | Etapa 1, alcance corregido | Medición desde clic real hasta pantalla |
| RNF-08 | 100 ciclos CRUD reales; 100 ciclos de aplicación con dobles; 20 ciclos de listener nativo | `test_secure_storage.py`, `test_lifecycle.py`, `scripts/check_capture_lifecycle.py` | Parcial: no son ciclos externos de extremo a extremo | Etapa 2 y fase 1 | Ensayo manual repetido en aplicaciones destino |
| RNF-09 | Estados, controles, cierre y revisiones de snapshots | `test_ui_smoke.py`, `test_library_ui.py`, `test_lifecycle.py` | Aprobado para transiciones ensayadas con Qt controlado | Etapas 1/2 y fase 1 | Observación de UI y bandeja reales |
| RNF-10 | Dominio, aplicación, adaptadores e interfaz separados | Inspección de organización/importaciones | Implementado | ADR-0001 | Evitar reescritura al ampliar atajos |
| RNF-11 | Errores genéricos, callbacks contenidos y sin logging de contenido | `test_privacy.py`, `test_lifecycle.py`, inspección `src` | Parcial: fronteras ensayadas, no garantía exhaustiva | Etapas 1/2 y fase 1 | Mantener regresiones en nuevas rutas |
| RNF-12 | Error controlado para payload o versión ilegible | `test_secure_storage.py` | Aprobado en repositorio; no obligatorio en MVP | Etapa 2 | Recuperación UI y preservación de archivos |

## Próximas evidencias

Las correcciones EST-01 a EST-09 tienen evidencia en fase 1; EST-10 requiere
reproducción manual. Continúan pendientes los atajos por fragmento, la bitácora
externa, los instrumentos/ensayos de productividad y la aprobación académica.
