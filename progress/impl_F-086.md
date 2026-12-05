<!-- progress/impl_F-086.md -->
# F-086 · Informe del implementer (`critico`)

Rama `feature/F-086-lectura-mes-delegacion` (worktree
`porcentajes-f086`), sobre `dev` `df92fd7`. Spec aprobada en `a789c8a` (D1,
D2 y D3 en la a). T1-T8 y T11 hechas, un commit por tarea; T9 y T10 (MANUAL)
preparadas en `progress/manual_F-086.md` y **ejecutadas por mí en SOLO
LECTURA**: cumplen (abajo). Nada escrito en Sigrid; ningún `ejecutar`; `.env`
sin leer.

## Hecho

Con la marca del parte de delegación, `lineas_mensuales_del_periodo` (por
trozo de recursos) y `lineas_por_synckey_del_periodo` leen en UNA sentencia
que une con `UNION ALL` la rama del parte (`m.ano`/`m.mes`, `NOT _ES_DELEG`,
obra `m.obride`) y la de delegación (`h.ano`/`h.mes`, `_ES_DELEG`, obra
`h.obride`), con un `ORDER BY ide` al final. Desaparecen el `OR` de periodos
(`_PERIODO_DELEG`) y el `CASE` de la obra. Sin marca, nada cambia. La mensual
con marca de 11/2026 pasa de 3,9-4,5 s (F-053) a ~1,0 s, con las mismas filas.

## Ficheros

- `services/dedicacion-transfer/infrastructure/sigrid/sigrid_write_client.py`:
  `_RAMAS_DELEG` en lugar de `_PERIODO_DELEG`; `_dos_ramas` nuevo (puro);
  el SQL con marca de `_mensuales_con_delegacion` y de
  `lineas_por_synckey_del_periodo`; docstrings F-086 en los dos métodos y en
  el del módulo. `_ES_DELEG`, `_params_deleg`, `_linea_mensual`, las ramas
  sin marca y las firmas, intactos.
- `services/dedicacion-transfer/tests/test_f086_lectura_delegacion.py`
  (nuevo): R1-R13.
- `services/dedicacion-transfer/tests/test_f053_cliente.py` y
  `test_f053_d2bis.py`: `[D1]` solo las aserciones de texto y parámetros de
  los cinco tests de design §6.4 (tabla abajo). Ningún otro test existente
  cambia.
- `progress/manual_F-086.md` (M1, M2 y su resultado),
  `progress/mutacion_F-086.md` (+ `.json`), este informe.

| Commit | Tarea |
|---|---|
| `19cffda` | T1 oráculo R13 (pasa con el código de F-053) |
| `419bdfd` | T2 R1-R8 y R12, en rojo |
| `4679b8b` | T3 R9-R11 (pasan antes) |
| `d8abb6b` | T4 `[D1]` los cinco tests de §6.4, en rojo |
| `29420c8` | T5 `_RAMAS_DELEG`, `_dos_ramas`, mensuales |
| `938a284` | T6 `[D2]` vinculados; fuera `_PERIODO_DELEG` |
| `22b5f42` | T7 docstring del módulo; orden de imports del test |
| `af596b6` | T8 el juego del oráculo distingue la obra en vinculados |

## Decisiones y desviaciones

- **`tasks.md` y `current.md` sin marcar**: el encargo del líder prohíbe
  tocar la spec y `current.md` (manda sobre `implementer.md`). El avance va en
  la tabla de commits.
- **T5 con `_PERIODO_DELEG` transitorio.** Quitarlo en T5 rompía los
  vinculados (aún lo usaban) y con ellos R10, R11 y R13 de vinculados. Lo dejé
  en T5 marcado «transitorio» y salió en T6. Por eso, tras T5, fallaban solo
  `r1_` y `r12_` (su `hasattr`) además de `r8_` y los dos de vinculados de T4;
  tras T6, todo verde.
