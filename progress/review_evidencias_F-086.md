<!-- progress/review_evidencias_F-086.md -->
Revisión de evidencias desde 275ebb0 (código en `af596b6`, sin cambios hasta HEAD `f5cf7b3`)

# F-086 · Review de evidencias

**Veredicto: APPROVED.** La campaña automática es válida y sus números son ciertos, pero no mide el cambio (2
mutantes aritméticos en 50 líneas: el generador no muta literales de texto). El cambio sí está medido: reproduje con
texto exacto los 15 mutantes del SQL del principal (15/15 muertos, mismos fallos) y añadí 9 variantes mías (9/9
muertas por el oráculo). RED, cobertura, M2 y «Evidencias» cuadran. Ningún superviviente ni equivalente para el humano.

**Principal:** APPROVED en pasada 2 (`275ebb0`), tras un CHANGES_REQUESTED solo por el rastro en la pasada 1.
**Nivel:** `critico`, declarado; sin `harness/rigor.local.json`. Exige RED, cobertura ≥ 90 %, mutación con la regla
del nivel y cero supervivientes sin aceptación escrita. **Delta `275ebb0..f5cf7b3`:** solo `current.md`,
`review_F-086.md` y `tasks.md` (N1, N2 y restos viejos); no toca código, tests ni evidencias.

## Qué ejecuté

- `ARNES_SIN_CACHE=1 bash harness/init.sh` en el worktree (HEAD `f5cf7b3`), sin otra suite a la vez: **exit 0,
  «ENTORNO LISTO», ningún `[KO]` ni línea «(caché: …)»**. Raíz 2.344 passed / 47 skipped, api 1.949, front 824,
  transfer 2.364. `PUERTA COBERTURA` `[OK]` 100 % (10/10); `TAMAÑO` y `CARRIL` en verde; `CAPA E2E: N/A`.
- Recálculo puro con `harness.alcance` y `harness.mutacion`. Mutantes a mano y RED sobre copias `git archive` en el
  scratchpad, nunca en el árbol (`git status` limpio al terminar). M2 en SOLO LECTURA desde `services/dedicacion-transfer`
  de la copia principal, con el script de `manual_F-086.md` tal cual: sin leer el `.env`, sin `ejecutar`, sin escribir.

## Mutación automática (`progress/mutacion_F-086.md` y `.json`)

- **Recálculo.** `alcance_de_feature("F-086")`: 1 fichero, **50 líneas** (las de la tabla). `mutantes_del_alcance`:
  **2** (l. 657 col 19 `+=`→`-=`; l. 659 col 41 `+`→`-`; `aritmetico`), mismo texto que el `.json`. `seleccionar` con
  la regla de `critico` (uno por línea, fracción 0,6, suelo 100, techo 300, semilla 20261030): **2 candidatos, tope
  100, campaña completa**. Coincide.
- **Control del casi-cero.** `generar_mutantes` sobre el fichero **entero**, sin alcance: **328**. El generador
  funciona; el 2 sale de que lo cambiado es casi todo texto SQL.
- **Regla de los 60 s.** «Tiempo total» 169,8 s: **campaña no reejecutada (169,8 s según el informe)**. En su lugar,
  recálculo puro y RM4: los dos mutantes, aplicados en la copia, mueren con **68 de 87** tests de F-086 cada uno
  (`TypeError` en `list -= list` y en `str - str`).
- **Coste por mutante** 169,8 × 2 ÷ 2 = 169,8 s, más de 1 s. Sin «⚠ CAMPAÑA NO VÁLIDA»; «Sin veredicto» 0; línea base
  medida en los dos workers.
- **RM1** [x]: SHA completo `af596b68…`; `git diff af596b6..HEAD -- services` vacío; el alcance en HEAD es el medido.
- **RM2** [x]: «Tiempo total» = 2 × 84,9. Media × W = 169,8 s frente a una base de 77,8/79,1 s (2,1×): no hay salto de
  orden de magnitud. Media con la suite entera 36,9 s (0,47 de la base), coherente con `-x`: el mutante revienta en el
  primer test con marca. Timeout 159 = ⌈79,1 × 2⌉. El transfer tardó 89 s en `init.sh`.
- **RM3** [x]: ningún muerto es equivalente. M7 (`UNION`) solo lo matan tests de texto, pero R5 exige `UNION ALL` en el
  SQL emitido, que es la salida observable del cliente.
- **RM5** N/A: no hay equivalentes declarados. **RM6** [x]: no se quitó código defensivo (el diff solo quita
  `_PERIODO_DELEG` y el `CASE`; los mutantes murieron sin tocar nada).
