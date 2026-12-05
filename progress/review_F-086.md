<!-- progress/review_F-086.md -->
Revisión incremental desde 52f59ae (pasada 2) · delta `52f59ae..275ebb0`: 6 ficheros, ninguno de código ni de tests

# F-086 · Review principal

**Veredicto: APPROVED** (pasada 2, HEAD `275ebb0`). Los cuatro cambios de la pasada 1 están hechos y bien; O1 y O2,
recogidas. El código no se ha movido desde el que aprobé (`git diff af596b6..HEAD -- services` vacío). Lo que queda
del rastro (abajo) no bloquea: dos matices de F-086 y restos de sesiones anteriores en `current.md`.

**Historia:** pasada 1 (`52f59ae`) CHANGES_REQUESTED solo por el rastro, ciclo 1 de 2; código, tests y equivalencia
aprobados allí. **Nivel:** `critico`, declarado; sin `harness/rigor.local.json`. La campaña la juzga el reviewer de
evidencias.

## Qué ejecuté en esta pasada

- `ARNES_SIN_CACHE=1 bash harness/init.sh` en el worktree, HEAD `275ebb0`, sin otra suite a la vez: **exit 0,
  «ENTORNO LISTO», ningún `[KO]`, ninguna línea «(caché: …)»**. Raíz 2344 passed / 47 skipped, api 1949, front 824,
  transfer 2364. `PUERTA COBERTURA` 100 % (10/10); `PUERTA TAMAÑO` en verde; `BACKLOG.md al día`. Árbol limpio.
- El diff del delta, entero, y `progress/current.md` **entero** (732 líneas), como pidió el líder.

## Los cuatro cambios de la pasada 1

1. **`tasks.md`**: T1-T11 en `[x]`; T9 y T10 dicen quién, cuándo y el resultado. Commits `F-086 Tn:` de T1-T8 y T11.
2. **`current.md`**: entrada de F-086 en «⚠» (l. 509) con el enlace a `progress/manual_F-086.md`, desde dónde se
   lanzan, quién las hizo y el resultado; la l. 6 describe la pasada 1 y el ciclo. Cumple C4.
3. **`features.json`**: `"branch": "feature/F-086-lectura-mes-delegacion"`; `BACKLOG.md` regenerado (la puerta lo da al día).
4. **`impl_F-086.md`**: «con 2 workers» en la fila Mutantes; tope 215/220.
- **O1**: design §10 ya dice que `_ES_DELEG` es UNKNOWN con `m.ano` nulo y que entonces ninguna rama ni F-053 cogen la
  fila. Correcto. **O2**: nota del líder fechada en la descripción de F-086 (remite a D1 y a design §2). **O3**: sin
  cambio, y está bien: R5 compara la sentencia entera (`sql == _union(...)`).

## Lo que queda del rastro (lista completa; nada bloquea)

De F-086:
- **N1 · «⚠» l. 509: «Al humano le queda: opcional, repetirlas antes de desplegar; no bloquean el cierre».** Es una
  propuesta del líder, no una decisión del humano: la spec que aprobó el humano dice que T9 y T10 son «MANUAL
  (humano)». Hay que rotularla como propuesta, por ejemplo «propuesta del líder, a confirmar por el humano en la
  PARADA 2». Y en la PARADA 2 hay que preguntarle si acepta la ejecución del implementer como T9 y T10.
- **N2 · `tasks.md` T10 (M2) dice «M1 repetida por el reviewer, idéntica»**: es verdad, pero es de T9. Lo que vale
  para T10 es que **M2 no la repitió el reviewer**.

Restos de sesiones anteriores en `current.md` (contradicen el estado de hoy; para podar, como pide el propio rastro):
- l. 24, F-081: «Siguiente en el backlog: F-071». F-071 está `blocked` (l. 22).
- l. 28, F-076: «Siguiente: **F-080** …; después, F-071». F-080 está cerrada y desplegada (l. 26).
- l. 87-97, «Para retomar (sesión nueva)»: termina en «**Siguiente:** F-076 (línea 4)». F-076 está cerrada desde el
  2026-11-24, y la línea 4 hoy es F-070.
- l. 36, arnés 1.10.1: «nada está en `todo`, el líder pedirá qué comprometer». Hoy hay 3 en `todo` (`BACKLOG.md`).
- l. 491-505, «Lo siguiente, por prioridad»: «**Hoy (2026-11-24):** … después, F-080 … y F-071». Lo de hoy es F-086 en
  review y, después, el orden de `BACKLOG.md` (F-083…).

Lo demás de F-086 en `current.md` cuadra con el repositorio. La l. 6 y la l. 509 coinciden entre sí, con
`manual_F-086.md` y con mi repetición de M1. F-053 (l. 8 y l. 510) remite a F-086 por la lentitud, y es coherente.

## Resumen de la pasada 1 (código; sigue valiendo)

- **Mismas filas que F-053**, demostrado con lógica de tres valores. Las ramas son disjuntas (`NOT _ES_DELEG` frente
  a `_ES_DELEG`). Con UNKNOWN, F-053 y las dos ramas excluyen la fila. El `CASE` daba la obra de la rama, `h.ide` es
  único y el `IN` del trozo va en las dos.
