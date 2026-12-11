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

## 6. Lo que no se ha podido medir

- Cuántas propuestas `auto_*` hay **guardadas** hoy en la base `dedicacion`
  (periodos abiertos, sin elegida): no se ha leído PostgreSQL. M3 empieza por
  ese recuento.
- Propuestas reales de viaje: no hay ningún viaje vinculado (§4).
