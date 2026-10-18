# Evidencia de la etapa 1

Fecha de corte: 17 de octubre de 2026.

Versión cerrada: `0.1.0` en la rama `feat/vertical-slice`.

## Resultado alcanzado

La rebanada vertical permite iniciar y detener una captura voluntaria, revisar y
editar el buffer, aprobar un fragmento temporal e iniciar su inserción mediante
`F8`. El contenido permanece únicamente en memoria.

Esta etapa no implementa filtrado preventivo, cifrado, persistencia, CRUD ni
atajos configurables. La interfaz comunica esa limitación para no presentar como
terminadas funciones previstas para etapas posteriores.

## Cobertura de los criterios de demostración

| Prueba | Estado | Evidencia actual | Pendiente |
|---|---|---|---|
| T-01 | Aprobada | Pruebas de sesión e interfaz para estado inicial, inicio explícito y controles visibles. | — |
| T-02 | Aprobada | Pruebas de caracteres, espacios, Enter, Tab, Backspace, Supr y edición con las cuatro flechas, Inicio y Fin. | — |
| T-03 | Aprobada | Pruebas de revisión editable y cancelación con descarte del buffer. | — |
| T-04 | Aprobada | Pruebas de Control Total visible y retorno automático de la selección a Flujo Seguro. | — |
| T-05 | Aprobada | Inserción exacta confirmada mediante `F8` en Bloc de notas `11.2607.14.0`, además de las pruebas automatizadas de la ruta RichEdit. | — |
| T-06 | Aprobada | Prueba explícita de descarte de eventos marcados como inyectados y estado `INYECTANDO`. | — |
| T-07 | Parcial | La etiqueta Qt cambió por debajo de `1000 ms` en 20 ciclos programáticos. | Medir desde la acción humana hasta la presentación en pantalla. |
| T-08 | Aprobada | Pruebas de fallos en captura e inserción confirman que el contenido no aparece en el estado visible, `stdout` ni `stderr`; el código de ejecución no genera logs. | — |

## Verificaciones ejecutadas

- 38 pruebas automatizadas aprobadas en Python 3.12.
- Compilación de `src` y `tests` sin errores de sintaxis.
- Creación y detención reales de los listeners de captura y atajo en Windows.
- Renderizado real de la ventana en Windows y corrección de contraste para tema oscuro.
- Identificación real del control `RichEditD2DPT` y prueba no destructiva de
  `EM_REPLACESEL` en Bloc de notas `11.2607.14.0`.
- Medición de 20 ciclos reales de inicio y detención mediante la interfaz y el
  listener de Windows.
- Revisión de que el repositorio no contiene contenido capturado, bases de datos ni registros.

## Diagnóstico de compatibilidad

En Bloc de notas `11.2607.14.0`, los paquetes Unicode y la simulación de
modificadores produjeron resultados variables con símbolos como `<` y `>`. La
inspección de la ventana confirmó que el editor activo utiliza la clase
`RichEditD2DPT` y responde a mensajes de texto Win32. La implementación actual
usa inserción directa y reversible en ese control. El recorrido manual quedó
confirmado.

## Resultado manual de T-05

| Campo | Resultado |
|---|---|
| Fecha | 12 de octubre de 2026 |
| Versión de trabajo | `0.1.0.dev0` |
| Aplicación destino | Bloc de notas `11.2607.14.0` |
| Fragmento | HTML sintético de varias líneas |
| Resultado esperado | Una inserción completa, ordenada y sin alteraciones |
| Resultado observado | El fragmento se insertó correctamente mediante `F8` |
| Estado | Aprobada |

## Resultado de rendimiento T-07

Medición ejecutada el 17 de octubre de 2026 con un ciclo de calentamiento y 20
ciclos registrados:

```powershell
.\.venv\Scripts\python.exe scripts\measure_capture_latency.py --iterations 20
```

| Transición visible | Mínimo | Mediana | P95 | Máximo |
|---|---:|---:|---:|---:|
| Inicio de captura | 14,768 ms | 18,478 ms | 28,629 ms | 30,410 ms |
| Detención y revisión | 1,485 ms | 2,224 ms | 3,264 ms | 6,509 ms |

El máximo observado fue el `3,041 %` del límite provisional de un segundo.
La auditoría del 18 de octubre precisó el alcance: se midió la actualización
programática de la etiqueta, sin mostrar la ventana ni medir su pintura. Se
conservan las cifras como verificación técnica parcial de RNF-07.

## Resultado de privacidad T-08

Las pruebas utilizan un marcador sintético y fuerzan dos fallos controlados:

- interrupción durante una captura con contenido en el buffer;
- excepción del adaptador durante la inserción de un fragmento aprobado.

En ambos casos, el mensaje visible permanece genérico, el buffer expuesto queda
vacío y el marcador no aparece en `stdout` ni `stderr`. Una búsqueda adicional
confirmó que `src` no contiene llamadas de impresión, logging o traceback.

## Protocolo manual de regresión

Usar únicamente un texto sintético que no contenga credenciales ni información
personal.

1. Ejecutar TypeLess y verificar que muestre `Inactivo` y `Flujo Seguro`.
2. Iniciar la captura y escribir en Bloc de notas un texto que incluya letras,
   Enter, Tab y Backspace.
3. Regresar con el mouse, detener la captura y comparar el buffer normalizado.
4. Editar una parte, aprobar el fragmento y confirmar que el buffer de revisión
   desaparezca.
5. Seleccionar Bloc de notas y presionar `F8`; comprobar que el texto se
   inserte una sola vez y sin alteraciones.
6. Repetir una captura con Control Total y confirmar que la siguiente selección
   vuelva automáticamente a Flujo Seguro.
7. Iniciar otra captura, cancelarla y comprobar que no se produzca fragmento.

Cada repetición debe registrarse con fecha, versión, aplicación destino,
resultado esperado, resultado observado y observaciones.
