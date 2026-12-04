# F-053 · Informe del implementer (`critico`) · 2026-12-04

**Estado: T1-T16 hechas y, en la pasada 2, los cambios de la review 1 (B1, B2,
B3, B5, O1, O2, O4, O5; B4 lo hizo el líder) en `feature/F-053-delegados-gastos-
generales` (worktree `porcentajes-f053`). T17 (mutación) espera a la pasada de
campaña; T18 es del líder; M1-M6 del humano (`progress/manual_F-053.md`).**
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
  ambiguo, sin obra) se omite en el paso 5 con ese motivo y sin cuenta, también si su
  titular sale `ya_registrado` (D-n, el `KeyError` de `por_ano`); `_ambitos` no crea
  ámbito para un año sin `ParteDestino`. Tests `test_f053_r8_con_vinculados_…` (3,
  preflight y `ejecutar` con `cli.escrito == []`) y `…_titular_ya_registrado_…`.
- **B2 (`2ff4eb0`)**: `INTEGRACION.md` §7 dice lo que hace el código: el parte se
  reconoce **solo por la marca**; renombrado el que creó el transfer, el preflight
  anuncia un alta cada vez y el registro falla con «no hay ninguno tras el alta»
  (la obra entera sin registrar). Reconocer también por `hmo.synckey` espera la
  decisión del humano: no hecho.
- **B3 (`e15b7f0`)**: R23, opción 1. `lineas_por_synckey_del_periodo` (traer de
  Sigrid, `vinculados_registrados`) con la marca lee las de un parte que la lleva
  por `h.ano/h.mes` y su obra, como `_mensuales_con_delegacion`; sin ella, el SQL
  de siempre. Tests `test_f053_r23_vinculados_registrados_…` (2). Regla 27,
  remisión de `#regla-traer-sigrid` e `INTEGRACION` §1 al día.
- **B5 (`23a4b46`)**: `config_incompleta` exige la marca en los primeros
  `LARGO_RES_PARTE` (128) caracteres de la descripción; `test_f053_r7_…_recorta…`
  usa una descripción válida y comprueba que la marca sobrevive al recorte.
  `.env.example` e `INTEGRACION` §3 lo dicen.
- **O1, O4 (`a98a532`)**: M1 mide las dos lecturas de traer de Sigrid de 11/2026
  con el SQL de `dev` y el de F-053, alternados, con umbral para parar; M4 explica
  que el parte de delegación de pruebas vive en 12/2026 de la 0404 y que allí las
  pruebas normales de diciembre saldrán «sin mensual», sin alta.
- **O2, no se mueve (`32bfec5`, motivo en el docstring)**: `config_incompleta`
  usa `es_parte_de_delegacion` (normalización y recorte). Llevarla a `config/`
  obliga a importar igual esa regla de `application` o a copiarla, y la copia es
  la divergencia que enseñan B2 y B5. `infrastructure/` ya importa de
  `application` (`cuenta_analitica`, `propuesta_partida`).
- **O5 (`32bfec5`)**: fuera la línea en blanco final del test de la api. **O3**: sin cambios.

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

## Commits (uno por tarea, `git log dev..HEAD`)

`2590d92` T1 · `10b9133` T2 · `e435378` T3 · `9e5dbb4` T4 · `2717360` T5 · `ee9b5ee`
T6 · `2ce18b6` T7 · `a8ea7e7` T8-T12 · `49b23ed` T13 · `0e6b0ae` T14 · `96e9702`
T15 · `922bec4` T16 · `938e011` T9 (cierre de racha, ver D19) · `2dec1a8` MANUAL ·
`afaf51e` ruff de lo nuevo · pasada 2: `7e00279` B1 · `23a4b46` B5 · `e15b7f0` B3 ·
`2ff4eb0` B2 · `a98a532` O1, O4 · `32bfec5` O5, O2.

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
- **D-d** El commit de T1 importa `delegacion`, que nace en T3: ese commit
  intermedio no arranca solo. La rama sí; no se reescribe historia.
