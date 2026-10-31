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

Actualización de fase 2, 29 de octubre: `v0.3.0` implementa las asociaciones
persistentes y fue recorrida manualmente por el autor. La corrección del diálogo
real de Control Total y dos
regresiones adicionales elevan el directorio de trabajo a 138 pruebas locales
aprobadas. El commit de código `0cab444` aprobó CI #6 con Python 3.12 y 3.14.
Bloc de notas conservó el contenido; VS Code añadió espacios con su
autoindentación activa.

Las rutas de implementación son relativas a `src/typeless`; las de prueba son
relativas a `tests`. «Aprobado» se refiere al alcance indicado de la prueba.

| Requisito | Implementación | Prueba | Resultado | Evidencia | Pendiente |
|---|---|---|---|---|---|
| RF-01 | `application/controller.py`, inicio explícito y limpieza de arranque | `test_application.py`, `test_ui_smoke.py`, `test_lifecycle.py` | Aprobado en casos automatizados y recorrido manual | Etapas 1/2, fases 1/2 | Mantener regresión al ampliar captura |
| RF-02 | Sesión inicial inactiva; listener bajo demanda y cierre protegido | `test_session.py`, `test_ui_smoke.py`, `test_lifecycle.py` | Aprobado: inicio, recuperación y cierre ensayados | Fase 1, EST-02/03 | No garantiza cancelar un driver bloqueado |
| RF-03 | Etiquetas y bandeja; revisiones crecientes | `test_ui_smoke.py`, `test_library_ui.py`; recorrido manual | Aprobado con Qt y observación real del autor | Etapa 1 y fases 1/2 | Bandeja no documentada con capturas |
| RF-04 | Adaptador pynput y buffer lógico | `test_session.py`, `test_pynput_adapters.py` | Aprobado para entradas admitidas | Etapa 1 | No reconstruye selecciones, pegado ni autocompletado |
| RF-05 | Detención, drenaje de cola y revisión | `test_application.py`, `test_ui_smoke.py`, `test_lifecycle.py`; recorrido manual | Aprobado; exacto en Bloc de notas | Etapa 1 y fases 1/2 | VS Code con autoindentación añade espacios |
| RF-06 | Sesión y revisión editable | `test_session.py`, `test_application.py` | Aprobado para buffer lógico | Etapa 1 | Líneas visuales y tabs variables fuera de alcance |
| RF-07 | Biblioteca, SQLite y DPAPI | `test_secure_storage.py` | Aprobado con DPAPI real y rechazo de actualización | Etapa 2 y fase 1 | No es un ensayo de pérdida de energía |
| RF-08 | Biblioteca y vista previa | `test_library_ui.py`; recorrido manual | Aprobado con UI controlada y uso real | Etapa 2 y fase 2 | Conservar evidencia sin contenido privado |
| RF-09 | Diálogo de edición, filtrado y guardado; suspensión de atajo | `test_library_ui.py`, `test_secure_storage.py`, `test_lifecycle.py`; recorrido manual | Aprobado, incluida modificación y persistencia | Etapa 2 y fases 1/2 | Mantener regresión |
| RF-10 | Borrado confirmado | `test_library_ui.py`, `test_library_application.py`; recorrido manual | Aprobado | Etapa 2 y fase 2 | Mantener regresión |
| RF-11 | `domain/shortcuts.py`, tabla `fragment_shortcuts`, diálogo `Atajo…` | `test_shortcuts.py`, `test_shortcut_ui.py`; A-01/A-05/A-06 | Aprobado en conjunto admitido | ADR-0003 y fase 2 | Conjunto deliberadamente limitado |
| RF-12 | `adapters/windows_hotkey.py`, registro múltiple y recuperación | `test_fragment_hotkeys.py`, `test_shortcut_application.py`, comprobador nativo; recorrido manual | Aprobado en casos ensayados | ADR-0003 y fase 2 | Un comando local del editor puede no ser conflicto global |
| RF-13 | Identificador persistente recuperado por asociación vigente | `test_shortcut_application.py`; A-02/A-03/A-10 | Aprobado e independiente de la selección | Fase 2 | Mantener comprobación contra asociación obsoleta |
| RF-14 | RichEdit para Bloc de notas; Unicode para otros | `test_windows_text.py`; reporte manual | Bloc de notas aprobado; VS Code funcional con exactitud parcial | Etapas 1/2 y fase 2 | Autoindentación de VS Code y EST-10 |
| RF-15 | Filtro sobre título y texto antes de escribir | `test_sensitive_filter.py`, `test_secure_storage.py` | Aprobado para patrones iniciales | Etapa 2 | No garantiza detección de todo dato sensible |
| RF-16 | Rechazo sin escritura y buffer descartado | `test_library_application.py`, `test_library_ui.py` | Aprobado | Etapa 2 | Mantener regresión al ampliar biblioteca |
| RF-17 | Patrones locales fijos | Sin administrador de patrones | Pendiente, fuera del MVP | Línea base | No ampliar para esta revisión |
| RF-18 | Confirmación explícita de Control Total | `test_ui_smoke.py`, incluido diálogo real; recorrido manual | Aprobado tras corregir comparación de Qt | Etapa 2, fase 2 y CI #6 | Mantener regresión |
| RF-19 | Omisión del filtro por una captura/edición, sin omitir cifrado | `test_library_application.py`, `test_secure_storage.py`; recorrido con dato sintético | Aprobado | Etapa 2 y fase 2 | Mantener cifrado obligatorio |
| RF-20 | Etiqueta de modo durante captura y revisión | `test_ui_smoke.py`, `test_library_application.py`; observación manual | Aprobado en recorrido ensayado | Etapa 2 y fase 2 | Captura de pantalla sintética no adjuntada |
| RF-21 | Revisión previa editable | `test_application.py`, `test_library_ui.py` | Aprobado | Etapas 1 y 2 | No implica corrección automática del código |
| RF-22 | Validación de dominio, unicidad SQLite y rechazo previo a reservar | `test_shortcuts.py`, `test_shortcut_application.py`, `test_shortcut_ui.py`; A-07 | Aprobado para duplicados e inválidos admitidos por protocolo | ADR-0003 y fase 2 | No detecta todos los comandos locales de editores |
| RF-23 | Flag inyectado descartado; estado INYECTANDO y callbacks invalidados | `test_pynput_adapters.py`, `test_session.py`, `test_lifecycle.py`; A-13 | Aprobado en límites automatizados y recorrido manual | Etapa 1 y fases 1/2 | Conservar regresión |
| RF-24 | Confirmación de borrado en UI | `test_library_ui.py` | Aprobado para confirmación y cancelación | Etapa 2 y fase 1 | No obligatorio en MVP |
| RF-25 | Avisos por categorías | `test_library_ui.py`, `test_secure_storage.py` | Aprobado sin coincidencias en aviso | Etapa 2 | Revisión de todos los caminos de error |
| RF-26 | Cancelación con descarte e invalidación de generación | `test_session.py`, `test_application.py`, `test_lifecycle.py` | Aprobado en flujo normal y callbacks tardíos | Etapa 1 y fase 1 | Preservar en futuras ampliaciones |
| RNF-01 | Inactividad y Flujo Seguro por defecto; Control Total de una operación | `test_session.py`, `test_library_application.py`, `test_lifecycle.py`, `test_secure_storage.py`, `test_ui_smoke.py`; recorrido manual | Aprobado, incluido retorno a Flujo Seguro | Etapas 1/2 y fases 1/2 | Mantener regresión |
| RNF-02 | Procesamiento local y adaptadores sin red | Inspección de código y pruebas locales | Implementado; sin llamadas remotas en flujo de datos | ADR-0001/0002 | Mantener ese alcance |
| RNF-03 | BLOB DPAPI; título y texto cifrados | `test_secure_storage.py` | Aprobado con DPAPI real | Etapa 2 | Metadatos siguen visibles |
| RNF-04 | Claves gestionadas por Windows | Inspección DPAPI y prueba real | Implementado | ADR-0002 | No protege frente a sesión comprometida |
| RNF-05 | Persistencia exacta; identificación dentro del payload y transacciones | `test_secure_storage.py` | Aprobado: ida/vuelta, alteración y rechazo de escritura | Etapa 2 y fase 1 | No demuestra recuperación tras corte eléctrico |
| RNF-06 | Windows, Bloc de notas y VS Code | Dobles de adaptadores y recorrido manual del autor | Parcial: Bloc de notas exacto; VS Code añade espacios con autoindentación | Etapas 1/2 y fase 2 | Repetir VS Code sin autoindentación y adjuntar bitácora por aplicación |
| RNF-07 | Etiqueta actualizada desde acciones Qt | `scripts/measure_capture_latency.py` | Parcial: sin tiempo de pintura visible | Etapa 1, alcance corregido | Medición desde clic real hasta pantalla |
| RNF-08 | 100 ciclos CRUD; 100 ciclos con dobles; 20 ciclos nativos; recorrido externo | `test_secure_storage.py`, `test_lifecycle.py`, comprobadores; A-15 | Parcial: sin pérdidas reportadas, pero no se adjuntó bitácora de diez repeticiones | Etapa 2 y fases 1/2 | Incorporar registro por repetición |
| RNF-09 | Estados, controles, cierre y revisiones de snapshots | `test_ui_smoke.py`, `test_library_ui.py`, `test_lifecycle.py`; recorrido manual | Aprobado para transiciones ensayadas, incluido Control Total | Etapas 1/2 y fases 1/2 | Evidencia visual no adjuntada |
| RNF-10 | Dominio, aplicación, adaptadores e interfaz separados | Inspección de organización/importaciones | Implementado | ADR-0001 | Evitar reescritura al ampliar atajos |
| RNF-11 | Errores genéricos, callbacks contenidos y sin logging de contenido | `test_privacy.py`, `test_lifecycle.py`, inspección `src` | Parcial: fronteras ensayadas, no garantía exhaustiva | Etapas 1/2 y fase 1 | Mantener regresiones en nuevas rutas |
| RNF-12 | Error controlado para payload, esquema o versión ilegible | `test_secure_storage.py`, `test_shortcuts.py` | Aprobado en repositorio, incluido esquema 2 incompleto | Etapa 2 y fase 2 | Recuperación UI y preservación de archivos |

## Próximas evidencias

Las correcciones EST-01 a EST-09 tienen evidencia en fase 1; EST-10 requiere
reproducción manual con búsqueda abierta. Los atajos por fragmento y Control
Total tienen confirmación funcional del autor y CI en Python 3.12/3.14. Continúan
pendientes la repetición exacta de VS Code sin autoindentación, la bitácora
detallada de ciclos/conflictos, los instrumentos de productividad y la aprobación
académica.

La clasificación de brechas, decisiones de alcance y criterios de entrada al
piloto se mantienen en
[`pre-evaluation-gap-audit.md`](pre-evaluation-gap-audit.md).
