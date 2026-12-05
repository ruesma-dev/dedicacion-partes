<!-- progress/review_F-086.md -->
Revisión completa (pasada 1) · diff `df92fd7..94c620d` (código final `af596b6`: `git diff af596b6..HEAD -- services docs specs` vacío)

# F-086 · Review principal

**Veredicto: CHANGES_REQUESTED, solo por el rastro.** El código, los tests y la equivalencia están bien y los doy por
aprobados: la pasada 2 puede ser incremental y mirar solo los cuatro cambios de abajo. Lo que falla es C5 (`tasks.md`
sin marcar, `features.json` sin rama) y C4 (las MANUAL de F-086 no están en `current.md`).

**Nivel de rigor:** `critico`, declarado (disparador 2: de estas lecturas salen las sobrantes que `poner_a_cero` escribe
en Sigrid). Exige fase RED, cobertura ≥ 90 %, mutación (uno por línea, completa con ≤ 100 candidatos) con 0
supervivientes sin aceptación del humano y MANUAL con comando y resultado real. Sin `harness/rigor.local.json`.

## Qué ejecuté

- `ARNES_SIN_CACHE=1 bash harness/init.sh` en el worktree, HEAD `94c620d`, solo: **exit 0, «ENTORNO LISTO», ningún
  `[KO]`, ninguna línea «(caché: …)»**. Raíz 2344 passed / 47 skipped, api 1949, front 824, transfer **2364**.
  `[OK] PUERTA COBERTURA: 100.0% de 10 líneas cambiadas cubiertas (10/10, umbral 90% (del nivel critico)…)`;
  `PUERTA TAMAÑO` en verde; `CAPA E2E: N/A (ningún servicio declara el bloque e2e)`. `git status` limpio al terminar.
- Todo lo mío, **fuera del árbol** (scratchpad, `git archive` de `df92fd7` y de HEAD), con el `.venv` del transfer:
  1. **El oráculo congela de verdad `df92fd7`.** El SQL y los parámetros que emite el cliente de `df92fd7` con marca
     (cargado de su fichero) son **idénticos** a `_f053_mensuales` / `_f053_vinculados` del test, en 54 combinaciones
     (empresas 1 y 2, texto en la entrada, recursos `None`, `[]`, `[None, 0]`, 1, repetidos, 501 y 1.199, `solo_m`).
  2. **R9.** Sin marca (`None`, `""`, `"   "`), tip 35 y 36: mismo SQL, mismos parámetros y mismas líneas que
     `df92fd7` en 204 combinaciones.
  3. **Diferencial aleatorio en SQLite** (3.000 juegos de tablas con nulos en `res`, `synckey`, `ano`, `mes`, `obride`,
     `reside`, `can`; marca en mayúsculas y minúsculas, `synckey` de otro año y de prefijo suelto; obras inexistentes y
     de otra empresa): **24.000 lecturas con las mismas filas en el mismo orden** que el SQL de `df92fd7`, 651 filas por
     la rama del parte y 431 por la de delegación. Tiene potencia: 7 variantes equivocadas de `_RAMAS_DELEG` (periodo o
     obra cruzados, sin `NOT`, `NOT` en las dos, sin `_ES_DELEG`) dan filas distintas, las 7.
  4. **M1 repetida por mí (SOLO LECTURA)**, script de `progress/manual_F-086.md` tal cual, desde la copia principal
     (`df92fd7`): **30 líneas idénticas**, mismas filas que anota el implementer (405/2.616, 442/2.833, 457/3.041 + 587,
     20/1.738 + 23, 0/6, 389/2.474). En 1, 6, 10/2026 y 12/2025 hay más de 500 recursos: **el trozo de 1.012
     parámetros corrió en SQL Server**. M2 no la repetí. Ni `ejecutar` ni `.env` leído; copia principal sin cambios.
  5. **Mutantes a mano del texto SQL** (abajo): 15 de 15 muertos con los tests de la feature.

## Lo que pidió el líder

