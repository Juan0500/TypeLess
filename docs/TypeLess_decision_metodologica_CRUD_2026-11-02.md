# TypeLess — decisión metodológica para el cierre del TCC

**Fecha:** 2 de noviembre de 2026  
**Estado:** propuesta de cambio de protocolo, pendiente de ejecución y eventual conformidad del orientador  
**Artefacto:** TypeLess v0.3.0  
**Rama de referencia informada:** `evaluacion/preparacion-piloto`

## 1. Motivo del cambio

La comparación preliminar de inserción aislada WEB-01 (escritura manual y TypeLess) informa solamente el tiempo de reescribir frente al tiempo de insertar un fragmento previamente creado. **No incluye el costo de producir, capturar, revisar, almacenar y configurar el fragmento**, por lo que no basta para estimar una ganancia neta en un flujo real.

Se prioriza un **mini-CRUD web** que contenga estructuras repetidas y oportunidades genuinas de reutilización. El objetivo principal pasa a ser comparar el tiempo acumulado de completar la misma tarea con dos métodos: escritura manual controlada y desarrollo utilizando captura y reutilización de TypeLess desde una biblioteca experimental vacía. La comparación aislada WEB-01 se conserva como resultado exploratorio auxiliar; no se agrega como si fuera una observación del nuevo protocolo.

## 2. Propuesta de tarea (mantener alcance pequeño)

Desarrollar un mini-CRUD de inventario/productos con HTML, CSS y JavaScript sin bibliotecas externas: listar productos, crear, modificar y eliminar. Persistencia local mediante `localStorage` solo si está especificada y es viable en ambos métodos. Definir de antemano campos y criterios de aceptación, así como cuáles son las estructuras repetidas realmente necesarias. No provocar duplicación artificial de código solo para favorecer TypeLess.

Se recomienda partir de **dos carpetas equivalentes** con `index.html`, `styles.css` y `app.js` vacíos, idénticas instrucciones y la misma configuración de VS Code. La primera carpeta se usa para `Manual` y la segunda para `TypeLess`. Mantener las mismas restricciones de autocompletado en ambos métodos.

### Método Manual

Escribir las estructuras necesarias para completar el CRUD desde el estado inicial común, sin copiar/pegar, Emmet, snippets nativos ni autocompletados. Conservar errores y tiempos de corrección dentro de la medición. No se prohíben las acciones que también se permitan explícitamente en la otra condición (por ejemplo, abrir/guardar/ejecutar el navegador).

### Método TypeLess

Comenzar con biblioteca experimental vacía (sin eliminar fragmentos personales; usar un perfil o biblioteca de prueba aislados si el producto lo permite). Al crear una estructura por primera vez, capturarla voluntariamente durante su escritura; revisar el contenido, guardarlo y asignar atajo. En posteriores apariciones, insertarla con TypeLess, adaptarla al contexto y corregirla cuando sea necesario. Contabilizar absolutamente todo ese trabajo dentro del tiempo total.

La escritura de la primera instancia capturada **no se cuenta dos veces**: ya forma parte de la construcción inicial del CRUD. Si la captura y la revisión requieren operaciones adicionales, ese tiempo sí se agrega como sobrecosto de TypeLess.

## 3. Cronometraje y resultados

- Inicio del cronometraje integral: primera acción de desarrollo desde el mismo estado inicial. 
- Fin del cronometraje integral: cumplimiento verificable de los criterios de aceptación acordados para el CRUD, o agotamiento del límite de prueba si se fija antes de iniciar.
- El cronometraje **no se pausa** por capturas, revisión, guardado de fragmentos, asignación de atajos, adaptaciones, correcciones ni depuración.
- Registrar por separado, cuando sea identificable, tiempo de primera escritura/captura, tiempo extra de configuración y tiempo de cada reutilización; estos componentes deben sumar al total sin doble conteo.
- Principal: tiempo total de tarea y cumplimiento funcional. Secundarios: tiempos por reutilización, número real de reutilizaciones, errores/correcciones observables. Pulsaciones solo si el registro es fiable; Keyboard OSD es evidencia visual, no necesariamente un contador exacto.
- Comparar el mismo conjunto de requisitos con los mismos criterios de aceptación. Una diferencia en nombres internos o formato de código no equivale automáticamente a una diferencia funcional; registrar exactitud estructural o textual cuando corresponda.
- Con un solo participante y un único CRUD, tratar el resultado como **estudio exploratorio de caso**, sin afirmar una ventaja universal o causal: el orden de ejecución, la práctica y la familiaridad con la tarea pueden introducir sesgo. Si es viable, utilizar dos tareas equivalentes y alternar el orden de los métodos; en caso contrario, declarar la limitación.
- Conservar en el registro los intentos fallidos, incidencias y decisiones de protocolo. No sustituir observaciones inconvenientes por nuevas grabaciones.

## 4. Costo y punto de equilibrio

