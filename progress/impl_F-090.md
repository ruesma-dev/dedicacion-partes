<!-- progress/impl_F-090.md -->
# F-090 · Informe del implementer (`critico`)

## Fase RED (T1, 2026-12-11, con el código de antes)

```
pytest services/dedicacion-transfer/tests/test_f090_orden_delegacion.py -k "r1_ or r2_ or r3_ or r4_ or r5_ or r6_ or r12_ or r15_"
```

Salida real (recortada: el `E` de cada fallo):

```
r1[otro_mes_sin_synckey]      At index 1 diff: ('T1', 192) != ('prev', 640)
r1[otro_mes_nuestra]          At index 1 diff: ('T1', 192) != ('prev', 640)
r1[otra_obra_sin_synckey]     At index 1 diff: ('T1', 192) != ('prev', 640)
r1[otra_obra_nuestra]         At index 1 diff: ('T1', 192) != ('prev', 640)
r1_dos_lineas_de_un_delegado  At index 0 diff: ('T1', 272) != ('T1', 448)
r2_dos_delegados_por_nombre   At index 0 diff: ('T1', 80) != ('T2', 320)
r3_cada_obra_seguida          At index 1 diff: ('T1', 272) != ('prev', 320)
r4_el_parte_que_otro_crea     At index 0 diff: ('T1', 128) != ('T1', 704)
r5_una_obra_nueva_al_final    At index 0 diff: ('T2', 277) != ('T2', 448)
r6_otro_delegado              At index 0 diff: ('T5', 85) != ('T1', 192)
r6_otra_linea                 At index 0 diff: ('T1', 277) != ('T1', 448)
r6_titular_borrado_a_mano     At index 0 diff: ('T2', 85) != ('v1', 128)
r12_el_ciz                    At index 0 diff: ('T1', 76) != ('T1', 704)
r12_el_cierre_de_racha        At index 0 diff: 76 != 704
r12_el_ciz_titular_registrado At index 0 diff: ('inc:7:fin', 768) != ('inc:7:fin', 964)
r15_en_pruebas                At index 0 diff: ('T1', 80) != ('T1', 192)
16 failed, 1 passed in 2.99s
```

El que pasa es `r4_el_parte_recien_creado_desde_la_primera_linea`: en un parte
vacío no hay ancla (**sin RED**, como prevé T1). El otro R4 (el parte que crea
otra persona a la vez, ya con líneas) sí falla.

**R3, el tramo «Hoy» de design §3**, tal cual lo deja el código de antes:

```
prev 256 · T1 272 · T2 276 · T4 277 · v4 278 · v4 279 · v2 280 · v2 284 · v1 288 · v1 304 · prev 320 · prev 384 · T3 448 · v3 512
```

Coincide número a número con la tabla del diseño.

### Sin RED (T2)

Los 12 tests de R7-R11, R13, R14 y R16 fijan lo que no debe cambiar: pasan con
el código de antes (`12 passed, 17 deselected`) y después de T3. Ninguno monta
su escenario con R1, así que no hay que anotar ninguno como excepción.

### RED de T4 (`test_f090_docs.py`, antes de tocar los documentos)

```
test_f090_docs.py:36: assert 0 == 1            (la excepción no estaba en #regla-orden)
test_f090_docs.py:49: AssertionError: 2026-12-11
test_f090_docs.py:57: AssertionError: assert ('por obra y al final' in '**Cada línea, a su obra.** …')
test_f090_docs.py:65: ValueError: substring not found          ("Desde F-090" en INTEGRACION §1)
4 failed in 0.26s
```

## Documento del ecosistema (T7)

`C:/Users/pgris/PycharmProjects/azure-apps/dedicacion.md`, commit `49cdd0e`
(solo ese fichero), tras `git pull --rebase` sin cambios ni conflicto. **Sin
push**: lo hace el humano. Lleva la nota de cabecera «Pendiente de desplegar
(F-090)», la frase de §1 (fila `sigrid-api`) y la de §7 («Que Administración
reordene…»). Esas dos filas ya no eran copia literal de `INTEGRACION.md`: se ha
añadido lo mismo, marcado «sin desplegar», y se ha quitado de la de §7 el «sin
desplegar a 2026-12-03» de F-079, que está desplegada desde ese día.

**Tras la review (O3, O4):** la frase de F-090 en §1 va ahora detrás de la de
F-053, que presenta el parte de delegación. Está así en `INTEGRACION.md`
(`7b569b6`) y en `azure-apps/dedicacion.md`, commit **`7badbb9`**, aparte, sin
push y tras un `pull --rebase` limpio. El resumen de `ejecutar` en
`ARCHITECTURE.md` nombra la excepción y remite a `#regla-orden` (`6ad0f37`).
`test_f090_docs.py`, `test_f079_docs.py` y `test_f002_fuente_unica.py` siguen
verdes (98 passed).

## Hecho

