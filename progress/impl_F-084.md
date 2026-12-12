# F-084 · Informe del implementer (`critico`)

## Hecho

- **Parte anterior**: la partida de la última línea con `can` > 0 (mes, `fec`,
  `ide`), no la del mes que más `can` suma. Igual en los vinculados.
- **Casador**: primero el nombre exacto y solo si ninguna casa, el parecido;
  el nombre, solo contra la descripción corta; `ING`, `ADMVO` y `AYTE` enteras
  en la categoría; empate de descripciones distintas, sin propuesta.
- **Viajes vinculados**: partida de viajes → la del trabajador → vehículos.

Producción: en el transfer, `partida_matcher.py`, `propuesta_partida.py`,
`reglas_vinculados.py`, `registro_vinculados.py` y `sigrid_write_client.py` (dos
columnas más en dos `SELECT`); en la api, `registro_sigrid.py` y
`envio_registro.py`; en el front, `app.js` (el rótulo). Y `docs/ARCHITECTURE.md`.

## Fase RED

### T1 · El parte anterior (R24-R28), con el código de antes

```
pytest services/dedicacion-transfer/tests/test_f084_parte_anterior.py
24 failed, 4 passed in 1.40s
```

Parte de esos 24 fallan solo porque `LineaHistorial` no tiene `hide` ni `fec`
(`TypeError`), que no dice nada de la regla. Por eso se repitió añadiendo
**únicamente** los dos campos, con `previa_en_obra` y las lecturas sin tocar:

```
r24_gana_la_ultima_escrita_no_la_de_mas_can            assert 2105 == 2108
r24_no_suma_can                                        assert 2105 == 2108
r24_la_fec_manda_sobre_el_ide                          assert None == 2105
r24_regularizacion_con_fec_atrasada                    assert 2108 == 2105
r24_una_linea_sin_can_positivo_no_cuenta[0|-0.5|None]  assert 2108 == 2105
r24_can_positivo_por_pequeno_que_sea_cuenta            assert 2105 == 2108
r24_solo_lineas_sin_can_positivo_va_al_casamiento[0|-1] assert Propuesta(paride=2105, …) is None
r24_misma_clave_en_dos_partidas_no_propone             assert 2105 is None
r24_el_empate_de_clave_es_solo_el_de_la_ultima         assert None == 2109
r24_de_la_fila_de_sigrid_a_la_propuesta                assert (2105, 'parte_anterior') == (2108, 'parte_anterior')
r26_origen_sin_las_de_otra_partida_del_mes             assert (2105, 'parte… · obra 0694') == (2108, …)
r27_el_historial_del_vinculado_tambien_la_ultima       assert (2105, 'parte… · obra 0694') == (2108, …)
r28_historial_partidas_lee_ide_y_fec                   "…p.res AS par_res FROM hmores h…" != "…p.res AS par_res, h.ide AS hide, h.fec AS fec FROM…"
r28_historial_de_vinculados_lee_ide_y_fec              ídem
r28_mapea_ide_y_fec[entero|texto]                      assert (0, 0) == (987654, 20260930)
19 failed, 9 passed in 1.06s
```

**Sin RED** (ya pasaban): R25, el primero de los dos de R26, el paso (3) de R27
y `misma_clave_en_la_misma_partida_si_propone`.

### T2 · Tests anteriores que caen al cambiar la regla (antes de reescribirlos)

```
pytest services/dedicacion-transfer/tests        → 6 failed, 2419 passed
test_f050_propuesta.py::test_f050_r2_paso1_gana_la_de_mas_can_sumado_en_el_mes
test_f050_propuesta.py::test_f050_r5_filas_barajadas_misma_propuesta
test_f050_propuesta.py::test_f050_r2_diferencias_por_debajo_de_la_millonesima_son_empate
test_f068_reglas.py::test_f068_r2_gana_la_de_mas_can_sumado
test_f068_sql.py::test_f068_r11_sql_exacta_y_parametros
test_f068_sql.py::test_f068_r11_lotes_de_recursos
```