1. **Mismas filas que F-053.** Demostrado en lógica de tres valores: la rama del parte exige `NOT _ES_DELEG` = TRUE y
   la de delegación `_ES_DELEG` = TRUE, así que son **disjuntas**; si `_ES_DELEG` es UNKNOWN (`m.ano` nulo), F-053 la
   excluía (`UNKNOWN AND …`) y las dos ramas también. En las filas que F-053 elegía, el `CASE` daba la obra de su rama.
   `h.ide` es único (todas las `JOIN` van a `ide`), así que `ORDER BY ide` da el mismo orden. Con recursos, el `IN`
   del trozo va en las dos ramas y los trozos son los mismos. Vinculados (D2), igual. Comprobado además en 1, 3 y 4.
   **La traducción de dialecto no esconde nada**: cambia `ISNULL(`→`IFNULL(` y `? + CAST(`→`? || CAST(` por igual en
   los dos SQL, con la misma semántica de nulos (`NULL || x` es NULL, como `NULL + x` en T-SQL). El oráculo **no**
   distingue `UNION` de `UNION ALL` (SQLite, filas distintas): lo cubren los tests de texto (M7, abajo). Lo propio de
   T-SQL (alias en `ORDER BY` de una unión, tipos de `obride`, 1.012 parámetros) solo lo prueba M1, y pasa.
2. **Los cinco tests de design §6.4.** El diff de `test_f053_cliente.py` (3 hunks) y `test_f053_d2bis.py` (2 hunks)
   coincide con la tabla: cambian el `CASE`, `_PERIODO_DELEG` y la lista de parámetros (14 → 12, 13 → 14), y siguen
   nombre, datos, «no el SQL de antes», `?` = parámetros y `(obra_ide, obra_cod, parte_cod)` / la línea leída. Ningún
   otro test existente cambia (`--stat`: solo esos dos y el nuevo). RED de los cinco en el informe (5 failed).
3. **Sin marca, lo de siempre (R9).** Ramas sin marca intactas en el diff; punto 2 de arriba; trozos, `truncated` (R10,
   una sola llamada y excepción) y nº de parámetros (`_marcas == len(params)` en todos).
4. **Mutación.** Recalculado (puro): alcance **50 líneas**, **2 mutantes** (l. 657 `+=`→`-=`, l. 659 `+`→`-`),
   iguales al informe. El 2 es legítimo: el generador no muta literales de texto (control sin alcance: 30 mutantes en
   l. 600-725, ninguno en el SQL). **La campaña no mide el cambio**: sus dos mutantes son `TypeError` que mata cualquier
   test que pase por `_dos_ramas`. Lo que sí lo mide son los tests de texto exacto (R3, R5, R6, R8) y el oráculo, y mis
   15 mutantes del SQL lo confirman. **Para `critico` basta** con esa tabla como campaña a mano reproducible (abajo).
   Tiempo total 169,8 s (> 60 s: no la reejecuto), 2 workers, base 77,8 s, 36,9 s por mutante juzgado: coherente.
   Lo demás de la campaña, a la pasada de evidencias.
5. **M1 y M2.** El script hace solo `SELECT` por `sigrid-api` (`lineas_mensuales_del_periodo`,
   `lineas_por_synckey_del_periodo`); importar `prueba_escritura_porcentajes` no ejecuta nada (`__main__` en l. 812); el
   `.env` lo lee pydantic desde el cwd. Lo anotado cuadra con el script (30 líneas = 6 meses × 5) y con mi repetición.
   M2: mediana 1,01 frente a 0,90 s (1,12 veces), con el criterio de design §8 (rama con marca contra `dev` sin marca).
6. **Copias de `partes`.** `git diff df92fd7..HEAD` vacío en `partida_catalog.py`, `partida_matcher.py`,
   `text_match.py`, `cuenta_analitica.py` y `estado_parte.py`. SQL parametrizado: la marca, el prefijo y los recursos
   van como `?`; `_RAMAS_DELEG` y la plantilla son constantes sin datos (`format` solo mete `{obra}`/`{periodo}`).
   Barrido del diff (`password|secret|token|api_key|AccountKey|Server=|Pwd=`, IPv4, GUID, correos, `€`, nombres
   propios): nada. Los datos del test son inventados (`ide`, códigos de obra ya usados por F-053).

