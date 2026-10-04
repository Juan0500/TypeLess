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

La línea base técnica comenzó el 3 de octubre de 2026. Actualmente están implementados el modelo de sesión, la máquina de estados y las pruebas unitarias iniciales. La captura global, la interfaz, la persistencia y la inyección se incorporarán incrementalmente.

## Alcance del primer prototipo demostrable

La primera demostración cubrirá este flujo:

```text
INACTIVO -> CAPTURANDO -> REVISANDO -> INACTIVO
    |                                      |
    +------------> INYECTANDO <------------+
```

El contenido se mantendrá inicialmente en memoria. La persistencia se habilitará únicamente cuando exista protección local adecuada.

## Ejecución de las pruebas

Con Python 3.12 o superior:

```powershell
python -m unittest discover -s tests -v
```

Para ejecutar el punto de entrada actual:

```powershell
python -c "import sys; sys.path.insert(0, 'src'); from typeless.__main__ import main; main()"
```

## Documentación

- [Arquitectura inicial](docs/architecture.md)
- [Línea base de requisitos](docs/requirements-baseline.md)
- [Plan de entregas](docs/roadmap.md)
- [Decisión de arquitectura ADR-0001](docs/adr/0001-aplicacion-escritorio-windows.md)
- [Política de seguridad](SECURITY.md)

## Uso responsable

TypeLess investiga un uso controlado y transparente del registro de entradas de teclado. No debe utilizarse para capturar información de terceros, credenciales ni contenido sin consentimiento. El repositorio no debe contener fragmentos capturados, bases de datos locales, claves o registros con contenido del usuario.

## Licencia

Pendiente de definición antes de la publicación del repositorio.