Modelo simplificado para un mismo fragmento que aparece `n` veces:

- `T_manual(n) = n * M`, con `M` = tiempo medio de escritura de una instancia.
- `T_TypeLess(n) = M + C + (n-1) * I`, con `C` = sobrecosto de captura, revisión, guardado y asignación; `I` = inserción **más adaptación** posterior.

La reutilización compensa el sobrecosto cuando `(n-1) * (M-I) > C`, bajo supuestos de tiempos relativamente estables y `M > I`. El indicador primario de la evaluación integral debe ser el tiempo observado del flujo completo; esta ecuación sirve para explicar la amortización y no sustituye las mediciones reales.

## 5. Compatibilidad con snippets nativos y autocompletado

Los snippets de VS Code, IntelliSense y Emmet pueden producir contenido que no corresponde a teclas efectivamente pulsadas. TypeLess, en su implementación actual de reconstrucción desde eventos de teclado, **no garantiza capturar el resultado expandido** de estos mecanismos; la secuencia registrada podría contener solamente la abreviatura, las teclas de activación o una reconstrucción parcial. Esta es una **limitación actual del alcance de captura**, no una prueba de que TypeLess no pueda coexistir con dichos mecanismos.

La afirmación académica de *complementariedad* significa que TypeLess ofrece otro flujo de creación voluntaria y reutilización, no que importe automáticamente el resultado de todos los complementos del editor ni que supere su productividad. Para el experimento controlado se desactivan dichas ayudas; por ello, las conclusiones se limitan a escritura manual sin asistencia frente al flujo TypeLess. Como trabajo futuro, se propone investigar un mecanismo explícito y consentido para importar el texto seleccionado o el resultado final del editor —por ejemplo, mediante integración con su API— sin observación encubierta ni lectura general del documento.

Una comparación posterior con snippets nativos/Emmet bajo sus condiciones habituales sería necesaria para evaluar competencia o complementariedad en un entorno realista. No implementar nuevas funciones de integración antes de cerrar el MVP salvo que impidan realizar el estudio.

## 6. Cambios necesarios antes de ejecutar el nuevo piloto

1. Congelar la versión 0.3.0 y documentar el commit utilizado.
2. Reemplazar, **antes de nuevas mediciones**, el protocolo de 12 inserciones aisladas como evaluación principal por el protocolo integral de mini-CRUD. Las verificaciones aisladas quedan como pruebas preliminares de exactitud/tiempo de inserción y no se mezclan en promedios con los CRUD completos.
3. Ajustar la planilla para registrar tareas completas, configuración/reutilización como submediciones, criterios de aceptación, incidencias y orden experimental. Conservar el Excel anterior para trazabilidad; no fingir que la matriz anterior de 12 inserciones representa este nuevo estudio.
4. Preparar una especificación mínima e idéntica de CRUD para ambos métodos, con estructuras repetidas identificables y prueba final de crear/editar/eliminar/listar.
5. Ejecutar una prueba técnica corta del cronometraje integral; después, registrar sin interrupciones el CRUD de cada método.
6. Actualizar `main.tex` en Métodos, Resultados, Limitaciones y Trabajos futuros. No incluir porcentajes netos de ahorro hasta tener el costo inicial medido.

## 7. Texto orientativo para el artículo (adaptar al estilo de la plantilla)

**Metodología.** Se propone una comparación exploratoria intra-sujeto mediante el desarrollo de un mini-CRUD web bajo dos condiciones: escritura manual controlada y utilización de TypeLess. En la segunda condición, los fragmentos se capturan voluntariamente durante la primera escritura, se revisan, almacenan y asocian a atajos antes de sus posteriores reutilizaciones. El tiempo integral incluye tanto estas operaciones iniciales como las inserciones, adaptaciones y correcciones posteriores, evitando considerar únicamente el tiempo de expansión de fragmentos previamente configurados. La evaluación emplea requisitos y criterios de aceptación equivalentes y mantiene desactivados los mecanismos de expansión automática del editor durante ambas condiciones.

**Limitaciones y trabajo futuro.** La reconstrucción basada en eventos de teclado no garantiza recuperar el contenido añadido directamente por funciones como IntelliSense, Emmet o snippets del editor. Este límite afecta la captura de texto generado automáticamente y restringe las condiciones actuales de interoperabilidad, sin invalidar el carácter complementario de la propuesta. Se plantea como mejora futura una integración explícita, con consentimiento del usuario, que permita capturar el contenido final seleccionado del editor. El estudio controlado tampoco permite inferir una ventaja de TypeLess frente a los mecanismos nativos de autocompletado, comparación que queda fuera del alcance actual.

---

**Estado al redactar:** los videos de WEB-01 proporcionaron un resultado exploratorio de inserción, pero su costo de captura/configuración no fue medido. El mini-CRUD integral y su costo neto **no han sido ejecutados**.
