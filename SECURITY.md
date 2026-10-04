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

## Reporte de vulnerabilidades

Durante la etapa académica, los problemas deben registrarse de forma privada con los responsables del proyecto. Un reporte nunca debe incluir el contenido capturado por un usuario.

