<!-- progress/explore_F-079.md -->
# F-079 · Exploración (solo lectura) · 2026-11-30

Spec-author. Petición (negocio, 2026-11-22, punto 10): «al registrar en Sigrid,
el orden de visualización en Sigrid ver si es por entrada, para que se registre
agrupado por persona, y no por item como ahora». Sin datos personales: recursos
por `reside` o «trabajador A/B»; partes por `hmoide`.

Lecturas hechas: `POST /api/sql/read` de `sigrid-api` (solo `SELECT`, base
`ruesma`), con la configuración del `.env` del transfer de la copia principal
(leída por `config/settings.py`, sin copiar nada). Script en el scratchpad de
la sesión, no versionado. Ninguna escritura, ningún `ejecutar`.

## 1. Cómo escribe hoy el transfer (código)

- `ejecutar` es **por obra** (una llamada por obra; no va en lote, F-055 D6).
  Una obra escribe en el parte de su obra y, si hay postventa, en el de la
  obra de postventa (que recibe líneas de varias llamadas).
- Orden de escritura (`registro_pipeline.py`, paso 10):
  1. Ediciones en su sitio (F-051): conservan `ide` y `pos`.
  2. **Inserciones de titulares**, ordenadas por `(ano, mes, registro_id)`.
  3. Inserciones de **incidencias** `CI*`/`CIZ` (por `(ano, mes, id)`).
  4. **Cierres** de racha del mes anterior (F-062), en el parte de M−1.
  5. Un `escribir` (lotes de 15). Después, en otra fase y tras releer,
     `EscrituraVinculados` (`registro_vinculados.py`) inserta los
     **vinculados** ordenados por `(ano, mes, registro_id, recurso_ide)`.
- `pos` de cada inserción: `max_pos(hmoide)` (`SELECT MAX(pos)`, una lectura
  por parte y fase) + `PASO_POS` (64) por línea, siempre **al final**.
- Resultado: en un parte, **primero todos los titulares, luego las
  incidencias y al final todos los vinculados**. Es el «por item» de la
  petición.
- El cliente ya lee las líneas del parte `ORDER BY hmores.pos`
  (`lineas_del_parte`, `lineas_de_partes`), y `stmt_editar_linea` no toca
  `pos` (regla-cero). Nada del transfer cambia nunca la `pos` de una línea.

## 2. Cómo ordena Sigrid (`hmores.pos`)

`sigrid_tablas.md`: `hmores.pos` «Posición», entero; sin índice ni unicidad.
No hay otro campo de orden en `hmores`. Pruebas, de los datos:

- **El orden de pantalla es `pos`.** En 37 partes de octubre de 2026 con
  líneas nuestras, todas las `pos` son distintas dentro de cada parte.
- **Sigrid añade al final con `MAX(pos)+64` e intercala con el punto medio.**
  Parte `hmoide` 2870969: Administración añadió una línea `KM` (sin
  `synckey`) en 576 = 512 + 64. Parte 2853327: una `CO` de Administración en
  **3168**, justo el medio entre 3136 y 3200.
- **Administración ya agrupa por persona a mano.** Parte 2870987 (obra de
  octubre, 41 líneas, 39 nuestras): los `ide` de nuestras líneas salen en el
  orden en que el transfer las insertó (titulares 413870-413883, vinculados
  413884-413908), pero sus `pos` hoy son 10, 21, 26, 31, 43, 44, 52, 61…:
  cada titular seguido de sus vinculados. El transfer nunca cambia `pos`, así
  que las movió una persona en la pantalla de Sigrid. Los 14 titulares quedan
  en **orden alfabético por nombre** (comprobado sin sacar nombres: compara
  la lista con su ordenada). Una `CIE` nuestra (fec 1 de octubre) quedó en
  160, entre el titular de su persona (155) y sus vinculados (168): se colocó
  por `pos`, no por fecha.
- **Alcance:** en octubre, **312 de 898** líneas nuestras (10 de 37 partes)
  tienen una `pos` que no es múltiplo de 64. En septiembre, 5 de 13. En
  noviembre, 9 de 9 (copia de un parte ya ordenado, abajo).
- Ejemplo «sin tocar», parte 2865278: 2 líneas diarias de Administración
  (192, 256), luego 3 titulares (320, 384, 448) y luego 7 vinculados (512 …
  896). Ese es el caso que molesta.
- Parte 2850324: titulares por `registro_id`, sin ordenar.

## 3. Partes copiados y líneas de otros sistemas

- **Copia de Administración.** Parte 2853327 (obra de octubre, 65 líneas):
  - 36 líneas diarias de `partes` (`synckey partes:…`, `HLGR`/`HEGR`) en
    64 … 2368.
  - Después, los bloques por persona (titular, vinculados y `KM`/`CO` de
    Administración), con `ide` consecutivos que mezclan nuestras y suyas.
  - Son las líneas al 0 % que copió Administración del mes anterior: el
    transfer las **editó en su sitio** (F-051) y conservaron su `pos`.
    Donde se edita, el orden por persona ya sale bien.
  - Lo nuevo de ese parte (un titular en 4032 y su vinculado en 4160) se
    insertó al final.
- **Parte de noviembre** 2874042 (67 líneas):
  - Arriba, nuestras líneas editadas sobre la copia, agrupadas por persona
    con `pos` irregulares (91, 116, 141…).
  - Debajo, 55 líneas diarias de Administración por fecha (10698 …), con
    `CIV`/`CIZ` intercalados.
- Las líneas ajenas (Administración sin `synckey`, `partes:`) tienen sus
  propias `pos`. **Agruparlas con las nuestras exige cambiar su `pos`**
  (renumerar líneas ajenas): fuera sin decisión expresa (D2).

## 4. ¿Se puede hacer?

- **Sí, para las líneas que el transfer inserta.** Basta con elegir su `pos`:
  - en bloques por persona;
  - detrás de la línea de esa persona si ya está en el parte (hay hueco: el
    paso es 64 y Sigrid intercala por punto medio);
  - si no hay hueco, al final.
  No exige tocar ninguna línea existente, nuestra o ajena.
- **No, sin `UPDATE` de `pos`, para lo ya escrito.** Las líneas de octubre ya
  insertadas «por item», y las ajenas, no se agrupan sin renumerar. Son D1
  y D2. Además, Administración ya reordenó a mano 10 partes de octubre.
- Ningún campo nuevo, ni del contrato api ↔ transfer ni de Sigrid. Solo
  cambia el transfer.

## 5. Obra de pruebas `0404` (para la MANUAL)

Partes de la 0404 (empresa 1, todos En registro):

| Periodo | `hmoide` | Líneas |
|---|---|---|
| 2032-01 | 2874009 (PT32/00001) | 2, restos de F-054 |
| 2032-03 | 2878280 | 0 |
| 2032-04 | 2878281 | 0 |
| 2026-10 | 2855815 | 4 |

No hay parte de 2032-05: el primer registro de ese mes lo crea (parte
vacío, caso «sin ancla»).
