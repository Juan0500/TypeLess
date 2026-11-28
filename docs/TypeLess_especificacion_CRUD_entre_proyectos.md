# TypeLess — especificación de evaluación integral con dos mini-CRUD web

**Fecha de definición:** 2 de noviembre de 2026  
**Estado:** propuesta de protocolo para congelar **antes** de ejecutar nuevas mediciones.  
**Artefacto:** TypeLess v0.3.0.  
**Objetivo:** medir el costo completo de capturar y reutilizar código entre dos proyectos web independientes.  
**Alcance:** estudio exploratorio intra-sujeto; no prueba ventaja universal ni superioridad sobre snippets globales de VS Code.

## 1. Pregunta de investigación

> ¿Cuánto tiempo demanda construir dos mini-CRUD web similares mediante escritura manual controlada frente a hacerlo con captura voluntaria y reutilización de fragmentos mediante TypeLess, incluyendo la escritura inicial, captura, revisión, guardado, asignación de atajos, inserciones y adaptaciones?

**Importante:** VS Code permite *snippets de usuario globales*, disponibles en distintos proyectos, además de los snippets exclusivos de cada carpeta. También permite asignar atajos a snippets. Por ello, la reutilización entre proyectos de VS Code **no es una capacidad exclusiva** de TypeLess. Su propuesta diferencial potencial es la captura voluntaria integrada en el flujo y la reutilización mediante atajos globales también fuera de VS Code, bajo las condiciones de compatibilidad verificadas. Una comparación frente a snippets globales de VS Code es necesaria para afirmar una ventaja respecto a ellos.

## 2. Tarea común: dos proyectos independientes

Ambos se implementan con **HTML, CSS y JavaScript nativos**, sin bibliotecas, backend, generadores de código, plantillas precargadas, Emmet o autocompletado. Ambos parten de `index.html`, `styles.css` y `app.js` vacíos (esos archivos se crean antes de iniciar la medición en ambas condiciones).

### Proyecto A: Inventario de productos

- Campos: **nombre** (texto obligatorio) y **precio** (número mayor que cero).
- Funciones: agregar, listar, editar y eliminar productos.
- La edición precarga los valores en el mismo formulario y guarda cambios sobre el registro seleccionado.
- La eliminación solicita confirmación.
- Persistencia: `localStorage` bajo la clave `typeless_eval_productos_v1`.
- Estado vacío: mensaje «No hay productos registrados».

### Proyecto B: Agenda de clientes

- Campos: **nombre** (texto obligatorio) y **correo electrónico** (valor no vacío con formato básico válido).
- Funciones: agregar, listar, editar y eliminar clientes.
- La edición precarga los valores en el mismo formulario y guarda cambios sobre el registro seleccionado.
- La eliminación solicita confirmación.
- Persistencia: `localStorage` bajo la clave `typeless_eval_clientes_v1`.
- Estado vacío: mensaje «No hay clientes registrados».

### Diseño visual mínimo común

Cada aplicación contiene título, formulario con etiquetas visibles, botones de guardar/cancelar edición, listado en tabla, botones de editar/eliminar y un mensaje de estado. Puede reutilizarse el mismo estilo visual (`.contenedor`, `.campo`, `.acciones`, `.mensaje`, `.tabla`) entre aplicaciones. El código no debe incluir funciones ni componentes duplicados sin motivo dentro de la *misma* aplicación; la repetición buscada surge del desarrollo de **dos aplicaciones separadas** que necesitan soluciones semejantes.

## 3. Fragmentos con oportunidades genuinas de reutilización

| Código candidato | Primera aparición | Reaparición | Qué debe medirse |
|---|---|---|---|
| Campos HTML etiquetados | Formulario de productos | Formulario de clientes | Captura del patrón, inserción y adaptación de `id`, `name`, `type`, etiquetas |
| CSS de formulario, botones y tabla | `styles.css` de Inventario | `styles.css` de Agenda | Reutilización exacta o pequeños retoques |
| Lectura y guardado de `localStorage` | `app.js` de Inventario | `app.js` de Agenda | Captura de funciones y cambio de clave/variables si corresponde |
| Patrón de renderizado de filas y acciones | Tabla de productos | Tabla de clientes | Reutilización parcial y adaptación de columnas y eventos |
| Mensaje de estado vacío | Inventario | Agenda | Adaptación del sustantivo y comprobación de que no se deforma el fragmento |

No es obligatorio capturar todos estos candidatos: el participante decide cuáles reutiliza realmente y se registra cada uno. No se agregan repeticiones artificiales para favorecer TypeLess. **No debe presuponerse que TypeLess ofrece marcadores editables como los snippets de VS Code:** toda adaptación posterior se contabiliza.

## 4. Condiciones comparadas

### Condición M — Manual controlada

1. Partir de archivos vacíos de Proyecto A y B.
2. Construir primero Inventario y luego Agenda según la especificación.
3. Escribir todo el código sin pegar, duplicar bloques, activar Emmet, usar snippets nativos o autocompletar estructuras.
4. Incluir dentro del tiempo el trabajo de corregir errores, guardar archivos y verificar la funcionalidad.

### Condición T — TypeLess

