# F-053 · Informe del implementer (`critico`) · 2026-12-04

**Estado: T1-T17 hechas en `feature/F-053-delegados-gastos-generales` (worktree
`porcentajes-f053`). Pasada 2: review 1. Pasada 3: O8 y la campaña (T17). Pasada 4:
review de evidencias (n.º 3, O-a, O-c). Quedan **7 equivalentes, pendientes de la
aceptación escrita del humano**. T18 es del líder; M1-M6, del humano (`progress/manual_F-053.md`).**
Ninguna escritura en Sigrid, ni lectura: no hizo falta ninguna.

## Hecho

Un delegado (`auxrestip.cod` en `DELEGADO_TIPOS`, hoy `99`) va al **parte de
delegación del año** (obra `GG`, `hmo.ano` A, «COSTE DELEGACI» en `con.res`, cualquier
mes); cada línea, con su obra, su mes y la partida de delegación de esa obra. Sin
parte del año, el preflight anuncia el alta y `ejecutar` lo crea (alta propia con
bloqueo, `hmo.mes` 12, `synckey porcentajes:delegacion:A`), relee y reintenta una vez.
Propuesta `delegacion`; nadie más elige ese parte (R22). Sin tipos, como antes (R2).

## Pasada 2 · cambios de la review 1 (`progress/review_F-053.md`)

- **B1 (`7e00279`)**: el vinculado de un delegado cuyo año da motivo (cerrado,
  ambiguo, sin obra) se omite en el paso 5 con ese motivo, también si su titular sale
  `ya_registrado`; `_ambitos` no crea ámbito para un año sin `ParteDestino`.
- **B2 (`2ff4eb0`)**: `INTEGRACION.md` §7: el parte se reconoce **solo por la marca**
  (renombrado, la obra entera sin registrar). Por `hmo.synckey`: decisión del humano.
- **B3 (`e15b7f0`)**: R23, opción 1: `lineas_por_synckey_del_periodo` con la marca lee por `h.ano/h.mes` y su obra.
- **B5 (`23a4b46`)**: `config_incompleta` exige la marca en los primeros `LARGO_RES_PARTE` (128) caracteres.
- **O1, O4 (`a98a532`)**: M1 cronometra las lecturas con y sin marca; M4, el «sin mensual» de diciembre en la 0404.
- **O2, no se mueve (`32bfec5`, motivo en el docstring)**. **O5 (`32bfec5`)**: fuera la línea en blanco del test de la api.

RED de la pasada 2 (desde `services/dedicacion-transfer`, test escrito antes):
```
$ .venv/Scripts/python.exe -m pytest tests/test_f053_pipeline.py -q --tb=line -p no:cacheprovider -k "r8_con_vinculados or r8_titular_ya"
E   AttributeError: 'str' object has no attribute 'obra_cod'     (x4, registro_pipeline.py:665)
4 failed, 42 deselected in 0.92s
$ … tests/test_f053_cliente.py -q --tb=line -p no:cacheprovider -k "r23_vinculados"
E   assert "((ISNULL(c.res, '') NOT LIKE ? AND m.ano = ? AND m.mes = ?) OR (…))" in 'SELECT … AND m.ano = ? AND m.mes = ? AND co.emp = ? AND h.synckey LIKE ? ORDER BY h.ide'
FAILED tests/test_f053_cliente.py::test_f053_r23_vinculados_registrados_por_el_mes_de_la_linea
1 failed, 1 passed, 19 deselected in 0.47s
$ … tests/test_f053_reglas.py tests/test_f053_cliente.py -q --tb=line -p no:cacheprovider -k "128 or r7_la_descripcion"
E   assert (None)
FAILED tests/test_f053_reglas.py::test_f053_r3_la_marca_en_los_primeros_128_caracteres
1 failed, 1 passed, 51 deselected in 2.03s
```

## Pasada 3 · O8 y T17 (campaña de mutación)

- **O8 (`58c0420`)**: el alta del parte de delegación recorta `desc` con
  `delegacion.LARGO_RES_PARTE`, la constante de la regla de arranque.
  `stmts_crear_parte` no se toca. RED (test escrito antes, con la constante a 40):
  ```
  $ … tests/test_f053_cliente.py -q --tb=line -p no:cacheprovider -k recorte_del_alta
  E   AssertionError: assert 128 == 40
  FAILED tests/test_f053_cliente.py::test_f053_r7_el_recorte_del_alta_es_el_de_la_regla_de_arranque
  1 failed, 21 deselected in 0.66s
  ```
