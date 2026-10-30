# Fase 2 — Protocolo manual de atajos en Windows

Estado actualizado el 29 de octubre de 2026: **recorrido ejecutado por el
autor, con observaciones**. Los resultados siguientes proceden de su reporte
manual; cuando no se adjuntó una bitácora por repetición se indica expresamente.
Se usaron ejemplos sintéticos y documentos de prueba.

## Preparación y respaldo

1. Cerrar todas las instancias de TypeLess. Cerrar también los procesos abiertos
   desde terminales anteriores; no deben competir por F8.
2. En PowerShell, desde la raíz del proyecto, respaldar la biblioteca antes de
   abrir esta rama. Estos comandos no sobrescriben un respaldo existente:

```powershell
$phase2Database = Join-Path $env:LOCALAPPDATA 'TypeLess\fragments.sqlite3'
$phase2Backup = Join-Path $env:LOCALAPPDATA 'TypeLess\fragments.pre-fase2.sqlite3'
if (Test-Path -LiteralPath $phase2Backup) {
    throw 'Ya existe el respaldo. Consérvalo y elige otro nombre antes de continuar.'
}
if (Test-Path -LiteralPath $phase2Database) {
    Copy-Item -LiteralPath $phase2Database -Destination $phase2Backup -ErrorAction Stop
}
```

La aplicación debe estar cerrada durante la copia. No subir ninguno de estos
archivos a GitHub. Si hay datos importantes, comprobar que el respaldo existe
antes de continuar. El esquema 2 no puede abrirse con `v0.2.0`; no probar una
versión antigua sobre la biblioteca migrada. Conservar el respaldo para una
recuperación planificada, sin sobrescribir la base nueva automáticamente.

En la ejecución del 29 de octubre la biblioteca ya estaba en esquema 2 y no
existía una copia pre-migración en la carpeta de TypeLess. Antes de continuar se
creó mediante la API de respaldo de SQLite la copia local
`fragments.schema2-pre-pruebas-20261029-203502.sqlite3`. `PRAGMA quick_check`
devolvió `ok`; la copia contenía dos fragmentos y un atajo. Este respaldo permite
volver al estado anterior a estas pruebas, pero no degradar a `v0.2.0`.

3. Confirmar rama y versión, instalar y ejecutar:

```powershell
git branch --show-current
.\.venv\Scripts\python.exe -m pip install -e .
.\.venv\Scripts\python.exe -c "import typeless; print(typeless.__version__)"
.\.venv\Scripts\python.exe -m typeless
```

Esperado: rama `feat/fragment-shortcuts`, versión `0.3.0.dev0`, captura inactiva
y Flujo Seguro. Si había biblioteca de esquema 1, comprobar títulos, texto,
indentación y cantidad antes/después de migrar. No continuar si difieren.

4. Registrar fecha, commit probado, versión de Windows, distribución de teclado,
versión de Bloc de notas y versión de VS Code. Ambas aplicaciones deben tener
el mismo nivel de privilegios que TypeLess. Usar un archivo de texto plano en
VS Code, sin autocompletado, autoindentación ni formato automático. En Bloc de
notas, poner foco en el cuerpo del documento, con búsqueda/menús cerrados.

Entorno reportado/inspeccionado el 29 de octubre:

| Campo | Valor |
|---|---|
| Rama | `feat/fragment-shortcuts` |
| Base Git | `6343052`; corrección de Control Total todavía local |
| Versión TypeLess | `0.3.0.dev0` |
| Windows | Windows 11 Home Single Language, build 26200 |
| Distribuciones de entrada | Español Uruguay y Portugués Brasil |
| Bloc de notas | 10.0.26100.9949 |
| VS Code | 1.143.1 |

## Datos de prueba

Crear voluntariamente y revisar dos fragmentos. En el ejemplo A, usar una
tabulación real antes de `<h1>`; en B, dos espacios antes de `return`. Comparar
siempre con el texto revisado y aprobado, no con lo que un IDE haya completado.

A, título `Ejemplo A`:

```html
<section>
	<h1>Hola, TypeLess: á ñ & "comillas"</h1>
</section>
```

B, título `Ejemplo B`:

```python
def sumar(a, b):
  return a + b
```

No usar selección con teclado/mouse, pegado o autocompletado durante captura:
no se reconstruyen. La revisión permite corregir explícitamente el resultado
antes de guardarlo. Conservar una copia de referencia de estos textos sintéticos.

## Casos de aceptación

Repetir las inserciones en **Bloc de notas y VS Code**, usando un documento vacío
para cada comparación. Soltar Ctrl, Shift y la tecla principal antes de escribir
otra cosa. Vaciar el destino entre pruebas; no considerar aprobada una cadena
parcial, un símbolo extra o un salto/tabulación alterado.

| Caso | Acción | Resultado esperado | Resultado observado |
|---|---|---|---|
| A-01 | Seleccionar A → `Atajo…` → escribir `shift+control+f6` → guardar | Lista muestra `Ctrl+Shift+F6`; texto de A intacto | Aprobado según reporte del autor. |
| A-02 | Asignar `Ctrl+Shift+F7` a B; dejar B seleccionado; enfocar destino y pulsar Ctrl+Shift+F6 | Se inserta A completo, no B; selección de biblioteca no cambia | Aprobado en selección y destino. Bloc de notas conservó el texto; VS Code añadió indentación automática. |
| A-03 | Dejar A seleccionado y pulsar Ctrl+Shift+F7 en destino | Se inserta B completo | Aprobado en selección y destino; exactitud de espacios en VS Code queda condicionada a desactivar autoindentación. |
| A-04 | Dejar B seleccionado y pulsar F8 sin modificadores | Se inserta B, no el último fragmento usado por otro atajo | Aprobado según reporte del autor, con la misma observación de VS Code. |
| A-05 | Modificar el atajo de A a Ctrl+Shift+F9 | F9 con modificadores inserta A; Ctrl+Shift+F6 deja de insertar desde TypeLess | Aprobado según reporte del autor. |
| A-06 | Quitar el atajo de B usando `Quitar atajo` | B se conserva; Ctrl+Shift+F7 ya no inserta desde TypeLess | Aprobado según reporte del autor. |
| A-07 | Intentar asociar Ctrl+Shift+F9 a B y luego probar Win+L, Alt+F4, F8 y Ctrl+Shift+F12 en el campo textual | Duplicado y combinaciones no admitidas rechazados; no cambia A ni B. Escribir los nombres, no pulsar esas combinaciones | Aprobado: el autor confirmó el rechazo del atajo duplicado. |
| A-08 | Ejecutar la reserva temporal descrita abajo y, mientras esté activa, intentar asignar Ctrl+Shift+F7 a B | Se informa conflicto; B queda sin atajo; A/F9 y F8 se restauran y siguen funcionando | Aprobado según reporte global; no se adjuntó salida de la segunda terminal. |
| A-09 | Terminada la reserva temporal, volver a asignar Ctrl+Shift+F7 a B | Se guarda y B vuelve a insertarse por esa combinación | Aprobado según reporte del autor. |
| A-10 | Cerrar/reabrir TypeLess; no seleccionar ningún fragmento; probar atajos de A y B | Se restauran ambas asociaciones y cada una inserta su texto exacto; F8 no inserta sin selección | Persistencia y restauración aprobadas; aplica la observación de autoindentación de VS Code. |
| A-11 | Editar el texto de A, guardar y reinsertar con Ctrl+Shift+F9 | Se usa el texto nuevo y se conserva el atajo | Aprobado: modificación y almacenamiento confirmados. |
| A-12 | Eliminar A con confirmación; probar Ctrl+Shift+F9 y F8 sin seleccionar otro | No se reutiliza A; su combinación queda libre | Aprobado según reporte del autor. |
| A-13 | Durante captura y después durante revisión, probar el atajo de B; durante su diálogo de atajo, probar F8 | No hay inserción ni recaptura. Cancelar la sesión de prueba | Aprobado según reporte del autor. |
| A-14 | Ensayar conflicto al arrancar y recuperación como se describe abajo | ERROR controlado, biblioteca conservada; al liberar y restablecer se recuperan las asociaciones | Aprobado según reporte global; no se adjuntó salida de la reserva o captura del estado ERROR. |
| A-15 | Completar diez recorridos de inserción/edición y cerrar/reabrir | Sin pérdidas, bloqueos ni dobles inserciones; registrar cada fallo y repetición | Sin pérdidas o bloqueos reportados; parcial porque no se adjuntó la bitácora de las diez repeticiones. |

