# TypeLess — bitácora de desarrollo y continuidad del TCC

> **Documento vivo.** Actualizar en cada sesión de desarrollo, antes de crear el commit correspondiente.
> **Objetivo:** que cualquier persona o nuevo chat pueda retomar el proyecto desde su estado comprobado, sin reconstruir la conversación anterior.
> **Regla:** separar lo **verificado** de lo **pendiente**, y no presentar resultados del piloto como resultados científicos definitivos.

## 1. Ficha del proyecto

| Campo | Valor |
| --- | --- |
| Proyecto | TypeLess: Automatización Dinámica para Fragmentos de Código |
| Repositorio | https://github.com/Juan0500/TypeLess |
| Plataforma | Windows, Python >= 3.12, interfaz PySide6, captura con pynput |
| Almacenamiento | SQLite local; títulos y contenidos protegidos con Windows DPAPI |
| Versión de referencia | `v0.3.0` (MVP estable; mantener congelado para la evaluación salvo corrección imprescindible) |
| Situación académica | Prototipo implementado; preparación experimental en curso; evaluación comparativa definitiva pendiente |
| Etapa actual | **3.5 — Preparación experimental** (TCC-003: versiones y configuración documentadas; TCC-004: comprobaciones de inserción realizadas; TCC-005: reproducción puntual satisfactoria; **siguiente TCC-006: auditar planilla y medición visible**; piloto comparativo pendiente) |
| Última actualización de esta bitácora | **2026-11-02** |

### Objetivo funcional y límites

TypeLess permite iniciar voluntariamente una captura, revisar el fragmento, guardarlo de forma local y reutilizarlo mediante F8 o combinaciones configurables por fragmento. La captura no se inicia de manera oculta. Incluye Flujo Seguro por defecto y Control Total solo por decisión explícita, con almacenamiento cifrado.

**No ampliar el MVP antes del piloto** con pegado del portapapeles, selecciones/mouse, autocompletado, patrones administrables (RF-17), sincronización, aprendizaje automático ni portabilidad de datos. Consultar `docs/pre-evaluation-gap-audit.md` antes de proponer nuevas funciones.

## 2. Estado técnico comprobado

### Evidencias anteriores documentadas en el repositorio

- Etapas 0, 1 y 2 cerradas; versiones históricas `v0.1.0` y `v0.2.0`.
- MVP `v0.3.0`: atajos persistentes por fragmento, control de conflictos, migración SQLite a esquema 2, correcciones de estabilidad y pruebas de biblioteca/captura.
- Documento de referencia: `docs/roadmap.md`, actualizado al 31/10/2026.
- Auditoría de brechas: `docs/pre-evaluation-gap-audit.md` (31/10/2026); protocolo inicial: `docs/evaluation-pilot-protocol.md` (versión 0.1).
- Requisitos pendientes/parciales destacados: RNF-06 (compatibilidad controlada), RNF-07 (medición visible), RNF-08 (bitácora por repetición), RNF-11 (privacidad del instrumento). RF-17 está fuera del MVP.

### Verificación local informada por el autor el 02/11/2026

| Control | Resultado |
| --- | --- |
| `git status` inicial | Rama de auditoría provisional sincronizada con su equivalente remoto; archivos sin seguimiento, sin cambios confirmados en esa inspección. |
| `git log -1 --oneline` | `5c968ed` — `docs: preparar protocolo e instrumento del piloto` |
| Suite `python -m unittest discover -s tests -v` | **138 pruebas; todas OK** (`Ran 138 tests in 6.777s`) en Windows y entorno virtual local |
| Exactitud en VS Code experimental | **TXT-01, PY-01 y JSON-01: EXACTO**, según capturas de los verificadores Python del autor el 02/11/2026 |
| Inserción en Bloc de notas | **TXT-01: EXACTO** mediante verificador Python; el autor también informa éxito manual de **PY-01 y JSON-01** (no consta comparación automatizada de estos dos) |
| Foco en Bloc de notas (EST-10) | El autor informó que la inserción llegó al documento en la posición que tenía el cursor antes de entrar en la búsqueda; caso concreto satisfactorio, sin afirmar comportamiento universal con todos los diálogos abiertos. |
| HTML exploratorio en VS Code | **Satisfactorio visualmente**, sin comparación automática |
| Piloto comparativo | **No realizado todavía** |
| Evaluación definitiva de productividad | **No realizada todavía** |

**Advertencia:** pruebas unitarias aprobadas y CI previa no equivalen a compatibilidad exacta con editores ni a demostrar ahorro de tiempo.

