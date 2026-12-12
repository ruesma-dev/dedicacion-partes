<!-- specs/F-084-casado-partida-por-nombre/requirements.md -->
# F-084 · Partida propuesta: la última del parte anterior; casado exacto, solo `res`, abreviaturas, empates y viajes

Rigor **`critico`** (design §0): decide la partida que se escribe en Sigrid.
Toca **`dedicacion-transfer`** (regla y la lectura del historial) y **dos
tablas de rótulos** de la api y del front (design §1). Origen: dos correos de
Administración del 2026-12-03 (la 0729 y los viajes). Medida:
`progress/explore_F-084.md`.

**Decidido por el humano**: D1 y D2 el 2026-12-03; D3-D14 el 2026-12-12
(citas en design §8). No queda ninguna abierta.

Glosario. **Casamiento**: el paso (2) de `#regla-partida` (`resolver_normal` →
`match_partida`). **Casar por nombre**: salir `auto_nombre`. **`res`**: la
descripción corta de la partida; **`tex`**: su texto largo. **Clave**: con la
que el casador ordena las hojas (puntuación, rol exacto, puntuación de rol,
aciertos de nombre). **Viaje**: vinculado de tipo `VIAJE` (`auxrestip.cod`).

## 1. El parte anterior: la última línea (`propuesta_partida.py`)

- **R24.** `[D11, D12]` El paso (1) debe proponer la partida de la **última**
  línea `M*` con `can` > 0 del recurso en esa obra, en la ventana: la del mes
  más reciente; en él, la de `fec` más reciente; a igual `fec`, la de mayor
  `ide` (la última escrita). Ya no suma `can`. Misma clave en partidas
  distintas (solo sin `ide`, en dobles): no propone, nunca «la primera». El
  casamiento solo actúa si no hay ninguna línea así en la obra. (capa: unit)
- **R25.** `[D14]` SI la partida de esa línea ya no es hoja activa, ENTONCES el
  paso (1) no debe proponer y sigue el casamiento, como hoy. (capa: unit)
- **R26.** El origen debe seguir siendo «parte P · MM/AAAA · obra O», con las
  líneas de ese mes y esa partida. (capa: unit)
- **R27.** `[D13]` El historial del vinculado (F-068 R2) debe usar la misma
  función, solo con sus líneas `CI*`. El paso (3) «último parte» no cambia:
  más `can` del último mes y, en empate, no propone. (capa: unit)
- **R28.** `historial_partidas` y `historial_de_vinculados` deben leer además
  `h.ide` y `h.fec`, en la misma lectura, con los mismos filtros, lotes y
  parámetros; `LineaHistorial` gana `hide` y `fec`. (capa: unit)

## 2. El nombre (`partida_matcher.py`)

- **R1.** `[D1]` El casador debe comparar primero el nombre **exacto**: una
  palabra suya de 4 letras o más, normalizada (sin acentos ni signos, en
  minúsculas), cuenta si es **igual** a una palabra de `res`. Sin plegado,
  sin distancia de edición y sin prefijos. (capa: unit)
- **R2.** `[D1, D3]` CUANDO en la pasada exacta ninguna hoja case por nombre,
  el sistema debe repetir el casamiento con la tolerancia fonética de hoy
  (plegado, distancia ≤ 1, prefijo de 4 letras). Si en la exacta casa alguna,
  la fonética no se hace. (capa: unit)
- **R3.** `[D2]` En las dos pasadas el nombre se debe comparar **solo** con
  `res`, nunca con `tex`, también con `res` vacío (entonces no casa). (capa:
  unit)
- **R4.** `[D6]` El casado de la **categoría** con el rol no debe cambiar,
  salvo R5: rol = `res` hasta el primer paréntesis (o `tex` si `res` está
  vacío), plegado, distancia ≤ 1, prefijo de 4 letras, umbral 0,50. Una sola
  palabra casada por prefijo sigue bastando. (capa: unit)

## 3. Abreviaturas de categoría

- **R5.** `[D4]` El casador debe leer `ING` como `INGENIERO`, `ADMVO` como
  `ADMINISTRATIVO` y `AYTE` como `AYUDANTE`, con o sin punto, en la categoría
  y en el rol de la partida. Lista cerrada, en `partida_matcher.py`. (capa:
  unit)
- **R6.** `[D4]` `ambito_categoria` debe usar esas palabras: «ING.
  INSTALACIONES» y «ADMVO OBRA» buscan solo en `CI`, y sin propuesta el
  selector sale en CI. (capa: unit)

## 4. Empates del casamiento

- **R7.** `[D5]` SI varias hojas empatan en la mejor clave y sus `res`
  normalizadas no son todas iguales, ENTONCES el casamiento no debe proponer y
  pasa al último parte. Nunca «la primera del presupuesto». (capa: unit)
- **R8.** `[D5]` CUANDO todas las empatadas tienen la misma `res` normalizada
  (`CI.01.08` y `CI.01.08_1`, «CAPATAZ»; o ninguna la tiene), el sistema debe proponer la de
  código menor en orden natural (`clave_orden_codigo`) y, a igual código, la
  de menor `ide`, sea cual sea su orden en el presupuesto. (capa: unit)
- **R9.** El caso de la 0729 debe tener un test con un presupuesto inventado:
  categoría «ING. INSTALACIONES», nombre de pila de 4 letras que casa
  fonéticamente con «irán» del `tex` de partidas de `CD`, partidas «INST. …»
  y `CI.01.16` y `CI.01.17` «INGENIERO INSTALACIONES». Hoy propone una de
  `CD`; con F-084, `CI.01.16`. (capa: unit)