El último no estaba en R20: se paró (`e4fec1a`) y el humano lo añadió a la
lista («ok», 2026-12-12). Con los de R20 reescritos: `2425 passed`.

### T3 · El casador (R1-R10, R19), con el casador de antes

```
pytest services/dedicacion-transfer/tests/test_f084_casado.py      → 36 failed, 33 passed in 0.47s
r9_el_ingeniero_de_la_0729_va_a_ci[Prueba, Ilan]     assert (121, '18.65', 'auto_nombre') == (216, 'CI.01.16', 'auto_categoria')
r9_el_ingeniero_de_la_0729_va_a_ci[Prueba, Alguien]  assert (111, '02.01.31', 'auto_categoria') == (216, 'CI.01.16', …)
r1_el_nombre_exacto_gana_al_parecido (3)     assert (11, 1.0, 'auto_nombre') == (12, 1.0, 'auto_nombre')
r1_sin_acentos… · r2_con_una_exacta_la_fonetica_no_se_hace   ídem
r1_una_palabra_de_menos_de_4_letras…         assert (11, 0.9, 'auto_categoria') is None
r3_el_nombre_en_el_tex_no_cuenta (2)         assert (11, 0.92, 'auto_nombre') == (12, 0.9, 'auto_categoria')
r3_sin_res_no_casa_por_nombre                assert (11, 1.0, 'auto_nombre') == (11, 0.9, 'auto_categoria')
r5_en_la_categoria_y_en_el_rol[ADMVO…|AYTE]  assert None == (12, 0.9, 'auto_categoria')
r5_en_la_categoria_y_en_el_rol[ING…]         assert (11, 0.7, 'auto_categoria') == (12, 0.9, …)
r6_ambito_con_las_abreviaturas[ING…|ADMVO…]  assert {'CD', 'CI'} == {'CI'}
r6_sin_propuesta_el_selector_sale_en_ci (2)  assert None == 'CI'
r7_empate_de_descripciones_distintas… (2)    assert (11|12, 0.7, 'auto_categoria') is None
r7_tras_el_empate_decide_el_ultimo_parte     assert (11, 'auto_categoria') == (12, 'ultimo_parte')
r8_iguales_la_de_codigo_menor (2)            assert (11, 0.9, 'auto_categoria') == (12, 0.9, …)
```

Los dos de R9 reproducen la 0729: hoy, dos partidas de `CD`. **Sin RED**: R4, el
orden puro de R10, R19 y, de los demás, lo que ya valía.

### T5 · Los viajes (R11-R17), con `reglas_vinculados.py` de antes

```
pytest services/dedicacion-transfer/tests/test_f084_viajes.py      → 40 failed, 11 passed in 1.94s
r12_la_cola_propone_la_partida_de_viajes       {'paride': 82210, … 'ci_tipo'} == {'paride': 82420, … 'viaje'}
r16_ni_por_su_cuenta_ni_por_su_nombre[30]      {'paride': 82210, … 'ci_tipo'} == {'paride': 80001, … 'viaje'}   («GASTOS ESTABLECIMIENTO»)
r16_ni_por_su_cuenta_ni_por_su_nombre[32]      {'paride': 82217, … 'ci_tipo'} == {'paride': 80001, … 'viaje'}   («GASTOS DESPLAZADOS»)
r14_cada_viaje_con_su_titular                  (82210, 82217) == (80001, 80002)
r15_titular_sin_partida_a_vehiculos            {'paride': 82210, … 'ci_tipo'} == {'paride': 82309, … 'viaje'}
r13_r15_sin_propuesta_con_su_motivo… (2)       {'paride': 82210, …} is None
r17_la_guardada_de_viaje_es_propia             'viaje' in ('parte_anterior', 'ci_tipo', 'auto_nombre', …)
r17_el_preflight_escribe_la_guardada_tal_cual  ('escribir', …, None, None) == ('escribir', … 'partida de viajes')
r17_el_preflight_omite_la_que_ya_no_es_hoja    ('escribir', None) == ('omitir', 'CI.4.20')
r12…r15 sobre `partida_de_viaje` y `es_viaje` (27)   AttributeError: no existen
```