### Entorno experimental documentado el 02/11/2026 (TCC-003)

| Elemento | Valor informado por el autor |
| --- | --- |
| Sistema operativo | Microsoft Windows 11 Home Single Language — versión `10.0.26200`, compilación `26200` |
| VS Code | `1.144.0` |
| Python | `3.12.10` |
| TypeLess | `0.3.0`, instalado en modo editable desde el proyecto local |
| Dependencias indicadas por el paquete | `pynput`, `PySide6-Essentials` (no se han registrado versiones individuales) |
| Bloc de notas | Paquete `Microsoft.WindowsNotepad`, versión `11.2607.14.0` |
| Carpeta de ensayo | `TypeLess-piloto`, **separada del repositorio** |
| Extensiones | Ventana de VS Code iniciada con `--disable-extensions`, según el procedimiento ejecutado por el autor |

Configuración recibida íntegra para el espacio experimental `TypeLess-piloto/.vscode/settings.json`:

```json
{
  "editor.autoIndent": "none",
  "editor.detectIndentation": false,
  "editor.formatOnType": false,
  "editor.formatOnPaste": false,
  "editor.formatOnSave": false,
  "editor.quickSuggestions": false,
  "editor.suggestOnTriggerCharacters": false,
  "editor.inlineSuggest.enabled": false,
  "editor.wordBasedSuggestions": "off",
  "editor.tabCompletion": "off",
  "editor.acceptSuggestionOnEnter": "off",
  "editor.autoClosingBrackets": "never",
  "editor.autoClosingQuotes": "never",
  "editor.insertSpaces": true,
  "editor.tabSize": 4,
  "files.autoSave": "off",
  "files.insertFinalNewline": false
}
```

**Alcance de cierre de TCC-003:** versiones de los programas y configuración del editor registradas. **Aún deben anotarse para cada sesión cronometrada** distribución del teclado, fuente/zoom, estado del listener de TypeLess, herramienta de grabación y FPS reales; estos datos no se deben inventar ni deducir de la configuración. La carpeta experimental no se añadirá al repositorio.

### Estado de higiene y Git revisado el 02/11/2026

- `git status --short --untracked-files=all` muestra **solo `?? probarTypeLess.html`**. No hay modificaciones de archivos versionados mostradas por ese comando; `??` significa archivo sin seguimiento, **no commit pendiente**. No incorporar automáticamente el HTML al repositorio.
- La carpeta temporal de validación **ya no aparece en `git status`**, coherente con haberla movido fuera de la carpeta de trabajo; **el comando por sí solo no prueba que el respaldo exista**. Verificar su existencia en `~/TypeLess-respaldos/` antes de marcar la limpieza completa.
- `git branch -a` muestra **dos referencias con nombre provisional**: la rama local activa y su equivalente remoto. `origin/HEAD` apunta a `origin/main`. La nomenclatura neutral aún está **pendiente**.
- La consulta de nombres de herramientas auxiliares en mensajes de commit devolvió **cero coincidencias** dentro del historial alcanzable localmente.
- La consulta de nombres de herramientas auxiliares en rutas de archivos versionados devolvió **cero coincidencias en archivos versionados actuales**. Eso **no audita el contenido de cada versión histórica, autorías de commits, ramas no descargadas o incidencias/PRs de GitHub**.
- **Actualización posterior verificada por captura:** `docs/seguimiento-proyecto.md` se añadió y confirmó en el commit `53cf182` (`docs: agregar bitacora de continuidad`), con **1 archivo nuevo y 165 líneas agregadas**. Se publicó la rama neutral `evaluacion/preparacion-piloto` mediante `git push -u origin evaluacion/preparacion-piloto`; GitHub devolvió la dirección para crear una PR. No hay evidencia todavía de una PR creada o de un merge a `main`.
- La advertencia `LF will be replaced by CRLF` al agregar la bitácora **no es un error**; conviene mantener una política consistente de finales de línea en el repositorio.
- **Verificado posteriormente el 02/11/2026:** `git status -sb` muestra seguimiento de `origin/evaluacion/preparacion-piloto`, con `docs/seguimiento-proyecto.md` modificado localmente y `probarTypeLess.html` sin seguimiento; `git branch -vv` confirma que la rama local apunta a `53cf182` y sigue a su equivalente remoto; se ejecutó `git fetch origin --prune`; la comparación contra la rama remota antigua no mostró commits faltantes en la nueva. Todavía resta confirmar que ninguna PR abierta dependa de la antigua rama y verificar la copia de seguridad externa antes de dar por terminada toda la higiene.

