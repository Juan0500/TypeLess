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
| Etapa actual | **3.5 — Preparación experimental** |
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
| Pruebas reales en VS Code con configuración experimental | **Pendiente de repetir/documentar** |
| Piloto comparativo | **No realizado todavía** |
| Evaluación definitiva de productividad | **No realizada todavía** |

**Advertencia:** pruebas unitarias aprobadas y CI previa no equivalen a compatibilidad exacta con editores ni a demostrar ahorro de tiempo.

### Estado de higiene revisado en la segunda captura del 02/11/2026

- `git status --short --untracked-files=all` muestra **solo `?? probarTypeLess.html`**. No hay modificaciones de archivos versionados mostradas por ese comando; `??` significa archivo sin seguimiento, **no commit pendiente**. No incorporar automáticamente el HTML al repositorio.
- La carpeta temporal de validación **ya no aparece en `git status`**, coherente con haberla movido fuera de la carpeta de trabajo; **el comando por sí solo no prueba que el respaldo exista**. Verificar su existencia en `~/TypeLess-respaldos/` antes de marcar la limpieza completa.
- `git branch -a` muestra **dos referencias con nombre provisional**: la rama local activa y su equivalente remoto. `origin/HEAD` apunta a `origin/main`. La nomenclatura neutral aún está **pendiente**.
- La consulta de nombres de herramientas auxiliares en mensajes de commit devolvió **cero coincidencias** dentro del historial alcanzable localmente.
- La consulta de nombres de herramientas auxiliares en rutas de archivos versionados devolvió **cero coincidencias en archivos versionados actuales**. Eso **no audita el contenido de cada versión histórica, autorías de commits, ramas no descargadas o incidencias/PRs de GitHub**.
- `docs/seguimiento-proyecto.md` **no aparece aún en esa salida**; confirmar que se descargue y copie a `docs/` antes de `git add`. Esta versión del archivo refleja la segunda captura.

**No ejecutar a ciegas `git add .`, `git clean -fd`, `git reset --hard`, reescritura de historial ni eliminación de ramas remotas.** Conservar trabajos útiles antes de limpiar.

## 3. Próximo trabajo: tareas en orden

- [ ] **TCC-001 — Higiene de repositorio (parcialmente verificada):** el único archivo sin seguimiento visible es `probarTypeLess.html`; verificar el respaldo externo de la carpeta temporal de validación, decidir destino del HTML y completar, si se requiere, auditoría de autorías/objetos históricos. Las rutas actuales y mensajes de commits revisados no mostraron coincidencias. No reescribir commits publicados.
- [ ] **TCC-002 — Rama neutral:** renombrar la rama local activa a `evaluacion/preparacion-piloto`, publicar con seguimiento (`git push -u origin evaluacion/preparacion-piloto`), verificar la rama nueva y solo entonces decidir la retirada de la rama remota antigua mediante un comando explícito, solo después de confirmar la nueva rama. No eliminar una rama remota mientras esté activa en otros lugares.
- [ ] **TCC-003 — Entorno controlado de VS Code:** configurar un *workspace* de prueba con autoindentación, sugerencias, formato automático y extensiones que modifiquen texto desactivadas. Registrar versión y configuración exacta.
- [ ] **TCC-004 — Exactitud de inserción:** ejecutar `TXT-01`, `PY-01` y `JSON-01` del protocolo en un documento vacío, tanto en Bloc de notas como en VS Code. Comparar caracteres, espacios, saltos de línea e indentación. Registrar fallo y repetición, sin sustituir el intento inicial.
- [ ] **TCC-005 — EST-10:** reproducir el caso del foco de Bloc de notas con la búsqueda abierta; decidir explícitamente si queda excluido del protocolo y registrar la limitación.
- [ ] **TCC-006 — Instrumento de medición:** verificar la planilla `TypeLess_registro_evaluacion.xlsx` y el procedimiento observable de fotogramas/FPS, pulsaciones, correcciones y exactitud. No guardar contenido privado.
- [ ] **TCC-007 — Piloto:** realizar el mínimo de 12 intentos válidos de ejecución de `docs/evaluation-pilot-protocol.md`, más las 3 mediciones de configuración inicial. Clasificar cada intento y justificar exclusiones.
- [ ] **TCC-008 — Revisión del piloto:** aprobar o ajustar protocolo, cantidad definitiva de repeticiones/participantes y criterios con orientadores antes de medir resultados finales.
- [ ] **TCC-009 — Evaluación definitiva y análisis:** recopilar mediciones, comparar manual vs. TypeLess, calcular reducciones e identificar el punto de compensación del costo inicial; no exagerar alcance ni significación.
- [ ] **TCC-010 — Artículo académico:** actualizar `main.tex` con las funciones de `v0.3.0`, evidencias y resultados realmente obtenidos. Preparar discusión, limitaciones, conclusiones, referencias y revisión con orientadores.
- [ ] **TCC-011 — Cierre:** trazabilidad final, versión y evidencia reproducible, revisión de seguridad, presentación y entrega académica.

### Bloqueo inmediato para la siguiente sesión

**Completar TCC-001 / iniciar TCC-002 tras incorporar esta bitácora**. No se modifica el motor de captura/inserción mientras no aparezca un defecto reproducible que invalide el piloto. El primer cambio de producto, si llega a ser necesario, deberá acompañarse de una prueba de regresión.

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
