<!-- progress/review_F-053.md -->
Revisión incremental desde bc28b1f (pasada 3, delta de D2 bis) · delta `bc28b1f..dd10bd9` (código final `57f9c56`); spec de D2 bis (`bc28b1f`) leída como referencia

# F-053 · Review principal

**Veredicto: APPROVED** (pasada 3, sobre HEAD `dd10bd9`). D2 bis está bien llevado al código: el parte de
delegación se reconoce por la marca **o** por la `synckey` del alta de su año en todos los caminos que lo
reconocen o lo evitan (R5, R8, R22, R23, `poner_a_cero` y el script). El `RuntimeError` de B2 ya no se da.
Ninguna regresión fuera de F-053. Pendiente del humano: la aceptación escrita de los 4 equivalentes.

**Historia:** pasada 1 CHANGES_REQUESTED (B1-B5, ciclo 1 de 2); pasada 2 APPROVED (`8bc61b5`); evidencias
APPROVED (`c58e8d7`); el 2026-12-05 el humano decidió D2 bis (a) y la spec se actualizó en `bc28b1f`
(glosario l. 30-33, R7 l. 66-67, design §9 l. 191: los tres dicen lo mismo). Lo anterior a `bc28b1f`, aprobado.

**Nivel de rigor:** `critico` (declarado en `features.json`): fase RED, cobertura ≥ 90 % de lo cambiado, mutación
(uno por línea, 60 % de candidatos en [100, 300]) con 0 supervivientes sin aceptación escrita del humano, MANUAL
con comando exacto. La campaña la juzga el reviewer de evidencias; aquí solo digo si está bien medida.

**Qué ejecuté:** `ARNES_SIN_CACHE=1 bash harness/init.sh` en el worktree, HEAD `dd10bd9`: **exit 0, ningún `[KO]`, ninguna suite por caché**: raíz 2344 passed / 47 skipped (912,1 s), api 1949, front 824, transfer **2277** (66,0 s).
Pruebas propias **fuera del árbol** (scratchpad, `--confcutdir`), con el `ClienteF053` del implementer:
las 11 de las pasadas 1 y 2 y 3 nuevas, **14/14 en verde**. La reproducción de B2 (parte creado por el transfer y
renombrado), reescrita con la `synckey` real del `hmo`: el preflight lo da por existente, sin aviso de alta, y
`ejecutar` escribe en él sin `INSERT INTO con`. Barrido de secretos del delta (`password|secret|token|api_key|
AccountKey|Server=|Pwd=`, IPv4, GUID, correos): nada. Ningún `print` nuevo fuera del script. `git status` limpio.

## Lo que pidió el líder

- **Marca o `synckey`.** `delegacion.es_de_delegacion(p, marca, ano)` (l. 122-128): marca en `con.res` **o**
  `hmo.synckey` == `porcentajes:delegacion:{ano}`. En SQL, `_ES_DELEG` (`sigrid_write_client.py:88-93`): `LIKE ?`
  **o** `ISNULL(m.synckey,'') = ? + CAST(m.ano AS VARCHAR(4))`. Las tres lecturas de partes (`partes_del_periodo`,
  `partes_de_periodos`, `partes_de_delegacion`) traen `hmo.synckey`, y `_parte` (l. 722, el único constructor de
  `ParteSigrid` en producción) la recorta. El script la lee en su `SELECT`.
- **El renombrado que creó el transfer ya no da el `RuntimeError` de B2.** Test
  `d2bis_renombrado_sin_alta_y_ejecutar_escribe_en_el` y mi reproducción. Renombrado **y cerrado**: `parte_cerrado`,
  sin alta y sin escribir (mía). Lote con el renombrado: se reconoce sin alta (mía).
- **`PT26/00109` (solo marca) sigue igual.** `d2bis_el_109_se_sigue_reconociendo_por_la_marca` (`synckey` None),
  y todos los `test_f053_*` de antes en verde con el 109.
- **Ambigüedad.** Uno por marca y otro por `synckey` del mismo año: `MOTIVO_PARTE_AMBIGUO` con los dos códigos
  (`d2bis_uno_por_marca_y_otro_por_synckey_es_ambiguo`).
- **La `synckey` de otro año no cuenta.** En Python, la de 2026 no vale para 2027, ni para el destino ni para
  R22 (`d2bis_la_synckey_de_otro_ano_no_cuenta`). En SQL se compara con el año **del propio parte** (`m.ano`). Un
  prefijo suelto (`porcentajes:delegacion:`) o una `synckey` de incidencia no lo reconocen (mía).
