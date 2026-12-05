# F-086 · Diseño: la lectura del mes con el parte de delegación, en dos ramas

## 0. Nivel de rigor

**`critico`** (propuesto por el líder; confirmado). Disparador 2 de «Niveles
de rigor» (`CHECKPOINTS.md`): no es una lectura para un informe, es la
**entrada de escrituras en producción** (Sigrid, base `ruesma`, transfer en
modo real desde el 2026-10-01). De `lineas_mensuales_del_periodo` salen las
sobrantes que `pipelines/poner_a_cero.py` pone a 0 en Sigrid
(`reglas_obra_cero.sobrantes`, vía `lecturas_lote._cargar_mensuales` y
`registro_lote`), y de las dos lecturas, lo que «Traer de Sigrid» da por
registrado (`porcentajes_existentes`). Una fila de más o de menos pone a 0 una
línea ajena o deja viva una sobrante. Es un cambio sin cambio de contrato,
pero no un refactor inocuo: por eso el oráculo de R13 y la huella de M1.

## 1. Servicio y límite

| Servicio | Qué cambia | Por qué ahí |
|---|---|---|
| `dedicacion-transfer` | El SQL de dos lecturas del cliente de Sigrid | Son suyas (F-053 R23, F-054, F-069) |
| `dedicacion-api`, `dedicacion-front` | Nada | Reciben las mismas líneas |

Ninguna responsabilidad nueva; nada de otro servicio. Despliegue: solo el
transfer.

## 2. La causa, medida (2026-12-05, SOLO LECTURA, empresa 1)

Scripts en el scratchpad de la sesión (fuera del repo): catálogo `sys` y
tiempos con `SigridWriteClient._read`, desde la copia principal (`dev`).

- **No hay índice de periodo.** `hmo` (7.013 filas) y `hmores` (339.325) son
  montones sin índice en `ano`/`mes`; `hmores` sí lo tiene en `hmoide`. `con`
  tiene 2,2 M de filas. La hipótesis del backlog («pierde el índice de
  `hmo(ano, mes)`») no se sostiene: ese índice no existe.
- **Lo que pasa** (deducido de los tiempos; el plan no se puede leer por
  `sigrid-api`, solo admite `SELECT`): el SQL de antes filtra `hmo` por el
  periodo (pocos partes) y baja a `hmores` por `hmoide`. El `OR` de
  `_PERIODO_DELEG` mezcla el periodo del parte (`m`) con el de la línea
  (`h`): ningún filtro de una sola tabla lo implica y el motor recorre
  `hmores` entera. Partido en dos ramas, cada una vuelve a filtrar primero:
  la del parte por `m.ano`/`m.mes`, la de delegación por `_ES_DELEG` sobre
  `hmo` (7.013 filas).
- **Tiempos** (segundos por lectura, cliente → `sigrid-api` → SQL; un
  `SELECT ?` trivial cuesta 0,54-1,12: la mayor parte es el viaje):

| Lectura, 2026 | `dev` sin marca | F-053 | F-053 + `OPTION (RECOMPILE)` | Dos ramas |
|---|---|---|---|---|
| Mensuales 11 (20 filas), 5 vueltas | 0,59-1,21 | 3,75-4,42 | 3,68-4,37 | 0,73-1,20 |
| Mensuales 10 (457 filas, 30 del parte de delegación) | 0,67-1,21 | 3,75-4,17 | — | 0,84-1,16 |
| Vinculados 11 (23 filas), 6 vueltas | 0,51-1,26 | 1,16-1,71 | — | 0,90-1,65 |
| Vinculados 10 (587 filas) | 0,73-0,91 | 1,37-1,60 | — | 0,94-1,46 |

  Estabilidad: las dos ramas, meses 1 a 12 de 2026 dos vueltas, 0,92-1,46 s
  frente a 0,90-1,90 de `dev`. Con un trozo de 500 recursos (1.012
  parámetros): 0,94-2,46 s y un valor suelto de 4,40 la primera vez.
- **Mismas filas**: el SQL de dos ramas frente al de F-053, 24 combinaciones
  (meses 1, 6, 10, 11 y 12 de 2026 y 12 de 2025 × sin/con recursos × `solo_m`
  sí/no): **iguales todas**, mismas `LineaMensualSigrid` en el mismo orden
  (hasta 3.041 filas, 92 del parte de delegación). Vinculados 10 y 11:
  iguales.

## 3. Ficheros a crear