- **T17**: `58c0420` → `177a111` → `4792ae6`, de 23 supervivientes a 8.
  - `test_f053_campana.py` mata 13; cada muerte, comprobada en una copia.
  - Un `ensure_ascii` inútil, fuera (`35bfb4a`). `906c78f` cubre `app.py`, que no tiene mutantes.
  - RM7 a mano, 6/6 ROJO. b2 salió VERDE la primera vez: lo caza la relectura tras el alta (`177a111`).

## Pasada 4 · review de evidencias (`progress/review_evidencias_F-053.md`)

- **N.º 3 (`:879`, `{"ide": 0}` → `1`) no era equivalente.** La acción omitida tras resolver su destino lleva esa partida, y
  `coberturas_de`/`cubierta` (F-054 D19) la leen. Lo mata `test_f053_r15_postventa_sin_definida_omitida_cubre_sus_partidas`
  (`00ae4b6`): `("omitir", "postventa", 0)` y `cubierta` de otra partida del recurso en POSTV2. En la copia, con el mutante:
  `assert ('omitir', 'postventa', 1) == (…, 0)`, 1 failed; con esa aserción relajada, `cubierta` da `assert False`.
- **Campaña 4 (`00ae4b6`)**: completa, porque O-c borra líneas de test. **107 muertos, 7 supervivientes**, los 7 equivalentes
  (1, 2 y 4-8 de antes), con su análisis releído (la producción no cambia desde `4792ae6`).
- **O-a**: RM7 (e), quitar `_omitir_sin_cuenta(v, r)`, sale ROJO, 1 failed (`r8_titular_ya_registrado…`); fila en la tabla.
- **O-c (`292b7a2`)**: el `SimpleNamespace` ya traía todo lo que lee `fase_preflight`. Se quita el `try/except`, y el test
  exige que la fase devuelva el preflight. Sin código de producción en toda la pasada.

## Commits (uno por tarea, `git log dev..HEAD`)

T1-T16: `2590d92` … `922bec4`, `938e011` (D19), `2dec1a8` MANUAL, `afaf51e` ruff · pasada 2: `7e00279` B1 ·
`23a4b46` B5 · `e15b7f0` B3 · `2ff4eb0` B2 · `a98a532` O1, O4 · `32bfec5` O5, O2 · pasada 3: `58c0420` O8 · `35bfb4a`,
`177a111`, `4792ae6`, `906c78f` T17 · pasada 4: `292b7a2` O-c · `00ae4b6` n.º 3 · más los informes.

## Ficheros

- transfer `config/settings.py`, `.env.example`: los seis ajustes y su validación.
- `domain/models/registro_models.py`: `HoraRecurso.tipo_cod`, `ParteSigrid.res`,
  `PartidaValida.caa_cod`, `LineaSigrid.obride/ano/mes`, `AccionLinea.delegado`,
  `AccionVinculado.delegado`, `destino "delegacion"` en `ParteDestino`.
- `application/services/delegacion.py` (nuevo, puro): tipo, parte, partida, motivos.
- `infrastructure/sigrid/sigrid_write_client.py`: `tipocod`, `res`, `caacod`,
  `obride/ano/mes` de línea, `partes_de_delegacion`, mensuales por la obra y el mes
  de la línea, `stmts_crear_parte_delegacion`. `stmts_crear_parte` intacta.
- `application/pipelines/registro_pipeline.py`: preflight (marca, partida, parte,
  ámbitos de identidad/capacidad, R22), `ejecutar` (alta y enrutado), `proponer`.
- `registro_vinculados.py`, `poner_a_cero.py`, `services/lecturas_lote.py`, `api/app.py`,
  `prueba_escritura_porcentajes.py` (fase `delegacion`, `--obra/--recurso/…`).
- api `application/registro_sigrid.py` (`delegacion` es método de propuesta);
  front `static/js/app.js` (rótulo «partida de delegación»).
- Docs: `docs/ARCHITECTURE.md` (regla 27 `#regla-delegacion` y 6 remisiones),
  `docs/INTEGRACION.md` (§1, §3, §7, §8), `README.md` del transfer.
- Tests nuevos: transfer `test_f053_{reglas,cliente,pipeline,propuesta,script}.py`,
  api `test_f053_metodo.py`, front `test_f053_rotulo.py`. Tocados: `test_f037_cliente_
  sigrid.py`, `test_f055_cliente_agrupado.py` (`con.res AS res`), `test_f037_pipeline.py`
  (`"res": None`), `test_f002_fuente_unica.py` (ancla).

