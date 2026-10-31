# Protocolo de piloto para la evaluación de TypeLess

Versión del protocolo: 0.1. Fecha: 31 de octubre de 2026.

Artefacto evaluado: TypeLess `v0.3.0`, commit `763b72e`.

## Propósito y alcance

El piloto comprueba que el procedimiento de medición puede ejecutarse sin
ambigüedades antes de comenzar la evaluación definitiva. Sus datos sirven para
corregir instrucciones, controles y criterios; no se incorporan a los resultados
finales.

La pregunta principal de la evaluación posterior será si la reutilización de un
fragmento con TypeLess reduce tiempo, pulsaciones y correcciones frente a su
escritura manual, sin reducir la exactitud del resultado visible.

El piloto no evalúa selección con mouse, pegado, autocompletado, diálogos
abiertos, sincronización, portabilidad ni administración de patrones sensibles.
El modo Control Total se mantiene activo como control de seguridad, pero no es
una condición de productividad.

## Diseño

- Comparación intra-sujeto: cada participante ejecuta las mismas tareas mediante
  `Manual` y `TypeLess`.
- Aplicaciones: Bloc de notas y VS Code.
- Unidad experimental: un intento identificado por una fila de la planilla.
- Fase: todas las filas de esta ejecución se marcan como `Piloto`.
- Mínimo del piloto: 12 intentos válidos de ejecución, correspondientes a tres
  tareas, dos aplicaciones y dos métodos.
- Costo inicial: la creación de cada fragmento y la asignación de su atajo se
  registra aparte como `Configuración inicial`; no se mezcla con los intentos de
  `Ejecución`.
- Orden contrabalanceado: en bloques impares se comienza con `Manual`; en bloques
  pares, con `TypeLess`. El orden de tareas dentro del primer bloque se sortea una
  vez y luego se reutiliza en orden inverso.

La cantidad de participantes y repeticiones de la evaluación definitiva se fija
después del piloto y de la revisión con los orientadores. No debe inferirse del
mínimo operativo de 12 intentos.

## Fragmentos sintéticos

Los saltos de línea forman parte del resultado esperado. No se agrega una línea
vacía al final.

### TXT-01

```text
Estado: listo
Origen: TypeLess
Resultado: correcto
```

### PY-01

```python
def saludo(nombre):
    mensaje = f"Hola, {nombre}"
    return mensaje
```

### JSON-01

```json
{
  "proyecto": "TypeLess",
  "version": "0.3.0",
  "activo": true
}
```

Antes de medir se crean los tres fragmentos en TypeLess y se les asignan atajos
sin conflicto. Los atajos elegidos se anotan en las notas de sesión, nunca junto
con contenido privado.

## Entorno controlado

Antes de cada sesión se registran versiones de Windows, TypeLess, Bloc de notas,
VS Code y software de grabación. Además:

1. se cierra cualquier aplicación que intercepte los atajos elegidos;
2. se usa un documento nuevo y vacío para cada intento;
3. se fija la misma distribución de teclado durante toda la sesión;
4. en VS Code se desactivan autoindentación, autocompletado, sugerencias y formato
   automático;
5. se desactivan extensiones de VS Code que modifiquen el texto o las teclas;
6. se usa una fuente y zoom constantes;
7. se confirma que TypeLess está iniciado y que el listener se encuentra activo.

La configuración exacta de VS Code se documenta con sus valores, no solo con la
frase “desactivado”. Si la inserción sigue alterándose en ese entorno, el piloto
se detiene y el caso se registra como defecto del producto.

## Medición visible

La fuente temporal es una grabación local con frecuencia de fotogramas conocida.
La grabación solo contiene los fragmentos sintéticos y se elimina cuando los
datos han sido revisados, salvo que los orientadores soliciten conservarla como
evidencia anonimizada.

- Fotograma inicial: primer fotograma que evidencia la primera pulsación del
  intento. Debe usarse una visualización de teclas o una señal observable con el
  mismo criterio para ambos métodos.
- Fotograma final: primer fotograma estable que contiene el último carácter del
  resultado esperado, o el estado de fallo que impide continuar.
- Duración: `(fotograma final - fotograma inicial) / FPS`, en segundos.
- Pulsaciones: teclas físicas presionadas desde el inicio hasta el fotograma
  final. Cada modificador y cada tecla del atajo cuentan por separado.
