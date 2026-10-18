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

Estado al 17 de octubre: rebanada funcional cerrada, incluida la confirmación
manual en Bloc de notas. La auditoría del 18 de octubre clasifica T-07 como
parcial: la medición disponible no demuestra latencia de pintura visible.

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
ciclos de biblioteca. El usuario confirmó el recorrido manual y se cerró
la funcionalidad. El commit y tag `v0.2.0` se publicaron el 18 de octubre,
después de ejecutar nuevamente las 62 pruebas de esa base.

- Repositorio SQLite.
- Protección mediante DPAPI.
- CRUD de fragmentos.
- Filtrado preventivo.
- Flujo Seguro y Control Total.

Salida alcanzada: `v0.2.0`.

## Etapa 3 — MVP estable

Fecha objetivo: 20 al 26 de octubre de 2026.

Avance del 18 de octubre, rama `fix/lifecycle-stability`, `0.2.1.dev0`:
auditoría, matriz de trazabilidad y correcciones de arranque, cierre, errores
y concurrencia. Suite ampliada a 90 pruebas y 20 ciclos nativos de listener
aprobados. Falta repetir la demostración externa tras estas correcciones.
Se conserva `v0.2.0` como referencia estable; todavía no se cierra `v0.3.0`.

- Atajos persistentes y validación de conflictos internos.
- Pruebas en VS Code y Bloc de notas.
- Manejo controlado de errores.
- Prueba repetida de estabilidad.
- Evidencias vinculadas a RF y RNF.

Salida prevista: `v0.3.0`.

Orden restante para la revisión de finales de octubre/principios de noviembre:

1. Atajos por fragmento y migración compatible de SQLite (fase 2 del encargo).
2. Protocolo de compatibilidad y bitácora real por aplicación (fase 3).
3. Consolidación de límites e instrumentos experimentales sin resultados
   inventados (fases 4 y 5).
4. Resumen ejecutivo y matriz actualizada para los orientadores (fase 6).

Las fechas son objetivos de planificación, no evidencia de finalización ni
aprobación académica. Si los atajos necesitan más tiempo, la revisión puede
mostrar el flujo estable por F8 y declarar explícitamente lo pendiente.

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