- **Oráculo (D3)**: un doble cuyo `_read` ejecuta en SQLite lo que emite el
  cliente, frente al SQL de F-053 congelado en el test (copia literal de
  `df92fd7`, con su composición de `solo_m`, `IN` y trozos de 500). Matriz: 6
  periodos (incluida empresa 2) × 5 juegos de recursos (`None`, 4, 1, 599 → dos
  trozos, `[]`) × `solo_m`, y vinculados en los 6. Compara filas crudas
  (todas las columnas, en orden) y las `LineaMensualSigrid`. Más un test
  que fija qué devuelve el juego (que no sea trivial).
- **El oráculo distingue SQL equivocados** (comprobado a mano, cambiando
  `_RAMAS_DELEG` en memoria; script fuera del repo): rama del parte por
  `h.ano`; obra `h.obride` en la rama del parte; obra `m.obride` en la de
  delegación; delegación por `m.ano`; sin el `NOT`; con el `NOT` en la de
  delegación. Las seis, en rojo en 12-30 de 60 casos mensuales y en 2-3 de 6
  de vinculados. Para las dos de la obra en vinculados añadí al juego (T8) una
  línea de parte normal y otra del de delegación con la obra de la línea en
  otra empresa.
- **`_ES_DELEG` sí puede ser nulo** (design §10 dice que no): sin marca y con
  `hmo.ano` nulo, `'' = ? + NULL` es UNKNOWN. No cambia nada: en F-053 esa fila
  quedaba fuera (`UNKNOWN AND …`), y en dos ramas también (`m.ano = ?` es
  UNKNOWN en la del parte; `_ES_DELEG` UNKNOWN en la de delegación). Lo cubre
  el parte 14 del juego (excluido en todas las combinaciones).
- **R7 pasa antes del cambio** (la traducción no cambia): sin RED, como R9-R11
  y R13.
- **Ruff**: `ruff check services/dedicacion-transfer` da 243 avisos, los mismos
  que en `dev`; los 4 del cliente son anteriores (imports, `setattr`). El test
  nuevo, limpio con la config de la raíz.

## Tests por requisito

| Req. | Tests (`test_f086_…` salvo indicación) |
|---|---|
| R1 | `r1_una_sentencia_con_union_all_sin_or_ni_case` |
| R2 | `r2_la_rama_del_parte_y_la_de_delegacion` |
| R3 | `r3_cada_rama_con_los_filtros_de_hoy[True/False]` (SQL exacto) |
| R4 | `r4_parametros_por_rama_…` (con texto en la entrada: salen `int`) |
| R5 | `r5_un_order_by_ide_al_final_y_union_all` |
| R6 | `r6_un_trozo_lleno_y_el_siguiente` (501: 1.012 + 12), `r6_quinientos_…`, `r6_sin_ningun_recurso_no_lee[[]/[None,0]]` |
| R7 | `r7_la_linea_de_delegacion_con_su_obra_y_su_parte` (contra SQLite) |
| R8 | `r8_vinculados_en_dos_ramas_una_lectura` (14 parámetros) |
| R9 | `r9_sin_marca_el_sql_de_siempre[None/""/"   "]` (literal) |
| R10 | `r10_truncated_sube_sin_filas` ×3 (`httpx.post` emulado, una llamada) |
| R11 | `r11_cada_lectura_con_su_nombre` |
| R12 | `r12_lo_que_no_cambia` (`_ES_DELEG`, `_params_deleg`, firmas) |
| R13 | `r13_mensuales_mismas_filas_que_f053` ×60, `r13_vinculados_…` ×6, `r13_el_juego_de_casos_distingue` |
| R14 | los cinco de §6.4 (abajo) |
| R15, R16 | MANUAL M1 y M2: `progress/manual_F-086.md` |

**R14 / D1.** Cambian solo aserciones de texto y parámetros; nombre, datos y
comportamiento siguen:

| Test | Antes | Ahora |
|---|---|---|
| `test_f053_r23_el_parte_de_delegacion_por_el_mes_y_la_obra_de_la_linea` | `CASE`, `_PERIODO_DELEG`, 14 params | ramas (`JOIN co` y periodo de cada una), 2×(tip, año, mes, D, emp, 5) |
| `test_f053_r23_con_marca_sin_recursos_tambien` | 14 | 12 |
| `test_f053_r23_vinculados_registrados_por_el_mes_de_la_linea` | `_PERIODO_DELEG`, `JOIN … CASE`, 13 params | ramas, 2×(tip, año, mes, D, emp, prefijo) |
| `test_f053_d2bis_r23_las_mensuales_del_renombrado_por_su_mes` | ídem al primero | ídem al primero (con `ES_DELEG`, que lleva la `synckey`) |
| `test_f053_d2bis_r23_los_vinculados_del_renombrado_por_su_mes` | ídem al tercero | ídem al tercero |