- **RM7** N/A: el requisito central no es un orden entre colaboradores. Es una sola lectura por trozo; R10 es
  atomicidad y lo fija `r10_` con una sola llamada a `httpx.post`.

## ¿Vale la tabla del principal como campaña MANUAL de C4 bis?

**Tal como está escrita, no del todo.**
- Faltan **fichero y línea** en las filas.
- Hay **fragmentos no únicos**: M8 (`int(ano), int(mes),`) aparece **7 veces** en el fichero, no una como dice la
  cabecera; M9 (`co.ide = {obra}`) aparece 2 veces y solo «de la mensual» lo desambigua.
- No todo es **texto exacto**: M2 y M15 van en palabras; M3, M6, M12 y M13 van con «…». M13 admite dos lecturas
  (quitar `h.synckey LIKE ?` da 5/4; quitar `co.emp`, 3/2).

**En sustancia, sí.** Reconstruidas con texto exacto, las 15 reproducen **al pie de la letra** los fallos de la tabla.
Abajo va la versión reproducible: fichero `services/dedicacion-transfer/infrastructure/sigrid/sigrid_write_client.py`,
y fallos con los 87 tests de F-086 / con los 67 de `-k r13_`; la base sin mutar da 87/67 en verde. C4 bis exige
campaña manual cuando la automática da 0; aquí dio 2 que no miden el riesgo, así que la marco **[x] por analogía**.

| # | l. | Original → mutado (exacto, en esa línea) | Fallos |
|---|---|---|---|
| M1 | 102 | `f"m.ano = ? AND m.mes = ? AND NOT {_ES_DELEG}"` → `f"h.ano = ? AND h.mes = ? AND NOT {_ES_DELEG}"` | 23/17 |
| M2 | 103 | `f"h.ano = ? AND h.mes = ? AND {_ES_DELEG}"` → `f"m.ano = ? AND m.mes = ? AND {_ES_DELEG}"` | 37/30 |
| M3 | 102 | `("m.obride", f"m.ano` → `("h.obride", f"m.ano` | 24/17 |
| M4 | 103 | `("h.obride", f"h.ano` → `("m.obride", f"h.ano` | 34/27 |
| M5 | 102 | `AND NOT {_ES_DELEG}")` → `AND {_ES_DELEG}")` | 40/33 |
| M6 | 103 | `h.mes = ? AND {_ES_DELEG}")` → `h.mes = ? AND NOT {_ES_DELEG}")` | 38/31 |
| M7 | 659 | `" UNION ALL ".join` → `" UNION ".join` | 7/0 |
| M8 | 657 | `int(ano), int(mes),` → `int(mes), int(ano),` (solo en esta línea) | 41/36 |
| M9 | 627 | `co.ide = {obra} "` → `co.ide = m.obride "` | 31/25 |
| M10 | 621 | `"{obra} AS obride, "` → `"m.obride AS obride, "` | 31/25 |
| M11 | 655 | `in _RAMAS_DELEG:` → `in _RAMAS_DELEG[:1]:` | 37/27 |
| M12 | 631 | `"AND co.emp = ? AND ISNULL(h.can` → `"AND ? IS NOT NULL AND ISNULL(h.can` | 21/16 |
| M13 | 717 | `"AND co.emp = ? AND h.synckey LIKE ?"` → `"AND co.emp = ? AND ? IS NOT NULL"` | 5/4 |
| M14 | 657 | `*self._params_deleg(),` → `*reversed(self._params_deleg()),` | 35/30 |
| M15 | 638-639 | `f"{plantilla} AND h.reside IN "` + `f"({','.join('?' for _ in t)})", ano, mes, empresa, t)` → `plantilla, ano, mes, empresa, t)` | 41/36 |

## Potencia del oráculo SQLite de R13

**Es suficiente.** De los 15 de arriba, 14 caen en el oráculo (entre 4 y 36 de 67). El único que no lo ve es M7: con
`ide` único y las ramas disjuntas, `UNION` da las mismas filas que `UNION ALL`, y lo caza el test de texto de R5.
Probé además 9 variantes que nadie había probado; todas caen en el oráculo (fallos 87/r13): **V1** sin `ORDER BY ide`
20/15 · **V2** `ORDER BY ide DESC` 20/15 · **V3** periodo mezclado en la rama de delegación (`h.ano`/`m.mes`) 36/29 ·
**V4** ídem en la del parte (`m.ano`/`h.mes`) 20/14 · **V5** `_ES_DELEG` sin paréntesis en la de delegación
(precedencia del `OR`) 56/50 · **V6** ídem en la del parte 57/50 · **V7** el UNKNOWN de `m.ano` nulo tomado como
delegación (`ISNULL({_ES_DELEG}, 1)`) 12/6 · **V8** la rama del parte sin excluir los de delegación (`NOT ({_ES_DELEG}
AND 1 = 0)`) 15/9 · **V9** `m.reside = 0` en lugar de `ISNULL(m.reside, 0) = 0` 13/8.
V7 confirma que el juego distingue los nulos de tres valores. Límites del oráculo, cubiertos por otras evidencias: no
ve el rendimiento (lo mide M2) ni lo propio de SQL Server (el tope de ~2.100 parámetros lo fija `r6_` con 1.012, y ese
trozo corrió en Sigrid en la repetición de M1 del principal).

