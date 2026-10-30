# Arquitectura inicial

## Contexto

TypeLess es una aplicación de escritorio para Windows. No es un sistema web ni requiere servicios remotos. En este proyecto, desarrollo de extremo a extremo significa integrar interfaz, reglas de dominio, persistencia y adaptadores del sistema operativo.

## Componentes

```text
┌────────────────────────────────────────────────────────────┐
│ Interfaz de usuario / bandeja del sistema                 │
└──────────────────────────┬─────────────────────────────────┘
                           │ comandos y estado visible
┌──────────────────────────▼─────────────────────────────────┐
│ Servicio de aplicación + máquina de estados              │
│ INACTIVO | CAPTURANDO | REVISANDO | INYECTANDO | ERROR   │
└───────┬──────────────┬──────────────┬──────────────┬───────┘
        │              │              │              │
        ▼              ▼              ▼              ▼
  Adaptador de    Servicio de    Repositorio     Hotkeys e
  captura         filtrado       cifrado local   inyección
  Windows         preventivo     SQLite/DPAPI    Windows
```

## Flujo de creación

```text
Inicio explícito
  -> Captura normalizada
  -> Revisión
  -> Flujo Seguro: filtrado preventivo
       o
     Control Total: omisión explícita del filtro
  -> Protección criptográfica
  -> Persistencia local
```

El Modo de Control Total se limita a una sesión. Al aprobar, cancelar o producirse un error, la siguiente captura vuelve al Flujo Seguro.

## Biblioteca protegida

`FragmentLibrary` valida título y contenido antes de cada alta o edición.
`SqliteFragmentRepository` protege un documento JSON con DPAPI antes de abrir
la transacción de escritura. El payload contiene identificador, título, texto
y modo; el identificador y modo se comprueban al descifrar para detectar
intercambios entre registros. SQLite guarda solo el payload cifrado y metadatos.

Cada operación abre y cierra su conexión, lo que permite recuperar fragmentos
desde el hilo del atajo sin compartir conexiones SQLite con la interfaz. La
base se ubica en `%LOCALAPPDATA%/TypeLess/fragments.sqlite3` y usa una versión
de esquema explícita. Una versión desconocida o un payload ilegible produce
un error controlado; la base existente no se reemplaza.

En fase 2, el esquema 2 añade `fragment_shortcuts`, con una combinación
canónica única por fragmento y clave foránea con borrado en cascada. La migración
de esquema 1 se ejecuta en una transacción explícita y conserva cada BLOB DPAPI,
modo y fecha. Las asociaciones son metadatos en claro; el payload mantiene su
formato 1. Cada conexión habilita claves foráneas y las operaciones se serializan
con `BEGIN IMMEDIATE`. No se promete compatibilidad del esquema 2 con ejecutables
antiguos: debe conservarse respaldo antes de migrar. Véase ADR-0003.

La edición usa Flujo Seguro por defecto y una omisión del filtro requiere una
nueva elección explícita. El filtro recibe tanto el título como el contenido.
El detalle de decisiones y límites figura en ADR-0002.

## Flujo de reutilización

```text
F8 -> identificador seleccionado
Atajo individual -> identificador asociado en SQLite
  -> Recuperación del fragmento
  -> Comprobación de asociación vigente para atajos individuales
  -> Descifrado en memoria
  -> Estado INYECTANDO
  -> Inserción nativa en la aplicación activa
  -> Estado INACTIVO
```

En Windows, el adaptador selecciona la estrategia según la aplicación activa.
Para Bloc de notas localiza el control `RichEditD2DPT` visible e inserta el texto
en su selección mediante `EM_REPLACESEL`. En las demás aplicaciones utiliza
`SendInput` con eventos Unicode; Enter y Tab conservan sus teclas virtuales. La
implementación no modifica ni consulta el portapapeles.

F8 y los atajos individuales se reservan mediante `RegisterHotKey` en el mismo
hilo con cola de mensajes. El adaptador traduce el modelo de dominio a códigos
virtuales, usa `MOD_NOREPEAT` y espera la liberación de toda la combinación
antes de insertar. F8 es solo compatibilidad y no puede asignarse. Su reserva
exclusiva también impide que dos instancias activas de TypeLess registren la
misma configuración.

Cambiar una asociación coordina un registro candidato y su escritura SQLite.
Se suspende la inserción y se reinicia el hilo de atajos con la candidata. Un
fallo parcial libera todas las reservas obtenidas. Si no se pudo registrar o
persistir, se intenta restaurar el registro previo; si eso falla, queda ERROR.
No es una transacción distribuida entre Windows y SQLite: la compensación se
prueba explícitamente. Al arrancar se cargan las asociaciones antes de registrar.
La recuperación desde ERROR recarga la biblioteca y vuelve a intentar el registro.

## Reglas de concurrencia

- El callback de captura solo normaliza y encola; no ejecuta interfaz, filtrado
  ni persistencia. Sus excepciones se contienen y comunican sin su texto.
- Cada captura tiene una generación propia en el adaptador y en la aplicación;
  callbacks atrasados de sesiones anteriores se descartan.
- La detención impide entradas nuevas, detiene el listener y drena los eventos
  ya admitidos. Si un recurso no termina, se conserva su referencia y se informa
  error en vez de afirmar que fue liberado.
- La interfaz recibe snapshots por señales Qt con una revisión creciente;
  ignora las revisiones anteriores a la última aplicada.
- Un fallo de captura o atajo invalida la generación, borra el buffer y trata
  de detener la captura antes de permitir restablecer el estado.
- El inicio de servicios se serializa con la limpieza de cierre. El cierre
  rechaza acciones nuevas, espera la inserción activa y se puede reintentar si
  un recurso no quedó liberado. No se fuerza la terminación de hilos.
- Restablecer un error no habilita otra captura mientras una inserción previa
  siga ejecutándose. Los diálogos modales de edición/borrado suspenden nuevas
  inserciones por atajo.
- Los eventos marcados como inyectados se descartan. La inserción solo comienza
  desde INACTIVO y no funciona durante captura, revisión, error o cierre.
- El registro de atajos tiene su propia generación: callbacks de hilos
  reemplazados no pueden insertar ni cambiar el estado de una configuración nueva.
  La reconfiguración y los diálogos de asignación suspenden nuevas inserciones.

Las esperas de finalización de hilos e inserción tienen timeout; esto no
garantiza cancelar una llamada nativa que deje de responder. Las pruebas
simulan fallos controlados; la compatibilidad externa requiere ensayo manual.

## Entradas admitidas en el MVP

- Caracteres imprimibles.
- Enter, representado como salto de línea.
- Tab, representado como tabulación.
- Backspace y Supr, aplicados respecto de la posición reconstruida del cursor.
- Las cuatro flechas, Inicio y Fin para reconstruir la posición lógica del cursor.

Quedan fuera de la primera versión: selección con teclado o mouse, clics para
reposicionar el cursor, autocompletado del IDE y reconstrucción automática del
texto pegado desde el portapapeles. El movimiento vertical usa líneas lógicas y
no reproduce el ajuste visual ni el ancho variable de tabulaciones. Los escenarios
de evaluación deben respetar esta restricción.

## Límites de plataforma

- Windows es la única plataforma comprometida para el prototipo.
- La inyección se verificará en VS Code y Bloc de notas.
- TypeLess y la aplicación destino deberán ejecutarse con el mismo nivel de privilegio.
- No se realizarán llamadas de red para capturar, filtrar, guardar o reutilizar fragmentos.