En el parte de delegación del año, lo que el transfer inserta en la fase de
titulares (líneas de % y, si caen ahí, `CIZ` y cierres de racha) ya no busca el
ancla de su persona: va al final, los delegados por nombre. La fase de
vinculados no cambia y los deja detrás de su titular. Resultado: cada obra nueva
queda seguida y detrás de todo lo anterior, sin mover ninguna línea existente.

Es una condición en `_posiciones_fase_t`, como pide design §2: el conjunto
`delegacion` con el `ide` de los partes de delegación de la petición, calculado
después del alta del parte (R4), y `ancla=None` para ellos. Los demás partes
siguen con F-079.

## Ficheros

- `services/dedicacion-transfer/application/pipelines/registro_pipeline.py`:
  `_posiciones_fase_t` y su docstring. Único cambio de código.
- `services/dedicacion-transfer/tests/test_f090_orden_delegacion.py` (nuevo, 29
  casos) y `test_f090_docs.py` (nuevo, 4).
- `docs/ARCHITECTURE.md` (`#regla-orden` y `#regla-delegacion`),
  `docs/INTEGRACION.md` (§1 y §7).
- `specs/F-090-orden-parte-delegacion/tasks.md` (casillas).
- `azure-apps/dedicacion.md` (otro repositorio, T7).

**Ningún test anterior se ha tocado**, ni `posiciones.py`,
`registro_vinculados.py`, la api o el front.

## Tests por requisito (`test_f090_orden_delegacion.py`)

| Req. | Test (`test_f090_…`) |
|---|---|
| R1 | `r1_el_titular_al_final_aunque_ya_tenga_lineas` (otro mes u otra obra, con y sin `synckey`), `r1_dos_lineas_de_un_delegado_van_seguidas_al_final` |
| R2 | `r2_dos_delegados_por_nombre_y_cada_uno_con_los_suyos` |
| R3 | `r3_cada_obra_seguida_y_detras_de_los_meses_anteriores` (la fila «F-090» de design §3, número a número) |
| R4 | `r4_el_parte_recien_creado_…`, `r4_el_parte_que_otro_crea_a_la_vez_…` |
| R5 | `r5_una_obra_nueva_al_final_aunque_su_codigo_sea_menor` |
| R6 | `r6_otro_delegado_…`, `r6_otra_linea_…`, `r6_titular_borrado_a_mano_…` |
| R7 | `r7_la_caja_que_llega_despues_…`, `r7_si_no_cabe_…`, `r7_detras_del_titular_editado_en_su_sitio` |
| R8 | `r8_registrar_otra_vez_no_inserta_ni_lee_posiciones` |
| R9, R10 | `r9_una_linea_ajena_entre_las_dos_fases`, `r10_los_vinculados_que_faltaban_con_otra_obra_detras` |
| R11 | `r11_la_incidencia_del_delegado_en_su_mensual_con_f079` |
| R12 | `r12_el_ciz_va_al_final_…`, `r12_el_cierre_de_racha_…`, `r12_el_ciz_con_el_titular_ya_registrado` |
| R13 | `r13_el_parte_mensual_igual_con_un_delegado_…`, `r13_el_mensual_de_gg_no_es_el_de_delegacion` |
| R14 | `r14_apagada_el_delegado_se_coloca_con_f079`, `r14_apagada_ni_aunque_escriba_en_ese_mismo_parte` |
| R15 | `r15_en_pruebas_el_de_la_0404_por_obra_y_su_mensual_igual` |
| R16 | `r16_sentencias_synckeys_lecturas_y_contrato` |
| R17 | los 4 de `test_f090_docs.py` |

## Mutación (T5, pasada de campaña, 2026-12-11)

`python -m harness.mutacion --feature F-090` → `progress/mutacion_F-090.md`
(HEAD `0f42e34`): 11 líneas en alcance, **1 mutante generado, 1 muerto, 0
supervivientes, 0 timeouts**, campaña completa (163 s). El mutante es la
condición nueva: `ancla=(None if hmoide in delegacion` → `… not in
delegacion`, de la l. 1992. **Sin supervivientes que analizar y sin
equivalentes que aceptar.**

**O5: mutantes a mano, texto exacto.** La campaña mutó solo la comparación.
Cada uno se aplicó sobre `registro_pipeline.py` y se pasó la suite entera
del transfer, de 2397 tests; después se restauró el fichero. En la tabla,
`D` es `delegacion = {p.ide for p in pf.partes if p.delegacion}` y `C` es
`ancla=(None if hmoide in delegacion`.

| | Original → mutado | Suite | De F-090 |
|---|---|---|---|
| M1 | `C` → `ancla=(None if False` (sin la condición) | 16 failed | 16 |
| M2 | `C` → `ancla=(None if hmoide not in delegacion` | 27 failed | 21 |
| M3 | `C` → `ancla=(None if True` (siempre `None`, del reviewer) | 12 failed | 6: R11, R13 ×2, R14 ×2, R15 |
| M4 | `D` → `… if not p.delegacion}` | 27 failed | 21 |
| M5 | `D` → `delegacion = {p.ide for p in pf.partes}` | 12 failed | 6, los de M3 |
| M6 | `D` → `delegacion = set()` | 16 failed | 16 |
| M7 | el `ide` antes de crear el parte (del reviewer): `self._delegacion_antes = {p.ide for p in pf.partes if p.delegacion}` antes del bucle del paso 9 y `D` → `delegacion = self._delegacion_antes` | 1 failed | 1: `r4_el_parte_que_otro_crea_a_la_vez_tambien_al_final` |