- **Condición del alta y relectura.** El `NOT EXISTS` ya miraba `synckey` (sin cambios; `h.ano = ?`, la del año
  del alta). La relectura usa `parte_de_delegacion` y ahora lo ve aunque lo renombren entre el alta y la relectura
  (`d2bis_alta_tras_la_lectura_lo_reconoce_por_la_synckey`). El doble del alta reproduce la condición real (marca
  **o** `synckey`, misma obra y año) y pone la `synckey` al parte que crea.
- **R22 por `synckey`, en todos los caminos.** `_leer_periodo` (l. 441, 445) sirve a `parte_normal`, a la
  relectura del alta normal (`_parte_del_periodo`, l. 453) y, en el lote, a los partes que sirve
  `LecturasDelLote` desde `partes_de_periodos` (con `synckey`); `_cierres_racha` (l. 543, `ano=k[1]` de
  `(obride, ano, mes)`); R23 en las dos lecturas con `_PERIODO_DELEG`. Tests: `d2bis_r22_en_gg_diciembre_…`,
  `d2bis_el_cierre_de_racha_no_cae_en_el_renombrado`, `d2bis_r23_*` (2), `poner_a_cero` en pruebas. Lote con
  una línea normal de GG en diciembre y el renombrado como único En registro: omitida «sin mensual» (mía).
  `elegir_parte` solo se llama en l. 453 y l. 1057, las dos con lo de `_leer_periodo`.
- **SQL parametrizado.** La marca y el prefijo de la `synckey` van como `?` (`_params_deleg`); `_ES_DELEG` y
  `_PERIODO_DELEG` son constantes del módulo, sin datos. `_marcas(sql) == len(params)` en los tests: 14 en las
  mensuales y 13 en los vinculados registrados.
- **`stmts_crear_parte` y las copias de `partes`.** Sin cambios frente a `dev`. `stmts_crear_parte` es idéntica
  (58 líneas, comparada función a función). `estado_parte.py` (`elegir_parte`), `cuenta_analitica.py`,
  `partida_catalog.py`, `partida_matcher.py` y `text_match.py` tienen `git diff` vacío desde la base de la rama.

## Tests existentes tocados (informe contra diff)

El informe dice «ajustados los de SQL y firmas» y los nombra en «Ficheros». El diff coincide, y **todo es
aditivo o más estricto, nada se afloja**:
- `test_f037_cliente_sigrid`, `test_f055_cliente_agrupado`: `hmo.synckey AS synckey` en el `SELECT` esperado.
- `test_f037_pipeline` (r15): `"synckey": None` en `del_periodo`. El contrato crece como con `res` en D2. Ni la api
  ni el front leen `del_periodo`.
- `test_f053_cliente`: el fragmento `ES_DELEG` y sus dos parámetros (`D`); de 10 a 14 marcas.
- `test_f053_reglas`: `ano=` en `sin_partes…` y `solo_delegacion…`.
- `test_f053_script`: el rótulo nuevo.
- `test_f053_pipeline`: el doble del alta, como el SQL real.
- `test_f053_campana`: la aserción de la l. 176-178 se aprieta (`Parte 2026/12:`), no se afloja.

## La campaña (solo la medida, RM1)

Bien medida. La 6 es completa (rama desde `7229d40`), con «SHA de HEAD medido» `57f9c56a…` = código final:
`git diff 57f9c56..dd10bd9 -- services docs specs` vacío. Tiene línea base, 0 sin veredicto y 117 evaluados de 313
(dentro de [100, 300]). Ninguno de los 4 supervivientes cae en el código de D2 bis (`registro_pipeline.py:612`,
`:674`, `:1647`, `sigrid_write_client.py:568`). El resto, al reviewer de evidencias.

## Pendiente con dueño (no es defecto)

- **Aceptación escrita de los 4 equivalentes · dueño: el humano** (en la PARADA 2; antes eran 7).
- **Que Administración no quite «COSTE DELEGACI» de `PT26/00109` · dueño: el humano** (M4, ya acotado a ese parte).

## Observaciones (no bloquean)

- **O9 · La concatenación `? + CAST(m.ano AS VARCHAR(4))` solo la ejecuta de verdad M1.** Es la primera de este
  tipo en el cliente. Es T-SQL válido (`sigrid-api` usa pyodbc y el `str` va como `nvarchar`), pero los tests solo
  comparan el texto. Su primera ejecución real es M1 (solo lectura), que lanza las dos lecturas con la marca.
  Añadir al «Esperado» de M1 una línea: si cualquiera de las dos lecturas falla, **parar** antes de desplegar.

## Checkpoints (delta; lo no tocado, como en las pasadas 1 y 2)

