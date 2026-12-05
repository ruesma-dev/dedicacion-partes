# F-053 · Informe del implementer (`critico`) · 2026-12-05

**Estado: T1-T17 hechas en `feature/F-053-delegados-gastos-generales` (worktree
`porcentajes-f053`). Pasadas: 2, review 1; 3, O8 y campaña (T17); 4, review de evidencias; 5, **D2 bis**
(reconocer también por `hmo.synckey`). Quedan **4 equivalentes, pendientes de la aceptación escrita
del humano**. T18 es del líder; M1-M6, del humano (`progress/manual_F-053.md`).**
Ninguna escritura en Sigrid, ni lectura: no hizo falta ninguna.

## Hecho

Un delegado (`auxrestip.cod` en `DELEGADO_TIPOS`, hoy `99`) va al **parte de
delegación del año** (obra `GG`, `hmo.ano` A, «COSTE DELEGACI» en `con.res`, cualquier
mes); cada línea, con su obra, su mes y la partida de delegación de esa obra. Sin
parte del año, el preflight anuncia el alta y `ejecutar` lo crea (alta propia con
bloqueo, `hmo.mes` 12, `synckey porcentajes:delegacion:A`), relee y reintenta una vez.
Propuesta `delegacion`; nadie más elige ese parte (R22). Sin tipos, como antes (R2).

## Pasada 2 · cambios de la review 1 (`progress/review_F-053.md`)

- **B1 (`7e00279`)**: el vinculado de un delegado cuyo año da motivo se omite en el paso 5, también con su titular
  `ya_registrado`. **B2 (`2ff4eb0`)**: `INTEGRACION` §7 (superado por D2 bis, pasada 5). **B3 (`e15b7f0`)**: R23 para
  los vinculados ya registrados. **B5 (`23a4b46`)**: la marca, en los primeros 128 caracteres. **O1, O4 (`a98a532`)**:
  M1 cronometra; M4 explica diciembre en la 0404. **O2** no se mueve, **O5** hecho (`32bfec5`).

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
- **T17**: `58c0420` → `177a111` → `4792ae6`, de 23 supervivientes a 8; `test_f053_campana.py` mata 13 (cada
  muerte, comprobada en una copia). RM7 6/6 ROJO; b2 salió VERDE la 1.ª vez: lo caza la relectura tras el alta.

## Pasada 4 · review de evidencias (`progress/review_evidencias_F-053.md`)

- **N.º 3 (`:879`) no era equivalente** (D19 de F-054: lo lee `cubierta` de la acción omitida): lo mata
  `…postventa_sin_definida_omitida_cubre_sus_partidas` (`00ae4b6`). Campaña 4 (`00ae4b6`): 107 / 7.
  **O-a**: RM7 (e) ROJO. **O-c (`292b7a2`)**: fuera el `try/except` del test del preflight del script.

## Pasada 5 · D2 bis (humano, 2026-12-05: opción a; spec en `bc28b1f`)

- **`c065819`**: `delegacion.es_de_delegacion(p, marca, ano)`: marca en `con.res` **o** `hmo.synckey` ==
  `porcentajes:delegacion:{ano}` (la de otro año no cuenta). La usan `parte_de_delegacion`,
  `sin_partes_de_delegacion` y `solo_delegacion_en_registro` (estas dos, con `ano`), `poner_a_cero` y la fase
  `delegacion` del script. `ParteSigrid.synckey` (opcional) y `hmo.synckey AS synckey` en `partes_del_periodo`,
  `partes_de_periodos` y `partes_de_delegacion`. R23: `_ES_DELEG` (marca **o** `m.synckey = ? + CAST(m.ano …)`),
  parametrizado, en `_mensuales_con_delegacion` y `lineas_por_synckey_del_periodo`. La relectura tras el alta y la
  condición de no duplicar (ya miraba la `synckey`) salen solas. `stmts_crear_parte` y las copias, intactas.
- **Contrato**: `del_periodo` del preflight lleva `synckey` además de `res` (aditivo, como `res` en D2).
- **Tests**: `test_f053_d2bis.py` (13) primero; el doble del alta pone la `synckey`; ajustados los de SQL y firmas.
- **`b36098a`**: regla 27, `INTEGRACION` §1 y §7, M4 (solo pide no quitar la marca a `PT26/00109`).
- **Campaña 5 (`b36098a`)**: 108 / 9. `fb56b73` mata 5 (`:543`, `:649`, `:742`, `delegacion.py:91`,
  `script:427`), comprobados en una copia. **Campaña 6 (`57f9c56`, SHA final)**: **113 / 4**, los 4 equivalentes.
  RM7 a-e repetidos sobre el código final: 7/7 ROJO.

