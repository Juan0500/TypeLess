# Auditoría de brechas previa a la evaluación

Fecha: 31 de octubre de 2026. Base: `v0.3.0`, commit `763b72e`.

## Objetivo

Determinar si TypeLess necesita ampliar su funcionalidad antes del piloto o si
las tareas restantes corresponden a verificación, control experimental y cierre
académico. Esta auditoría usa como alcance vinculante la línea base del MVP y no
convierte ideas de producto en requisitos retroactivos.

## Resultado ejecutivo

- 25 de 26 requisitos funcionales tienen implementación y evidencia dentro del
  alcance admitido.
- RF-17, administración de patrones locales, es el único requisito funcional no
  implementado y fue clasificado desde la línea base como no perteneciente al MVP.
- 8 de 12 requisitos no funcionales están aprobados o implementados dentro del
  alcance ensayado.
- RNF-06, RNF-07, RNF-08 y RNF-11 permanecen parciales.
- No falta una función central para ejecutar un piloto controlado. Sí falta cerrar
  las condiciones de compatibilidad, medición, repetición y privacidad del piloto.

La recomendación es congelar `v0.3.0` como artefacto experimental. Solo un fallo
que impida ejecutar el protocolo o altere la validez de sus datos justifica una
corrección de producto antes de medir.

## Brechas que bloquean el piloto

| Brecha | Requisito | Decisión requerida | Criterio de cierre |
|---|---|---|---|
| VS Code modifica la indentación al recibir Enter | RNF-05/RNF-06 | Estandarizar VS Code sin autoindentación, autocompletado ni formato automático. Corregir el motor solo si el comportamiento persiste con esa configuración. | Inserción exacta de los fragmentos sintéticos y configuración registrada. |
| Tiempo visible no medido desde una acción real | RNF-07 | Definir un procedimiento observable desde clic hasta cambio visible; no reutilizar la medición interna como si fuera pintura de pantalla. | Piloto con instrumento, unidad, reloj y regla de repetición documentados. |
| Falta bitácora por repetición | RNF-08 | Registrar cada recorrido, incluido fallo y repetición, sin reemplazar un fallo por el resultado posterior. | Diez recorridos identificables o el número definitivo justificado. |
| Privacidad del instrumento | RNF-11 | Usar identificadores y fragmentos sintéticos; excluir contenido, base local y coincidencias sensibles de planillas, capturas y logs. | Revisión del instrumento sin campos que soliciten contenido privado. |

Estas cuatro brechas son de preparación experimental. No requieren añadir nuevas
capacidades al usuario final.

## Decisiones necesarias, pero no bloqueantes

| Tema | Tratamiento recomendado |
|---|---|
| EST-10, búsqueda abierta en Bloc de notas | Ejecutar una reproducción aislada. Si el foco no es determinista, excluir diálogos y menús abiertos del protocolo y declararlo como limitación. |
| RF-17, patrones administrables | Mantener fuera del MVP. Puede proponerse como trabajo futuro; no altera la comparación de reutilización de fragmentos. |
| Clasificador `Pre-Alpha` | Mantener mientras el artefacto sea académico y de uso controlado; revisarlo solo si se distribuye como producto. |
| Licencia | Definir antes de publicación abierta. No bloquea un piloto privado con el autor. |
| Instalador | No es necesario si el piloto usa el entorno preparado. Se vuelve necesario si participan usuarios externos sin asistencia técnica. |

## Funciones deliberadamente fuera del alcance

No deben incorporarse antes del piloto salvo cambio formal de objetivos:

- selección o reposicionamiento con mouse;
- reconstrucción de pegado desde portapapeles;
- texto producido por autocompletado;
- reproducción de líneas visualmente ajustadas o tabulaciones variables;
- combinaciones arbitrarias con Alt, Win o teclas dependientes de distribución;
- sincronización, portabilidad entre cuentas o equipos y recuperación fuera de DPAPI;
- múltiples instancias con configuraciones independientes;
- aprendizaje automático o transmisión remota.

Agregar estas funciones ampliaría el objeto evaluado y obligaría a repetir
seguridad, trazabilidad, compatibilidad y línea base.

## Puerta de entrada al piloto

El piloto puede comenzar cuando todos los puntos siguientes estén presentes:

1. `v0.3.0` y CI de Python 3.12/3.14 permanecen como referencia congelada.
2. Los fragmentos sintéticos y las tareas manual/TypeLess están definidos.
3. VS Code y Bloc de notas tienen configuración y versión registradas.
4. El protocolo excluye selección, pegado, autocompletado y diálogos no ensayados.
5. La planilla registra tiempo, pulsaciones, correcciones, exactitud, orden,
   repetición, aplicación y observaciones, sin contenido capturado.
6. Existe una regla previa para fallos, reinicios, datos inválidos y abandono.
7. Un piloto corto confirma que las instrucciones y la medición son ejecutables.

## Orden de trabajo aprobado

1. Preparar protocolo e instrumento de recolección.
2. Repetir inserción exacta en VS Code con configuración controlada.
3. Reproducir EST-10 y decidir inclusión o exclusión.
4. Ejecutar un piloto sin usar sus datos como resultado definitivo.
5. Corregir únicamente problemas que invaliden el experimento.
6. Congelar escenarios y comenzar la evaluación definitiva.

La evaluación no cierra el TCC: después siguen análisis, discusión de
limitaciones, conclusiones, revisión académica y la entrega `v1.0.0`.

## Avance del 31 de octubre

El primer punto quedó preparado mediante el
[protocolo de piloto](evaluation-pilot-protocol.md) y una planilla local de
recolección. El instrumento separa piloto de evaluación definitiva, distingue
configuración inicial de ejecución, calcula duración desde fotogramas y excluye
contenido real. Su validez todavía debe confirmarse al ejecutar el piloto; este
avance no aprueba por sí solo la puerta de entrada.
