# ADR-0002: persistencia protegida y filtrado previo

Fecha: 17 de octubre de 2026.

Estado: aceptada para la etapa 2.

## Decisión

SQLite almacenará identificadores, fechas, modo de aprobación y un BLOB DPAPI
que contiene el título y el texto del fragmento. El cifrado se ejecuta antes de
la escritura; ninguna consulta SQL recibe el título o contenido en claro.

DPAPI opera con el usuario actual y `CRYPTPROTECT_UI_FORBIDDEN`, sin
`CRYPTPROTECT_LOCAL_MACHINE`. Windows administra las claves fuera de la base
de datos; TypeLess no genera ni guarda una clave paralela. El archivo local se
ubica en `%LOCALAPPDATA%/TypeLess/fragments.sqlite3`, fuera del repositorio.

Las conexiones SQLite se abren por operación para permitir el acceso desde el
hilo de interfaz o el del atajo. Las escrituras son transaccionales. Los fallos
de lectura, descifrado o escritura se comunican mediante mensajes genéricos.
La aplicación no sustituye automáticamente una base dañada.

En Flujo Seguro se inspeccionan título y texto revisados antes de cada alta o
edición. Una coincidencia impide toda escritura. Si procede de una captura,
se descarta todo su buffer. El aviso comunica categorías, nunca coincidencias.
Control Total omite el filtro por una decisión explícita para esa captura o
edición y conserva siempre el cifrado.

El modo de captura se conserva durante la revisión y vuelve a Flujo Seguro
al aprobar, cancelar o fallar. En esta etapa `F8` inserta el fragmento elegido
en la biblioteca; los atajos individuales configurables corresponden a etapa 3.

## Límites

El filtro inicial reconoce asignaciones de credenciales, claves privadas,
algunos formatos de tokens y correos electrónicos. Es una heurística local,
no una garantía de ausencia de información sensible. Puede producir falsos
positivos en ejemplos de código y falsos negativos en secretos desconocidos.

DPAPI protege datos en reposo bajo las credenciales de Windows; no protege
frente a procesos que ya se ejecutan como ese usuario, administradores ni una
sesión comprometida. No se promete portabilidad a otra cuenta o equipo ni
borrado forense de archivos SQLite o copias de respaldo.

## Referencias

- [CryptProtectData](https://learn.microsoft.com/en-us/windows/win32/api/dpapi/nf-dpapi-cryptprotectdata)
- [CryptUnprotectData](https://learn.microsoft.com/en-us/windows/win32/api/dpapi/nf-dpapi-cryptunprotectdata)
- [Transacciones SQLite en Python](https://docs.python.org/3.12/library/sqlite3.html#transaction-control)
