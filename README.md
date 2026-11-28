# TypeLess

TypeLess es un prototipo académico de escritorio para Windows orientado a capturar voluntariamente un fragmento textual, revisarlo, almacenarlo localmente y reutilizarlo mediante un atajo configurable.

El sistema se diseña con privacidad por defecto:

- la captura comienza únicamente por una acción explícita;
- el estado de captura debe permanecer visible;
- el procesamiento previsto es local;
- el contenido capturado no debe aparecer en registros técnicos;
- el Flujo Seguro es el modo predeterminado;
- el Modo de Control Total debe activarse explícitamente para una sola sesión.

## Estado del proyecto

La versión candidata `v0.3.1` conserva la biblioteca SQLite cifrada y los atajos
persistentes de `v0.3.0`, y agrega la asignación de atajos mediante pulsación
directa con protección durante el registro. El 29 de octubre el autor
confirmó el recorrido manual de asignación,
modificación, eliminación, reinicio, persistencia, rechazo de duplicados e
inserción. Bloc de notas conservó el contenido; VS Code insertó el fragmento
correcto, pero su autoindentación añadió espacios, por lo que la exactitud en ese
editor continúa condicionada a desactivar esa función. La CI de cierre aprobó
las 138 pruebas en Python 3.12 y 3.14.

La misma comprobación descubrió que la confirmación real de Control Total se
interpretaba como cancelación por una comparación de identidad de Qt. La
comparación se corrigió, se añadió una regresión con el diálogo real y el autor
confirmó después la captura, el guardado cifrado y el retorno a Flujo Seguro.

La primera apertura con esta rama migra SQLite de esquema 1 a 2 sin reescribir
los fragmentos. **Antes de abrirla con tu biblioteca, cierra TypeLess y conserva
una copia de la base.** `v0.2.0` no puede abrir el esquema nuevo. El
[protocolo de fase 2](docs/evidence/phase-2-manual-protocol.md) incluye los pasos.

## Alcance del primer prototipo demostrable

La primera demostración cubrirá este flujo:

```text
INACTIVO -> CAPTURANDO -> REVISANDO -> INACTIVO
    |                                      |
    +------------> INYECTANDO <------------+
```

En la etapa 2, la revisión se mantiene en memoria hasta que el usuario decide
guardar. El contenido se filtra y cifra antes de escribirlo en la base local.

## Preparación del entorno

