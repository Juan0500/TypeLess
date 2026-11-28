# Protocolo de piloto para la evaluación de TypeLess

Versión del protocolo: 0.2.1 (adaptación web y decisión de alcance previa al piloto). Fecha: 2 de noviembre de 2026.

Cambio respecto de 0.1: los tres fragmentos para el piloto de productividad son ahora WEB-01/02/03 (HTML, CSS y JavaScript). TXT-01/PY-01/JSON-01 se conservan como evidencia funcional preliminar, fuera de esta medición. Esta versión debe revisarse y congelarse antes de la primera observación. No hay resultados de productividad todavía.

Artefacto evaluado: TypeLess `v0.3.0`. La referencia funcional original del MVP es el commit `763b72e`; el commit exacto de la rama experimental se registrará antes de la recolección, y deberá mantenerse fijo durante todos los intentos.

## Propósito y alcance

El piloto comprueba que el procedimiento de medición puede ejecutarse sin
ambigüedades antes de comenzar la evaluación definitiva. Sus datos sirven para
corregir instrucciones, controles y criterios; no se incorporan a los resultados
finales.

La pregunta principal de la evaluación posterior será si la reutilización de un
fragmento **web sintético** con TypeLess reduce tiempo, pulsaciones y correcciones
frente a su **escritura manual sin asistencia del editor**, sin reducir la exactitud
del resultado visible. Esto NO prueba una ventaja frente a snippets nativos,
IntelliSense, Emmet o un entorno de desarrollo con ayudas activas.

El piloto no evalúa selección con mouse, pegado, autocompletado, snippets nativos, Emmet, diálogos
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

## Fragmentos sintéticos de desarrollo web (versión 0.2)

Los tres archivos canónicos se proporcionan también por separado en UTF-8 y
**sin carácter de salto de línea al final del archivo**. La comparación de
exactitud se realiza contra esos archivos; no se comparan solo las capturas
visuales. Se mantienen los saltos de línea internos y todos los espacios.
En los tres casos se comienza en un documento vacío, con cursor en (1,1).

### WEB-01 — HTML (`.html`)

```html
<section class="aviso">
  <h2>Estado del proyecto</h2>
  <p data-estado="listo">TypeLess activo</p>
</section>
```

### WEB-02 — CSS (`.css`)

```css
.aviso {
  padding: 12px;
  border: 1px solid #245a81;
  background-color: #f4f8fb;
}
```

### WEB-03 — JavaScript (`.js`)

```javascript
function mostrarEstado(nombre) {
  const mensaje = `Hola, ${nombre}`;
  return mensaje;
}
```

**En VS Code** se utilizan archivos nuevos `intento-web01.html`,
`intento-web02.css` y `intento-web03.js`, según corresponda.
**En Bloc de notas** se crean documentos vacíos y se guardan con extensión
`.html`, `.css` o `.js` y codificación UTF-8, pero sin ejecución de código.
No se usan Emmet, IntelliSense, snippets nativos, pegado ni completado
automático en ningún intento del método Manual. Para evitar diferencias de
tabulaciones, la indentación manual debe producirse con espacios físicos,
no con la tecla Tab.

Antes de medir se crean los tres fragmentos mediante el flujo previsto de
TypeLess y se asignan atajos globales sin conflicto. El costo de configuración
inicial se mide y registra **por separado**, una vez por fragmento. No se deben
reutilizar fragmentos ya configurados de una sesión anterior para medir ese
costo como si fuese nuevo. Se guardan solo fragmentos sintéticos.

La referencia de texto exacta debe ser igualmente accesible para quienes
escriban manualmente, con un método constante que no introduzca acciones
dentro de la ventana medida. No debe utilizarse copiar y pegar.

## Entorno controlado

Antes de cada sesión se registran versiones de Windows, TypeLess, Bloc de notas,
VS Code y software de grabación. Además:

1. se cierra cualquier aplicación que intercepte los atajos elegidos;
2. se usa un documento nuevo y vacío para cada intento;
3. se fija la misma distribución de teclado durante toda la sesión;
4. en VS Code se desactivan autoindentación, autocompletado, sugerencias y formato
   automático (incluidos snippets/Emmet sugeridos, aceptación por caracteres y
   hints de parámetros);
5. se desactivan extensiones de VS Code que modifiquen el texto o las teclas;
6. se usa una fuente y zoom constantes;
7. se confirma que TypeLess está iniciado y que el listener se encuentra activo.

Se añaden en el espacio aislado, además de las claves registradas previamente:

```json
{
  "editor.snippetSuggestions": "none",
  "editor.acceptSuggestionOnCommitCharacter": false,
  "editor.parameterHints.enabled": false,
  "emmet.showExpandedAbbreviation": "never",
  "emmet.triggerExpansionOnTab": false
}
```

Las opciones se integran al JSON existente; no se reemplaza todo el archivo
por este objeto. Estas opciones no impiden invocar algunos comandos de
expansión manualmente: se prohíbe hacerlo durante el intento.

La configuración exacta de VS Code se documenta con sus valores, no solo con la
frase “desactivado”. Si la inserción sigue alterándose en ese entorno, el piloto
se detiene y el caso se registra como defecto del producto.

## Medición visible

La fuente temporal es una grabación local con frecuencia de fotogramas conocida.
En la calibración preliminar se obtuvo un MP4 de Recortes de Windows a 30 FPS;
esto NO valida automáticamente los FPS, la visibilidad del inicio ni el conteo
de teclas de cada video experimental. Antes de medir se debe validar la señal
observable de inicio, la estabilidad de fotogramas y el conteo de teclas
(incluidos los modificadores) en al menos una prueba técnica. Si no se pueden
verificar, no se comienza la serie de 12 intentos.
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
4. Medir la configuración inicial de cada fragmento WEB-01/02/03: creación,
   guardado y asignación del atajo. Registrar una fila TypeLess por tarea con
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

La planilla local `TypeLess_registro_evaluacion_web.xlsx` (copia derivada de la
plantilla anterior, que debe conservarse como respaldo) contiene:

- `Resumen`: selector de fase, controles previos e indicadores calculados sobre
  filas válidas de ejecución;
- `Mediciones`: bitácora por intento, validaciones, duración calculada y separación
  entre piloto, evaluación definitiva, ejecución y configuración inicial.

El archivo binario se mantiene fuera de Git conforme a `.gitignore`; las fuentes
textuales y decisiones del protocolo sí se versionan.

## Control de cambios 0.2 y límites

- La prueba preliminar satisfactoria de HTML/Python/JSON/TXT realizada el
  02/11/2026 es evidencia funcional, no tiempo de productividad de este piloto.
- Por decisión del autor para priorizar el cierre académico, se omiten las comprobaciones aisladas adicionales de preinserción de WEB-02 y WEB-03. Existen verificaciones funcionales previas con otros fragmentos y WEB-01 obtuvo resultado exacto en VS Code. **No se clasifican WEB-02/03 como formalmente verificados** antes del piloto. La exactitud de cada intento medido debe comprobarse y registrarse; una falla se reporta y no se descarta por conveniencia.
- La evaluación definitiva requiere aprobación del diseño por los orientadores
  y criterios de participantes/repeticiones propios, no solo 12 filas.
- Una comparación con snippets nativos de VS Code o Emmet sería un experimento
  secundario con otro método, protocolo, control y análisis; no se mezcla
  retrospectivamente con los 12 intentos de esta versión.
- El artículo `main.tex` deberá reflejar los IDs y el alcance de este diseño
  al redactar la sección metodológica. No modificar resultados sin datos reales.