| Fichero | Qué |
|---|---|
| `services/dedicacion-transfer/tests/test_f086_lectura_delegacion.py` | R1-R13 (§7) |
| `progress/manual_F-086.md` | M1 y M2 con su comando exacto y su resultado (§8) |

## 4. Ficheros a modificar

| Fichero | Qué cambia |
|---|---|
| `services/dedicacion-transfer/infrastructure/sigrid/sigrid_write_client.py` | `_PERIODO_DELEG` → `_RAMAS_DELEG`; `_dos_ramas` nuevo; el SQL con marca de `_mensuales_con_delegacion` y de `lineas_por_synckey_del_periodo`; docstrings (§6) |
| `services/dedicacion-transfer/tests/test_f053_cliente.py` | `[D1]` Solo las aserciones de texto y parámetros de tres tests de R23 (§6.4) |
| `services/dedicacion-transfer/tests/test_f053_d2bis.py` | `[D1]` Ídem en dos tests de R23 (§6.4) |

## 5. Ficheros que NO se tocan

- `_ES_DELEG`, `_params_deleg`, `_linea_mensual`, la rama sin marca de los
  dos métodos y `partes_de_delegacion` (mismo fichero).
- `application/services/porcentajes_existentes.py`, `lecturas_lote.py`,
  `reglas_obra_cero.py`, `pipelines/*`: reciben lo mismo.
- `prueba_escritura_porcentajes.py`: la verificación va en un script de
  `progress/manual_F-086.md`, no como fase nueva.
- Las copias de `partes` (`partida_catalog.py`, `partida_matcher.py`,
  `text_match.py`, `cuenta_analitica.py`, `estado_parte.py`).
- `docs/ARCHITECTURE.md` (la regla 27 y `#regla-traer-sigrid` describen qué
  se lee, no cómo: siguen ciertas), `docs/INTEGRACION.md`, `azure-apps/`.
- Sigrid: ni índices ni nada (§10).

## 6. El cliente (`sigrid_write_client.py`, capa infrastructure)

### 6.1 La constante

`_PERIODO_DELEG` desaparece. En su lugar, junto a `_ES_DELEG`:

```python
#: F-086: las dos ramas del `UNION ALL` de las lecturas con el parte de
#: delegación, (obra, periodo): la del parte, por SU periodo y SU obra; la de
#: delegación, por los de la línea (F-053 R23). Sustituye al `OR` de F-053,
#: que obligaba a recorrer `hmores` (sin índice de periodo; design §2).
_RAMAS_DELEG = (
    ("m.obride", f"m.ano = ? AND m.mes = ? AND NOT {_ES_DELEG}"),
    ("h.obride", f"h.ano = ? AND h.mes = ? AND {_ES_DELEG}"),
)
```

### 6.2 El ayudante

`_dos_ramas(self, plantilla: str, ano: int, mes: int, empresa: int, cola:
list) -> tuple[str, list]`: formatea `plantilla` (lleva `{obra}` y
`{periodo}`, y sus `?` en este orden: `c.tip`, el periodo con `_ES_DELEG`,
`co.emp` y los de `cola`) con cada rama de `_RAMAS_DELEG`; las une con
`" UNION ALL "` y añade `" ORDER BY ide"`. Parámetros: por rama, `[self._tip,
ano, mes, *self._params_deleg(), empresa, *cola]`, primero la del parte.
Puro (no lee).

### 6.3 Las dos lecturas con marca

`_mensuales_con_delegacion` (misma firma): la plantilla es la SELECT de hoy
con `{obra}` en la columna `obride` y en `JOIN con co ON co.ide = {obra}`, y
`WHERE c.tip = ? AND ISNULL(m.reside, 0) = 0 AND {periodo} AND co.emp = ?
AND ISNULL(h.can, 0) <> 0` (+ `AND a.cod LIKE 'M%'` con `solo_m`). Sin
recursos: `_dos_ramas(plantilla, ano, mes, empresa, [])`. Con recursos: por
cada trozo de `_trozos` (igual que hoy), la plantilla + ` AND h.reside IN
(?,…)` y `cola` = el trozo. Cada sentencia, por `self._lectura(
"lineas_mensuales_del_periodo", …)` y `_linea_mensual`.

`lineas_por_synckey_del_periodo` con marca `[D2]`: su SELECT de hoy con
`JOIN con co ON co.ide = {obra}`, `WHERE c.tip = ? AND ISNULL(m.reside, 0) =
0 AND {periodo} AND co.emp = ? AND h.synckey LIKE ?` y `cola` =
`[f"{prefijo}%"]`. UNA lectura.

