<!-- progress/explore_F-084.md -->
# F-084 · Exploración (spec-author, 2026-12-11/12, solo lectura)

Todo leído con `POST /api/sql/read` (cliente del transfer, `.env` de la copia
principal sin tocarlo). Ninguna escritura, ni `preflight` ni `ejecutar`. Las
simulaciones corren en local con el código de la rama (`f1040c7`) y un
casador nuevo escrito fuera del repositorio (scratchpad de la sesión:
`nuevo.py`, `sim.py`, `simvin.py`, `simviaje.py`, `m2_manual.py`). Sin nombres
de personas: recursos por `ide` o código `MO/…`.

## 1. Código y copias

- `partida_matcher.py`, `text_match.py` y `partida_catalog.py` del transfer
  son **iguales**, salvo finales de línea, a los de
  `partes/services/partes-persistencia` (rama de `partes` del 2026-12-11).
  `partes-front` lleva otra copia igual de `partida_matcher.py` y la usa su
  selector (`interface_adapters/web/app.py`). Ningún test de `porcentajes`
  compara estas copias byte a byte (`test_f037_copias_partes.py` solo vigila
  `estado_parte.py` y `cuenta_analitica.py`).
- Usan `match_partida`: `resolver_normal` (titular, paso c) y
  `reglas_vinculados.puntuar` (vinculado, una hoja cada vez). `text_match` lo
  usan además `propuesta_partida`, `reglas_vinculados`, `partida_resolver` y
  `delegacion`, solo con `normalize` y `normalize_code`.
- La api guarda solo los métodos de su lista (`METODOS_PROPUESTA_VINCULADO`,
  fijada por `test_f068_r17_…`) y rotula con `TEXTOS_ORIGEN`, que
  `test_f089_r2_…` compara con `rotuloOrigen` de `app.js`.

## 2. El caso 0729 (noviembre de 2026)

Dos trabajadores con categoría «ING. INSTALACIONES», recursos `1619681`
(MO/0474) y `2481800` (MO/0685), los dos sin parte anterior en la obra. Hoy el
casamiento les propone `18.65` «INST. INTERIOR BAÑO …» (`auto_nombre`, por
«irán» del `tex`) y `02.01.31` «INST. PEQUEÑA RED DE EVACUACIÓN …»
(`auto_categoria`): **las dos de `CD`**. En Sigrid se escribieron `CI.01.17` y
`CI.01.16` (elegidas a mano), las dos «INGENIERO INSTALACIONES». Con D1+D2
solas, el primero pasa a `02.01.31`: sigue en `CD`. Hace falta D4 (`ING`).

No es solo la 0729: los dos tienen líneas en 24 obras en noviembre, y el
casamiento de hoy les da una partida de `CD` en **19** (casi todas
`auto_nombre`, por el `tex`). Lo tapa el parte anterior, que va antes; en una
obra nueva saldría. Con D4 su ámbito es solo `CI` (M1 de
`progress/manual_F-084.md`, lanzado con `dev`).

## 3. Medida: octubre y noviembre de 2026 (titulares)

- 1.966 líneas con `synckey` `porcentajes:` en partes de trabajo (898 + 1.068):
  645 de titular y 1.321 de vinculado. Ninguna en la 0404.
- Fuera `GG` (delegados), `POSTV2` y `VAR`: **466** líneas de obra normal
  (recurso × obra × mes). Se simula la propuesta con el historial de los meses
  **anteriores** al de la línea (ventana de 24), como cuando se calculó.
- **423** salen por parte anterior (F-084 no las toca). **43** llegan al
  casamiento o al último parte; hoy **31 de 43** coinciden con la partida que
  se escribió.

| Variante (sobre lo de hoy) | Cambian | A sin propuesta | Coinciden con lo escrito | Propuestas en `CD` |
|---|---|---|---|---|
| D1 + D2 | 1 | 0 | 31 | 2 (las dos de la 0729) |
| D1 + D2 + D4 (a) | 6 | 0 | 36 | 0 |
| + D5 (a) empate ⇒ sin propuesta | 14 | 10 | 30 | 0 |
| + D5 (b) iguales ⇒ código menor | 10 | 4 | **35** | 0 |
| D5 (a) con D3 (b), D6 (b) o D6 (c) | 14 / 15 / 14 | 10 / 11 / 10 | 30 | 0 |

Los cambios (D1 + D2 + D4 + D5 b), por obra, mes y categoría:

