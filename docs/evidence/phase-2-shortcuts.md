# Fase 2 — Atajos configurables por fragmento

Fecha: 18 de octubre de 2026. Rama: `feat/fragment-shortcuts`.
Versión de desarrollo: `0.3.0.dev0`. Base: `1bad0e9`, estabilización de fase 1.
Referencia estable conservada: `v0.2.0`, commit `e31140b`.

## 1. Funcionalidades implementadas

- Modelo explícito de combinación, normalización y conjunto admitido.
- Una asociación persistente por fragmento, independiente de la selección UI.
- Migración transaccional SQLite 1 → 2 sin reescribir payloads DPAPI ni fechas.
- Duplicados rechazados tanto en aplicación como dentro de la transacción SQL.
- Registro de F8 y combinaciones individuales en el mismo hilo de Windows.
- Liberación de todas las reservas obtenidas si falla un registro parcial.
- Restauración del registro anterior si no pudo registrarse o guardarse un cambio.
- ERROR controlado si la restauración falla; recuperación mediante restablecer.
- Recuperación de asociaciones al arrancar y comprobación de su vigencia al usar.
- Diálogo `Atajo…` para asignar, modificar o quitar; combinación visible en lista.
- Borrado de fragmento y asociación en la misma transacción, con compensación
  del registro nativo si falla el borrado.
- Invalidación de callbacks viejos, rechazo de reentrada y suspensión durante
  captura, revisión, diálogos, reconfiguración, ERROR y cierre.

F8 sin modificadores sigue insertando únicamente el fragmento seleccionado.
Ctrl+Shift con A–Z, 0–9 o F1–F11 son las combinaciones individuales admitidas.
No se cambió el motor de inserción ni se añadieron dependencias, captura
permanente, red, sincronización o aprendizaje automático.

## 2. Archivos modificados y commits revisables

Rutas de código relativas a `src/typeless/`:

- Dominio: nuevo `domain/shortcuts.py`; ampliado `domain/fragments.py`.
- Aplicación: `application/ports.py`, `application/library.py`,
  `application/controller.py`.
- Adaptadores: `adapters/sqlite_fragments.py`, `adapters/windows_hotkey.py`.
- Interfaz: nuevo `ui/shortcut_dialog.py`; ampliado `ui/main_window.py`.
- Versión: `__init__.py` y `pyproject.toml`.

Pruebas nuevas: `test_shortcuts.py`, `test_fragment_hotkeys.py`,
`test_shortcut_application.py`, `test_shortcut_ui.py`. Dobles ampliados en
`test_application.py` y `test_windows_hotkey.py`. Comprobador nuevo:
`scripts/check_shortcut_lifecycle.py`.

Documentación: README, arquitectura, línea base, hoja de ruta, seguimiento,
trazabilidad, ADR-0003 y las dos evidencias de fase 2.

| Commit | Incremento | Suite completa ejecutada |
|---|---|---|
| `70abc21` | Modelo, persistencia y migración | 103 aprobadas |
| `238202e` | Registro Windows y coordinación de aplicación | 121 aprobadas |
| `b3eff87` | Diálogo, biblioteca y comprobador inicial | 130 aprobadas |
| `6343052` | Regresiones adicionales, diagnóstico nativo y versión | 135 aprobadas |

La fase comenzó sin cambios pendientes en archivos versionados. Durante la
implementación del 18 de octubre no se abrió la biblioteca real. El 29 de octubre
el autor ejecutó el protocolo sobre su entorno después de crear un respaldo
verificado de la base, que ya estaba en esquema 2. No se creó tag estable.

## 3. Decisiones arquitectónicas

El detalle de alternativas y consecuencias está en
[ADR-0003](../adr/0003-atajos-por-fragmento.md).

Se mantuvieron las cuatro capas. La combinación es un valor de dominio y solo
el adaptador conoce códigos virtuales y modificadores Win32. Las asociaciones
son metadatos en tabla separada con unicidad y clave foránea; título y texto
siguen cifrados. Cambiar un atajo no vuelve a guardar ni refiltrar el texto ya
aprobado, ni activa Control Total implícitamente.