## Mutantes a mano del SQL (RM4, copia de HEAD en el scratchpad; `pytest tests/test_f086_lectura_delegacion.py`)

Fragmento original → mutado (único en el fichero) · fallos con los 87 de F-086 / con los 67 de R13. M1 rama del parte
`m.ano = ? AND m.mes = ? AND NOT` → `h.ano … h.mes …` · 23/17. M2 la de delegación por `m.ano`/`m.mes` · 37/30. M3
`("m.obride", f"m.ano` → `("h.obride", …` · 24/17. M4 `("h.obride", f"h.ano` → `("m.obride", …` · 34/27. M5 `AND NOT
{_ES_DELEG}")` → `AND {_ES_DELEG}")` · 40/33. M6 `h.mes = ? AND {_ES_DELEG}")` → `… AND NOT …` · 38/31. M7 `" UNION
ALL ".join` → `" UNION ".join` · **7/0** (solo los de texto). M8 `int(ano), int(mes),` → `int(mes), int(ano),` · 41/36.
M9 `co.ide = {obra}` de la mensual → `= m.obride` · 31/25. M10 `"{obra} AS obride, "` → `"m.obride AS obride, "` · 31/25.
M11 `in _RAMAS_DELEG:` → `in _RAMAS_DELEG[:1]:` · 37/27. M12 `"AND co.emp = ? AND ISNULL(h.can` → `"AND ? IS NOT NULL
AND ISNULL(h.can` · 21/16. M13 `"AND co.emp = ? AND h.synckey LIKE ?"` → `"… AND ? IS NOT NULL"` · 5/4. M14
`*self._params_deleg(),` → `*reversed(self._params_deleg()),` · 35/30. M15 el `IN` del trozo fuera (recursos en `cola`) · 41/36.

## Cambios requeridos (todos del rastro; ninguno toca código)

1. **`specs/F-086-lectura-mes-delegacion/tasks.md`: las 11 tareas siguen `[ ]`** (C5). T1-T8 y T11 están hechas con su
   commit `F-086 Tn:` (`19cffda`…`af596b6`, `da45a89`); T9 y T10, hechas por el implementer (`b8a446e`). Marcarlas `[x]`
   (T9/T10 con quién y cuándo). El implementer dice que el encargo le prohibía tocar la spec: entonces lo hace el líder.
2. **`progress/current.md`: las MANUAL de F-086 no están** (C4). Ni en «⚠ Lo que espera al humano» ni con su comando:
   la l. 6 no enlaza `progress/manual_F-086.md`. Añadir M1 y M2 con ese enlace (el comando exacto vive allí), quién las
   ejecutó y cuándo (el implementer, 2026-12-05, cumplen; M1 repetida por el reviewer, idéntica), y **qué le queda al
   humano**: el fichero dice que «no sustituyen su verificación», así que hay que decir si las repite antes de desplegar.
3. **`harness/features.json`, F-086 sin `"branch"`** (C5, «refleja el estado real»): todas las cerradas la llevan y
   `BACKLOG.md` sale con la columna Rama vacía. `"branch": "feature/F-086-lectura-mes-delegacion"`.
4. **`progress/impl_F-086.md`, «Evidencias», fila Mutantes: falta el nº de workers** (C4 bis; hoy solo está en el
   informe de mutación): «con 2 workers». Cabe en el tope (215/220).

## Observaciones (no bloquean)

- **O1 · design §10 dice que `_ES_DELEG` «nunca es nulo»** y no es así (`m.ano` nulo → UNKNOWN). La conclusión vale
  (ver punto 1) y el implementer lo dejó escrito. Si se toca la spec por el cambio 1, corregir esa frase.
- **O2 · La entrada de F-086 en `features.json`** conserva el criterio «los tests de F-053 … siguen en verde sin
  cambiar» y la «CAUSA PROBABLE … índice de `hmo(ano, mes)`», que D1 (humano, 2026-12-05) y design §2 desmienten. Una
  nota en la entrada que remita a D1 evita que `BACKLOG.md` contradiga la spec aprobada.