**Sin RED**: R11, el historial por delante, de R16 el titular en `CD`, postventa
o VAR, y «los motivos caben» (sin texto sale el código).

### T7 · Los rótulos (R18)

```
pytest services/dedicacion-api/tests/test_f084_api.py              → 5 failed
la_propuesta_de_viaje_se_guarda    assert False is True
su_rotulo                          KeyError: 'viaje'
en_el_excel_con_su_origen (3)      assert 'viaje: partida de viajes' == 'regla de viajes: partida de viajes'
pytest services/dedicacion-front/tests/test_f084_front.py          → 1 failed
rotulo_del_metodo_viaje            assert 'viaje: "regla de viajes",' in 'function rotuloOrigen(metodo, origen) {…'
```

### T8 · `docs/ARCHITECTURE.md` (R21)

```
pytest services/dedicacion-transfer/tests/test_f084_docs.py        → 4 failed, 1 passed
el_parte_anterior_es_la_ultima_linea   AssertionError: gana la partida de la **última** línea con `can` > 0
el_casamiento                          assert 0 == 1
el_vinculado_y_los_viajes              assert 'la última línea, como el parte anterior' in '22. <a id="regla-vinculado">…'
la_decision_con_su_fecha_y_su_spec     AssertionError: specs/F-084-casado-partida-por-nombre/
```

**Sin RED**: la cabecera de `partida_matcher.py`, que se escribió en T4.

## Tests anteriores cambiados (T9, R20)

Comparando las funciones de `dev` y de la rama (`ast`), solo cambian estos:

| Fichero | Test | Qué espera ahora |
|---|---|---|
| `test_f050_propuesta.py` | `r2_paso1_gana_la_de_mas_can_sumado_en_el_mes` | la última línea del mes, aunque otra sume más |
| | `r2_paso1_empate_no_propone_nunca_la_primera` | el empate es de la clave (mes, `fec`, `ide`), no de `can` |
| | `r2_paso1_empate_por_redondeo_tambien_es_empate` | a igual `can`, la última; en el paso (3) sigue siendo empate |
| | `r2_diferencias_por_debajo_de_la_millonesima_son_empate` | pasa a comprobarlo en el paso (3); en el (1), la última |
| | `r5_filas_barajadas_misma_propuesta` | lo mismo que antes; sus filas ganan `hide` |
| `test_f068_reglas.py` | `r2_gana_la_de_mas_can_sumado`, `r2_empate_no_propone` | como los dos primeros |
| `test_f068_sql.py` | `r11_sql_exacta_y_parametros`, `r11_lotes_de_recursos` | la constante `SQL` que comparten gana las dos columnas; sus funciones no se tocan |
| `test_f068_api.py` (api) | `r17_metodos_de_propuesta_de_subfila` | la tupla, con `viaje` |

Conservan el nombre (R20 los cita) y un docstring dice qué cambió. Las ayudas
`_h` (F-050) y `_l` (F-068) ganan parámetros opcionales con defecto 0.

## `bash harness/init.sh` (2026-12-12)

- De partida, sin cambios de F-084: 1.ª pasada, roja solo por
  `test_f059_r9_timeout_mata_el_arbol_y_no_es_rojo` (`1 failed, 1416 passed`);
  2.ª, `ENTORNO LISTO`, raíz `2344 passed, 47 skipped`.
- T13: 1.ª pasada, roja solo por
  `test_f059_r7_el_arranque_va_antes_y_se_para_al_terminar[…30-2-TIMEOUT]`
  (`1 failed, 1427 passed`): no es el `r9` conocido, pero sí su fichero y
  mecanismo. F-084 no los toca y aparte pasó 3 de 3 veces. Se atribuye a la
  carga, sin demostrarlo. 2.ª, mismo árbol: `ENTORNO LISTO`, sin `[KO]`.
- Tras T14 y T15: `ENTORNO LISTO` a la primera, sin `[KO]` (api y front, por caché).

