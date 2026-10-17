# Seguridad y privacidad

TypeLess procesa entradas de teclado y, por ello, se considera un sistema de uso dual. Su implementación debe mantener controles técnicos y documentales explícitos.

## Principios obligatorios

- Captura desactivada por defecto.
- Inicio y finalización voluntarios.
- Estado de captura y modo de seguridad siempre visibles.
- Procesamiento local, sin transmisión del contenido.
- Ausencia de contenido capturado en logs, excepciones y telemetría.
- Revisión del fragmento antes de su persistencia.
- Flujo Seguro como comportamiento predeterminado.
- Cifrado antes de escribir contenido persistente.
- Ninguna base de datos, fragmento o secreto en Git.

## Límites previstos

La primera versión se probará únicamente en Windows, VS Code y Bloc de notas ejecutados con el mismo nivel de privilegio que TypeLess. No se garantiza la inyección de entradas en aplicaciones elevadas ni en escritorios seguros.

La persistencia usa DPAPI con el usuario actual. Tanto título como contenido
se cifran antes de llegar a SQLite; el identificador, las fechas y el modo son
metadatos visibles. La protección depende de las credenciales de Windows y no
impide el acceso desde procesos ejecutados con la misma identidad ni desde una
sesión comprometida. No se garantiza la portabilidad entre cuentas o equipos.

El filtro preventivo usa patrones locales concretos. Puede bloquear ejemplos
legítimos de código y no identifica todos los secretos ni datos personales.
Control Total omite el filtro para una operación explícita; nunca desactiva el
cifrado. La eliminación lógica no equivale a borrado forense de copias de la base.

## Reporte de vulnerabilidades

Durante la etapa académica, los problemas deben registrarse de forma privada con los responsables del proyecto. Un reporte nunca debe incluir el contenido capturado por un usuario.