Sin marca, las dos ramas de hoy quedan intactas (R9). Docstrings: una línea
«F-086: dos ramas con `UNION ALL` (design §2)» en cada método y en el
docstring del módulo, junto a F-053.

### 6.4 Los tests de R23 que fijan el SQL `[D1]`

Fijan el texto de `_PERIODO_DELEG`, el `CASE` de la obra y la lista exacta de
parámetros, así que **ningún arreglo del SQL los deja intactos** (§10).
Cambian solo esas aserciones, a la forma nueva (ramas de R2, parámetros de
R4); el nombre, los datos (`FILA_MENSUAL`, `MARCA`, `D`, `ES_DELEG`) y las
aserciones de comportamiento siguen:

| Test | Cambia | Sigue |
|---|---|---|
| `test_f053_cliente.py::test_f053_r23_el_parte_de_delegacion_por_el_mes_y_la_obra_de_la_linea` | `CASE`, `_PERIODO_DELEG`, `params` | `(obra_ide, obra_cod, parte_cod)`, «no el SQL de antes», `?` = parámetros |
| `…::test_f053_r23_con_marca_sin_recursos_tambien` | 14 → 12 parámetros | sin `a.cod LIKE 'M%'` |
| `…::test_f053_r23_vinculados_registrados_por_el_mes_de_la_linea` | `_PERIODO_DELEG`, `JOIN … CASE`, `params` | la línea leída, `?` = parámetros |
| `test_f053_d2bis.py::test_f053_d2bis_r23_las_mensuales_del_renombrado_por_su_mes` | ídem al primero | `_ES_DELEG` (con la `synckey`) en las dos ramas |
| `…::test_f053_d2bis_r23_los_vinculados_del_renombrado_por_su_mes` | ídem al tercero | ídem |

Los de «sin marca» (`test_f053_r23_sin_marca_…`, `…_vinculados_registrados_
sin_marca_…`) y todos los demás no se tocan. El reviewer contrasta el diff de
esos dos ficheros con esta tabla.

## 7. Tests nuevos (`test_f086_lectura_delegacion.py`, sin red ni BBDD)

- **Doble**: `ClienteSQL` como el de `test_f053_cliente.py` (`_read`
  sustituido, anota SQL y parámetros). R10, con `httpx.post` emulado
  respondiendo `truncated: true`, como hace F-053 en R9. R11, con
  `medir_lecturas`.
- **R1-R8, R12**: aserciones sobre el texto (dos ramas, `UNION ALL`, un `ORDER
  BY ide` al final, ni `CASE` ni `OR` de periodos), parámetros por rama, `?`
  = parámetros; con 1, 500 y 501 recursos (dos lecturas, 1.012 parámetros la
  llena); sin recursos ni `resides=[]`.
- **R9**: el SQL y los parámetros sin marca, comparados con una copia literal
  de los de hoy.
- **R13, oráculo en SQLite** (`sqlite3` de la biblioteca estándar, en
  memoria; no es una BBDD del proyecto): el SQL de F-053 de las dos lecturas
  va **congelado** en el test como literal (copia del de `df92fd7`). Tablas
  mínimas con las columnas que leen las consultas y un juego de filas con los
  casos de R13; los dos SQL pasan por la misma traducción de dialecto
  (`ISNULL(`→`IFNULL(`, `? + CAST(`→`? || CAST(`) y se comparan las filas
  enteras en orden, para mensuales (sin/con recursos, `solo_m` sí/no) y
  vinculados. Probado en prototipo el 2026-12-05: mismas filas, y una línea
  de parte normal de otro mes (rama del parte) y una de delegación de otra
  empresa (excluida) lo distinguen. El `LIKE` de SQLite no distingue
  mayúsculas en ASCII, como `CI_AS`; el juego no usa letras acentuadas.
- **Fase RED** (en `progress/impl_F-086.md`): R1-R8 y los cinco de §6.4 fallan
  antes del cambio; R9, R10-R12 y R13 pasan antes (fijan lo de hoy: sin RED,
  se anota).

## 8. Verificación MANUAL (humano; SOLO LECTURA, nunca `ejecutar`)

Desde `services/dedicacion-transfer` de la **copia principal** (su `.env`;
nadie lo lee ni lo cambia) con su `.venv`. Estas lecturas no dependen del
modo pruebas. El script (here-string en `progress/manual_F-086.md`, como el
M1 de F-053) recibe la raíz del código a probar (`sys.path.insert(0, raíz)`):
la copia principal en `dev` o el worktree de la rama.

