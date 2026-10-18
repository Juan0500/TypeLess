# Fases 0 y 1 — Auditoría y estabilización

Fecha: 18 de octubre de 2026. Plataforma local: Windows, Python 3.12.14.
Base preservada: commit `e31140b`, tag `v0.2.0`.
Trabajo posterior: rama `fix/lifecycle-stability`, versión `0.2.1.dev0`.
Commit de código y regresiones: `633e54a`.

## 1. Cambios implementados

La auditoría ejecutó las 62 pruebas existentes y contrastó requisitos, código
y documentación. Se creó el seguimiento EST-01 a EST-10 y la matriz de
trazabilidad. Se corrigió el alcance atribuido a la medición de latencia T-07:
no mide pintura visible ni permite aprobar por sí sola RNF-07.

La estabilización conserva las cuatro capas y añade:

- Limpieza de arranques fallidos y detención del listener en errores.
- Invalidación de callbacks de capturas anteriores y operaciones tras cierre.
- Recuperación del registro de F8 después de un conflicto transitorio.
- Espera cancelable al liberar F8 y liberación del registro en fallos del hilo.
- Serialización de inicio/cierre de servicios y espera de inserciones activas.
- Protección frente a restablecer ERROR mientras todavía termina una inserción.
- Rechazo de snapshots desordenados en la interfaz.
- Suspensión de nuevas inserciones durante edición y confirmación de borrado.
- Manejo de transiciones rechazadas en diálogos y cierre reintentable.
- Rechazo de modos inválidos antes de capturar o saltarse el filtro.
- Regresión que comprueba preservación del registro ante actualización SQLite
  rechazada, sin modificar el repositorio que ya usa transacciones.

No se modificó el motor de inserción `windows_text.py`, no se migró el esquema,
no se añadió ninguna dependencia y no se tocaron datos de la biblioteca real.
El artículo académico y `archivoDePrueba.txt` no se modificaron.

## 2. Archivos afectados

Rutas de código relativas a `src/typeless/`:

- `adapters/pynput_keyboard.py`, `adapters/windows_hotkey.py`.
- `application/controller.py`, `application/library.py`, `domain/session.py`.
- `ui/main_window.py`, `ui/fragment_dialog.py`, `__main__.py`, `__init__.py`.

Pruebas: nuevo `tests/test_lifecycle.py`; ampliados `tests/test_library_ui.py`
y `tests/test_secure_storage.py`. Comprobación nativa opcional:
`scripts/check_capture_lifecycle.py`.

Documentación: README, arquitectura, hoja de ruta, seguimiento técnico, matriz,
esta evidencia y corrección de alcance en la evidencia de etapa 1. La versión
también cambia en `pyproject.toml`.

## 3. Requisitos afectados

Refuerzo de RF-01/02/03/05/07/09/12/23/24/26 y RNF-01/05/08/09/11.
La validación del modo protege también RF-18/19. No se declaran completos
RF-11/22 ni las variantes configurables de RF-12/13.

El detalle por requisito, prueba y pendiente se mantiene en
[`../traceability.md`](../traceability.md).