- `ADMVO OBRA` sin propuesta → `CI.01.05` «ADMINISTRATIVO DE OBRA»: 0726, 0727 y
  0728 (octubre), 0730 (noviembre). Las cuatro, la escrita.
- 0729 noviembre, los dos ingenieros: `18.65` y `02.01.31` → `CI.01.16` (D5 b,
  la de código menor de las dos «INGENIERO INSTALACIONES»). Uno coincide; el
  otro se escribió en `CI.01.17`.
- Empates de descripción distinta → sin propuesta: `JEFE PRODUCCION` en 0726
  y 0728 (cuatro hojas a 0,70: «JEFE DE GRUPO», «JEFE DE OBRA», «AYTE. JEFE
  DE OBRA», «RESPONSABLE DE PRODUCCIÓN»; hoy gana la primera, que coincide en
  la 0728 y no en la 0726), `JEFE PRODUCCION` en 0686 (cuatro «JEFE/A DE
  PRODUCCIÓN …» con nombre; la escrita era otra) y `ENCARGADO DE OBRA` en 0713
  (dos «ENCARGADO n …» con nombre; la escrita era la segunda).
- Con D5 (a), además, `CAPATAZ` en 0729 y 0730 y `ENCARGADO DE OBRA` en 0730
  (dos veces), cuyas hojas se llaman igual (`CI.01.08` y `CI.01.08_1`,
  `CI.01.03` y `CI.01.03_1`), pasan a sin propuesta: las cuatro coincidían.
- Con D4 (a), ninguna propuesta queda en `CD` (hoy, las dos de la 0729).

## 4. Viajes

- 19 recursos de tipo `VIAJE` («GASTOS VIAJES»), hora `VI`. **Los 19 tienen
  el campo «Recurso Asociado» vacío** (`conext.valn` 0): hoy ninguno es
  vinculado, así que en octubre y noviembre **no hay ninguna propuesta de viaje
  que cambie**. Cuenta de su hora: `CIIN10` en 12, `CICO20` en 6, ninguna en 1.
- En las 37 obras normales del periodo, la cuenta `CIIN10` está en «GASTOS
  ESTABLECIMIENTO» (`CI.2.10` o `CI.02.10`; dos hojas en 0692, 0693 y 0694):
  por eso el viaje caía ahí (`ci_tipo`) y en la 0694 no proponía nada.
- «VIAJES Y DESPLAZAMIENTOS» (o «… Y ALQUILER PISO»): 11 de 37 obras; 8 con
  una, 3 con dos: 0678 (`CI.4.20` y `CI.0.14`: decide el CI.4), 0692
  (`CI.04.20` y `CI.4.20`, las dos del CI.4: sin propuesta) y 0693 (fases
  `CI_F1`/`CI_F2`: sin propuesta). Su cuenta: `CICO20`, `CICO17` o ninguna.
  `CICO17` es también la de «GASTOS DESPLAZADOS» (0702, 0711, 0693) y
  «DESPLAZADOS»: por cuenta no se distinguen (D9).
- 0702, 0716, 0726 y 0694 no tienen partida de viajes: con la regla, la del
  trabajador.
- Hoja `CI*` que se llama solo «VEHICULOS»: una en 29 obras, varias en 8
  (`CI.03A.9` y `CI.03P.9`; en 0692 tres), ninguna del CI.4. Con la palabra
  hay muchas más que no valen: «TASAS DE SALIDAS DE VEHICULOS» (todas),
  «GASOIL VEHICULOS», «COMBUSTIBLE VEHICULOS», «REPARACION VEHICULO».

## 5. Vinculados (D7)

1.023 líneas de vinculado de octubre y noviembre cuyo titular va a `CI*` (otras 13
van con un titular fuera de `CI*` o sin línea suya en la obra). Paso de cuenta y nombre de F-068 (sin
historial): `ci_tipo` 887, `varias_ci` 64, `capitulo_ci4` 54, `auto_categoria`
8, `empate_nombre` 6, `auto_nombre` 4. Con D2 + D4 + D5: **0 cambios**. Sin
nombre (D7 c): 1 cambio, un `VP` de la 0686 que pasa de sin propuesta a
`CI.00.08` «VEHICULOS» cuando se escribió en `CI.03P.9`.

## 6. D11: el parte anterior por la última línea (2026-12-12)

Lecturas de Sigrid solo en lectura (`hmores` con `ide`, `fec` y `pos`, ventana
de 2024-10 a 2026-11, obras normales; sin `GG`, `POSTV2` ni `VAR`).