**Actualización 02/11/2026:** se confirmó el commit `92555d5` (`docs: registrar verificacion de ramas`) y su publicación en la rama neutral. GitHub muestra 0 solicitudes de cambios abiertas y 0 cerradas. En esta bitácora aún no hay copia de la salida concluyente de eliminación de la rama remota antigua; el autor informó posteriormente que la comprobación de existencia resultó como se esperaba. Reconfirmar si fuera necesario antes de afirmar la limpieza de todo el historial.

**No ejecutar a ciegas `git add .`, `git clean -fd`, `git reset --hard`, reescritura de historial ni eliminación de ramas remotas.** Conservar trabajos útiles antes de limpiar.

## 3. Próximo trabajo: tareas en orden

- [ ] **TCC-001 — Higiene de repositorio (parcialmente verificada):** el único archivo sin seguimiento visible es `probarTypeLess.html`; verificar el respaldo externo de la carpeta temporal de validación, decidir destino del HTML y completar, si se requiere, auditoría de autorías/objetos históricos. Las rutas actuales y mensajes de commits revisados no mostraron coincidencias. No reescribir commits publicados.
- [x] **TCC-002 — Publicación y comprobación de rama neutral:** rama local `evaluacion/preparacion-piloto`, publicada en `origin` y con seguimiento verificado; commit `53cf182` incorpora exclusivamente esta bitácora. La comparación con la rama anterior no mostró commits exclusivos de esta última.
- [ ] **TCC-002B — Retiro de referencia de rama anterior:** comparación de commits sin diferencias y cero PR abiertas verificados por capturas; todavía falta constatar desde la terminal la eliminación efectiva de la referencia remota antigua. Este paso no elimina entradas de sistemas externos ni reescribe historial.
- [x] **TCC-003 — Versiones y configuración del entorno documentadas:** Windows 11 (`10.0.26200`), VS Code `1.144.0`, Python `3.12.10`, TypeLess `0.3.0` y Bloc de notas `11.2607.14.0`; contenido completo de `TypeLess-piloto/.vscode/settings.json` guardado en esta bitácora. Antes de cada intento piloto quedan controles operativos por sesión (teclado, zoom/fuente, listener y FPS) según el protocolo.
- [x] **TCC-004 — Comprobación funcional preliminar de inserción (6 de 6 combinaciones ensayadas):** en VS Code `TXT-01`, `PY-01` y `JSON-01` dieron `EXACTO` con verificador; en Bloc de notas `TXT-01` dio `EXACTO` con verificador y `PY-01`, `JSON-01` fueron satisfactorias según comprobación manual informada por el autor. **Solo 4/6 combinaciones tienen evidencia de comparación automatizada**, por lo que no se afirma exactitud computacional de los otros dos casos. El HTML exploratorio fue visualmente satisfactorio. Estos ensayos no son los 12 intentos cronometrados del piloto.
- [x] **TCC-005 — EST-10, comprobación puntual:** el autor confirmó que el fragmento se insertó en el documento de Bloc de notas, donde estaba el cursor antes de abrir el buscador. **Decisión experimental:** mantener diálogos/búsquedas abiertos fuera del protocolo de productividad 0.1, pues el protocolo evalúa documentos vacíos con foco en el editor. El caso puntual informado no garantiza el mismo comportamiento en otros diálogos o versiones.
- [ ] **TCC-006 — Instrumento de medición:** verificar la planilla `TypeLess_registro_evaluacion.xlsx` y el procedimiento observable de fotogramas/FPS, pulsaciones, correcciones y exactitud. No guardar contenido privado.
- [ ] **TCC-007 — Piloto:** realizar el mínimo de 12 intentos válidos de ejecución de `docs/evaluation-pilot-protocol.md`, más las 3 mediciones de configuración inicial. Clasificar cada intento y justificar exclusiones.
- [ ] **TCC-008 — Revisión del piloto:** aprobar o ajustar protocolo, cantidad definitiva de repeticiones/participantes y criterios con orientadores antes de medir resultados finales.
- [ ] **TCC-009 — Evaluación definitiva y análisis:** recopilar mediciones, comparar manual vs. TypeLess, calcular reducciones e identificar el punto de compensación del costo inicial; no exagerar alcance ni significación.
- [ ] **TCC-010 — Artículo académico:** actualizar `main.tex` con las funciones de `v0.3.0`, evidencias y resultados realmente obtenidos. Preparar discusión, limitaciones, conclusiones, referencias y revisión con orientadores.
- [ ] **TCC-011 — Cierre:** trazabilidad final, versión y evidencia reproducible, revisión de seguridad, presentación y entrega académica.

