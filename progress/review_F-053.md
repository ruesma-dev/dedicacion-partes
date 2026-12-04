<!-- progress/review_F-053.md -->
Revisión incremental desde d5bee6f (pasada 2) · delta `d5bee6f..b9b2afe` (código final `32bfec5`); pasada 1 completa sobre `02db101..5fcaa6a`

# F-053 · Review principal

**Veredicto: APPROVED** (pasada 2, sobre HEAD `b9b2afe`). Los cinco bloqueos de la pasada 1 están resueltos y
verificados por ejecución; ninguna regresión fuera de F-053. Queda **D2 bis pendiente del humano** (no es defecto
de código) y tres observaciones de rastro y estilo para recoger antes de la pasada de evidencias.

**Pasada 1, en una línea:** CHANGES_REQUESTED (ciclo 1 de 2) por B1 (el vinculado de un delegado tumbaba la
petición), B2 y B3 (`INTEGRACION.md` falso; R23 sin vinculados registrados), B4 (D2 «abierta» en la spec) y B5
(marca más allá del carácter 128). Detalle: `git show d5bee6f:progress/review_F-053.md`.

**Nivel de rigor:** `critico` (declarado en `features.json`): fase RED, cobertura ≥ 90 % de lo cambiado, mutación
(uno por línea, 60 % de candidatos en [100, 300]) con 0 supervivientes sin justificación aceptada por el humano,
MANUAL con comando exacto. Mutación, RM1-RM7 y capa e2e: «pendiente: pasada de evidencias».

**Qué ejecuté:** `ARNES_SIN_CACHE=1 bash harness/init.sh` en el worktree, HEAD `b9b2afe`: **exit 0, ningún `[KO]`, ninguna suite por caché**: raíz 2344 passed / 47 skipped (1266,4 s), api 1949, front 824, transfer **2242** (+7 sobre la pasada 1; 39,9 s).
Pruebas propias **fuera del árbol** (scratchpad, `--confcutdir`) con el `ClienteF053` del implementer: las 8 de
la pasada 1 (B1 cerrado/ambiguo/sin obra, el `KeyError` de `por_ano`, B2, R22 con vinculado, partida no válida +
vinculado, titular ya registrado + vinculado nuevo) y 3 nuevas (abajo), **11/11 en verde**; B2 sigue dando el
`RuntimeError` que ahora documenta §7. Barrido de secretos del delta (`password|secret|token|api_key|AccountKey|
Server=|Pwd=`, IPv4, GUID, correos): solo «secreta/secreto» en `.env.example` e `INTEGRACION` §3. `git status` limpio.

## Arreglos de la pasada 1

| | Commit | Lo que comprobé | |
|---|---|---|---|
| B1 | `7e00279` | Paso 5 (`registro_pipeline.py:1086-1094`): vinculado de un delegado con motivo ⇒ `_omitir_sin_cuenta` + `linea_cero=None`; `_ambitos` (l. 656-660) sin ámbito para un año sin `ParteDestino`. 4 tests nuevos (preflight y `ejecutar`, `cli.escrito == []`) | [x] |
| B2 | `2ff4eb0` | `INTEGRACION.md` §7 dice lo que hace el código (solo marca; renombrado el propio ⇒ `RuntimeError`, obra entera sin registrar). Reproducido de nuevo: coincide | [x] |
| B3 | `e15b7f0` | `lineas_por_synckey_del_periodo` (`sigrid_write_client.py:657-684`) con el trato de `_mensuales_con_delegacion`; sin marca, SQL y parámetros de `dev`. Regla 27, `#regla-traer-sigrid` e `INTEGRACION` §1 al día | [x] |
| B4 | `1e462c4` | `requirements.md` l. 10-12 y `design.md` l. 206-207: D2 decidida («ok» a la (a)), coherente con §9. El pendiente con dueño apunta a un sitio que no lo tiene (O6) | [x] |
| B5 | `23a4b46` | `config_incompleta` exige la marca en `descripcion[:LARGO_RES_PARTE]`; frontera exacta probada (128 justos pasa, 129 no). `test_f053_r7_…` ya no da por bueno el caso roto | [x] |
| O1, O4 | `a98a532` | M1 mide las dos lecturas de traer de Sigrid (SQL de `dev` frente a F-053, alternadas, umbral de parada); solo lectura. M4 explica la 0404 en diciembre | [x] |
| O2, O5 | `32bfec5` | O2 no se mueve, con motivo escrito (aceptado: la copia sería la divergencia de B2/B5). Línea en blanco fuera | [x] |
| O3 | — | Aceptada en la pasada 1; el delta no añade métodos a ningún doble | [x] |