**Cuándo hay más de una partida en el mes.** Titulares: 5.141 líneas en 5.074
grupos recurso-obra-mes; solo 21 grupos tienen varias partidas, y en 19 todas
las líneas tienen la misma `fec` (el último día del mes: día 31 en 2.614
líneas, 30 en 2.028, 28 en 428). Los casos: fases duplicadas (`CI_F1.x` y
`CI_F2.x` en el mismo parte) y regularizaciones (un parte de junio con líneas
de `fec` de enero a abril, escritas después). Orden de las varias: `fec` e
`ide` coinciden en 20 de 21, `fec` y `pos` en 21, `ide` y `pos` en 20; la de
más `can` coincide con la de `fec` más reciente solo en 3 (en 11 hay empate de
`can`). Vinculados: 10.387 líneas, 58 grupos con varias, 55 con la misma
`fec`; `ide` y `pos` coinciden en 57.

**Sobre las 466 líneas de §3** (la regla de la rama simulada con cada variante;
«coinciden» = la propuesta es la partida escrita):

| Variante | Coinciden (de 466) | Paso 1 | Llegan al casamiento | Cambian frente a hoy |
|---|---|---|---|---|
| hoy (`dev`) | 453 | 423 | 43 | — |
| F-084 sin D11 (D1-D9 decididas) | 457 | 423 | 43 | 10, todas en el casamiento |
| D11 por mes + `fec` + `ide`, `can` > 0 (D12 a) | 457 | 423 | 43 | 10, ninguna en el paso 1 |
| D11 solo `ide` (D12 b) / solo `pos` (D12 c) | 457 | 423 | 43 | ídem |
| D11 con todas las líneas, también `can` ≤ 0 | 457 | 423 | 43 | ídem |
| D11 y, si es de baja, la anterior activa (D14 b) | 457 | 423 | 43 | ídem |
| D11 y también el paso 3 por la última (D13 b) | 457 | 423 | 43 | ídem |

D11 no cambia ninguna propuesta del paso 1 en octubre y noviembre: ninguno de
esos trabajadores tuvo, en su último mes en la obra, más de una partida. El
recuento de `dev` se repitió con el script de M1 (453 de 466 y 423).

**Vinculados** (historial de F-068 R2 con D11, 1.023 líneas de §5): el paso
propone en 898 antes y después, 0 cambios; coincide con lo escrito en 894.

**Lo que se propondría el mes siguiente** (el final del historial, todos los
pares recurso-obra): titulares, 712 pares, **4 cambian**: 2 de fases
(`CI_F1.01.19` → `CI_F2.01.19` y `CI_F1.01.02` → `CI_F2.01.02` en la 0693: la
`F2` se escribió después con algo menos de `can`) y 2 que solo tienen líneas a
0 o negativas (hoy proponen esa partida; con `can` > 0, nada). Otros 3 pares
tienen el último mes a 0 o negativo y D11 va al mes anterior: la misma
partida. Vinculados, 1.500 pares, **7 cambian**: 2 de fases (la 0693) y 5 con
solo líneas a 0. Entre `fec` + `ide`, `ide` y `pos`, 0 diferencias.

**Tests anteriores que caen con D11** (simulado en una copia del transfer en
el scratchpad, no en el repositorio; diff de fallos contra la copia sin
tocar): con «misma clave sin `ide` ⇒ no propone» caen 4
(`test_f050_r2_paso1_gana_la_de_mas_can_sumado_en_el_mes`,
`test_f050_r2_diferencias_por_debajo_de_la_millonesima_son_empate`,
`test_f050_r5_filas_barajadas_misma_propuesta`,
`test_f068_r2_gana_la_de_mas_can_sumado`); los de «empate» siguen pasando,
pero por el empate de clave de sus dobles sin `ide`, así que R20 los reescribe
también. Con «la última de la lista» caían además
`test_f055_r38_a_que_no_propone_pasa_a_c_no_a_b` y, por arrastre,
`test_f055_r21_cada_propuesta_da_lo_mismo_suelta_y_en_lote`: por eso design
§3.1 elige no proponer. Falta la SQL exacta de `test_f068_sql.py`, que cae al
añadir las columnas.

## 7. Lo que no se ha podido medir

- Propuestas reales de viaje: no hay ningún viaje vinculado (§4).
- Las propuestas `auto_*` ya guardadas en la base `dedicacion` (no se leyó
  PostgreSQL): con D10 (a) se quedan como están.