- **D-e R22 solo con F-053 encendida** (R2): apagada, `elegir_parte` ve todo.
- **D-f Sin obra `GG` en la empresa** ⇒ `MOTIVO_SIN_OBRA_DELEG` (omitida, sin alta).
- **D-g `poner_a_cero` en pruebas** acepta los partes de delegación de la obra de
  pruebas (los que crea M3), filtrados por la marca.
- **D-h `lineas_por_synckey_del_periodo`**: en la pasada 1 no se tocó con un
  motivo falso (filtra por el periodo del parte, no es global). Corregido en B3.
- **D-i Lote «actualizados tras un alta»**: N/A, el lote solo lee; el alta va por `ejecutar`.
- **D-j `ParteSigrid` sin `synckey`**: el reconocimiento es solo por la marca (D2
  a); la `synckey` entra solo en la condición del alta, que la mira en SQL.
- **D-k T8-T12 en un commit**: comparten `_preflight`/`ejecutar` y sus tests se
  escribieron juntos; el test de T7 (lote) vive en `test_f053_pipeline.py`.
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
- **Entorno**: *junctions* no versionadas a los `.venv` de la copia principal; el
  `init.sh` de partida de la pasada 1 se paró a medias (sin resultado de base).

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

Pasada 2, HEAD `32bfec5` (código final; después solo este informe), sin `[KO]`:
```
2344 passed, 47 skipped in 1229.70s (0:20:29)                 (suite raíz)
1949 passed, 1 warning in 176.61s (0:02:56)                    (api)
[OK] servicio front: pytest en verde (caché: sin cambios desde el verde de 17:20)
2242 passed, 2 warnings in 45.73s                              (transfer)
[OK] PUERTA COBERTURA: 98.1% de 486 líneas cambiadas cubiertas (477/486, umbral 90% (del nivel critico), nivel critico; diff desde 7229d404f8, merge-base con dev)
[OK] PUERTA TAMAÑO: F-053 dentro de los topes (requirements 150/150, design 239/250, impl 206/220, review 133/140)
[OK] PUERTA CARRIL: N/A · [OK] CAPA E2E: N/A (ningún servicio declara el bloque e2e)
ENTORNO LISTO. Puedes trabajar.
```
Front por caché: no cambia desde la pasada 1 (824 passed, 128,56 s). Avisos: F-071
`blocked` (ajena) y ruff 448 (441 en `dev`): +7 a propósito, 5 UP045 de
`registro_models.py` (el fichero usa `Optional`), un B010 (`setattr` como sus cuatro
vecinos) y un TRY004 (`RuntimeError`: es un motivo, no un tipo).

## Evidencias

| Evidencia | Valor real |
|---|---|
| Tests F-053 | **124 passed**: transfer 121 (`test_f053_*.py`), api 2, front 1 |
| Suites (`init.sh`) | transfer **2242**, 45,73 s · api 1949, 176,61 s · front 824 · raíz 2344 (+47 skipped), 1229,70 s |
| Cobertura de las líneas cambiadas | **98,1 % (477/486)**, línea `PUERTA COBERTURA` |
| Mutación | **PENDIENTE de la pasada de campaña** (tras el APPROVED, por encargo) |
| Capa e2e | N/A (`CAPA E2E: N/A`) |

## Pendiente

- **B2, decisión del humano**: reconocer también por `hmo.synckey` (no hecho).
- **T17, pasada de campaña** (tras el APPROVED): `python -m harness.mutacion
  --feature F-053` y análisis de supervivientes. No lanzada (encargo).
- **MANUAL M1-M6 (humano)**: comandos exactos y lo esperado en
  `progress/manual_F-053.md`. M3 escribe en la 0404: autorización expresa.
- **T18 (líder, al desplegar)**: `azure-apps/dedicacion.md` desde
  `docs/INTEGRACION.md` (§1, §3, §7, §8), commit aparte, sin push. `azure-apps` no
  se ha tocado. Aviso a `partes` (humano): su `estado_parte.py` elegiría el parte de
  delegación si algún día escribe en GG en diciembre (INTEGRACION §7).
- **Fuera de alcance**: mover lo ya registrado, el alta protegida de `partes`
  (`elegir_parte`, `stmts_crear_parte`: intactas), las copias de `partes`.