- **O3 · M7 solo lo cazan los tests de texto**: que R5 siga comparando la sentencia entera (el oráculo no lo ve).

## Checkpoints

**C1** [x] `ARNES_SIN_CACHE=1 bash harness/init.sh` exit 0, sin «(caché: …)». [x] Ficheros base presentes.
**C2** [x] Una activa (F-086). [x] Comprometida por el humano (`6998184`). [x] Rama de la feature. [x] `current.md`
l. 6 describe F-086 (salvo el cambio 2). [x] F-053, la última `done`, con resumen en `history.md`.
**C3** [x] Hexagonal: solo `infrastructure/sigrid/`; dominio y aplicación intactos. [x] El test nuevo lleva su ruta en
la primera línea. [x] Sin `print` (solo en el script de la MANUAL, que es su salida), TODO ni secretos; sin dependencias
nuevas (`sqlite3` es de la biblioteca estándar, previsto en design §7). [x] Las tres trampas: sin escala, sin
postventa, sin escritura nueva.
**C3 bis** N/A: no toca `docs/referencia/`. **C3 ter** [x] D1-D3 con fecha y origen (humano, 2026-12-05, «ok»); M1/M2
atribuidas al implementer con fecha. **C3 quater** N/A: design §11 responde «no» (mismas tablas, mismo endpoint).
**C4** [x] R1-R14 trazables y en verde (tabla). [x] Sin red ni BBDD de Sigrid (`sqlite3` en memoria). **[ ] MANUAL en
`current.md` con su comando: cambio 2.** [x] Dobles: `ClienteSQL` y `ClienteLite` heredan del cliente real y solo
sustituyen `_read` (existe, l. 253, misma firma).
**C4 bis** [x] `critico`. [x] Fase RED con salida real: T2 (10 failed, R1-R8 y R12) y T4 (5 failed, los de §6.4);
R7, R9-R11 y R13 sin RED, declarado (fijan lo de hoy, design §7). [x] Cobertura `[OK]` 100 % (10/10). [x] Totales de
mutación recalculados (2 = 2). Mutación (RM1-RM6, supervivientes): **pendiente: pasada de evidencias**; RM7 N/A (no
hay un orden entre colaboradores). [ ] «Evidencias» sin el nº de workers: cambio 4. Capa e2e N/A (`CAPA E2E: N/A`).
[x] Ningún N/A sin motivo. **C4 ter** N/A: no existe `harness/rutas_sensibles.json`.
**C5** **[ ] `tasks.md` sin marcar: cambio 1.** [x] Sin temporales; árbol limpio. **[ ] `features.json` sin rama:
cambio 3.**

## Trazabilidad (requisito → test, en verde; `test_f086_` salvo indicación)

R1 `r1_una_sentencia_con_union_all_sin_or_ni_case` · R2 `r2_la_rama_del_parte_y_la_de_delegacion` · R3
`r3_cada_rama_con_los_filtros_de_hoy` ×2 · R4 `r4_parametros_por_rama_…` · R5 `r5_un_order_by_ide_al_final_…` · R6
`r6_un_trozo_lleno_…`, `r6_quinientos_…`, `r6_sin_ningun_recurso_no_lee` ×2 · R7 `r7_la_linea_de_delegacion_…` · R8
`r8_vinculados_en_dos_ramas_…` · R9 `r9_sin_marca_el_sql_de_siempre` ×3 · R10 `r10_truncated_sube_sin_filas` ×3 · R11
`r11_cada_lectura_con_su_nombre` · R12 `r12_lo_que_no_cambia` · R13 `r13_mensuales_…` ×60, `r13_vinculados_…` ×6,
`r13_el_juego_de_casos_distingue` · R14 los cinco de design §6.4. R15-R16: M1 y M2 (`progress/manual_F-086.md`).

## Propuesta de protocolo (no aplicada; para `CHECKPOINTS.md` C4 bis y `arnes-base`)

Si el cambio es sobre todo **texto SQL u otros literales**, el generador da casi 0 mutantes (aquí 2 triviales en 50
líneas): extender la «campaña MANUAL» de «la automática dio 0» a «no muta el riesgo central», con tabla exacta como la de arriba.
