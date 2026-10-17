# Línea base de requisitos del MVP

Fecha de la línea base: 3 de octubre de 2026.

Fuente de trabajo: `Requisitos y Diseño de TypeLess.xlsm`. El archivo binario se conserva localmente, pero esta síntesis textual es la referencia versionable para decisiones técnicas y commits.

## Interpretación de estados

`Validado` en la matriz funcional significa **aprobado por el autor para iniciar la implementación**. No significa implementado, probado ni aprobado formalmente por los orientadores.

En adelante se separarán cuatro dimensiones:

1. Línea base: propuesto o aprobado para implementar.
2. Revisión académica: pendiente, observado o aprobado.
3. Implementación: pendiente, en curso o implementado.
4. Verificación: no ejecutada, aprobada o fallida, con evidencia.

## Requisitos funcionales

| ID | Prioridad | MVP | Síntesis |
|---|---|---:|---|
| RF-01 | Debe | Sí | Iniciar explícitamente una sesión de captura. |
| RF-02 | Debe | Sí | Mantener la captura desactivada hasta que el usuario la inicie. |
| RF-03 | Debe | Sí | Mostrar si la captura está activa o inactiva. |
| RF-04 | Debe | Sí | Registrar únicamente las entradas admitidas durante la sesión. |
| RF-05 | Debe | Sí | Finalizar explícitamente una sesión activa. |
| RF-06 | Debe | Sí | Construir un fragmento textual reutilizable. |
| RF-07 | Debe | Sí | Almacenar localmente cada fragmento aprobado. |
| RF-08 | Debe | Sí | Consultar los fragmentos almacenados. |
| RF-09 | Debe | Sí | Editar fragmentos almacenados. |
| RF-10 | Debe | Sí | Eliminar fragmentos almacenados. |
| RF-11 | Debe | Sí | Asociar un atajo configurable a un fragmento. |
| RF-12 | Debe | Sí | Detectar la ejecución de un atajo configurado. |
| RF-13 | Debe | Sí | Recuperar el fragmento asociado al atajo. |
| RF-14 | Debe | Sí | Insertar el fragmento en la aplicación activa compatible. |
| RF-15 | Debe | Sí | Evaluar el contenido antes de persistirlo en Flujo Seguro. |
| RF-16 | Debe | Sí | Descartar el fragmento completo ante una coincidencia sensible. |
| RF-17 | Debería | No | Administrar patrones locales de filtrado. |
| RF-18 | Debe | Sí | Habilitar explícitamente Control Total para una captura. |
| RF-19 | Debe | Sí | Omitir el filtro únicamente durante esa captura. |
| RF-20 | Debe | Sí | Indicar visiblemente que Control Total está activo. |
| RF-21 | Debería | Sí | Revisar el fragmento antes de guardarlo. |
| RF-22 | Debe | Sí | Rechazar atajos internos duplicados o inválidos. |
| RF-23 | Debe | Sí | Evitar que la inyección automática sea recapturada. |
| RF-24 | Podría | No | Solicitar confirmación antes de eliminar. |
| RF-25 | Debería | Sí | Informar el motivo del descarte sin revelar contenido. |
| RF-26 | Podría | No | Cancelar una captura sin producir un fragmento. |

## Requisitos no funcionales

| ID | Categoría | Prioridad | MVP | Síntesis |
|---|---|---|---:|---|
| RNF-01 | Privacidad | Debe | Sí | Captura desactivada y Flujo Seguro activo por defecto. |
| RNF-02 | Privacidad | Debe | Sí | Procesamiento, filtrado y almacenamiento locales. |
| RNF-03 | Seguridad | Debe | Sí | Fragmentos persistidos no legibles en texto plano. |
| RNF-04 | Seguridad | Debe | Sí | Protección de claves separada de los datos cifrados. |
| RNF-05 | Integridad | Debe | Sí | Preservar exactamente el contenido almacenado. |
| RNF-06 | Compatibilidad | Debe | Sí | Verificar Windows, VS Code y Bloc de notas. |
| RNF-07 | Rendimiento | Debería | Sí | Reflejar inicio y detención en un máximo provisional de un segundo. |
| RNF-08 | Confiabilidad | Debe | Sí | Completar operaciones repetidas sin bloqueo ni pérdida. |
| RNF-09 | Usabilidad | Debe | Sí | Comunicar claramente los estados de captura y seguridad. |
| RNF-10 | Mantenibilidad | Debería | Sí | Separar interfaz, coordinación, captura, filtro, persistencia e inyección. |
| RNF-11 | Privacidad | Debe | Sí | Excluir contenido capturado de logs y mensajes técnicos. |
| RNF-12 | Recuperación | Debería | No | Fallar de forma controlada ante persistencia dañada. |

## Criterios de aceptación de la primera demostración

| Prueba | Requisitos | Criterio observable |
|---|---|---|
| T-01 | RF-01, RF-02, RF-03 | Al abrir la aplicación el estado es inactivo. Una acción explícita inicia la captura y actualiza el estado visible. |
| T-02 | RF-04, RF-05, RF-06 | Caracteres imprimibles, Enter, Tab y Backspace producen el buffer normalizado esperado. |
| T-03 | RF-21, RF-26 | Al detener se muestra la revisión; cancelar elimina el buffer volátil. |
| T-04 | RF-18, RF-20, RNF-01 | Control Total se muestra de forma diferenciada y la siguiente sesión vuelve a Flujo Seguro. |
| T-05 | RF-11 a RF-14 | Un atajo recupera el fragmento temporal y lo inserta exactamente en Bloc de notas. |
| T-06 | RF-23 | Durante `INYECTANDO` los eventos generados por TypeLess no aumentan el buffer de captura. |
| T-07 | RNF-07 | El estado visible cambia dentro del límite provisional medido desde la acción del usuario. |
| T-08 | RNF-11 | Ninguna prueba, log o excepción contiene el texto capturado. |

## Decisiones de implementación de la persistencia

- DPAPI y representación SQLite: definidos en ADR-0002; título y texto cifrados.
- Patrones iniciales y límites: implementados y documentados en la evidencia de etapa 2.
- RNF-08: 100 ciclos consecutivos verificados para CRUD; la estabilidad de
  captura e inserción en aplicaciones externas continúa en etapa 3.

RF-21 a RF-26 son decisiones de diseño del autor, derivadas del control
voluntario y de riesgos de privacidad, integridad y pérdida de contenido.
No implican una validación adicional de los orientadores:

| Requisito | Justificación de diseño |
|---|---|
| RF-21 | Revisar permite corregir la reconstrucción antes de persistir. |
| RF-22 | Evitar duplicados impide que una acción inserte el fragmento equivocado. |
| RF-23 | Excluir entradas generadas evita recaptura y realimentación. |
| RF-24 | Confirmar el borrado reduce pérdidas por acciones accidentales. |
| RF-25 | Informar categorías permite entender el descarte sin revelar coincidencias. |
| RF-26 | Cancelar ofrece salida explícita sin guardar contenido. |

