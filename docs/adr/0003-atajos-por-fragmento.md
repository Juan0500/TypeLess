# ADR-0003: atajos explícitos por fragmento

Fecha: 18 de octubre de 2026.
Estado: aceptada para implementación incremental de fase 2.

## Decisión

El dominio representa combinaciones como `Shortcut`, sin constantes de Windows.
Se admite `Ctrl+Shift` con A–Z, 0–9 o F1–F11. Orden, mayúsculas y nombres de
modificadores se normalizan. Se excluyen Win, Alt, F12, teclas de control,
secuencias, duplicación de modificadores y teclas dependientes de distribución.
El conjunto acotado evita combinaciones peligrosas y el uso de Ctrl+Alt como
AltGr. No pretende enumerar todos los comandos locales de cada editor.

F8 sin modificadores conserva su función de insertar el fragmento seleccionado.
No puede asignarse a un fragmento. Un atajo individual recupera su identificador
persistente, aunque otro fragmento esté seleccionado. `Ctrl+Shift+F8` es una
combinación distinta de F8 y puede asignarse.

El esquema SQLite pasa de 1 a 2 agregando `fragment_shortcuts`: un registro por
fragmento, combinación canónica única y clave foránea con borrado en cascada.
La migración y cada operación usan una transacción explícita. No se reescriben
payloads DPAPI ni fechas al migrar o cambiar una asociación. Los atajos son
metadatos sin cifrar, al igual que identificadores, fechas y modos. El contenido
y los títulos permanecen cifrados con el formato anterior.

El registro usa el hilo existente de mensajes de Windows, no un hook permanente
de teclado. Un cambio de asociaciones detiene y reinicia ese registro durante
un intervalo controlado, con inserción suspendida. Si falla una reserva parcial,
se liberan las ya obtenidas. Durante una edición de asociaciones se prueba la
configuración candidata antes de persistir; si falla, se restaura la anterior.
Si falla SQLite después de reservar la candidata, también se restaura el
registro anterior. Si la restauración no es posible, la sesión queda en ERROR.

Al reiniciar se cargan las asociaciones persistidas antes de registrar las
combinaciones. Un conflicto inicial deja ERROR y conserva los datos; al liberar
la combinación puede restablecerse el servicio. Las generaciones de servicio
invalidan callbacks anteriores. La recuperación comprueba la asociación vigente
antes de insertar, y los estados de captura/revisión/error/cierre bloquean el uso.

## Alternativas y consecuencias

- Cifrar las combinaciones dentro del payload obligaría a descifrar todos los
  registros para garantizar unicidad. La tabla separada permite una restricción
  SQLite incluso entre escritores concurrentes, sin cambiar el texto aprobado.
- Añadir registro incremental en caliente conservaría F8 continuamente, pero
  añade cola de comandos, rollback parcial y eventos antiguos en el mismo hilo.
  Para el MVP se prefiere reinicio completo y verificable, sin matar hilos.
- El intervalo de reconfiguración no acepta inserciones. Otra aplicación podría
  apropiarse de una combinación liberada: una restauración fallida se comunica,
  nunca se presenta como una configuración operativa.
- La restricción al conjunto admitido es deliberada, no una limitación de
  `RegisterHotKey`. Futuros conjuntos requieren análisis y pruebas explícitos.
- Windows detecta conflictos entre registros globales; un comando local de un
  editor puede no estar registrado globalmente. El autor debe elegir atajos que
  no quiera seguir usando en el editor mientras TypeLess esté abierto.
- El esquema 2 no se abre con versiones antiguas de TypeLess. Antes de probar
  con datos importantes debe conservarse una copia de la base con la app cerrada;
  el programa no borra ni recrea bases para resolver incompatibilidades.

## Referencias

- [RegisterHotKey: hilo, modificadores y restricciones](https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-registerhotkey)
- [Control de transacciones sqlite3](https://docs.python.org/3.12/library/sqlite3.html#transaction-control)

## Verificación por incremento

1. Modelo y persistencia: 103 pruebas locales aprobadas, incluidas migración
   desde esquema 1, preservación de BLOB DPAPI y reinicio en otro proceso.
2. Registro e integración de aplicación: 121 pruebas locales aprobadas con
   dobles de la API de atajos, SQLite/DPAPI reales y errores concurrentes.
   Falta la comprobación del registro real en Windows y la inserción externa.
3. Interfaz: 130 pruebas locales aprobadas, incluidas nueve pruebas nuevas de
   Qt fuera de pantalla.
4. Regresión ampliada: 135 pruebas locales aprobadas, incluidas salida inesperada
   del hilo, borrado rechazado y rechazo de reentrada/asociaciones obsoletas.
5. Windows real: 20 ciclos de reserva/liberación y despacho de mensajes propios,
   más conflicto parcial y recuperación, aprobados. La primera ejecución había
   quedado bloqueada por una reserva existente; se repitió después de que el
   autor cerrara TypeLess. No hubo captura ni inserción de texto.
6. Combinaciones físicas e inserción externa: pendientes de protocolo manual.