- **R10.** El orden parte anterior → casamiento → último parte (F-055 R38) no
  debe cambiar; tras un empate de R7 decide el último parte. (capa: unit)

## 5. Vinculados y viajes (`reglas_vinculados.py`)

- **R11.** `[D7]` El casado por nombre del vinculado debe seguir como en F-068
  (categoría = tipo, nombre = descripción del recurso, hoja a hoja), con R3 y
  R5. (capa: unit)
- **R12.** `[D8, D9]` CUANDO un viaje no tiene elegida, su titular va a una
  partida `CI*` de obra normal y su historial no propone, el sistema debe
  proponerle la **partida de viajes**: la única hoja activa `CI*` cuya `res`
  tiene la palabra `VIAJE` o `VIAJES`. Método `viaje`, origen «partida de
  viajes». (capa: unit)
- **R13.** SI hay varias, ENTONCES la única del capítulo CI.4
  (`desempate_ci4`); si no, sin propuesta, motivo `varias_viajes`. (capa: unit)
- **R14.** SI la obra no tiene partida de viajes, ENTONCES la **del titular**,
  método `viaje`, origen «la del trabajador». (capa: unit)
- **R15.** SI tampoco el titular tiene partida, ENTONCES la **de vehículos**:
  la única hoja activa `CI*` cuya `res` normalizada es `VEHICULO` o
  `VEHICULOS` (varias: la única del CI.4); origen «vehículos». Si no, sin
  propuesta, motivo `sin_viaje`. (capa: unit)
- **R16.** Un viaje nunca debe pasar por su cuenta (`ci_tipo`), el nombre ni el
  CI.4 de F-068: `CIIN10` no lleva a «GASTOS ESTABLECIMIENTO» y «GASTOS
  DESPLAZADOS» no es de viajes. Postventa, VAR y titular en partida no `CI*`:
  con el titular (F-044 R17). (capa: unit)
- **R17.** Al registrar, la propuesta guardada `viaje` debe contar como propia
  (`METODOS_PROPUESTA_PROPIA`): se valida por `ide` y se escribe tal cual, o
  se omite nombrándola. (capa: unit)
- **R18.** La api debe guardar el método `viaje`
  (`METODOS_PROPUESTA_VINCULADO`) y rotularlo «regla de viajes»
  (`TEXTOS_ORIGEN`); el front, igual (`rotuloOrigen`). Los motivos nuevos, en
  palabras, caben en los 300 de `sigrid_motivo`. (capa: unit)

## 6. Lo que no cambia

- **R19.** `text_match.py` y `partida_catalog.py` deben quedar byte a byte
  como en `dev` (`f1040c7`). (capa: unit)
- **R20.** Postventa, VAR, delegados (F-053), la validación por `ide` y el
  contrato api ↔ transfer (salvo el valor `viaje`) no deben cambiar. Cambian
  **solo** estos tests anteriores, por D11 y D8, decisiones expresas del
  humano: en `test_f050_propuesta.py`,
  `test_f050_r2_paso1_gana_la_de_mas_can_sumado_en_el_mes`,
  `test_f050_r2_paso1_empate_no_propone_nunca_la_primera`,
  `test_f050_r2_paso1_empate_por_redondeo_tambien_es_empate` y
  `test_f050_r2_diferencias_por_debajo_de_la_millonesima_son_empate` y
  `test_f050_r5_filas_barajadas_misma_propuesta` (sus filas ganan `hide`); en
  `test_f068_reglas.py`, `test_f068_r2_gana_la_de_mas_can_sumado` y
  `test_f068_r2_empate_no_propone`; en `test_f068_sql.py`,
  `test_f068_r11_sql_exacta_y_parametros` y `test_f068_r11_lotes_de_recursos`
  (solo su constante `SQL`; añadido por el humano el 2026-12-12, «ok»); en la
  api, `test_f068_r17_metodos_de_propuesta_de_subfila`. Ni los de mapeo
  (`FILA_SIGRID`) ni `test_f055_r38_a_que_no_propone_pasa_a_c_no_a_b`. Si otro
  lo pide, PARA y se pregunta. (capa: unit)

## 7. Documentación y verificación

- **R21.** `docs/ARCHITECTURE.md` debe decir en `#regla-partida` el paso (1) y
  el casamiento nuevos y en `#regla-vinculado` el historial y los viajes, con
  fecha y spec; la cabecera de `partida_matcher.py`, que no es copia literal
  de `partes` desde F-084. (capa: unit)
- **R22.** Con el código de la rama y lecturas de Sigrid, los dos «ING.
  INSTALACIONES» de la 0729 no deben recibir partida de `CD`, y el recuento de
  octubre y noviembre debe dar lo de `explore` §3 y §6. (capa: MANUAL, solo
  lectura, `progress/manual_F-084.md` M1-M2)
- R23 se retiró con D10 (a): las propuestas guardadas no se tocan.

## 8. Fuera de alcance

- La copia de `partes` (el mismo fallo): aviso del líder al cerrar (T12).
- Vincular los `VIAJE` en Sigrid (los 19 tienen el campo vacío): Administración.
- Recalcular las propuestas ya guardadas (D10 a) y el paso (3) (D13 a).