### Bloqueo inmediato para la siguiente sesión

**Continuar TCC-006 (único paso siguiente):** obtener y auditar la **plantilla vacía** `TypeLess_registro_evaluacion.xlsx` descrita en `docs/evaluation-pilot-protocol.md`, verificando las hojas `Resumen` y `Mediciones`, fórmulas de fotogramas/FPS, clasificación de exactitud y validez, campos de pulsaciones y correcciones, y privacidad. El archivo no se encuentra en los materiales extraídos del repositorio compartidos en esta conversación: pedirlo al autor sin datos personales, o crear una plantilla compatible si no existe. **Todavía no comenzar** los 12 intentos del piloto ni generar resultados ficticios. Antes de medir, registrar teclado, zoom/fuente, listener, programa de grabación y FPS. No repetir pruebas ya informadas ni modificar el motor sin defecto reproducible.

## 4. Protocolo de pruebas que debe preservarse

- Referencia: `docs/evaluation-pilot-protocol.md`.
- Tres fragmentos sintéticos: `TXT-01`, `PY-01`, `JSON-01`; sin línea extra al final.
- Dos aplicaciones: Bloc de notas y VS Code.
- Dos métodos: escritura `Manual` y reutilización `TypeLess`.
- Separar fase `Piloto` de `Evaluación definitiva` y `Configuración inicial` de `Ejecución`.
- Registrar duración visible como `(fotograma_final - fotograma_inicial) / FPS` (no sustituir por latencia interna).
- Registrar pulsaciones, correcciones, exactitud, validez, orden, repetición y causa de exclusión.
- Los fallos del producto se conservan como observaciones válidas; no descartar fallos por dar resultados desfavorables.
- Usar datos sintéticos, identificadores de participantes y sesiones; nunca copiar contraseñas, fragmentos reales, bases SQLite ni rutas privadas a la planilla o bitácora.

## 5. Artículo académico — control de consistencia

Se recibió un `main.tex` separado del archivo comprimido. Su sección de resultados preliminares indica un corte al **17/10/2026** y aún afirma que la persistencia de atajos individuales está pendiente; el repositorio documenta ese avance en `v0.3.0` al 29/10/2026. **Este desfase debe corregirse**, pero solo reflejando verificaciones sustentadas.

Para compilar el artículo completo, comprobar que existan los recursos externos referenciados (por ejemplo, clase/estilo `sbc-template`, bibliografía y figuras). Este seguimiento no reemplaza esos materiales.

Cambios documentales pendientes:

1. Sincronizar arquitectura, versión y atajos configurables/persistentes con el software actual.
2. Separar con claridad pruebas automatizadas, pruebas manuales y evaluación comparativa.
3. Incorporar datos del piloto solo para justificar ajustes metodológicos, no como resultado definitivo.
4. Incorporar resultados científicos y limitaciones únicamente después de completar la evaluación.
5. Consultar pautas académicas de autoría, tratamiento ético de datos y uso de herramientas auxiliares cuando correspondan.

## 6. Mapa de archivos para retomar rápidamente

| Ubicación | Propósito |
| --- | --- |
| `README.md` | Instalación, uso, advertencias de migración y estado publicado del MVP |
| `pyproject.toml` | Versión y dependencias Python |
| `src/typeless/__main__.py` | Punto de entrada de la aplicación |
| `src/typeless/application/` | Lógica de aplicación y biblioteca |
| `src/typeless/domain/` | Estados, fragmentos, filtrado y atajos |
| `src/typeless/adapters/` | Teclado, inyección Windows, SQLite y DPAPI |
| `src/typeless/ui/` | Ventanas y diálogos de la interfaz |
| `tests/` | Pruebas automatizadas (`unittest`) |
| `docs/requirements-baseline.md` | Requisitos funcionales y no funcionales |
| `docs/traceability.md` | Vinculación entre requisitos, implementación y evidencias |
| `docs/pre-evaluation-gap-audit.md` | Riesgos y puerta de entrada al piloto |
| `docs/evaluation-pilot-protocol.md` | Diseño experimental y reglas de medición |
| `docs/roadmap.md` | Etapas globales del proyecto |
| **`docs/seguimiento-proyecto.md`** | **Esta bitácora de continuidad; actualizarla en cada sesión** |