- Correcciones: pulsaciones destinadas a deshacer, borrar, reemplazar o volver a
  escribir contenido después de comenzar el intento.

La planilla calcula la duración desde los tres valores de fotogramas y FPS. No se
usa la telemetría interna de TypeLess como sustituto del cambio visible.

## Procedimiento por sesión

1. Completar el control previo de la hoja `Resumen`.
2. Iniciar la grabación y verificar la frecuencia de fotogramas.
3. Ejecutar una práctica con un texto distinto de los tres fragmentos; no se
   registra como dato.
4. Medir la configuración inicial de cada fragmento: creación, guardado y
   asignación del atajo. Registrar una fila TypeLess por tarea con
   `Tipo_registro = Configuración inicial`.
5. Ejecutar los 12 intentos según el orden contrabalanceado. En cada intento:
   abrir un documento vacío, colocar el foco en la primera posición, producir el
   fragmento y detenerse sin corregir después del fotograma final.
6. Registrar la fila inmediatamente después del intento, aunque haya fallado.
7. Si corresponde repetir, crear una fila nueva y aumentar `Repetición`; nunca
   reemplazar la fila original.
8. Al terminar, revisar que cada fila tenga fase, tipo, aplicación, método,
   tarea, exactitud y regla de validez.

## Reglas de clasificación

### Exactitud

- `Exacta`: en el fotograma final coinciden caracteres, espacios, indentación y
  saltos de línea con el fragmento canónico.
- `Con diferencias`: el intento terminó, pero existe al menos una diferencia
  visible que no impide comparar el recorrido.
- `Fallida`: no se produjo el fragmento, se activó una acción ajena, la interfaz
  quedó bloqueada o no existe un final medible.

La columna `Éxito` se deriva automáticamente: solo `Exacta` se considera `Sí`.

### Validez

Un intento es válido cuando se siguieron las instrucciones, la aplicación y la
grabación permanecieron estables y los fotogramas inicial/final pueden
determinarse. Un resultado incorrecto puede seguir siendo válido: exactitud y
validez no son equivalentes.

Se marca `Válida = No` únicamente por una causa externa o procedimental, por
ejemplo pérdida de foco antes del inicio, interrupción de otra persona, grabación
corrupta, frecuencia desconocida o incumplimiento del orden. El motivo se escribe
en `Motivo_exclusión`.

Un fallo propio de TypeLess o de la interacción controlada con el editor no se
excluye. Se conserva como observación válida y se clasifica como `Fallida`.

## Privacidad y custodia

- Los participantes se identifican como `P01`, `P02`, etc.
- La planilla solo guarda `Task_ID`; el texto aparece únicamente en este
  protocolo y en la grabación sintética.
- No se registran contraseñas, coincidencias sensibles, rutas personales,
  contenido de portapapeles, bases locales ni capturas de trabajo real.
- La base de TypeLess usada en el piloto contiene solo los fragmentos anteriores.
- Las notas describen eventos observables, no el contenido insertado.

## Criterio de salida del piloto

La evaluación definitiva puede comenzar solo si:

1. existen 12 intentos válidos de ejecución balanceados por método y aplicación;
2. las tres configuraciones iniciales tienen duración calculable;
3. ninguna fila carece de fase, tipo, tarea, aplicación, método o exactitud;
4. VS Code reproduce los fragmentos sin indentación añadida en la configuración
   controlada;
5. la regla de fotogramas produce resultados repetibles entre dos revisiones;
6. los fallos y reinicios pueden clasificarse sin cambiar las reglas después de
   ver los resultados;
7. el instrumento no contiene información privada.

Si alguno falla, se corrige el protocolo o un defecto que invalide la medición y
se repite el piloto completo. Al aprobarlo se congelan este documento, los
fragmentos, la configuración y el orden antes de recolectar datos definitivos.

## Instrumento

La planilla local `TypeLess_registro_evaluacion.xlsx` contiene:

- `Resumen`: selector de fase, controles previos e indicadores calculados sobre
  filas válidas de ejecución;
- `Mediciones`: bitácora por intento, validaciones, duración calculada y separación
  entre piloto, evaluación definitiva, ejecución y configuración inicial.

El archivo binario se mantiene fuera de Git conforme a `.gitignore`; las fuentes
textuales y decisiones del protocolo sí se versionan.
