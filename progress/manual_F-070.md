# F-070 · Verificación MANUAL M1 (T10, la hace el humano)

Estado: **HECHA el 2026-12-04 por el humano: CUMPLE** («funciona todo bien»), en local desde `dev` (merge `693d1a4`), con api, front y transfer arrancados por el líder (transfer en modo pruebas, obra 0404, comprobado con `/health`).

## Preparación

1. Rama `feature/F-070-cabecera-fija` (worktree
   `C:\Users\pgris\PycharmProjects\porcentajes-f070`).
2. API en local (desde `services/dedicacion-api`, con su `.env`):
   `python main.py` (puerto 8090).
3. Front en local (desde `services/dedicacion-front`, con su `.env`):
   `python main.py` (puerto 8080). Abrir `http://localhost:8080` en Chrome o
   Edge actuales, con **recarga forzada** (Ctrl+F5) para no usar el CSS de
   caché.
4. Transfer en local (desde `services/dedicacion-transfer`, con su `.env`):
   `python main.py` (puerto 8006), en modo pruebas (`OBRA_PRUEBAS_FORZAR=true`,
   el de siempre en local); antes, `curl -s http://localhost:8006/health` debe
   dar `"modo_pruebas": true` (si no, PARA). Solo hace falta para el paso 7.
5. Mes: **Abril 2028** de la base local (el de la prueba del humano del
   2026-12-04: 166 trabajadores, un delegado al 60/40 en dos obras con sus
   vinculados y caja). Si no tiene ninguna incidencia, añadir una a cualquier
   trabajador antes del paso 6.

## Pasos

| # | Qué hacer | Qué se espera | Resultado |
|---|---|---|---|
| 1 | Ventana maximizada a 1920×1080; luego portátil o ventana de ~640 px de alto | La página no se mueve: solo la zona de trabajadores. Anotar cuántos trabajadores se ven en cada caso (design §6 estima ~12 y ~7) | |
| 2 | Rueda sobre la tabla y sobre el bloque superior | Sobre la tabla baja la zona; sobre el bloque superior, nada. La cabecera (títulos y filtros) queda fija, opaca y sin franjas por las que se vean filas | |
| 2b | Ordenar, filtrar, «Limpiar», mover y redimensionar columnas, desmarcar «Recursos vinculados»; bajar del todo | Todo como antes; la última fila se ve entera | |
| 3 | ↑/↓ hasta salir por arriba y por abajo de la zona; abrir el editor del último trabajador | La zona se desplaza lo justo; la fila queda entera **debajo** de la cabecera, nunca tapada | |
| 3b | En el editor: sugerencias de obra y selector de partida; desplazar la zona con ellos abiertos | Se ven enteros, por encima de la cabecera, y siguen a su campo | |
| 4 | Sin editor y con el foco fuera de campos: AvPág, RePág, Inicio, Fin. Luego, dentro del buscador | Sin campo: la zona baja/sube una página (menos la cabecera), va al principio/al final, el cursor no se mueve. En el buscador: lo de siempre (el campo) | |
| 5 | Ventana estrecha (~900 px) o zoom 150 % | Scroll horizontal dentro de la zona, con la cabecera alineada con sus columnas | |
| 5b | Reabrir/cerrar periodo (aparece/desaparece el aviso) | La zona se ajusta sola al alto que queda | |
| 6 | Mirar las rayas | Entre subfilas de un trabajador, una sola (discontinua, F-050 R22); entre trabajadores, una sola | |
| 7 | «Registrar en Sigrid» con varias obras; cambiar una partida de las de abajo | Título y pie («Cancelar», «Registrar») quietos, cabeceras de las tablas fijas al llegar a ellas; al cambiar la partida **no vuelve arriba**. **Cancelar, nunca «Registrar»** | |
| 8 | «Sincronizar Sigrid» | Su ventana, igual que antes. Cerrarla **sin «Traer»** | |
| 9 | (R5) Ventana muy baja (menos de ~570 px de alto) | La página vuelve a desplazarse entera, con la barra superior arriba | |

## Resultado

2026-12-04, el humano en su navegador, front local en `http://localhost:8080` (Abril 2028): «funciona todo bien». Todos los pasos OK; no detalló resolución ni número de trabajadores a la vista. Nada registrado en Sigrid.