## 7. Bitácora cronológica

### Sesión 2026-11-02 — Auditoría inicial y transferencia de contexto

- **Entrada:** copia comprimida del proyecto, `main.tex`, capturas de terminal/Source Control y enlace del repositorio.
- **Verificado por el autor en Windows:** último commit `5c968ed`; rama remota sincronizada; 138/138 pruebas aprobadas en 6.777 s.
- **Comprobación de archivos recibidos:** no hay menciones explícitas a asistentes de código en las fuentes Python ni en la documentación textual examinada; sí hay una carpeta temporal de validación y un nombre de rama provisional que requieren higiene. El historial completo y el remoto actual no se han auditado exhaustivamente.
- **Cambios producidos en esta sesión:** creación de **esta bitácora** como archivo descargable; **todavía no incorporada ni publicada en el repositorio local del autor**.
- **Decisiones:** preservar la base `v0.3.0`; no ampliar el MVP antes del piloto; no confirmar archivos temporales ni borrar historial Git sin evidencia.
- **Pendientes inmediatos:** TCC-001 y después TCC-002; iniciar pruebas de exactitud de VS Code en TCC-003/TCC-004.

### Sesión 2026-11-02 — Auditoría de nombres Git y preparación de rama neutral (continuación)

- **Tareas:** TCC-001 (parcial), TCC-002 (pendiente).
- **Evidencia recibida:** captura de `git status --short --untracked-files=all`, `git branch -a`, consulta de mensajes de commit y consulta de rutas versionadas.
- **Estado confirmado:** solo `probarTypeLess.html` figura como archivo no versionado. No se observan mensajes de commit ni rutas actuales de archivos versionados que coincidan con los nombres de herramientas auxiliares revisados. Sí hay referencias de una rama provisional local y otra remota.
- **Límite de la revisión:** la salida no prueba que el respaldo de la carpeta temporal exista ni descarta apariciones en contenidos históricos, metadatos de autor, PRs, issues o interfaces web externas.
- **Archivos creados en este entorno:** esta versión actualizada de `seguimiento-proyecto.md` para copiar a `docs/` del repositorio. **Aún no confirmada ni publicada en GitHub**.
- **Próxima acción precisa:** copiar la bitácora a `docs/`, verificar que el respaldo temporal exista y crear/publicar una rama con nombre neutral, sin incluir `probarTypeLess.html`.

### Sesión 2026-11-02 — Bitácora publicada en rama neutral

- **Tarea / ID:** TCC-002 (publicación confirmada; verificación final pendiente).
- **Evidencia:** captura de VS Code con `git add -- docs/seguimiento-proyecto.md`, `git diff --cached --name-only`, `git commit` y `git push -u origin evaluacion/preparacion-piloto`.
- **Commit creado:** `53cf182` (`docs: agregar bitacora de continuidad`), un único archivo nuevo, 165 líneas agregadas.
- **Publicación:** GitHub recibió la nueva rama y ofreció crear una solicitud de incorporación; esto **no significa** que los cambios estén integrados en `main`.
- **Advertencia no bloqueante:** aviso Git sobre LF/CRLF al agregar el archivo.
- **Verificaciones pendientes en ese momento (ya resueltas):** estado, seguimiento remoto y comparación de commits entre rama nueva y antigua. Sigue pendiente confirmar respaldo de la carpeta temporal.
- **Archivo sin seguimiento conocido:** `probarTypeLess.html`, intencionalmente excluido del commit; comprobar si permanece sin seguimiento.
- **Siguiente acción precisa (completada después):** consultar estado/upstream y comparar ramas. Pendiente comprobar dependencias antes de retirar la referencia remota antigua; después iniciar TCC-003.

### Sesión 2026-11-02 — Comprobación final de la rama publicada

