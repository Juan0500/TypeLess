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

## Flujo de reutilización

```text
Atajo configurado
  -> Recuperación del fragmento
  -> Descifrado en memoria
  -> Estado INYECTANDO
  -> Inserción nativa en la aplicación activa
  -> Estado INACTIVO
```

En Windows, la inserción consulta la distribución activa con `VkKeyScanExW` y
utiliza `SendInput` para reproducir cada pulsación con sus modificadores. Los
caracteres sin traducción directa se envían como Unicode. Enter y Tab conservan
sus teclas virtuales y cada operación incluye una pausa breve para evitar pérdida
de eventos en aplicaciones con procesamiento de entrada más lento.

El atajo `F8` se reserva mediante `RegisterHotKey` en un hilo con cola de
mensajes. Antes de insertar, el adaptador espera que la tecla esté físicamente
liberada. El registro exclusivo impide que dos instancias nuevas respondan al
mismo atajo.

## Reglas de concurrencia

- El callback de captura no ejecutará operaciones de interfaz, filtrado o persistencia.
- Los eventos admitidos se enviarán a una cola acotada.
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