1. Partir de **otras** copias idénticas de archivos vacíos de Proyecto A y B.
2. No reutilizar fragmentos personales preexistentes; usar únicamente los creados durante esta condición. Si no hay perfil aislado, documentar qué fragmentos de prueba se crearon y cuáles se usaron, **sin borrar la biblioteca personal**.
3. Construir Inventario: durante la primera escritura capturar voluntariamente fragmentos que se espera reutilizar; revisar, guardar y configurar atajos.
4. Construir Agenda reutilizando esos fragmentos mediante TypeLess y realizando las adaptaciones necesarias.
5. Incluir **todo** en el tiempo: primera escritura, inicio y cierre de captura, revisión, guardado, atajos, inserciones, adaptaciones, correcciones y comprobación funcional. La primera escritura se cuenta **una sola vez**.

### Comparación adicional opcional — Snippets globales de VS Code

Si queda tiempo, repetir un **subconjunto acotado** (por ejemplo, CSS y utilidades de almacenamiento) con snippets de usuario de VS Code configurados globalmente; contar el tiempo de definirlos y activarlos. Esta prueba está separada del contraste principal. Si no se realiza, indicar explícitamente que la comparación principal no mide ventaja sobre snippets nativos.

## 5. Preparación reproducible

Estructura sugerida, fuera del repositorio TCC:

```
TypeLess-piloto/
  crud-integral/
    manual/
      inventario/index.html, styles.css, app.js
      agenda/index.html, styles.css, app.js
    typeless/
      inventario/index.html, styles.css, app.js
      agenda/index.html, styles.css, app.js
    videos/
    registro.csv
```

Todos los archivos de código empiezan vacíos. Se utiliza la misma versión de VS Code, el mismo `settings.json` sin autocompletado ni cierres automáticos HTML, el mismo navegador y los mismos requisitos. Desactivar el autocompletado de etiquetas y comillas (`html.autoClosingTags=false`, `html.autoCreateQuotes=false`). Evitar extensiones que modifiquen el texto. Mantener Keyboard OSD solo como evidencia visual: **no asumir que cuenta todas las pulsaciones**. Grabar con Recortes de Windows y conservar los MP4 originales.

### Criterio temporal

- **Inicio de cada proyecto:** primera acción de edición luego de tener preparados los tres archivos vacíos.
- **Fin de cada proyecto:** último requisito funcional comprobado. La verificación en el navegador también forma parte del tiempo.
- No detener el cronómetro para capturar, guardar, asignar atajos, adaptar fragmentos o depurar.
- Registrar si una interrupción externa invalida una medición; no eliminar resultados desfavorables.
- Al comparar ambos métodos, usar el tiempo acumulado `Inventario + Agenda`, no solo el tiempo de inserción de TypeLess.
- Anotar por cada fragmento el **número de reutilizaciones** y, cuando se identifique, el tiempo adicional de configuración; no duplicar el tiempo de primera escritura.

## 6. Criterios de aceptación (idénticos para cada método)

Para **cada** aplicación:

1. Se muestra el estado vacío cuando no hay registros.
2. Se puede agregar un registro válido y aparece en la tabla.
3. Un formulario inválido no agrega registros (producto sin nombre/precio positivo; cliente sin nombre/correo básico válido).
4. Se puede editar el primer registro y se observan los datos actualizados.
5. Se puede cancelar la edición sin alterar los datos persistidos.
6. Se puede eliminar un registro tras confirmar; cancelar la confirmación no lo elimina.
7. Los datos sobreviven a recargar la página.

**Resultado funcional:** `7/7` por aplicación; cualquier fallo se registra, no se oculta. Un CRUD terminado más rápido pero incompleto **no** se compara como equivalente a otro completo.

## 7. Datos a registrar

Una fila por combinación *método × proyecto*, cuatro filas en total:

`fecha;metodo;proyecto;orden;fps;fotograma_inicio;fotograma_fin;segundos;criterios_7;capturas_creadas;reutilizaciones;correcciones_observables;incidencias;archivo_video`

Anotar en un registro separado cada creación/reutilización de fragmento (`nombre`, `archivo_destino`, `uso`, `tipo=creación/configuración/reutilización`, `duración_si_se_pudo_identificar`). El tiempo global es el dato prioritario; no inventar conteos de teclas a partir de una superposición visual.

**Sesgo de aprendizaje:** una sola persona que resuelve los mismos proyectos dos veces conocerá la solución en la segunda condición. Fijar y publicar el orden real; si no se pueden alternar participantes, tratar los resultados como *exploratorios*, no causalmente concluyentes. No modificar el orden una vez iniciada la grabación.

## 8. Resultados e interpretación

- `T_manual = t_manual_inventario + t_manual_agenda`
- `T_TypeLess = t_TypeLess_inventario + t_TypeLess_agenda`
- Si ambos completan los mismos criterios: `ahorro_neto_% = 100 × (T_manual − T_TypeLess) / T_manual`.
- Informar, además, el número real de capturas, número de reutilizaciones, coste total visible de configuración si se pudo delimitar y resultados de aceptación.
- Informar el efecto del orden de las tareas y la falta de comparación directa con snippets globales de VS Code.

Las dos grabaciones previas `WEB-01` son **demostración preliminar de inserción**, no forman parte de estas cuatro unidades del nuevo estudio. No se mezclan sus tiempos con los del CRUD integral.

## 9. Estado y siguiente paso

**Estado:** solo especificación; no se ejecutó todavía ningún CRUD comparativo.  
**Próximo paso:** crear las cuatro carpetas y seis archivos vacíos por condición; congelar el texto de esta especificación; empezar por el método elegido y documentar el orden. Si el orientador exige el protocolo anterior de 12 inserciones, conservarlo como método alternativo y registrar la sustitución formal, sin presentarlo como ya completado.