- **Tarea / ID:** TCC-002 completada; TCC-002B pendiente de comprobación de dependencias.
- **Evidencia aportada:** captura de `git status -sb`, `git branch -vv`, `git fetch origin --prune` y `git log --oneline` para comparar la nueva rama remota contra la antigua.
- **Resultado:** `evaluacion/preparacion-piloto` sigue a `origin/evaluacion/preparacion-piloto`; punta local `53cf182`; la comparación de ramas devolvió salida vacía, por lo que no se observaron commits exclusivos de la rama antigua.
- **Cambios locales:** `docs/seguimiento-proyecto.md` figura modificado (`M`) porque se copió una actualización de la bitácora; `probarTypeLess.html` permanece sin seguimiento (`??`). No se ha creado un commit de esa modificación.
- **Hallazgo documental:** una versión anterior de la bitácora conservaba literalmente el nombre de la rama provisional; se sustituyó por una referencia neutral en esta edición para evitar reintroducirlo.
- **Precaución:** no se pudo comprobar desde la copia recibida si existe una solicitud de cambios abierta que dependa de la antigua rama. No eliminarla hasta comprobarlo en GitHub. Tampoco se ha confirmado aquí la existencia del respaldo externo de la carpeta temporal.
- **Estado:** TCC-002 completada; TCC-002B pendiente. Las pruebas funcionales siguen en 138/138 según la ejecución del autor; no se han vuelto a ejecutar tras estos cambios exclusivamente documentales.
- **Próximo paso preciso:** revisar las solicitudes de cambios abiertas en GitHub; si ninguna usa la rama anterior, eliminar esa referencia remota, actualizar esta bitácora y confirmar únicamente la documentación. Después iniciar TCC-003.

### Sesión 2026-11-02 — Publicación de bitácora actualizada y comienzo de preparación de VS Code

- **Tareas / IDs:** TCC-002 (publicación documental completada), TCC-002B (comprobación remota pendiente), TCC-003 (instrucciones preparadas; ejecución por el autor aún pendiente).
- **Evidencia:** captura de `git diff --cached --name-only`, `git commit -m "docs: registrar verificacion de ramas"` y `git push` exitosos; nueva punta de rama `92555d5`, con un solo archivo confirmado (`docs/seguimiento-proyecto.md`), 30 inserciones y 5 eliminaciones.
- **GitHub:** captura del listado de pull requests con **0 abiertas y 0 cerradas**. Esto resuelve la consulta visible de dependencias por PR, pero no verifica otras posibles dependencias de colaboradores.
- **Límite:** se ve el comando `git branch -a`, pero su salida no está visible en la captura; no declarar borrada la rama remota antigua hasta comprobarlo con `git ls-remote --heads origin`.
- **Estado de pruebas:** continúan las 138 pruebas previas aprobadas; después del último control solo hubo cambios de documentación.
- **Decisión experimental:** preparar el espacio de VS Code **fuera del repositorio**, con `.vscode/settings.json`, extensiones desactivadas y entorno documentado; no registrar observaciones como datos formales del piloto antes de validar TCC-003/TCC-004.
- **Próximo paso preciso:** comprobar la ausencia de la antigua referencia remota, crear el espacio `TypeLess-piloto` fuera de `TCC`, guardar configuración de VS Code y verificarla visualmente. Registrar versión de VS Code y resultados antes de iniciar TCC-004.

### Sesión 2026-11-02 — Comprobación manual de HTML en VS Code (sin medición formal)

- **Tareas / IDs:** TCC-003 en progreso y TCC-004 iniciado como prueba auxiliar.
- **Evidencia aportada:** captura de `TypeLess-piloto` en una ventana experimental de VS Code; se ve `.vscode/settings.json`, un archivo `prueba-typeless.html` con estructura HTML y la biblioteca de TypeLess con cuatro fragmentos guardados. El autor informa que el HTML se insertó utilizando TypeLess y conservó la indentación del contenido almacenado.
- **Resultado permitido:** inserción HTML **visualmente satisfactoria** bajo la configuración experimental descrita. No se comprobó una comparación automática del archivo con el fragmento cifrado almacenado; la captura por sí sola no acredita igualdad de bytes ni de todos los caracteres invisibles.
- **No mezclar con el piloto:** el HTML es un caso exploratorio adicional y no forma parte de los tres fragmentos canónicos `TXT-01`, `PY-01` y `JSON-01` del protocolo 0.1. No representa un intento formal, medición de productividad ni cambio de software.
- **Cambios de producto:** ninguno. **Archivos del repositorio modificados por esta prueba:** ninguno confirmado. **Pruebas unitarias:** permanecen en 138/138 de la ejecución previa; no se reportó una nueva ejecución.
- **Pendientes:** registrar versión de VS Code, inspeccionar la configuración guardada; comprobar el resultado por comparación de caracteres con un fragmento canónico; repetir los tres casos en VS Code y Bloc de notas; registrar cualquier fallo.
- **Próxima acción precisa:** guardar e insertar `PY-01` en un archivo Python vacío de `TypeLess-piloto`, después comparar su contenido con las tres líneas canónicas mediante un script local de Python. Sin línea final añadida.

### Sesión 2026-11-02 — Verificaciones de exactitud en VS Code y Bloc de notas