Se eligió reiniciar el registro completo durante cambios en vez de introducir
una cola de comandos de reconfiguración en caliente. Esto permite invalidar
callbacks anteriores y probar compensaciones claras, a cambio de un intervalo
breve sin inserciones. No existe transacción distribuida Windows/SQLite: si
falla la escritura después de reservar, se restaura la configuración anterior.

Se conserva F8 por compatibilidad y para no alterar el flujo ya conocido. No
puede asignarse individualmente y su selección nunca sustituye el identificador
de una asociación propia. Se limita deliberadamente el conjunto de combinaciones
para rechazar las peligrosas/no soportadas; no es una promesa de detectar todos
los comandos locales de cada editor.

## 4. Pruebas ejecutadas y resultados reales

Plataforma local: Windows, Python 3.12.14.

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests
.\.venv\Scripts\python.exe scripts\check_shortcut_lifecycle.py --cycles 20
.\.venv\Scripts\python.exe -m pip check
git diff --check
```

| Comprobación | Resultado | Alcance |
|---|---|---|
| Base de fase 1 | 90 aprobadas | Reejecutada antes de modificar |
| Suite final local | 135 aprobadas en 9,163 s | 45 pruebas nuevas respecto de fase 1 |
| CI Windows, Python 3.12 | 135 aprobadas en 13,077 s | Commit `6343052` |
| CI Windows, Python 3.14 | 135 aprobadas en 14,061 s | Mismo commit |
| Suite local posterior al recorrido | 138 aprobadas | Incluye regresiones de registro, esquema 2 incompleto y confirmación real de Control Total |
| Repetición de registro/aplicación | 10 ejecuciones de 23 pruebas, todas aprobadas | Dobles de API y SQLite/DPAPI reales |
| Migración de base esquema 1 | Aprobada | BLOB DPAPI, fechas, modo y texto preservados |
| Migración rechazada | Aprobada | Base y versión anteriores conservadas |
| Reinicio | Aprobado | Repositorio y proceso nuevo; registro recargado con API simulada |
| Fallos parciales, SQLite y restauración fallida | Aprobados en casos ensayados | Sin candidata persistida; ERROR si no se restaura |
| Ciclo nativo de atajos | 20 aprobados | Reservas Windows reales y mensajes al propio servicio |
| Conflicto parcial nativo | Aprobado | Un hilo propio reserva F7; se rechaza la candidata y se recuperan F8/F6 |
| Reserva temporal CLI | Aprobada durante 1 segundo | Proceso independiente, sin captura/inserción |
| Interfaz | 9 pruebas nuevas y revisión del render fuera de pantalla | Controles, errores y distribución; no ensayo de usuario |
| Combinaciones físicas y destino externo | Ejecutadas con observaciones | Bloc de notas aprobado; VS Code selecciona el fragmento correcto, pero su autoindentación añade espacios |
| Control Total desde interfaz real | Aprobado tras corrección | Se corrigió la comparación de la confirmación Qt y el autor repitió captura, guardado cifrado y retorno a Flujo Seguro |

[CI final de código](https://github.com/Juan0500/TypeLess/actions/runs/39165106686).
Las actualizaciones documentales posteriores no alteran el código comprobado.
Módulo e instalación editable coinciden en `0.3.0.dev0`; no hay dependencias
incompatibles según `pip check`.

La primera comprobación nativa no pudo reservar una combinación y **no se
consideró aprobada**. Tras el aviso del autor de que cerró TypeLess se repitió
correctamente. Los mensajes al propio hilo no demuestran pulsaciones físicas,
exactitud de inserción externa ni tratamiento de todas las distribuciones.
No se midió ni se afirma mejora de productividad. La suite de 138 pruebas y la
corrección posterior aún corresponden al directorio de trabajo local; requieren
commit y CI antes de atribuirlas a una revisión publicada.

## 5. Requisitos completados y pendientes

RF-11, RF-12, RF-13 y RF-22 quedan **implementados en el conjunto admitido**,
con pruebas unitarias, integración y UI, más comprobaciones del registro Windows.
El autor confirmó manualmente asignación, modificación, eliminación, persistencia,
reinicio, rechazo de duplicados e inserción el 29 de octubre. El protocolo conserva
como observaciones la autoindentación de VS Code, la falta de una bitácora por cada
una de las diez repeticiones y la ausencia de salidas adjuntas para los conflictos.
La matriz separa implementación, resultado de prueba y pendiente; no equivale a
aprobación de los orientadores.

También se reforzaron RF-07/09/10/18/19/20/23 y RNF-01/05/08/09/10/11. RNF-06
continúa parcial por la indentación añadida por VS Code, RNF-07 sigue sin medición
de pintura visible y EST-10 conserva su pendiente de foco específico en búsqueda
de Bloc de notas. RF-17 permanece fuera del MVP; no se añadieron funciones de
ese alcance.

## 6. Riesgos y limitaciones

- El esquema 2 no se abre desde `v0.2.0`. Respaldar con TypeLess cerrado antes
  de migrar la biblioteca real; no se implementó degradación de esquema.
- Combinaciones, identificadores, fechas y modo son metadatos en claro. El
  cifrado no protege frente a una sesión de Windows ya comprometida.
- Windows puede rechazar una reserva por conflicto u otro fallo. Un comando
  local del editor podría no detectarse como conflicto global.
- Hay una ventana sin registro durante reconfiguración. Si otra aplicación
  ocupa un atajo liberado e impide restaurarlo, queda ERROR y se informa.
- Un conflicto al arrancar bloquea inserciones hasta liberar la combinación y
  restablecer. No se ofrece un modo parcialmente operativo silencioso.
- El registro siempre incluye F8; no pueden coexistir dos instancias activas
  con configuraciones distintas. La multinstancia no es objetivo del MVP.
- Persisten límites de captura: selección, pegado, mouse, autocompletado,
  ajuste visual de líneas y combinaciones Ctrl/Alt/Win. No se modificaron la
  heurística del filtro, el aislamiento de DPAPI ni el motor de inserción.
- Un driver o llamada nativa bloqueada no se cancela matando hilos.

## 7. Verificación exacta en Windows

El [protocolo manual de fase 2](phase-2-manual-protocol.md) registra el recorrido
del 29 de octubre, el entorno y las observaciones comunicadas por el autor.
Incluye datos sintéticos, asignación cruzada con selección distinta,
edición/eliminación, reinicio, conflictos y recuperación. La aceptación funcional
no elimina las observaciones sobre VS Code ni sustituye las salidas/capturas que
no fueron adjuntadas a la bitácora.

Para una comprobación rápida: guardar A/B, asignar Ctrl+Shift+F6/F7 desde
`Biblioteca → Atajo…`, dejar B seleccionado, enfocar un documento de prueba y
pulsar Ctrl+Shift+F6 soltando las tres teclas. Debe insertarse A completo. F8
debe seguir insertando B. Repetir en ambos editores antes de declarar aceptación.

## 8. Preparación para demostración académica

La rama está preparada para **cierre técnico y demostración guiada**, todavía no
para publicar una versión estable nueva. Hay avance demostrable: asociaciones
persistentes, migración, validación, recuperación de fallos, recorrido manual y
trazabilidad. Antes del tag deben consolidarse los cambios locales y ejecutarse
CI sobre la suite de 138 pruebas.

No se fusionó esta funcionalidad en `main` ni se creó un tag estable. La
aprobación académica y la evaluación experimental no se infieren de la CI ni del
reporte manual. La siguiente fase es consolidar el commit/CI, mantener explícita
la limitación de VS Code y comenzar los instrumentos de evaluación, conservando
la referencia estable.