- **Comprobaciones fuera del árbol** (scratchpad, `git archive`):
  - El oráculo del test es el SQL que emite `df92fd7`, texto y parámetros, en 54 combinaciones.
  - Sin marca, el SQL y los parámetros son idénticos a los de `df92fd7` en 204 combinaciones (R9).
  - Diferencial aleatorio en SQLite: 24.000 lecturas iguales sobre tablas con nulos, con 651 y 431 filas por rama. Caza
    7 de 7 variantes equivocadas.
  - **M1 repetida en SOLO LECTURA** desde la copia principal: 30 líneas idénticas, y el trozo de 1.012 parámetros
    corrió en SQL Server.
- **Los cinco tests de design §6.4**: el diff coincide con la tabla. Ningún otro test existente cambia.
- **Copias de `partes`**: sin cambios. SQL parametrizado. Sin secretos, nombres ni precios.
- **Mutación.** Recalculada a mano: 50 líneas y **2 mutantes**, igual que el informe. Esos dos (`+=`→`-=` y `+`→`-`
  en `_dos_ramas`) no miden el cambio, porque el generador no muta literales. Lo miden los tests de texto exacto y el
  oráculo. La tabla de abajo es la campaña a mano reproducible que, a mi juicio, basta para `critico`; la decisión es
  del reviewer de evidencias.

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

## Checkpoints

**C1** [x] `ARNES_SIN_CACHE=1 bash harness/init.sh` exit 0, sin «(caché: …)». [x] Ficheros base presentes.
**C2** [x] Una activa (F-086). [x] Comprometida por el humano (`6998184`). [x] Rama de la feature. [x] `current.md`
l. 6 y l. 509 describen F-086 al día (los restos de arriba no tocan a F-086; las reviews anteriores aceptaron el
fichero así). [x] F-053, la última `done`, tiene su resumen en `history.md`.
**C3** [x] Hexagonal: solo `infrastructure/sigrid/`. [x] Ruta en la primera línea del test nuevo. [x] Sin `print` de
depuración, TODO, secretos ni dependencias nuevas (`sqlite3` es de la biblioteca estándar, design §7). [x] Las tres
trampas: sin escala, sin postventa, sin escritura nueva.
**C3 bis** N/A: no toca `docs/referencia/`. **C3 ter** [x] D1-D3 con fecha y origen; M1/M2 atribuidas con fecha
(matiz N1). **C3 quater** N/A: design §11 responde «no».
**C4** [x] R1-R14 trazables y en verde. [x] Sin red ni BBDD de Sigrid. [x] MANUAL en «⚠» con su comando
(`manual_F-086.md`), quién las hizo, cuándo y el resultado. [x] Los dobles heredan del cliente real y solo cambian `_read`.
**C4 bis** [x] `critico`. [x] Fase RED con salida real (T2: 10 failed; T4: 5 failed); R7, R9-R11 y R13 sin RED,
declarado. [x] Cobertura `[OK]` 100 %. [x] «Evidencias» con los cuatro números y los 2 workers. [x] Totales de
mutación recalculados (2 = 2). RM1-RM6 y supervivientes: **pendiente: pasada de evidencias**. RM7 N/A: no hay orden
entre colaboradores. Capa e2e N/A (`CAPA E2E: N/A`). [x] Ningún N/A sin motivo. **C4 ter** N/A: no hay
`harness/rutas_sensibles.json`.
**C5** [x] `tasks.md` T1-T11 `[x]`, con commit `F-086 Tn:` (T9 y T10 son MANUAL, en `b8a446e`). [x] Sin temporales;
árbol limpio. [x] `features.json`: `in_review` y rama.

## Trazabilidad (requisito → test, en verde; `test_f086_` salvo indicación)

R1 `r1_una_sentencia_con_union_all_sin_or_ni_case` · R2 `r2_la_rama_del_parte_y_la_de_delegacion` · R3
`r3_cada_rama_con_los_filtros_de_hoy` ×2 · R4 `r4_parametros_por_rama_…` · R5 `r5_un_order_by_ide_al_final_…` · R6
`r6_un_trozo_lleno_…`, `r6_quinientos_…`, `r6_sin_ningun_recurso_no_lee` ×2 · R7 `r7_la_linea_de_delegacion_…` · R8
`r8_vinculados_en_dos_ramas_…` · R9 `r9_sin_marca_el_sql_de_siempre` ×3 · R10 `r10_truncated_sube_sin_filas` ×3 · R11
`r11_cada_lectura_con_su_nombre` · R12 `r12_lo_que_no_cambia` · R13 `r13_mensuales_…` ×60, `r13_vinculados_…` ×6,
`r13_el_juego_de_casos_distingue` · R14 los cinco de design §6.4. R15-R16: M1 y M2 (`progress/manual_F-086.md`).

## Propuesta de protocolo (no aplicada; el líder la lleva a la PARADA 2)

Si el cambio es sobre todo **texto SQL u otros literales**, el generador da casi 0 mutantes (aquí 2 triviales en 50
líneas): extender la «campaña MANUAL» de «la automática dio 0» a «no muta el riesgo central», con tabla exacta como la de arriba.