## Decisiones de diseño e interpretaciones (para el reviewer)

- **D-a `destino`** sigue siendo `obra`/`postventa` (la obra de registro); el parte
  lo decide `a.delegado`. Así VAR, postventa, cuenta y `pos` no cambian.
- **D-b `AccionVinculado.delegado`**: no estaba en la lista del design §3; hace
  falta para enrutar el vinculado al parte de su titular (R17).
- **D-c T2 tocó `test_f037_pipeline.py`** («sin tocar ningún test»): su r15 compara
  `asdict` del parte; `ParteSigrid.res` (nulo) es aditivo: `"res": None` y nada más.
- **D-e R22 solo con F-053 encendida** (R2): apagada, `elegir_parte` ve todo.
- **D-f Sin obra `GG` en la empresa** ⇒ `MOTIVO_SIN_OBRA_DELEG` (omitida, sin alta).
- **D-g `poner_a_cero` en pruebas** acepta los partes de delegación de la obra de
  pruebas (los que crea M3), filtrados por la marca.
- **D-h `lineas_por_synckey_del_periodo`**: la pasada 1 no lo tocó; corregido en B3.
- **D-j `ParteSigrid` sin `synckey`**: el reconocimiento es solo por la marca (D2
  a); la `synckey` entra solo en la condición del alta, que la mira en SQL.
- **D-k T8-T12 en un commit** (comparten `_preflight`/`ejecutar`); el commit de T1
  importa `delegacion`, que nace en T3: no arranca solo, la rama sí.
- **D-l Vinculado de un delegado**: toma siempre la partida del titular (R17),
  aunque traiga elegida; sin partida del titular, `paride` 0 y el aviso.
- **D-m Delegado de postventa sin definida**: Regla C como el resto (R13), no el
  `MOTIVO_PV_SIN_DEFINIDA` de F-074.
- **D-n** Una acción omitida en el paso 5 (parte cerrado/ambiguo) puede salir
  `ya_registrado` en el 6 si su `synckey` ya está: idempotencia global (R19).
- **D-o** El `cod` previsto del alta de delegación y el de un alta normal pueden
  coincidir en el preflight; en `ejecutar` el segundo lo ve ocupado y reintenta (R6).
- **D-p** El test del rótulo vive en el front. **D-q** `--permitir-modo-real` en la
  fase `delegacion` significa «mira GG real»; la fase nunca escribe.
- **D19 (hallazgo en T16)**: el cierre de racha de M−1 (F-062 D14) elegía el En
  registro de mayor `ide`, y en GG de diciembre podía ser el de delegación. R22
  pide descartarlo: `_cierres_racha` filtra con `sin_partes_de_delegacion`. Test
  primero (traza abajo).

## Fase RED (trazas reales; desde `services/dedicacion-transfer` salvo T14)

Método: `git stash push -- <ficheros de producción>`, ejecutar, `stash pop`.

**T3** `.venv/Scripts/python.exe -m pytest tests/test_f053_reglas.py -q --tb=line -p no:cacheprovider`
```
E   ImportError: cannot import name 'delegacion' from 'application.services'
ERROR tests/test_f053_reglas.py
1 error in 1.58s
```
**T4-T6** `… tests/test_f053_cliente.py -q --tb=line -p no:cacheprovider`
```
E   AttributeError: 'ClienteSQL' object has no attribute 'stmts_crear_parte_delegacion'
FAILED tests/test_f053_cliente.py::test_f053_r6_alta_condicional_con_bloqueo_por_codigo_marca_y_synckey
17 failed, 2 passed in 0.56s
```
**T7-T12** `… tests/test_f053_pipeline.py -q --tb=line -p no:cacheprovider`
```
FAILED tests/test_f053_pipeline.py::test_f053_r1_marca_al_delegado_y_no_al_resto
FAILED tests/test_f053_pipeline.py::test_f053_r8_dos_partes_es_ambiguo
31 failed, 10 passed in 1.05s
```
(los 10 que pasan son los de R2 y R22 con F-053 apagada, que ya cumplía el código.)
**T13** `… tests/test_f053_propuesta.py -q --tb=line -p no:cacheprovider`
```
E   AssertionError: assert {'paride': 69...tegoria', ...} == {'paride': 69...egacion', ...}
7 failed, 1 passed in 0.70s
```
**T14** (api y front) `… tests/test_f053_metodo.py` / `tests/test_f053_rotulo.py`
```
FAILED tests/test_f053_metodo.py::test_f053_r14_delegacion_es_metodo_de_propuesta
E   assert 'delegacion: "partida de delegación",' in '// static/js/app.js\n…'
2 failed, 1 passed in 3.20s
```
**T15** `… tests/test_f053_script.py -q --tb=line -p no:cacheprovider`
```
FAILED tests/test_f053_script.py::test_f053_t15_delegacion_solo_lectura_y_parametrizada[True-False-0404]
11 failed, 1 passed in 1.03s
```
**D19** `… tests/test_f053_pipeline.py -q --tb=short -p no:cacheprovider -k cierre_de_racha`
```
E   AssertionError: assert ('escribir', 990) == ('escribir', 777)
FAILED tests/test_f053_pipeline.py::test_f053_r22_el_cierre_de_racha_no_cae_en_el_parte_de_delegacion
1 failed, 41 deselected, 1 warning in 3.19s
```