## Lo que pidió el líder

- **B1 omite con motivo, en preflight y en `ejecutar`, sin escribir.** Sí, en los tres motivos de R8 (cerrado,
  ambiguo, sin obra `GG`) y con el titular `ya_registrado` (D-n: sin `KeyError`). Mías, además: (a) titular sin
  partida + año cerrado: los dos omitidos, **ningún conflicto huérfano**, nada escrito; (b) un trabajador normal de
  la misma obra en la misma petición **sí se escribe** (PT de la 0694, recurso 600): el cerrado de delegación no
  arrastra a los demás; (c) lote (`RegistroLote.preflight`, `limite=1`) con cerrado + vinculado: sin excepción, la
  obra sale con sus dos acciones omitidas. El caso `r is None` (titular omitido antes del paso 5) sigue yendo a
  `paso.cerrar`, como en la pasada 1.
- **B3 no rompe traer de Sigrid ni las sobrantes de los demás.** Un único llamador
  (`porcentajes_existentes.py:135`, `vinculados_registrados`, que casa por `synckey`); las sobrantes no usan esta
  lectura. Sin marca (F-053 apagada) el SQL es el de siempre (test). Con marca, los partes **sin** ella se filtran
  igual que antes (`m.ano/m.mes`, obra del `hmo`): mismas filas para todos los demás; solo cambian los partes con la
  marca, que se leen por `h.ano/h.mes` y `h.obride`, el trato ya aprobado de las mensuales. 10 `?` = 10 parámetros,
  orden cotejado contra el SQL. Solo entran filas con `synckey` `porcentajes:vin:`: ninguna línea ajena. Riesgo
  que queda: el tiempo del `OR`/`LIKE`, el mismo de las mensuales; lo mide M1 (O1).
- **Sin regresiones fuera de F-053.** `init.sh` entero sin caché (arriba). El delta solo toca código de F-053 y
  la lectura de B3, cuya rama sin marca es idéntica a `dev`. `stmts_crear_parte`, `elegir_parte` y las copias de
  la lista cerrada: sin cambios en todo `02db101..b9b2afe` (`test_f037_copias_partes` en verde).

## Pendiente con dueño (no es defecto de código)

- **D2 bis · dueño: el humano.** Reconocer también por `hmo.synckey` el parte que crea el transfer. Hasta que
  conteste rige D2 y B2 queda como documentación del efecto real. **Si la respuesta cambia código**, ese delta
  vuelve a review (incremental) y la campaña se mide sobre el SHA final (RM1): conviene decidirlo **antes** de T17
  para no pagar la campaña dos veces.
- **Que Administración confirme que no cambiará la descripción del parte (D2) · dueño: el humano.** Consta en
  `design.md` §9 (C3 ter), pero el sitio al que remite no lo tiene (O6).

## Observaciones (no bloquean; recoger antes de la pasada de evidencias)

- **O6 · Rastro: el pendiente de D2 remite a un sitio que no lo tiene.** `design.md` l. 206-207 dice «Pendiente con
  dueño (el humano, MANUAL M4 y «⚠»)», pero M4 (`manual_F-053.md`) solo pide la conformidad de M3 y la viñeta de
  F-053 en «⚠» (`current.md` l. 506) no lo nombra. Añadirlo a M4 y a «⚠» (o cambiar la remisión). D2 bis solo
  está en `current.md` l. 6 («Pregunta al humano»): ponerlo también en «⚠», con su efecto (`INTEGRACION` §7).