RED (test escrito antes; con solo el campo del modelo, para que los tests importen):
```
$ .venv/Scripts/python.exe -m pytest tests/test_f053_d2bis.py -q --tb=line -p no:cacheprovider
E   AssertionError: assert (False, None,...e las líneas') == (True, 990, '.../00990', None)   (renombrado: anuncia alta)
E   AssertionError: assert ('PT26/00902', True) == ('PT26/00901', True)    (relectura tras el alta no lo ve)
E   TypeError: sin_partes_de_delegacion() got an unexpected keyword argument 'ano'
11 failed, 1 passed in 0.88s                                     (+ el del script: 1 failed, aparte)
```
Sin el campo, la colección fallaba: `TypeError: ParteSigrid.__init__() takes from 4 to 5 positional arguments`.

## Commits (uno por tarea, `git log dev..HEAD`)

T1-T16: `2590d92` … `922bec4`, `938e011` (D19), `2dec1a8` MANUAL, `afaf51e` ruff · pasada 2: `7e00279` B1 ·
`23a4b46` B5 · `e15b7f0` B3 · `2ff4eb0` B2 · `a98a532` O1, O4 · `32bfec5` O5, O2 · pasada 3: `58c0420` O8 · `35bfb4a`,
`177a111`, `4792ae6`, `906c78f` T17 · pasada 4: `292b7a2` O-c · `00ae4b6` n.º 3 · pasada 5: `c065819` D2 bis ·
`b36098a` docs · `fb56b73` T17 · más los informes.

## Ficheros

- transfer: `config/settings.py` y `.env.example` (los seis ajustes); `domain/models/registro_models.py`
  (`HoraRecurso.tipo_cod`, `ParteSigrid.res/synckey`, `PartidaValida.caa_cod`, `LineaSigrid.obride/ano/mes`,
  `AccionLinea/AccionVinculado.delegado`, `ParteDestino.delegacion`); `application/services/delegacion.py`
  (nuevo, puro); `sigrid_write_client.py` (lecturas, R23, `stmts_crear_parte_delegacion`; `stmts_crear_parte`
  intacta); `registro_pipeline.py`, `registro_vinculados.py`, `poner_a_cero.py`, `lecturas_lote.py`,
  `api/app.py`, `prueba_escritura_porcentajes.py`.
- api `application/registro_sigrid.py` (método `delegacion`); front `static/js/app.js` (rótulo).
- Docs: `ARCHITECTURE.md` (regla 27 y 6 remisiones), `INTEGRACION.md` (§1, §3, §7, §8), `README.md` del transfer.
- Tests nuevos: transfer `test_f053_{reglas,cliente,pipeline,propuesta,script,campana,d2bis}.py`, api
  `test_f053_metodo.py`, front `test_f053_rotulo.py`. Tocados: `test_f037_cliente_sigrid.py`,
  `test_f055_cliente_agrupado.py` (`res`, `synckey` en el SELECT), `test_f037_pipeline.py` (`asdict`), `test_f002` (ancla).

## Decisiones de diseño e interpretaciones (para el reviewer)

- **D-a `destino`** sigue siendo `obra`/`postventa` (la obra de registro); el parte
  lo decide `a.delegado`. Así VAR, postventa, cuenta y `pos` no cambian.
- **D-b `AccionVinculado.delegado`**: no estaba en la lista del design §3; hace
  falta para enrutar el vinculado al parte de su titular (R17).
- **D-c T2 tocó `test_f037_pipeline.py`** («sin tocar ningún test»): su r15 compara
  `asdict` del parte; `ParteSigrid.res` (nulo) es aditivo: `"res": None` y nada más.