Siguen: «no el SQL de antes» (`m.ano = ? AND m.mes = ? AND co.emp` ausente),
`?` = parámetros, `(obra_ide, obra_cod, parte_cod)` y la línea leída.

## Fase RED

**T2** (antes de T5), desde `services/dedicacion-transfer`:
`.venv/Scripts/python.exe -m pytest tests/test_f086_lectura_delegacion.py -k "r1_ or r2_ or r3_ or r4_ or r5_ or r6_ or r7_ or r8_ or r12_" -q --tb=line -p no:cacheprovider`

```
tests\test_f086_lectura_delegacion.py:135: assert (0 == 1)
tests\test_f086_lectura_delegacion.py:145: ValueError: not enough values to unpack (expected 2, got 1)
tests\test_f086_lectura_delegacion.py:163: AssertionError: assert 'SELECT h.ide...RDER BY h.ide' == 'SELECT h.ide... ORDER BY ide'
tests\test_f086_lectura_delegacion.py:163: AssertionError: assert 'SELECT h.ide...RDER BY h.ide' == 'SELECT h.ide... ORDER BY ide'
tests\test_f086_lectura_delegacion.py:174: AssertionError: assert ['%COSTE DELE...LEGACI%', ...] == [35, 2026, 10...ion:', 2, ...]
tests\test_f086_lectura_delegacion.py:184: assert (False)
tests\test_f086_lectura_delegacion.py:194: assert 514 == 1012
tests\test_f086_lectura_delegacion.py:214: assert 514 == 1012
tests\test_f086_lectura_delegacion.py:398: AssertionError: assert 'SELECT h.ide...RDER BY h.ide' == 'SELECT h.ide... ORDER BY ide'
tests\test_f086_lectura_delegacion.py:411: AssertionError: assert not True
FAILED tests/test_f086_lectura_delegacion.py::test_f086_r1_una_sentencia_con_union_all_sin_or_ni_case
FAILED tests/test_f086_lectura_delegacion.py::test_f086_r2_la_rama_del_parte_y_la_de_delegacion
FAILED tests/test_f086_lectura_delegacion.py::test_f086_r3_cada_rama_con_los_filtros_de_hoy[True]
FAILED tests/test_f086_lectura_delegacion.py::test_f086_r3_cada_rama_con_los_filtros_de_hoy[False]
FAILED tests/test_f086_lectura_delegacion.py::test_f086_r4_parametros_por_rama_en_el_orden_de_sus_marcadores
FAILED tests/test_f086_lectura_delegacion.py::test_f086_r5_un_order_by_ide_al_final_y_union_all
FAILED tests/test_f086_lectura_delegacion.py::test_f086_r6_un_trozo_lleno_y_el_siguiente
FAILED tests/test_f086_lectura_delegacion.py::test_f086_r6_quinientos_recursos_una_lectura
FAILED tests/test_f086_lectura_delegacion.py::test_f086_r8_vinculados_en_dos_ramas_una_lectura
FAILED tests/test_f086_lectura_delegacion.py::test_f086_r12_lo_que_no_cambia
10 failed, 3 passed, 67 deselected in 0.89s
```

Los 3 que pasan: R7 (la traducción no cambia) y los dos de
`r6_sin_ningun_recurso_no_lee` (ya no leía).

**T4** (antes de T5):
`.venv/Scripts/python.exe -m pytest tests/test_f053_cliente.py tests/test_f053_d2bis.py -k r23 -q --tb=line -p no:cacheprovider`

