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

La edición usa Flujo Seguro por defecto y una omisión del filtro requiere una
nueva elección explícita. El filtro recibe tanto el título como el contenido.
El detalle de decisiones y límites figura en ADR-0002.

## Flujo de reutilización

```text
Atajo F8 y fragmento seleccionado en la biblioteca
  -> Recuperación del fragmento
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

El atajo `F8` se reserva mediante `RegisterHotKey` en un hilo con cola de
mensajes. Antes de insertar, el adaptador espera que la tecla esté físicamente
liberada. El registro exclusivo impide que dos instancias nuevas respondan al
mismo atajo.

## Reglas de concurrencia

- El callback de captura no ejecutará operaciones de interfaz, filtrado o persistencia.
- Los eventos admitidos se enviarán a una cola de eventos fuera del callback.
- La interfaz consumirá resultados mediante señales o mensajes seguros para su hilo.
- Una excepción del adaptador llevará la sesión a `ERROR` y eliminará el buffer volátil.
- Los eventos generados por el motor de inyección no se incorporarán a una captura.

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