- **D-e R22 solo con F-053 encendida** (R2). **D-f Sin obra `GG`** ⇒ `MOTIVO_SIN_OBRA_DELEG`, sin alta.
- **D-g `poner_a_cero` en pruebas** acepta los partes de delegación de la obra de pruebas (marca o `synckey`).
- **D-h `lineas_por_synckey_del_periodo`**: la pasada 1 no lo tocó; corregido en B3.
- **D-j** (D2 bis): `es_de_delegacion` compara la `synckey` con la de SU año; `sin_partes…` recibe el `ano` del
  periodo (en el cierre de racha, `k[1]` de la clave `(obride, ano, mes)`).
- **D-k T8-T12 en un commit** (comparten `_preflight`/`ejecutar`); el commit de T1
  importa `delegacion`, que nace en T3: no arranca solo, la rama sí.
- **D-l Vinculado de un delegado**: toma siempre la partida del titular (R17),
  aunque traiga elegida; sin partida del titular, `paride` 0 y el aviso.
- **D-m Delegado de postventa sin definida**: Regla C (R13), no el `MOTIVO_PV_SIN_DEFINIDA` de F-074.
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

Pasada 5, HEAD `ff77230` (código final; después solo este informe), sin `[KO]`:
```
2344 passed, 47 skipped in 1084.19s (0:18:04)                 (suite raíz)
[OK] servicio api / front: pytest en verde (caché: sin cambios desde el verde de 21:38 / 21:41)
2277 passed, 2 warnings in 51.36s                              (transfer)
[OK] PUERTA COBERTURA: 98.2% de 492 líneas cambiadas cubiertas (483/492, umbral 90% (del nivel critico), nivel critico; diff desde 7229d404f8, merge-base con dev)
[OK] PUERTA TAMAÑO: F-053 dentro de los topes (requirements 150/150, design 240/250, impl 220/220, review 139/140)
[OK] PUERTA CARRIL: N/A · [OK] CAPA E2E: N/A (ningún servicio declara el bloque e2e)
ENTORNO LISTO. Puedes trabajar.
```
Avisos: F-071 `blocked` (ajena); ruff 449 (441 en `dev`), +8 a propósito: 6 UP045 de `registro_models.py`, B010, TRY004.

## Evidencias

| Evidencia | Valor real |
|---|---|
| Tests F-053 | **159 passed**: transfer 156 (`test_f053_*.py`; 21 de `campana`, 13 de `d2bis`), api 2, front 1 |
| Suites (`init.sh`, pasada 5) | transfer **2277**, 51,36 s · api 1949 y front 824 (caché, sin cambios) · raíz 2344 (+47 skipped), 1084,19 s |
| Cobertura de las líneas cambiadas | **98,2 % (483/492)**, línea `PUERTA COBERTURA` |
| Mutación, campaña final (`57f9c56`, completa) | 313 generados, 194 candidatos, 117 en muestra (semilla `20261030`): **113 muertos, 4 supervivientes, 0 timeouts**. 4 workers, 1021,0 s; base transfer 48-58 s, api 110,2 s; timeout 221 s |
| Mutación, campañas previas | `58c0420` 92/23 · `177a111` 105/9 · `4792ae6` 106/8 · `00ae4b6` 107/7 · `b36098a` (D2 bis) 108/9 |
| Supervivientes | **4 equivalentes** (`:612`, `:674`, `:1647`, `sigrid_write_client:568`), caminos recorridos, **pendientes de la aceptación escrita del humano** |
| RM7 a mano | 7/7 en rojo (a, b1, b2, b3, c, d, e), repetidos sobre el código final |
| Capa e2e | N/A (`CAPA E2E: N/A`) |

## Pendiente

- **Aceptación escrita del humano de los 4 equivalentes** (`mutacion_F-053.md`, «Supervivientes»), o la
  orden de cambiar el código (p. ej. quitar el `delegacion=True` del ámbito, n.º 2).
- **MANUAL M1-M6 (humano)**: comandos exactos y lo esperado en
  `progress/manual_F-053.md`. M3 escribe en la 0404: autorización expresa.
- **T18 (líder, al desplegar)**: `azure-apps/dedicacion.md` desde
  `docs/INTEGRACION.md` (§1, §3, §7, §8), commit aparte, sin push. `azure-apps` no
  se ha tocado. Aviso a `partes` (humano): su `estado_parte.py` elegiría el parte de
  delegación si algún día escribe en GG en diciembre (INTEGRACION §7).
- **Fuera de alcance**: mover lo ya registrado, el alta protegida de `partes`
  (`elegir_parte`, `stmts_crear_parte`: intactas), las copias de `partes`.