- **O7 · `current.md` l. 6** acumula la pasada 1 dentro de la línea de la pasada 2 («Antes (pasada 1): …»): podar al
  próximo cambio de estado.
- **O8 · El 128 vive en dos sitios.** `stmts_crear_parte_delegacion` (`sigrid_write_client.py:1186`) corta con el
  literal `desc[:128]` y la regla de arranque usa `delegacion.LARGO_RES_PARTE`: si uno cambia sin el otro vuelve
  B5. Usar la constante en el alta (no en `stmts_crear_parte`, l. 1129, que es copia de `partes` y no se toca).

## Checkpoints (delta; lo no tocado por el delta, como en la pasada 1)

**C1** [x] `ARNES_SIN_CACHE=1 bash harness/init.sh` exit 0, «ENTORNO LISTO», sin «(caché: …)»; `PUERTA TAMAÑO` en verde.
**C2** [x] Una activa (F-053, `in_review`). [x] Rama `feature/F-053-delegados-gastos-generales`. [x] `current.md`
l. 6 describe la pasada 2 y el pendiente del humano (O6, O7). [x] Commits del delta: uno por arreglo, con su B/O.
**C3** [x] Hexagonal: el delta no mueve capas; O2 justificada por escrito. [x] Sin ficheros nuevos; los tocados
conservan la ruta en la primera línea. [x] Sin `print` de depuración, TODO ni secretos (barrido arriba). [x] SQL
de B3 parametrizado: la marca, el periodo, la empresa y el prefijo van como `?`; la f-string solo inserta el
fragmento constante `ISNULL(c.res, '') LIKE ?`.
**C3 bis** N/A: no toca `docs/referencia/`. **C4 ter** N/A: sin `harness/rutas_sensibles.json`.
**C3 ter** [x] D2 decidida con fecha y origen (`requirements.md` l. 10-12, design §9); la confirmación de
Administración, pendiente con dueño dentro del propio design (su remisión: O6).
**C3 quater** Pendiente de T18 (el líder, al desplegar); su fuente, `INTEGRACION.md`, ya es fiel (B2, B3).
**C4** [x] R1-R29 trazables y en verde (tabla); R8 ahora también con vinculados, R23 con vinculados registrados.
[x] Sin red ni BBDD. [x] MANUAL M1-M6 en «⚠» y en `manual_F-053.md` con comandos exactos; M1 suma la medida de
tiempo (solo lectura). [x] Dobles: el delta no añade métodos a ningún doble.
**C4 bis** [x] `critico`. [x] RED de la pasada 2 con trazas reales en `impl_F-053.md` (B1: 4 failed,
`AttributeError` en l. 665; B3: 1 failed por el SQL; B5: 1 failed). [x] Cobertura: `[OK] PUERTA COBERTURA: 98.1% de 486 líneas cambiadas cubiertas (477/486, umbral 90%)`. Mutación, RM1-RM7,
supervivientes y capa e2e (`N/A`, ningún servicio declara el bloque e2e): pendiente: pasada de evidencias.
[x] «Evidencias» al día. [x] Ningún N/A sin motivo.
**C5** [x] `tasks.md` sin cambios en el delta: T1-T16 `[x]`; T17, T18, M1-M6 y T19 pendientes por el flujo.
[x] Sin temporales; `git status` limpio. [x] `in_review`.

## Trazabilidad (requisito → test, en verde)