**C1** [x] `ARNES_SIN_CACHE=1 bash harness/init.sh` exit 0, «ENTORNO LISTO», sin «(caché: …)»; `PUERTA TAMAÑO` en verde.
**C2** [x] Una activa (F-053, `in_review`). [x] Rama `feature/F-053-delegados-gastos-generales`. [x] `current.md`
l. 6 describe la review del delta y el pendiente del humano. [x] `features.json`: solo `in_progress` → `in_review`.
**C3** [x] Hexagonal: la regla, en `delegacion.py` (puro); el SQL, en `infrastructure/`; el modelo gana un campo
opcional. [x] Sin ficheros nuevos de producción; `test_f053_d2bis.py` lleva su ruta en la primera línea. [x] Sin
`print` de depuración, TODO ni secretos. [x] SQL parametrizado (arriba).
**C3 bis** N/A: no toca `docs/referencia/`. **C4 ter** N/A: sin `harness/rutas_sensibles.json`.
**C3 ter** [x] D2 bis atribuida con fecha y origen (humano, 2026-12-05, «ok» a la (a); design §9, current l. 6).
**C3 quater** Pendiente de T18 (el líder, al desplegar). Su fuente, `INTEGRACION.md` §1 y §7, es fiel: el §7
describe el renombrado del propio («no pasa nada») y el del 109 (alta de otro, «el primero conserva las suyas»).
**C4** [x] R1-R29 trazables y en verde (tabla); R7 ahora con la `synckey`. [x] Sin red ni BBDD. [x] MANUAL
M1-M6 en «⚠» y en `manual_F-053.md`; M1 y M4 al día con D2 bis (O9). [x] Dobles: el del alta mira la `synckey`
como el SQL real; ningún método nuevo.
**C4 bis** [x] `critico`. [x] RED real de D2 bis en «Pasada 5» (11 failed: el renombrado anuncia alta, la
relectura no lo ve y `sin_partes…` no acepta `ano`; más el del script). [x] Cobertura: `[OK] PUERTA COBERTURA: 98.2% de 492 líneas cambiadas cubiertas (483/492, umbral 90%)`. Mutación
(RM1-RM7), supervivientes y su aceptación: al reviewer de evidencias; capa e2e N/A (ningún servicio declara el
bloque e2e). [x] Ningún N/A sin motivo.
**C5** [x] `tasks.md` sin cambios en el delta. [x] Sin temporales; `git status` limpio. [x] `in_review`.

## Trazabilidad (requisito → test, en verde)

| R | Test | R | Test |
|---|---|---|---|
| R1 | `reglas::r1_*`, `cliente::r1_*`, `pipeline::r1_marca…` | R14 | `api::r14_*`, `front::r14_rotulo…` |
| R2 | `pipeline::r2_*`, `propuesta::r2_*`, `pipeline::r22_sin_tipos…` | R15 | `pipeline::r15_*` (4) |
| R3 | `reglas::r3_*`, `r3_la_marca_en_los_primeros_128…` | R16 | `pipeline::r4_r16_…`, `r16_pos_por_regla_orden…` |
| R4 | `pipeline::r4_r16_la_linea_va_al_parte_de_delegacion…` | R17 | `pipeline::r17_*` (3) |
| R5 | `pipeline::r5_*`, `cliente::r5_alta_*` | R18 | `pipeline::r18_nunca_delete…` |
| R6 | `pipeline::r6_*` (4), `cliente::r6_*` | R19 | `pipeline::r19_ya_registrada…` |
| R7 | `reglas::r7_*`, `cliente::r7_…`, `d2bis::*renombrado*`, `d2bis::*synckey*` (D2 bis) | R20 | `cliente::r20_…`, `pipeline::r20_*` |
| R8 | `reglas::r8_*`, `pipeline::r8_*` (con vinculados), `d2bis::…es_ambiguo` | R21 | `pipeline::r21_*` (3) |
| R9 | `cliente::r9_*`, `pipeline::r9_*` (petición y lote) | R22 | `reglas::r22_*`, `pipeline::r22_*`, `d2bis::*r22*`, `campana::…cierre_de_racha…` |
| R10-R11 | `reglas::r11_*`, `propuesta::r10_*`, `r11_*` | R23 | `cliente::r23_*`, `d2bis::r23_*` (2) |
| R12 | `reglas::r12_…`, `cliente::r12_…`, `pipeline::r12_*` | R24 | `pipeline::r24_…` |
| R13 | `pipeline::r13_sin_definida…` | R25 | `pipeline::r25_…`, `d2bis::poner_a_cero_en_pruebas…` |

R26: `test_f002_fuente_unica`. R27 = T18. R28-R29 = MANUAL (M2-M5).

**Propuesta de protocolo (no aplicada):** cuando una feature reconoce una entidad por **dos** criterios
(aquí marca **o** `synckey`), el reviewer hace `grep` del criterio antiguo (`es_parte_de_delegacion(` y
`c.res … LIKE`) y comprueba que **no queda ningún llamador** con un solo criterio. Aquí no quedaba ninguno: solo
lo usan `es_de_delegacion` y `config_incompleta`, que no reconoce partes.