- **Tareas / IDs:** TCC-003 (entorno configurado, documentación de versiones pendiente), TCC-004 (4 de 6 combinaciones canónicas verificadas).
- **Lugar de ejecución:** carpeta experimental `TypeLess-piloto` independiente del repositorio; archivos nuevos por prueba; extensiones desactivadas según información del autor. Los cambios de configuración de VS Code fueron realizados para reducir autoindentación, sugerencias y formateo, pero no se ha archivado aún el contenido completo de `settings.json` junto con las versiones de las aplicaciones.
- **Mecanismo:** el autor informa haber guardado los fragmentos sintéticos en TypeLess y haberlos insertado mediante la propia aplicación. Los resultados siguientes se obtuvieron ejecutando verificadores de texto con Python 3.12, capturados en terminal:

| Editor | Fragmento | Salida observada | Alcance de la comparación |
| --- | --- | --- | --- |
| VS Code | `PY-01` | `PY-01: EXACTO` | `read_text(utf-8)` y normalización CRLF a LF; compara espacios, indentación y contenido, sin eliminar líneas extra. |
| VS Code | `JSON-01` | `JSON-01: EXACTO` | `read_text(utf-8)` y normalización CRLF a LF; compara estructura, espacios, indentación y contenido. |
| VS Code | `TXT-01` | `TXT-01: EXACTO` | `read_text(utf-8)` con traducción universal de saltos de línea de Python; compara caracteres y líneas resultantes, no los bytes originales. |
| Bloc de notas | `TXT-01` | `BLOC DE NOTAS: EXACTO` | `read_text(utf-8-sig)`, normalización CRLF a LF; compara contenido y espacios después de esas normalizaciones. |
| VS Code | HTML adicional | Coincidencia visual satisfactoria (informada por el autor y observada en captura). | Sin comparación automática; no es un fragmento canónico del protocolo. |

- **Interpretación:** los cuatro verificadores textuales reportaron igualdad con los resultados esperados **bajo sus reglas de lectura y normalización**. No demuestra igualdad de bytes, ni productividad, ni rendimiento fuera del entorno configurado.
- **Pendiente de TCC-004:** `PY-01` y `JSON-01` en Bloc de notas, para cubrir las seis combinaciones tarea × editor del protocolo. No llamar “piloto completado” a estas comprobaciones, porque no incluyen método Manual, contrabalanceo ni tiempos/FPS.
- **Pruebas unitarias:** última ejecución comunicada: 138/138 OK; no se han ejecutado nuevamente tras las verificaciones experimentales.
- **Rama y commit de documentación conocidos:** `evaluacion/preparacion-piloto`, `92555d5` (`docs: registrar verificacion de ramas`); estas comprobaciones todavía no tienen commit nuevo confirmado.
- **Restricciones de privacidad:** no subir bases SQLite de usuario, grabaciones de pantalla de trabajo real, ni datos personales; conservar solo contenidos sintéticos y salidas resumidas.
- **Siguiente acción precisa:** completar las dos verificaciones restantes en Bloc de notas, recopilar versiones/configuración, revisar incidencia EST-10 y preparar el instrumento del piloto. El artículo `main.tex` permanece sin resultados comparativos definitivos.

### Sesión 2026-11-02 — Confirmaciones de Bloc de notas y foco (actualización del autor)

- **Tareas / IDs:** TCC-004 (comprobaciones funcionales previas completas), TCC-005 (comprobación puntual realizada), TCC-003 (registro de versiones pendiente), TCC-006 y TCC-007 (pendientes).
- **Evidencia directa:** captura de la terminal con `BLOC DE NOTAS: EXACTO` para `TXT-01`; en turnos posteriores el autor confirma que también realizó inserciones `PY-01` y `JSON-01` en Bloc de notas y que **funcionaron**. No se aportaron salidas de comparación automática de estos dos últimos casos.
- **Matriz honesta:** VS Code 3/3 `EXACTO` con verificador; Bloc de notas 1/3 `EXACTO` con verificador y 2/3 satisfactorias manualmente según reporte. Por lo tanto 6/6 inserciones funcionales reportadas, pero 4/6 exactitudes verificadas mediante script. HTML adicional con resultado visual satisfactorio.
- **EST-10:** el autor hizo la prueba y reporta que TypeLess insertó en el documento de Bloc de notas, respetando la ubicación del cursor anterior a entrar en el buscador. **Alcance limitado a esa reproducción**: no inferir que funcionará de igual forma con cualquier menú, cuadro o condición de foco. Conservar la exclusión de diálogos abiertos del protocolo comparativo 0.1.
- **Código del producto:** sin cambios necesarios por estas comprobaciones; no confundir compatibilidad preliminar con evaluación de mejora de productividad.
- **Estado académico:** todavía no existen tiempos, pulsaciones, correcciones ni datos de los 12 intentos del piloto. No anunciar ahorro porcentual.
- **Bitácora/Git:** el último commit documental confirmado por captura es `92555d5` en `evaluacion/preparacion-piloto`; esta actualización aún **no está confirmada como commit**.
- **Siguiente paso único:** documentar versiones del entorno, y la configuración exacta usada en VS Code. Después revisar la hoja de medición y el sistema de grabación con FPS conocido.