Original: `2397 passed`. Todos mueren. M7 lo caza un solo test, y es lo
esperado: cuando el parte lo crea el transfer, nace vacío, así que sin ancla
sale lo mismo con un `ide` que con el otro. Solo cambia algo si lo ha creado
otra persona a la vez y ya trae líneas (F-053 R6), y ese es el caso del test.

## Desviaciones de la spec

- El doble sustituye, además de `OBRAS` y `PARTIDAS` (design §4), la tabla
  `HORAS` de F-053, para los recursos vinculados. Siempre con `monkeypatch`, sin
  tocar `test_f053_pipeline.py`.
- En `azure-apps` los dos textos no son copia literal (ver T7, arriba).
- Nada más: el código es el de design §2 y el script de `manual_F-090.md`
  reconoce la rama (busca `p.delegacion}`, que está).

## Fuera de alcance y pendiente

- Fuera: lo ya escrito en noviembre, la postventa y los cierres en otros partes
  (F-091), la api y el front.
- Límite aceptado en design §3: una petición sin ninguna línea de delegado de
  ese año no sabe que un parte es el de delegación y usa F-079.
- **T8 (MANUAL)**: no lanzada; escribe en la 0404 y exige el OK expreso del
  humano (`progress/manual_F-090.md`, M1-M4).
- **T9 (MANUAL)**: tras desplegar y registrar diciembre, solo mirar.
- Push de la rama y de `azure-apps`: del humano. Desplegar solo el transfer,
  antes de registrar diciembre.

## Salida de `bash harness/init.sh` (T10)

- **Primera pasada: `[KO]`**, el test del arnés
  `tests/test_f059_ejecucion.py::test_f059_r9_timeout_mata_el_arbol_y_no_es_rojo`
  (`FileNotFoundError: …\svc\nieto.pid`; `1 failed, 1416 passed, 18 skipped in
  985.49s`). No lo toca F-090: el proceso hijo no llegó a escribir su `pid`
  dentro de los 3 s de timeout, con la máquina cargada por la suite de 16
  minutos. Lanzado solo, pasa 3 de 3 (`1 passed … in 6.26s`). Intermitente:
  conviene que el líder lo sepa por si vuelve a salir.
- **Segunda pasada: verde, ningún `[KO]`** (código de salida 0):

```
2344 passed, 47 skipped in 1225.98s (0:20:25)          (raíz: arnés)
[OK] servicio transfer: pytest en verde (caché del verde de las 19:58)
[OK] PUERTA COBERTURA: 100.0% de 1 líneas cambiadas cubiertas (1/1, umbral 90% (del nivel critico), nivel critico; diff desde 1dca6897c3, merge-base con dev)
[OK] PUERTA TAMAÑO: F-090 dentro de los topes (requirements 111/150, design 187/250, impl 68/220)
[OK] PUERTA CARRIL: N/A (F-090 es de nivel critico: no declara límites)
[OK] CAPA E2E: N/A (ningún servicio declara el bloque e2e)
[AVISO] ruff: 464 avisos (deuda previa, no bloquea)
```

Los dos ficheros de test nuevos y el código cambiado pasan `ruff check` sin
avisos.

## Evidencias

| Evidencia | Valor real |
|---|---|
| Tests del transfer | **2397 passed**, 0 failed, en 61.33 s (primera pasada de `init.sh`; 2393 antes de T4 + 4 de docs). En la segunda, la caché del verde |
| Tests de F-090 | 29 en `test_f090_orden_delegacion.py` + 4 en `test_f090_docs.py`, todos verdes |
| Cobertura de las líneas cambiadas | **100.0 %** (1/1 según la puerta, que cuenta la sentencia nueva del conjunto; la expresión del `ancla` la ejecutan los dos lados del `if`, como prueban M1-M3) |
| Mutantes | Campaña oficial: **1 generado, 1 muerto, 0 supervivientes**, 0 timeouts (`progress/mutacion_F-090.md`). A mano: 7, los 7 muertos (O5) |
| Tiempo de la suite | transfer 61.33 s; raíz del arnés 1225.98 s |
| Capa e2e | N/A (`CAPA E2E: N/A`, ningún servicio declara el bloque) |

**`init.sh` tras T5, O3 y O4 (2026-12-11):** verde, ningún `[KO]`. Raíz
`2344 passed, 47 skipped in 871.42s`, transfer en verde, cobertura al 100.0 %
(1/1), tamaño dentro de los topes (impl 210/220) y carril y e2e en N/A.