## Fase RED (reproducida con el comando del informe, sobre `git archive` de cada commit)

- **T2** (`419bdfd`): **10 failed, 3 passed**, los mismos 10 tests y las mismas líneas (135 … 411).
- **T4** (`d8abb6b`, código aún de F-053): **5 failed, 2 passed**, los cinco de §6.4.
- **Sin RED:** `r13_` da 67 en verde sobre `419bdfd`, como se declaró; R7 y R9-R11 constan como «fijan lo de hoy».

## MANUAL M1 y M2 (`progress/manual_F-086.md`)

- **Coherente con el script.** Las 30 líneas de M1 son 6 meses × (2 juegos × 2 `solo_m` + vinculados); que la huella
  con recursos difiera de la de sin recursos se explica por el orden por trozos de 500. Las medianas de M2 cuadran con
  su tabla: 1,01/0,90 = 1,12×; vinculados 1,24/0,85 = 1,46×.
- **M2 repetida por mí (SOLO LECTURA, 2026-12-05):** tres vueltas alternando `dev` sin marca y rama con marca. Mensual:
  `dev` 1,16 / 1,28 / 1,02 s; rama 1,35 / 1,12 / 3,41 s. Medianas 1,35/1,16 = **1,16×** (umbral 1,5): **cumple**, con
  las mismas filas (20 mensuales, 23 vinculados). Vinculados: `dev` 3,76 / 3,21 / 0,99 s; rama 3,81 / 1,42 / 1,52 s.
  El ruido del viaje a `sigrid-api` es grande: la mediana es la medida correcta. M1 no la repetí (ya lo hizo el principal).

## «Evidencias» de `impl_F-086.md`: cuadran

Transfer 2.364 passed (igual en `init.sh`; 89 s aquí, 49,4 s en el informe). 87 nuevos, 67 del oráculo (en verde en
la copia). Cobertura 10/10. Mutación 2/2/0 con 2 workers (recálculo igual, muertos reproducidos). Sin equivalentes.
Capa e2e N/A (`CAPA E2E: N/A`, ningún requisito `(capa: e2e)`).

## C4 bis (pasada de evidencias)

[x] Mutación (informe de la herramienta, totales verificados, regla del nivel). [x] Muertos: > 60 s, recálculo + RM4.
[x] Coste por mutante. [x] Sin «⚠» ni base rota. [x] RM1. [x] RM2. [x] RM6. [x] Campaña MANUAL por analogía (tabla
exacta, 15 reproducidas). [x] Fase RED (reproducida). [x] Cobertura. [x] «Evidencias». N/A con motivo: supervivientes
y su análisis (hay 0); PODADO (selección apagada); RM5 (sin equivalentes); RM7 (no hay orden entre colaboradores);
capa e2e (`CAPA E2E: N/A`). [x] Ningún N/A sin motivo. **Supervivientes o equivalentes para el humano: ninguno** (ni
en la automática, ni en la manual, ni en mis variantes), así que no hace falta tabla de opinión.

## Para el líder (no bloquea; que no quede en «anotado»)

1. `tasks.md` T10 dice «M2 no la repitió el reviewer», y «⚠» de `current.md` no lo recoge. Hay que poner «M2 repetida
   por el reviewer de evidencias el 2026-12-05: cumple, 1,16×» en T10, en «⚠» y en «Resultado» de `manual_F-086.md`.
2. La tabla del principal no es reproducible al pie de la letra; la válida es la de este informe, y quien cite la
   campaña manual remite aquí.

## Propuesta de protocolo (no aplicada; para el humano)

- **Apoyo la del principal** (campaña MANUAL también cuando «la automática no muta el riesgo central»), con una
  condición: cada fila lleva **fichero y número de línea**, y el original es único **en esa línea**. «Único en el
  fichero» no se comprobó y falló dos veces aquí (M8, M9). Lo más barato es pedir la tabla como datos ejecutables
  `(fichero, línea, original, mutado)`.
- **Para `arnes-base`:** un operador de mutación de SQL dentro de literales (`AND NOT`→`AND`, alias `m.`↔`h.` en un
  predicado, `UNION ALL`→`UNION`). Haría que la campaña automática mida features como esta.