- **M1 (R15)**: por cada combinación de R15, número de filas y SHA-256 de
  `repr` de las `LineaMensualSigrid` / `LineaVinculadoSigrid` en orden. Se
  ejecuta con la raíz de `dev` y con la de la rama: **huellas idénticas**.
- **M2 (R16)**: el bucle de M1 de F-053 (mensuales y vinculados de 11/2026),
  seis procesos alternando raíz `dev` sin marca y raíz de la rama con marca
  (tres vueltas). Cumple si la mediana de la rama ≤ 1,5 × la de `dev` en
  mensuales (la mediana, por el ruido del viaje: §2); se anotan las seis.

## 9. Decisiones

| Decisión | Opciones | Recomendado | Decidido |
|---|---|---|---|
| D1 Los cinco tests de R23 de F-053 fijan el texto del SQL y la lista de parámetros: el criterio «siguen sin cambiar» es imposible con cualquier arreglo del SQL (§10) | (a) cambian solo sus aserciones de texto y parámetros (§6.4); nombre, datos y aserciones de comportamiento siguen, y el oráculo de R13 prueba las mismas filas; (b) no se tocan, y F-086 no se hace | (a) || 2026-12-05, humano: «ok» a la recomendación (a) |
| D2 Alcance | (a) las dos lecturas con marca (mensuales y vinculados) pasan a dos ramas; (b) solo la mensual, que es la del criterio | (a): una sola forma para la regla, `_PERIODO_DELEG` desaparece y la de vinculados también baja (1,49 → 1,22 s de media en 10/2026) || 2026-12-05, humano: «ok» a la recomendación (a) |
| D3 Cómo se prueba «las mismas filas» sin BBDD | (a) oráculo en SQLite en memoria con el SQL de F-053 congelado (§7) más la huella de M1; (b) solo aserciones de texto y la huella de M1 | (a): es la única prueba automática de la equivalencia que sobrevive al merge || 2026-12-05, humano: «ok» a la recomendación (a) |

## 10. Riesgos y alternativas descartadas

- **`OPTION (RECOMPILE)` u otra pista sin parámetros**, que dejaría los tests
  de R23 intactos: medida, no mejora (3,68-4,37 s). Sin parámetros nuevos no
  hay forma de decirle al motor el periodo del parte por separado.
- **Dos lecturas con los `ide` de `partes_de_delegacion`** (propuesta del
  backlog): un viaje más a `sigrid-api` cuesta 0,5-1,1 s (§2), así que no
  entra en 1,5 veces; y no da el mismo conjunto: esa lectura mira la obra
  `GG` y el año, y `_ES_DELEG` reconoce el parte en cualquier obra y año
  (en pruebas, el de la 0404).
- **Retorcer el SQL para que conserve el texto y los parámetros de hoy** (un
  `WITH` que recoloque los marcadores): se descarta, sería escribir el SQL
  para los tests.
- **Crear un índice en Sigrid**: no es nuestro y no hace falta.
- **`UNION` en vez de `UNION ALL`**: fallaría (`tex` es `text`,
  `azure-apps/sigrid_api.md`) y no hace falta: las ramas son disjuntas
  (`_ES_DELEG` es UNKNOWN si `m.ano` es nulo, y entonces ninguna rama ni el SQL de F-053 cogen la fila; si no, el `NOT` las separa; review O1); `ORDER BY ide` da el
  orden de hoy.
- **Riesgo: plan distinto en otro mes o con más datos.** Medido en 12 meses;
  `hmo` es pequeña y crece un parte por obra y mes. M2 se repite si el
  `medir` de F-055 muestra la lectura lenta.
- **Riesgo: parámetros.** Con un trozo lleno, 1.012 (< ~2.100).

## 11. Frontera

¿Cruza la frontera del proyecto? **No.** Lee las mismas tablas de Sigrid por
la misma ruta (`sigrid-api`, `POST /api/sql/read`) con el mismo tope de filas;
cambia solo el texto del `SELECT`. Ni endpoint, ni tabla, ni variable, ni
recurso compartido: `azure-apps/dedicacion.md` no se toca.

## 12. Encaje en la arquitectura

Infrastructure del transfer (hexagonal): el adaptador de Sigrid cambia cómo
pregunta, no qué devuelve. Dominio, aplicación y contrato api ↔ transfer,
igual. Regla 27 (`#regla-delegacion`) y `#regla-traer-sigrid`, sin cambios.