| R | Test | R | Test |
|---|---|---|---|
| R1 | `reglas::r1_*`, `cliente::r1_*`, `pipeline::r1_marca…` | R14 | `api::r14_*`, `front::r14_rotulo…` |
| R2 | `pipeline::r2_*`, `propuesta::r2_*`, `pipeline::r22_sin_tipos…` | R15 | `pipeline::r15_*` (4) |
| R3 | `reglas::r3_*`, `r3_la_marca_en_los_primeros_128…` (B5) | R16 | `pipeline::r4_r16_…`, `r16_pos_por_regla_orden…` |
| R4 | `pipeline::r4_r16_la_linea_va_al_parte_de_delegacion…` | R17 | `pipeline::r17_*` (3) |
| R5 | `pipeline::r5_*`, `cliente::r5_alta_*` | R18 | `pipeline::r18_nunca_delete…` |
| R6 | `pipeline::r6_*` (4), `cliente::r6_*` | R19 | `pipeline::r19_ya_registrada…` |
| R7 | `reglas::r7_*`, `cliente::r7_…_recorta…` (B5), `pipeline::r5_r7_…` | R20 | `cliente::r20_…`, `pipeline::r20_*` |
| R8 | `reglas::r8_*`, `pipeline::r8_*`, `r8_con_vinculados…` (3), `r8_titular_ya_registrado…` (B1) | R21 | `pipeline::r21_*` (3) |
| R9 | `cliente::r9_*`, `pipeline::r9_*` (petición y lote) | R22 | `reglas::r22_*`, `pipeline::r22_*` (7, con D19) |
| R10-R11 | `reglas::r11_*`, `propuesta::r10_*`, `r11_*` | R23 | `cliente::r23_*`, `r23_vinculados_registrados_*` (2, B3) |
| R12 | `reglas::r12_…`, `cliente::r12_…`, `pipeline::r12_*` | R24 | `pipeline::r24_…` |
| R13 | `pipeline::r13_sin_definida…` | R25 | `pipeline::r25_…`, `r22_poner_a_cero_en_pruebas…` |

R26: `test_f002_fuente_unica`. R27 = T18. R28-R29 = MANUAL (M2-M5).

## Lo que espero de la campaña (T17, tras este APPROVED)

- Sobre el SHA aprobado (`b9b2afe`, código `32bfec5`) o el final si D2 bis cambia código (RM1), con la regla
  `critico` de `rigor.json` y los «Workers» en «Evidencias».
- **RM7 a mano, en una copia:** (a) el alta del parte de delegación después de las líneas ⇒ rojo; (b)
  `elegir_parte` con los partes **sin filtrar** (R22) en `parte_normal`, `_crear_parte` y `_cierres_racha` ⇒ rojo
  en cada uno; (c) la omisión de R8 después de buscar parte y cuenta ⇒ rojo; (d) el vinculado de un delegado al
  parte de su obra ⇒ rojo; (e) **nuevo, B1:** quitar la omisión del vinculado en el paso 5 (o llevarla tras el
  paso 7) ⇒ rojo en `r8_titular_ya_registrado…` y `r8_con_vinculados…`.
- B3 y B5: el `is None` de `_marca_deleg` y la frontera 128 los matan los tests nuevos; el SQL es cadena y la
  herramienta no lo muta: su defensa son los tests de forma (`_marcas(sql) == len(params)`).
- Supervivientes previsibles: `print` y argumentos de `prueba_escritura_porcentajes.py`, `_texto`, `logger`. El
  `desc[:128]` del alta ya no debería sobrevivir (`r7_…` comprueba largo 128 con 228 de entrada). Cada uno, test o
  justificación aceptada por escrito por el humano (RM5: reproduzco uno).

**Propuesta de protocolo (no aplicada, se mantiene de la pasada 1):** en `critico`, si la spec trae motivos de
omisión nuevos (como R8), un test de cada motivo **con vinculados**: su paso va por otro camino y aquí se rompió
solo con ellos. **Y una nueva:** cuando una spec diga que un pendiente «vive en» una MANUAL o en «⚠», el reviewer lo
busca allí con `grep` (O6 solo se ve así).