```
tests\test_f053_cliente.py:223: ValueError: not enough values to unpack (expected 2, got 1)
tests\test_f053_cliente.py:238: AssertionError: assert 14 == 12
tests\test_f053_cliente.py:261: ValueError: not enough values to unpack (expected 2, got 1)
tests\test_f053_d2bis.py:167: ValueError: not enough values to unpack (expected 2, got 1)
tests\test_f053_d2bis.py:181: ValueError: not enough values to unpack (expected 2, got 1)
FAILED tests/test_f053_cliente.py::test_f053_r23_el_parte_de_delegacion_por_el_mes_y_la_obra_de_la_linea
FAILED tests/test_f053_cliente.py::test_f053_r23_con_marca_sin_recursos_tambien
FAILED tests/test_f053_cliente.py::test_f053_r23_vinculados_registrados_por_el_mes_de_la_linea
FAILED tests/test_f053_d2bis.py::test_f053_d2bis_r23_las_mensuales_del_renombrado_por_su_mes
FAILED tests/test_f053_d2bis.py::test_f053_d2bis_r23_los_vinculados_del_renombrado_por_su_mes
5 failed, 2 passed, 28 deselected in 3.64s
```

(Los 2 que pasan son los «sin marca», que no se tocan.) **Sin RED** (fijan lo
de hoy, se anota): T1 `-k r13_` 67 en verde con el código de F-053; T3 `-k
"r9_ or r10_ or r11_"` 7 en verde. **Tras T6**: `test_f086…`, `test_f053_cliente`
y `test_f053_d2bis`, 122 en verde.

## Verificación MANUAL (T9, T10)

Ejecutadas por mí el 2026-12-05, SOLO LECTURA, con el script de
`progress/manual_F-086.md` desde la copia principal (`dev`, `df92fd7`):

- **M1 (R15): CUMPLE.** 30 líneas (6 meses × 4 mensuales + vinculados),
  **huellas idénticas** entre `dev` (`codigo F-053`) y la rama (`codigo dos
  ramas`), marca `'COSTE DELEGACI'` en las dos.
- **M2 (R16): CUMPLE.** Mensual 11/2026, mediana rama 1,01 s frente a `dev` sin
  marca 0,90 s: **1,12 veces** (umbral 1,5). Vinculados: 1,24 frente a 0,85 s.

El humano puede repetirlas con el comando del fichero.

## Pendiente

- Integrar y desplegar el transfer (lo decide el humano). `azure-apps`: no
  aplica (design §11, no cruza la frontera).
- Nada más fuera de alcance: ni índices en Sigrid, ni `partes_de_delegacion`,
  ni las copias de `partes`.

## Evidencias

| Evidencia | Valor |
|---|---|
| Tests del transfer | **2.364 passed** en 49,4 s (`pytest tests`, desde el servicio) |
| Tests nuevos de F-086 | 87, de ellos 67 del oráculo (60 + 6 + 1) |
| Cobertura de las líneas cambiadas | **100 %** (10/10, umbral 90 % del nivel `critico`), línea `PUERTA COBERTURA` |
| Mutantes | **2 generados, 2 muertos, 0 supervivientes**, campaña completa (2 ≤ 100), con 2 workers, sobre `af596b6` (código final de T7): `progress/mutacion_F-086.md` |
| Equivalentes | ninguno |
| Capa e2e | N/A: ningún requisito `(capa: e2e)`; solo el transfer |

**Lectura de la mutación.** Solo 2 mutantes en 50 líneas: el generador no muta
literales de texto, y casi todo el cambio es SQL. El riesgo real (una rama mal
escrita) no lo mide la campaña: lo cubren el SQL exacto de R3/R5/R6/R8 y el
oráculo, con las seis variantes equivocadas de arriba en rojo.

## Salida de `bash harness/init.sh`

Sobre `b8a446e`, solo, sin otra suite a la vez: **ENTORNO LISTO, sin `[KO]`**
(avisos previos: F-071 `blocked` y 449 de ruff). Raíz 2.344 passed, 47
skipped; api, front y transfer en verde (caché del verde de las 18:26-18:40,
mismo árbol: transfer 2.364 passed). `PUERTA COBERTURA` 100 % (10/10);
`PUERTA TAMAÑO` impl 211/220; `PUERTA CARRIL` N/A (`critico`); `CAPA E2E` N/A.
