# Plan de entregas

## Etapa 0 — Línea base técnica

Fecha objetivo: 3 al 5 de octubre de 2026.

- Repositorio Git local.
- Alcance y requisitos versionables.
- Arquitectura inicial y ADR.
- Proyecto Python ejecutable.
- Máquina de estados y pruebas unitarias.
- CI sobre Windows.

Salida prevista: `v0.0.1`.

## Etapa 1 — Rebanada vertical en memoria

Fecha objetivo: 6 al 12 de octubre de 2026.

Estado al 17 de octubre: etapa cerrada con los ocho criterios de demostración
aprobados, incluida la validación manual en Bloc de notas.

- Interfaz con estado visible.
- Inicio, detención, cancelación y revisión.
- Adaptador de captura de Windows.
- Buffer con entradas admitidas.
- Atajo temporal e inserción en Bloc de notas.
- Exclusión de eventos inyectados.

Salida alcanzada: `v0.1.0` y demostración reproducible.

## Etapa 2 — Persistencia segura

Fecha objetivo: 13 al 19 de octubre de 2026.

Estado al 17 de octubre: implementación integrada en `feat/secure-storage`,
con pruebas de cifrado real, reinicio en otro proceso, CRUD, filtrado y 100
ciclos de biblioteca. La verificación manual de la nueva versión y el cierre
`v0.2.0` están pendientes.

- Repositorio SQLite.
- Protección mediante DPAPI.
- CRUD de fragmentos.
- Filtrado preventivo.
- Flujo Seguro y Control Total.

Salida prevista: `v0.2.0`.

## Etapa 3 — MVP estable

Fecha objetivo: 20 al 26 de octubre de 2026.

- Atajos persistentes y validación de conflictos internos.
- Pruebas en VS Code y Bloc de notas.
- Manejo controlado de errores.
- Prueba repetida de estabilidad.
- Evidencias vinculadas a RF y RNF.

Salida prevista: `v0.3.0`.

## Etapa 4 — Evaluación

Fecha objetivo: 27 de octubre al 8 de noviembre de 2026.

- Piloto del protocolo.
- Escenarios definitivos y repeticiones.
- Medición de tiempo, pulsaciones, correcciones y exactitud.
- Cálculo del punto de compensación del costo inicial.

Salida prevista: `v0.9.0` y datos reproducibles.

## Etapa 5 — Cierre académico

Fecha objetivo: desde el 9 de noviembre de 2026.

- Resultados, discusión, limitaciones y conclusiones.
- Actualización de la presentación.
- Demostración de respaldo.
- Revisión final de requisitos y evidencias.

Salida prevista: `v1.0.0`.

