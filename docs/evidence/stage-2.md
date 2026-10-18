# Evidencia de la etapa 2

Fecha de corte: 17 de octubre de 2026.

Versión cerrada: `0.2.0`, rama `feat/secure-storage`.

## Alcance implementado

La aplicación guarda fragmentos revisados en una biblioteca SQLite local.
Título y texto se cifran con DPAPI antes de escribir. Flujo Seguro comprueba
patrones sensibles; una coincidencia descarta la captura completa y comunica
solo su categoría. Control Total omite el filtro únicamente para la captura
o edición elegida y mantiene el cifrado.

La interfaz permite listar, consultar, editar, eliminar y elegir el fragmento
que se insertará mediante `F8`. Los atajos individuales configurables siguen
reservados para etapa 3. Cierre identificado por el tag `v0.2.0`.

## Verificaciones

Suite local: 62 pruebas aprobadas con Python 3.12 en Windows.

| Criterio | Requisitos | Estado | Evidencia |
|---|---|---|---|
| E2-01: cifrar antes de escribir | RF-07, RNF-03, RNF-04, RNF-05 | Aprobado automáticamente | Round trip real DPAPI; título y contenido ausentes del archivo en UTF-8 y UTF-16; fallo de cifrado sin crear base. |
| E2-02: rechazo completo en Flujo Seguro | RF-15, RF-16, RF-25 | Aprobado automáticamente | Título y texto inspeccionados; buffer y revisión de interfaz vacíos tras el rechazo; aviso sin coincidencias. |
| E2-03: Control Total de una operación | RF-18 a RF-20, RNF-01 | Aprobado automáticamente | Modo conservado durante revisión, cifrado obligatorio y retorno a Flujo Seguro; edición sin heredar la omisión anterior. |
| E2-04: CRUD y selección | RF-08 a RF-10, RF-13 | Aprobado automáticamente | Altas, consultas, edición, borrado y selección; el borrado impide la inserción del registro eliminado. |
| E2-05: recuperación tras reinicio | RF-07, RF-13, RNF-05 | Aprobado automáticamente | Un segundo proceso Python recupera y descifra el fragmento exacto. |
| E2-06: datos dañados | RNF-11, RNF-12 | Aprobado automáticamente | Ciphertext inválido, intercambio de payloads y versión desconocida generan errores controlados. |
| E2-07: repetición | RNF-08, alcance biblioteca | Aprobado automáticamente | 100 ciclos consecutivos de alta, lectura, edición y borrado con DPAPI real. |
| E2-08: recorrido en aplicaciones destino | RF-14, RNF-06 | Aprobado manualmente | El usuario confirmó el funcionamiento del recorrido propuesto de guardado, reinicio e inserción desde la biblioteca. |

Las pruebas usan datos sintéticos y bases temporales. Las dos pestañas de la
interfaz se renderizaron e inspeccionaron visualmente. Las pruebas de interfaz
se ejecutan con adaptadores controlados; no equivalen a una prueba manual de
captura e inserción en otra aplicación.

## Límites del filtro

Las categorías iniciales son: credencial asignada, clave privada, token de
acceso y correo electrónico. Un ejemplo de contraseña en código puede ser un
falso positivo. Una cadena confidencial sin etiqueta puede ser un falso
negativo. Estos límites deben mantenerse en la discusión del artículo.

## Confirmación manual

El 17 de octubre de 2026 el usuario confirmó que la versión entregada funciona
y autorizó continuar con la siguiente etapa. La suite remota también fue
aprobada en Windows con Python 3.12 y 3.14:
[ejecución de CI](https://github.com/Juan0500/TypeLess/actions/runs/39072992911).

## Protocolo manual de regresión

1. Cerrar cualquier instancia anterior y ejecutar la versión de esta rama.
2. Capturar un HTML sintético; detener, escribir un título y guardar.
3. Abrir Biblioteca y comprobar título, modo y vista previa.
4. Cerrar y reabrir TypeLess; comprobar que el fragmento sigue en la lista.
5. Seleccionarlo e insertar con F8 en un Bloc de notas vacío y en VS Code.
   Comparar símbolos, saltos y tabulaciones con el original.
6. Editar el fragmento, guardar y verificar que F8 inserte el nuevo contenido.
7. Capturar `password='ejemplo'` en Flujo Seguro: confirmar descarte completo,
   aviso por categoría y ausencia del registro nuevo.
8. Repetir con Control Total: confirmar guardado, etiqueta del modo y siguiente
   captura en Flujo Seguro. Usar exclusivamente valores ficticios.
9. Eliminar el fragmento de prueba y comprobar que ya no se ofrece para insertar.

Para futuras repeticiones, registrar fecha, versión, aplicaciones destino y
resultado observado.