Ctrl+Shift+F9/F7 son ejemplos: podrían estar registrados en el equipo o coincidir
con comandos locales del editor. Si se eligen otras combinaciones admitidas,
anotar la sustitución en la bitácora y mantenerla en todos los casos.

### Comprobación adicional de Control Total

Durante el recorrido inicial, confirmar el diálogo de Control Total no inició la
captura. Se reprodujo el fallo con el diálogo real de Qt: el resultado era igual
a `QMessageBox.StandardButton.Ok`, pero no el mismo objeto, y la comparación con
`is not` lo trataba como cancelación. Se cambió a comparación por valor y se
añadió una prueba que pulsa el botón real. La suite local pasó a 138 pruebas.

El autor repitió luego el flujo con una credencial sintética y confirmó:

- inicio visible de captura en Control Total;
- revisión y almacenamiento del fragmento sensible;
- conservación del cifrado obligatorio;
- retorno automático a Flujo Seguro en la captura siguiente.

### Conflicto controlado durante una asignación — A-08

Después de A-06, B no debe tener Ctrl+Shift+F7. En una **segunda terminal**, con
TypeLess abierto y captura inactiva, ejecutar desde la raíz:

```powershell
.\.venv\Scripts\python.exe scripts\check_shortcut_lifecycle.py --hold-shortcut 'Ctrl+Shift+F7' --seconds 30
```

El script debe informar que reservó la combinación. Si no pudo reservarla, el
caso no está preparado: liberar la reserva externa o elegir otra combinación
admitida en ambas ventanas. Intentar asignar durante esos 30 segundos. El script
no captura ni inserta texto y libera la combinación al terminar o con Ctrl+C.
Después, repetir la asignación. No se ejecuta el comprobador completo de ciclos
mientras TypeLess está abierto, porque ambos necesitan F8.

### Conflicto al arrancar — A-14

Con B asociado a Ctrl+Shift+F7, cerrar TypeLess. Ejecutar la reserva temporal de
arriba y, mientras esté vigente, abrir TypeLess. Debe informar que no pudo
reservar Ctrl+Shift+F7 y quedar en ERROR, sin modificar los fragmentos. Al
terminar la reserva, pulsar `Restablecer`; debe volver a INACTIVO y recuperar
las asociaciones. Si la reserva expira antes de abrir, repetir el caso y no
anotar una aprobación por ausencia de conflicto.

## Registro de resultados y límites

Por caso/aplicación anotar: esperado, observado, aprobado/fallido/no ejecutado,
número de repetición, diferencias exactas, capturas de pantalla sintéticas y
commit. Una prueba fallida seguida de otra aprobada no borra el fallo inicial.
No incluir contenido privado, bases, tokens ni credenciales reales en evidencias.

El hallazgo EST-10 (foco en búsqueda de Bloc de notas) sigue separado y pendiente:
no usar búsqueda abierta para dar por aprobada la inserción normal. La captura
con selecciones, pegado, autocompletado y líneas visualmente ajustadas permanece
fuera del conjunto admitido. Estas verificaciones tampoco miden productividad
ni constituyen aprobación académica.

Conclusión del recorrido: los atajos, persistencia, modificación, rechazo de
duplicados y Control Total funcionan dentro del conjunto ensayado. RNF-06 se
mantiene parcial porque VS Code con autoindentación activa altera la cantidad de
espacios recibida, y A-15 no dispone todavía de la bitácora por repetición.
