# TypeLess

TypeLess es un prototipo académico de escritorio para Windows que permite capturar voluntariamente un fragmento textual, revisarlo, almacenarlo localmente y reutilizarlo mediante un atajo configurable.

El sistema se diseña con privacidad por defecto:

- la captura comienza únicamente por una acción explícita;
- el estado de captura debe permanecer visible;
- el procesamiento previsto es local;
- el contenido capturado no debe aparecer en registros técnicos;
- el Flujo Seguro es el modo predeterminado;
- el Modo de Control Total debe activarse explícitamente para una sola sesión.

## Estado del proyecto

La línea base técnica comenzó el 3 de octubre de 2026. La rama de desarrollo de la primera demostración incorpora el modelo de sesión, los casos de uso en memoria, una interfaz PySide6, captura mediante `pynput` y adaptadores nativos de Windows para el atajo y la inserción. La persistencia continúa deshabilitada.

## Alcance del primer prototipo demostrable

La primera demostración cubrirá este flujo:

```text
INACTIVO -> CAPTURANDO -> REVISANDO -> INACTIVO
    |                                      |
    +------------> INYECTANDO <------------+
```

El contenido se mantendrá inicialmente en memoria. La persistencia se habilitará únicamente cuando exista protección local adecuada.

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
5. Revisar y aprobar el contenido.
6. Seleccionar Bloc de notas y presionar `F8`.

La inserción traduce cada carácter a una pulsación válida para la distribución
activa mediante la API de Windows. Cuando un carácter no tiene una combinación
directa, utiliza un evento Unicode como respaldo. Los eventos se envían de forma
secuencial con una pausa mínima para mantener compatibilidad entre editores.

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

## Documentación

- [Arquitectura inicial](docs/architecture.md)
- [Línea base de requisitos](docs/requirements-baseline.md)
- [Plan de entregas](docs/roadmap.md)
- [Evidencia de la etapa 1](docs/evidence/stage-1.md)
- [Decisión de arquitectura ADR-0001](docs/adr/0001-aplicacion-escritorio-windows.md)
- [Política de seguridad](SECURITY.md)

## Uso responsable

TypeLess investiga un uso controlado y transparente del registro de entradas de teclado. No debe utilizarse para capturar información de terceros, credenciales ni contenido sin consentimiento. El repositorio no debe contener fragmentos capturados, bases de datos locales, claves o registros con contenido del usuario.

## Licencia

Pendiente de definición antes de la publicación del repositorio.