Se requiere una distribución oficial de Python 3.12 o superior para Windows.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e .
```

## Ejecución

```powershell
.\.venv\Scripts\python.exe -m typeless
```

Flujo de demostración:

1. Seleccionar Flujo Seguro.
2. Iniciar la captura.
3. Escribir el fragmento en una aplicación compatible.
4. Volver a TypeLess con el mouse y detener la captura.
5. Revisar el contenido, escribir un título y seleccionar `Guardar fragmento`.
6. Abrir `Biblioteca` y seleccionar el fragmento para consultar su vista previa.
7. Seleccionar Bloc de notas y presionar `F8`.
8. Cerrar y reabrir TypeLess; seleccionar otra vez el fragmento en la biblioteca.

Los botones `Editar` y `Eliminar` actúan sobre el fragmento seleccionado. Toda
edición comienza en Flujo Seguro, aunque el fragmento se hubiera creado con
Control Total. El borrado requiere confirmación.

### Atajos por fragmento

En `Biblioteca`, selecciona un fragmento, pulsa `Atajo…`, haz clic en el campo y
presiona, por ejemplo, `Ctrl+Alt+Shift+1`. Pulsa `Guardar atajo` y la combinación aparece en la lista.
Puedes modificarla en el mismo diálogo o usar `Quitar atajo`, sin borrar el
fragmento. Cerrar y reabrir conserva las asociaciones; no hace falta seleccionar
un fragmento para usar su combinación propia.

Se admite Ctrl+Shift, con Alt opcional, más A–Z, 0–9 o F1–F11. El selector acepta
un solo acorde y el formato se normaliza antes de guardarlo. Se rechazan
combinaciones incompletas, duplicados, Win, F12 y teclas fuera del conjunto
admitido. F8 sin modificadores conserva exclusivamente la inserción del
fragmento seleccionado; no es asignable. Ctrl+Shift+F8 es distinta de F8.

Mientras el campo de registro tiene el foco, TypeLess libera temporalmente F8 y
los atajos individuales para que la combinación no inserte un fragmento. El
registro vigente se restaura al guardar, cancelar, cerrar o abandonar el campo.
Si Windows rechaza la nueva combinación, se conserva el atajo anterior.

Si Windows rechaza una reserva al cambiar un atajo, no se guarda la asociación
candidata y se intenta restaurar el registro anterior. Si tampoco puede
restaurarse, la aplicación queda en ERROR. Un conflicto al arrancar conserva la
biblioteca: libera la combinación ocupada y pulsa `Restablecer`. Windows detecta
reservas globales, no todos los comandos locales de los editores; elige
combinaciones que no quieras usar en esos editores mientras TypeLess esté abierto.

Cambiar atajos o actualizar la biblioteca reinicia brevemente su registro, con
inserción suspendida. La captura sigue siendo exclusivamente voluntaria.

La base local se guarda en `%LOCALAPPDATA%/TypeLess/fragments.sqlite3`. DPAPI
protege título y contenido con las credenciales del usuario de Windows. No se
guarda una clave en el repositorio ni se garantiza recuperación desde otra
cuenta o equipo. Identificadores, fechas, modo y combinaciones son metadatos
sin cifrar; títulos y textos permanecen cifrados.

El filtro reconoce asignaciones de credenciales, claves privadas, algunos
tokens y correos electrónicos. Una coincidencia en Flujo Seguro descarta toda
la captura. El aviso solo muestra la categoría. Es una heurística con falsos
positivos y negativos; no reemplaza la revisión. Control Total omite ese filtro
para una captura o edición explícita, pero mantiene siempre el cifrado.

En Bloc de notas, la inserción se realiza directamente sobre un control RichEdit
visible. Está pendiente verificar el foco con diálogos de búsqueda abiertos.
Esta ruta evita que los símbolos dependientes de Shift se alteren durante
el procesamiento. Las demás aplicaciones reciben eventos Unicode secuenciales.
Ninguna de las dos estrategias utiliza el portapapeles.

`F8` se registra como atajo global nativo. Windows permite que una sola
instancia sea propietaria de la tecla, evitando inyecciones simultáneas.

La primera versión admite caracteres imprimibles y espacios, Enter, Tab,
Backspace, Supr, las cuatro flechas, Inicio y Fin. Los atajos con Ctrl, Alt o
la tecla Windows se ignoran durante la construcción del fragmento.

El prototipo todavía no reconstruye selecciones, clics del mouse, pegado desde
el portapapeles ni texto generado por el autocompletado del editor. El movimiento
vertical se calcula sobre líneas lógicas; su comportamiento puede diferir en
líneas ajustadas visualmente o con tabulaciones de ancho variable. Esos casos
deben evitarse durante la demostración de esta etapa.

## Pruebas

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

La suite local contiene 145 pruebas. Combina dobles de captura/inserción,
Qt fuera de pantalla y SQLite/DPAPI reales. No sustituye la comprobación manual
en aplicaciones externas. La prueba nativa opcional de inicio y detención del
listener se ejecuta en Windows con:

```powershell
.\.venv\Scripts\python.exe scripts\check_capture_lifecycle.py --cycles 20
```

Este script activa el listener únicamente durante los ciclos solicitados,
descarta las entradas y no comprueba la exactitud del texto capturado.

Para comprobar el registro real de atajos, cierra TypeLess y libera F8,
Ctrl+Shift+F6/F7; después ejecuta:

```powershell
.\.venv\Scripts\python.exe scripts\check_shortcut_lifecycle.py --cycles 20
```

Este comprobador no captura ni inserta texto. Ensaya un conflicto parcial
controlado, su recuperación y mensajes dirigidos al propio servicio, no
combinaciones físicas ni compatibilidad con editores.

La comprobación manual final de `v0.3.1` debe realizarse en Windows y permanece
separada de la suite automatizada:

1. Crear un fragmento y registrar su atajo presionando las teclas en el selector.
2. Ejecutar el atajo en VS Code y en Bloc de notas.
3. Editarlo y comprobar que solo funciona la nueva combinación.
4. Iniciar otra modificación, cancelarla y comprobar que continúa funcionando el atajo anterior.
5. Con el selector enfocado, presionar un atajo ya asociado y confirmar que no se inserta ningún fragmento.

## Documentación

- [Arquitectura inicial](docs/architecture.md)
- [Línea base de requisitos](docs/requirements-baseline.md)
- [Plan de entregas](docs/roadmap.md)
- [Evidencia de la etapa 1](docs/evidence/stage-1.md)
- [Evidencia de la etapa 2](docs/evidence/stage-2.md)
- [Auditoría y seguimiento técnico](docs/technical-followup.md)
- [Matriz de trazabilidad](docs/traceability.md)
- [Auditoría de brechas previa a evaluación](docs/pre-evaluation-gap-audit.md)
- [Protocolo de piloto para la evaluación](docs/evaluation-pilot-protocol.md)
- [Evidencia de estabilización](docs/evidence/phase-1-stability.md)
- [Evidencia de atajos configurables](docs/evidence/phase-2-shortcuts.md)
- [Protocolo manual de atajos](docs/evidence/phase-2-manual-protocol.md)
- [Decisión de arquitectura ADR-0001](docs/adr/0001-aplicacion-escritorio-windows.md)
- [Persistencia y filtrado ADR-0002](docs/adr/0002-persistencia-y-filtrado.md)
- [Atajos por fragmento ADR-0003](docs/adr/0003-atajos-por-fragmento.md)
- [Política de seguridad](SECURITY.md)

## Uso responsable

TypeLess investiga un uso controlado y transparente del registro de entradas de teclado. No debe utilizarse para capturar información de terceros, credenciales ni contenido sin consentimiento. El repositorio no debe contener fragmentos capturados, bases de datos locales, claves o registros con contenido del usuario.

## Licencia

Pendiente de definición. El repositorio de trabajo es privado.