## 4. Pruebas ejecutadas y resultados

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe scripts\check_capture_lifecycle.py --cycles 20
git diff --check
```

| Ejecución | Resultado real | Alcance |
|---|---|---|
| Suite antes de las correcciones | 62 aprobadas | Base de etapa 2 |
| Suite ampliada local | 90 aprobadas en 10,176 s | 28 regresiones nuevas; sin fallos ni omisiones |
| CI Windows, Python 3.12 | 90 aprobadas en 25,070 s | Runner de GitHub; commit `633e54a` |
| CI Windows, Python 3.14 | 90 aprobadas en 46,355 s | Runner de GitHub; mismo commit |
| Repetición de ciclo de vida | 10 ejecuciones de las 22 pruebas, todas aprobadas | Mismo proceso; sincronización y adaptadores controlados |
| Ciclos de aplicación | 100 aprobados dentro de la suite | Captura/revisión/inserción con adaptadores simulados |
| Ciclos CRUD | 100 aprobados dentro de la suite | SQLite/DPAPI reales sobre bases temporales |
| Listener nativo | 20 inicios/detenciones aprobados | Windows/pynput reales; entradas descartadas, sin validar reconstrucción |
| Integridad de actualización | Aprobada | Trigger SQLite rechaza UPDATE; título y texto previos intactos |
| Reinicio de proceso | Aprobado dentro de la suite | Segundo proceso descifra el fragmento con DPAPI |
| UI | Aprobada dentro de la suite | Qt fuera de pantalla; sin prueba visual humana |
| Inserción externa después del cambio | Pendiente | No se ejecutó de nuevo en Bloc de notas/VS Code |

Los adaptadores simulados no prueban compatibilidad con editores externos. Los
20 ciclos nativos no prueban 20 capturas de texto correcto. No se midió ahorro
de tiempo ni productividad. La confirmación anterior del usuario permanece
registrada en la evidencia de etapa 2, sin extenderla a esta nueva rama.

La instalación editable se sincronizó: módulo y metadata indican
`0.2.1.dev0`; `pip check` no encontró dependencias incompatibles.

La [ejecución de CI de esta fase](https://github.com/Juan0500/TypeLess/actions/runs/39163198757)
terminó con éxito para ambas versiones de Python. Verifica el commit de código
`633e54a`, no aplicaciones externas ni resultados experimentales. Las
actualizaciones documentales posteriores no alteran ese código.

## 5. Riesgos y limitaciones

- EST-10 continúa pendiente: verificar el destino de inserción cuando Bloc de
  notas tiene foco en búsqueda u otro control, sin alterar todavía la ruta.
- No se fuerzan hilos a terminar. Un driver o llamada nativa que se bloquee
  puede impedir cerrar limpiamente; la interfaz informa que se reintente.
- F8 sigue siendo único y provisional. Si otra aplicación lo ocupa, se
  informa ERROR; liberarlo y restablecer permite intentar registrarlo otra vez.
- No se reconstruyen selección, pegado, clics, autocompletado ni ajuste visual
  de líneas. DPAPI mantiene su dependencia del contexto de Windows.
- El filtro sigue siendo heurístico, con falsos positivos y negativos.
- Las pruebas de errores cubren fronteras concretas; no son una garantía
  exhaustiva de ausencia de filtraciones en toda dependencia del sistema.

## 6. Decisiones y justificación

Se eligieron generaciones y snapshots versionados para invalidar trabajo viejo
sin trasladar Qt al dominio. Se conserva la cola y un listener por captura;
no se introduce monitoreo permanente. Los errores comunican mensajes genéricos,
sin contenido capturado ni detalles de excepciones.

Se espera la finalización de operaciones en lugar de matar hilos. Los diálogos
suspenden nuevas inserciones para evitar que F8 actúe sobre un control modal.
Se preserva F8 hasta diseñar los atajos por fragmento y su migración en fase 2.
No hay cambio de arquitectura que requiera reemplazar los ADR existentes.

## 7. Pendientes y comprobación previa a integrar

Repetir manualmente con datos sintéticos, registrando fecha, versión de Windows,
versiones de editores, resultado observado y aplicación destino:

1. Arrancar inactivo y en Flujo Seguro; capturar un fragmento con símbolos,
   Enter, Tab y correcciones por flechas dentro de líneas lógicas.
2. Detener, revisar y guardar; insertar por F8 en un documento vacío de Bloc de
   notas y otro de VS Code; comparar el texto completo, no solo su apariencia.
3. Cerrar/reabrir y comprobar persistencia; editar, reinsertar y eliminar;
   verificar que el fragmento borrado no vuelva a insertarse.
4. Probar rechazo con una credencial ficticia, Control Total explícito y retorno
   a Flujo Seguro; cerrar durante captura y volver a abrir sin captura activa.
5. Verificar conflicto de F8 y recuperación; ensayar por separado foco en el
   editor y en el cuadro de búsqueda de Bloc de notas (EST-10).

Estos cinco puntos son una comprobación pendiente, no resultados aprobados.
El protocolo formal por escenario se completa en fase 3.

Después: modelo de atajos, validación, persistencia/migración sin pérdida,
conflictos internos/externos, recuperación tras reinicio y UI (fase 2). Seguirán
compatibilidad, instrumentos experimentales y resumen académico (fases 3 a 6).

## 8. Preparación para demostración académica

La base `v0.2.0` conserva el recorrido confirmado previamente. Esta rama aporta
estabilidad y evidencia técnica adicional, pero requiere repetir el recorrido
externo antes de presentarla como nueva versión estable. No se publica aún
otro tag estable ni se afirma terminar el MVP.

Puede mostrarse el avance real desde la última presentación: biblioteca local
cifrada, modos, filtrado, edición/borrado, suite de regresión y trazabilidad.
Los atajos por fragmento y la evaluación experimental deben mostrarse como
pendientes. Implementación y verificación técnica no equivalen a aprobación
académica; la validación formal por los orientadores continúa pendiente.