## Salida de `bash harness/init.sh`

Pasada 3, HEAD `f857866` (código final; después solo este informe), sin `[KO]`:
```
2344 passed, 47 skipped in 1233.31s (0:20:33)                 (suite raíz)
[OK] servicio api / front: pytest en verde (caché: sin cambios desde el verde de 18:22 / 18:25)
2259 passed, 2 warnings in 44.72s                              (transfer)
[OK] PUERTA COBERTURA: 98.2% de 487 líneas cambiadas cubiertas (478/487, umbral 90% (del nivel critico), nivel critico; diff desde 7229d404f8, merge-base con dev)
[OK] PUERTA TAMAÑO: F-053 dentro de los topes (requirements 150/150, design 239/250, impl 214/220, review 139/140)
[OK] PUERTA CARRIL: N/A · [OK] CAPA E2E: N/A (ningún servicio declara el bloque e2e)
ENTORNO LISTO. Puedes trabajar.
```
Avisos: F-071 `blocked` (ajena) y ruff 448 (441 en `dev`), +7 a propósito: 5 UP045
de `registro_models.py` (usa `Optional`), un B010 y un TRY004 (motivos en la pasada 2).

## Evidencias

| Evidencia | Valor real |
|---|---|
| Tests F-053 | **142 passed**: transfer 139 (`test_f053_*.py`, 17 de `campana`), api 2, front 1 |
| Suites (`init.sh`, pasada 3) | transfer **2259**, 44,72 s · api 1949 y front 824 (caché, sin cambios) · raíz 2344 (+47 skipped), 1233,31 s |
| Cobertura de las líneas cambiadas | **98,2 % (478/487)**, línea `PUERTA COBERTURA` |
| Mutación, campaña final (`00ae4b6`, completa) | 307 generados, 190 candidatos, 114 en muestra (semilla `20261030`): **107 muertos, 7 supervivientes, 0 timeouts**. 4 workers, 1096,5 s; base transfer 62-70 s, api 127,3 s; timeout 255 s |
| Mutación, campañas previas | `58c0420`: 92 / 23 · `177a111`: 105 / 9 · `4792ae6` (incremental): 106 / 8, el n.º 3 mal juzgado equivalente |
| Supervivientes | **7 equivalentes, pendientes de la aceptación escrita del humano** (`progress/mutacion_F-053.md`) |
| RM7 a mano | 7/7 en rojo (a, b1, b2, b3, c, d, e) |
| Capa e2e | N/A (`CAPA E2E: N/A`) |

## Pendiente

- **B2, decisión del humano**: reconocer también por `hmo.synckey` (no hecho).
- **Aceptación escrita del humano de los 7 equivalentes** (`mutacion_F-053.md`, «Supervivientes»), o la
  orden de cambiar el código (p. ej. quitar el `delegacion=True` del ámbito, n.º 2).
- **MANUAL M1-M6 (humano)**: comandos exactos y lo esperado en
  `progress/manual_F-053.md`. M3 escribe en la 0404: autorización expresa.
- **T18 (líder, al desplegar)**: `azure-apps/dedicacion.md` desde
  `docs/INTEGRACION.md` (§1, §3, §7, §8), commit aparte, sin push. `azure-apps` no
  se ha tocado. Aviso a `partes` (humano): su `estado_parte.py` elegiría el parte de
  delegación si algún día escribe en GG en diciembre (INTEGRACION §7).
- **Fuera de alcance**: mover lo ya registrado, el alta protegida de `partes`
  (`elegir_parte`, `stmts_crear_parte`: intactas), las copias de `partes`.