## Tests que pidió la review (T15, B2)

Sin tocar producción, así que pasan a la primera: su RED son los mutantes de la
review, en una copia desechable (`git archive`; base `73 passed`):

```
m2  r7_el_empate_exacto_no_se_repite_con_la_fonetica  assert (13, 1.0, 'auto_nombre') is None            → 1 failed, 72 passed
m3  r8_sin_descripcion_cuentan_como_iguales (2)       assert None == (11, 0.9, 'auto_categoria')         → 2 failed, 71 passed
```

Sin `res` en ninguna, vale la letra de R8: iguales, la de código menor (4 de
45.076 partidas tienen `tex` sin `res`, todas de `CD`; medido por el líder).

## Decisiones y desviaciones de la spec

- R8: si coinciden descripción **y** código, gana el menor `ide`. Sin ello, el
  resultado dependería del orden de las filas. El líder lo añadió después a R8.
- AYTE (D4 a): tal cual. En Sigrid (leído por el líder) la única categoría con
  «AYTE» es «AYTE. ALBAÑIL», que ya buscaba en CI y CD: hoy no cambia nada.

## Tests por requisito (`test_f084_rN_…`)

R1-R10 y R19, `test_f084_casado.py`; R11-R17, `test_f084_viajes.py`; R18,
`test_f084_viajes.py` (motivos), `test_f084_api.py` y `test_f084_front.py`; R20,
la tabla de arriba y las suites anteriores; R21, `test_f084_docs.py`; R22,
MANUAL; R23, retirado; R24-R28, `test_f084_parte_anterior.py`.

## Evidencias

| Evidencia | Resultado |
|---|---|
| Tests | raíz 2344 passed, 47 skipped; api 2059 passed (5 de F-084); front 851 passed (1); transfer 2554 passed (157) |
| Cobertura de las líneas cambiadas | `PUERTA COBERTURA`: 100,0 % de 87 (87/87, umbral 90 %, nivel `critico`) |
| Mutación | `python -m harness.mutacion --feature F-084` sobre `d8a6ea4` (después, solo tests y papeleo): 65 generados, 38 candidatos (uno por línea), 38 evaluados: 35 muertos, **3 supervivientes**, 0 timeouts; 814,8 s, 4 workers |
| Ronda a mano | 21 mutantes de orden y literales: 18 muertos, 1 hueco cerrado con test (R5), **2 supervivientes**. De los 13 de la review, m2 y m3 ya mueren |
| Tiempo de las suites | raíz 1499,4 s; transfer 61,3 s; api 275,6 s y front 267,3 s (su última pasada sin caché) |
| Capa e2e | N/A: ningún servicio declara el bloque e2e |

**Los 5 supervivientes, equivalentes: aceptados por el humano el 2026-12-12
(«ok a amabas cosas»)**: `partida_matcher.py:205`, `propuesta_partida.py:110`,
`reglas_vinculados.py:314`, E1 y E21. Motivo y demostración ejecutable de cada
uno, en `progress/mutacion_F-084.md`.

## Documento del ecosistema (T14, B1)

El método `viaje` no estaba en los dos documentos que listan los métodos; el
«no aplica» de antes era un error. Ahora consta en `docs/INTEGRACION.md` §5 (sus
tres `origen`, quién lo guarda y quién lo escribe; son seis) y §7 (orden de
despliegue y la api vieja), y en esos dos sitios de
`C:\Users\pgris\PycharmProjects\azure-apps\dedicacion.md`: commits **`fae53d0`** y `a2364cf` (cabecera, del líder)
en `main`, solo ese fichero, tras `git pull --rebase` sin conflicto. Sin push.

## Pendiente

- T12 (líder): aviso al humano de que `partes` tiene el mismo fallo de casado.
  T11, hecha por el líder (`progress/manual_F-084.md`).
- Del humano: aceptar los 5 equivalentes; push de `azure-apps`.
- Fuera de alcance: las propuestas ya guardadas no se recalculan (D10 a).