### Sesión 2026-11-02 — Registro de versiones y cierre de TCC-003

- **Tarea / ID:** TCC-003 — Documentar versiones y configuración del entorno experimental.
- **Entrada recibida:** resultados de comandos `Get-CimInstance Win32_OperatingSystem`, `code --version`, `py -3.12 --version`, `pip show typeless`, `Get-AppxPackage Microsoft.WindowsNotepad` y lectura completa de `settings.json`.
- **Entorno informado:** Windows 11 Home Single Language 10.0.26200 (build 26200); VS Code 1.144.0; Python 3.12.10; TypeLess 0.3.0 (editable); Bloc de notas 11.2607.14.0. Configuración de VS Code de 17 claves reproducida íntegramente arriba.
- **Cambios implementados:** documentación exclusivamente; **sin cambios de código fuente ni nuevas pruebas automatizadas** en este paso.
- **Pruebas previas preservadas:** suite 138/138 OK; VS Code `TXT-01`, `PY-01`, `JSON-01` con comprobación textual `EXACTO`; Bloc de notas `TXT-01` `EXACTO` y `PY-01`/`JSON-01` satisfactorios manualmente; reproducción puntual de foco EST-10 satisfactoria. Estas pruebas no son las mediciones comparativas del piloto.
- **Rama y último commit conocido:** `evaluacion/preparacion-piloto`, `92555d5`. **Esta actualización del documento todavía no tiene commit confirmado**; registrar el nuevo hash cuando el autor haga push.
- **Decisión:** marcar TCC-003 completada para registro de versiones/configuración; antes de grabar cada sesión seguir controles del protocolo relativos a distribución de teclado, fuente/zoom, listener, herramienta de grabación y FPS.
- **Estado de la tarea:** completada en su alcance documental.
- **Próximo paso preciso:** TCC-006, auditar la planilla vacía de medición y establecer una prueba de medición con FPS conocido sin inventar tiempos ni resultados.

### Plantilla para próximas sesiones (copiar debajo)

#### Sesión AAAA-MM-DD — [título de la tarea]

- **Tarea / ID:** TCC-___
- **Objetivo:**
- **Rama y commit inicial:**
- **Archivos modificados:**
- **Cambios implementados:**
- **Pruebas ejecutadas y resultados (comando + salida):**
- **Validación manual / evidencias:**
- **Decisión / limitaciones / problemas abiertos:**
- **Commit final (si se creó):**
- **Estado de la tarea:** pendiente / en curso / aprobada / bloqueada
- **Próximo paso preciso:**

## 8. Instrucciones para continuar en un chat nuevo

Copiar y pegar el siguiente mensaje junto con **este archivo actualizado** (o con un enlace al archivo del repositorio accesible para el asistente):

> Estoy terminando mi TCC TypeLess. Lee primero `docs/seguimiento-proyecto.md`, después `docs/roadmap.md`, `docs/pre-evaluation-gap-audit.md` y `docs/evaluation-pilot-protocol.md`. Trabajamos en Windows con VS Code y Python. Necesito instrucciones por pasos cortos: archivo/ruta, cambio exacto de código o configuración, comando de prueba, resultado esperado y criterio de cierre. No supongas que una tarea está terminada sin una salida de prueba o evidencia aportada. No añadas funciones fuera del MVP sin justificación; preserva privacidad y consistencia del artículo `main.tex`. Retoma la primera tarea pendiente de la bitácora y, al concluir, dame el texto exacto para actualizarla.

**Regla de cierre de cada sesión:** marcar la tarea completada solo con evidencia, registrar archivos y commit, actualizar la fecha y dejar una única próxima acción concreta. Confirmar la bitácora junto con los cambios pertinentes en Git para que viaje con el repositorio.
