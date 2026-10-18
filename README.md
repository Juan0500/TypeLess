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

La versión estable `v0.2.0` incorpora una biblioteca SQLite con títulos y
contenido cifrados por DPAPI, filtrado preventivo y edición de fragmentos.
El recorrido manual fue confirmado por el usuario. La versión anterior
`v0.1.0` conserva la demostración en memoria.

La rama `fix/lifecycle-stability` desarrolla `0.2.1.dev0`: corrige arranque,
recuperación de errores, cierre y concurrencia antes de ampliar el MVP. La
auditoría y la evidencia de esta fase están enlazadas al final. Los atajos por
fragmento todavía no están implementados: se conserva el F8 provisional.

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

La base local se guarda en `%LOCALAPPDATA%/TypeLess/fragments.sqlite3`. DPAPI
protege título y contenido con las credenciales del usuario de Windows. No se
guarda una clave en el repositorio ni se garantiza recuperación desde otra
cuenta o equipo. Las fechas y el modo de aprobación son metadatos sin cifrar.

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

La suite de esta fase contiene 90 pruebas. Combina dobles de captura/inserción,
Qt fuera de pantalla y SQLite/DPAPI reales. No sustituye la comprobación manual
en aplicaciones externas. La prueba nativa opcional de inicio y detención del
listener se ejecuta en Windows con:

```powershell
.\.venv\Scripts\python.exe scripts\check_capture_lifecycle.py --cycles 20
```

Este script activa el listener únicamente durante los ciclos solicitados,
descarta las entradas y no comprueba la exactitud del texto capturado.

## Documentación

- [Arquitectura inicial](docs/architecture.md)
- [Línea base de requisitos](docs/requirements-baseline.md)
- [Plan de entregas](docs/roadmap.md)
- [Evidencia de la etapa 1](docs/evidence/stage-1.md)
- [Evidencia de la etapa 2](docs/evidence/stage-2.md)
- [Auditoría y seguimiento técnico](docs/technical-followup.md)
- [Matriz de trazabilidad](docs/traceability.md)
- [Evidencia de estabilización](docs/evidence/phase-1-stability.md)
- [Decisión de arquitectura ADR-0001](docs/adr/0001-aplicacion-escritorio-windows.md)
- [Persistencia y filtrado ADR-0002](docs/adr/0002-persistencia-y-filtrado.md)
- [Política de seguridad](SECURITY.md)

## Uso responsable

TypeLess investiga un uso controlado y transparente del registro de entradas de teclado. No debe utilizarse para capturar información de terceros, credenciales ni contenido sin consentimiento. El repositorio no debe contener fragmentos capturados, bases de datos locales, claves o registros con contenido del usuario.

## Licencia

Pendiente de definición. El repositorio de trabajo es privado.

