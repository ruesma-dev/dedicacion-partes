<!-- progress/review_F-053.md -->
Revisión completa (pasada 1) · reviewer principal · HEAD `5fcaa6a` (implementación `02db101..5fcaa6a`)

# F-053 · Review principal

**Veredicto: CHANGES_REQUESTED.** El diseño está bien llevado al código (alta propia con bloqueo, R22 en los
cinco caminos, R2 intacto, copias de `partes` sin tocar), pero hay **un fallo que tumba el registro de la obra
entera** con datos reales (B1), dos afirmaciones falsas en documentación que irá a `azure-apps` (B2, B3) y el
rastro de la spec con D2 «abierta» (B4). B5 es pequeño.

**Nivel de rigor:** `critico` (declarado en `features.json`): fase RED, cobertura ≥ 90 % de lo cambiado,
mutación (uno por línea, 60 % de candidatos en [100, 300]) con 0 supervivientes sin justificación aceptada por el
humano, y MANUAL con comando exacto. Mutación y capa e2e: «pendiente: pasada de evidencias».

**Qué ejecuté:** `ARNES_SIN_CACHE=1 bash harness/init.sh` en el worktree, HEAD `5fcaa6a`: **exit 0, ningún `[KO]`,
ninguna suite por caché**: raíz 2344 passed / 47 skipped (1347,6 s), api 1949, front 824, transfer 2235 (45,9 s).
Pruebas propias **fuera del árbol** (scratchpad, `--confcutdir`) con el `ClienteF053` del implementer: B1 (3/3
rojas, y el `KeyError` que saldría arreglando solo `_ambitos`), B2 (reproducido); en verde R22 con vinculado,
titular con partida no válida + vinculado y titular ya registrado + vinculado nuevo. Dobles cruzados con
`inspect.signature` (O3). Ninguna toca el árbol: `git status` limpio.

## Cambios requeridos

1. **B1 · Un delegado con vinculados y parte del año cerrado, ambiguo o sin obra de delegación tumba la petición.**
   `registro_pipeline.py:665` (`_ambitos`): `pd = partes_deleg[ano]` es el **motivo** (`str`) y `pd.obra_cod`
   lanza `AttributeError: 'str' object has no attribute 'obra_cod'`. En el paso 5 (`registro_pipeline.py`
   ~1076-1083) el vinculado de un delegado cuyo año da motivo se queda en `escribir` (solo lo omite `paso.cerrar`,
   que corre tras el paso 7). Reproducido en preflight **y** en `ejecutar` con R8 cerrado, R8 ambiguo y D-f sin
   obra. Los dos delegados reales tienen cuatro vinculados cada uno (`explore_F-053.md` §3): cuando Administración
   cierre `PT26/00109`, el registro de **todas** las obras con un delegado falla entero (en el lote, error de la
   obra) en vez de omitir sus líneas con motivo (R8).
   Arreglo: en el paso 5, si `r` es motivo, omitir el vinculado con ese motivo (como `_omitir_sin_cuenta`); en
   `_ambitos`, ningún ámbito de delegado para un año sin `ParteDestino`. Sin lo primero, arreglando solo `_ambitos`
   sale un `KeyError: 2026` en `ejecutar` (comprobado) (`por_ano[av.ano]`, l. 1832) para el vinculado de un titular que el paso 6
   deja `ya_registrado` (D-n). Tests: `test_f053_r8_*` con vinculados (cerrado, ambiguo, sin obra; preflight y
   `ejecutar` con `cli.escrito == []`) y titular ya registrado + vinculado nuevo + cerrado.
2. **B2 · `docs/INTEGRACION.md` §7 (l. ~831) dice algo que el código no hace.** «el suyo, con `synckey`, sí lo
   reconoce siempre»: se reconoce **solo por la marca** (D-j, `delegacion.parte_de_delegacion`). Si Administración
   renombra el parte que creó el transfer, el preflight anuncia un alta cada vez y el `ejecutar` falla con
   `RuntimeError` («no hay ninguno tras el alta»): la condición del alta lo frena por la `synckey` y la relectura no
   lo reconoce; **la obra entera** se queda sin registrar (reproducido). Reescribir la fila con ese efecto real
   (pasa a `azure-apps` en T18). Reconocerlo también por `hmo.synckey` cambiaría D2: al humano si el líder lo quiere.
3. **B3 · R23 incompleto y D-h con un motivo falso.** `lineas_por_synckey_del_periodo`
   (`sigrid_write_client.py:653-662`) filtra por `m.ano = ? AND m.mes = ?`, el periodo **del parte**: no es global
   (`explore_F-053.md` §5 ya la listaba). Traer de Sigrid (`porcentajes_existentes.py:135`,
   `vinculados_registrados`, F-069 R31) no devuelve en enero-noviembre los vinculados de los delegados (sus
   comentarios cambiados en Sigrid no vuelven) y en diciembre devuelve los de todo el año; la regla 27 afirma lo
   contrario. Arreglo: el trato de `_mensuales_con_delegacion` (por `h.ano/h.mes` en los partes con la marca) con su
   `test_f053_r23_*`; o, aceptado por escrito por el humano como límite, corregir D-h, regla 27 e `INTEGRACION` §7.
4. **B4 · Rastro de la spec: D2 sigue «abierta».** `requirements.md` l. 11-12 («**Abierta: D2** … siguen la
   recomendación») y `design.md` l. 206-207 («Sigue abierta **D2**») contradicen §9 (D2 decidida el 2026-12-04,
   «ok» → a) y el commit `c1b85d4`: el defecto que paró F-070 en su pasada 1. Reescribir los dos sitios
   (`requirements.md` está en 150/150: sustituir, no añadir); lo que de verdad queda pendiente —que Administración
   confirme que no cambiará la descripción— consta como pendiente con dueño (M1 o «⚠»).
5. **B5 · R3/R7: arranca con la marca más allá del carácter 128 de la descripción.** El alta corta `desc[:128]`
   (`stmts_crear_parte_delegacion`) y ese parte no se reconocería (el fallo de B2).
   `test_f053_r7_la_descripcion_del_alta_se_recorta_como_la_de_partes` construye ese caso y lo da por bueno.
   Arreglo: `config_incompleta` exige la marca en los primeros 128 caracteres; ajustar ese test.

## Observaciones (no bloquean)

- **O1 · Rendimiento de `_mensuales_con_delegacion`:** el `OR` entre el periodo del `hmo` y el de la línea, con
  `LIKE` sobre `con.res`, puede perder el índice de `hmo(ano, mes)`; corre en cada traer de Sigrid y en las
  sobrantes, y `sigrid-api` corta a 230 s. Añadir a M1 (solo lectura) el tiempo de `existentes` de 11/2026 frente a `dev`.
- **O2 · `config/settings.py` importa `application.services.delegacion`:** primera dependencia config →
  aplicación del transfer. Funciona (módulo puro); valorar llevar `config_incompleta` a `config/`.
- **O3 · Dobles:** `ClienteF053.incidencias_en_ventana(*a, **k)` y `lineas_registradas(…, ides=())` aceptan
  llamadas que el original rechaza; `sentencias`/`insertadas` son ayudas públicas. Lo que la producción invoca
  (`partes_de_delegacion`, `stmts_crear_parte_delegacion`, `siguiente_cod_pt`, `cuentas_del_presupuesto`,
  `obra_por_codigo`) existe en el cliente y, lo de lectura, en `LecturasDelLote`. Aceptado como en F-079.
- **O4 · 0404 en diciembre tras M3:** el parte de delegación de pruebas vive en 12/2026 de la 0404; las pruebas
  normales de 12/2026 allí saldrán «sin mensual» y `stmts_crear_parte` no creará el mensual. Decirlo en M4.
- **O5 · Commits y tareas:** T8-T12 en uno (D-k) y T1 que no arranca solo (D-d): constan, se aceptan. T19 sin marcar
  con `init.sh` en verde; `tests/test_f053_metodo.py` (api) acaba con una línea en blanco de más.

## Checkpoints

**C1** [x] `ARNES_SIN_CACHE=1 bash harness/init.sh` exit 0, sin «(caché: …)». [x] Existen los siete ficheros.
**C2** [x] Una activa (F-053). [x] Orden: venía de `spec_ready`, antes que `todo` (F-073, F-077). [x] Rama
`feature/F-053-delegados-gastos-generales`. [x] `current.md` l. 6 describe la sesión activa; M1-M6 en «⚠».
[x] Las `done`, con resumen (sin cambios aquí).
**C3** [x] Hexagonal: `delegacion.py` puro, cliente en `infrastructure/` (O2). [x] Ruta en la primera línea de
los 9 nuevos. [x] Sin `print` de depuración (solo el script CLI), sin TODO, sin secretos ni dependencias nuevas.
[x] Trampas: `can` sobre 1 (P3, R16) sin conversión nueva; postventa a su obra con la partida de delegación de
**esa** obra (R15, D10); solo escribe el transfer, con `synckey`, modo pruebas a la 0404 en alta y líneas (R25) y
`MAX(ide)+1` bajo bloqueo. SQL nuevo parametrizado (la marca va como `?`; las f-strings solo montan `?` y
fragmentos constantes). Copias de la lista cerrada, `stmts_crear_parte` y `elegir_parte`: sin cambios
(`git diff` vacío; `test_f037_copias_partes` en verde).
**C3 bis** N/A: no toca `docs/referencia/`. **C4 ter** N/A: sin `harness/rutas_sensibles.json`.
**C3 ter** [x] Decisiones atribuidas con fecha y origen (design §9, regla 27). [ ] D2 «abierta» en dos sitios y la
confirmación de Administración sin dueño (B4).
**C3 quater** Pendiente de T18 (líder, al desplegar), como en F-079/F-080; su fuente, `INTEGRACION.md`, necesita
B2 y B3 antes.
**C4** [ ] R1-R25 con test trazable en verde (tabla), pero R8 falla con vinculados (B1) y R23 no cubre los
vinculados registrados (B3); R26 por `test_f002_fuente_unica`, R27 = T18, R28-R29 = MANUAL. [x] Sin red ni BBDD
(`http://sigrid.invalid`, `_read` que lanza). [x] MANUAL M1-M6 en «⚠» y en `manual_F-053.md` con comandos
exactos; M3 pide autorización expresa. [x] Dobles cruzados (O3).
**C4 bis** [x] `critico` declarado. [x] Fase RED con trazas reales (T3, T4-T6, T7-T12, T13, T14, T15, D19) y los
10 verdes de partida (R2/R22 apagada) explicados. [x] Cobertura: `[OK] PUERTA COBERTURA: 98.3% de 470 líneas cambiadas (462/470, umbral 90%)`. Mutación, RM1-RM7, supervivientes y
workers: pendiente: pasada de evidencias. [x] «Evidencias» con tests, cobertura y tiempos. [x] Capa e2e N/A:
`CAPA E2E: N/A (ningún servicio declara el bloque e2e)`. [x] Ningún N/A sin motivo.
**C5** [x] T1-T16 `[x]` con commits; T17, T18, M1-M6 y T19 pendientes por el flujo (O5). [x] Sin temporales (las
*junctions* a los `.venv` no salen en `git status`). [x] `in_review`.

## Trazabilidad (requisito → test, en verde)

| R | Test | R | Test |
|---|---|---|---|
| R1 | `reglas::r1_*`, `cliente::r1_*`, `pipeline::r1_marca…` | R14 | `api::r14_*`, `front::r14_rotulo…` |
| R2 | `pipeline::r2_*`, `propuesta::r2_*`, `pipeline::r22_sin_tipos…` | R15 | `pipeline::r15_*` (4) |
| R3 | `reglas::r3_*` | R16 | `pipeline::r4_r16_…`, `r16_pos_por_regla_orden…` |
| R4 | `pipeline::r4_r16_la_linea_va_al_parte_de_delegacion…` | R17 | `pipeline::r17_*` (3) |
| R5 | `pipeline::r5_*`, `cliente::r5_alta_*` | R18 | `pipeline::r18_nunca_delete…` |
| R6 | `pipeline::r6_*` (4), `cliente::r6_*` | R19 | `pipeline::r19_ya_registrada…` |
| R7 | `reglas::r7_*`, `pipeline::r5_r7_…` (B5) | R20 | `cliente::r20_…`, `pipeline::r20_*` |
| R8 | `reglas::r8_*`, `pipeline::r8_*` (**sin vinculados: B1**) | R21 | `pipeline::r21_*` (3) |
| R9 | `cliente::r9_*`, `pipeline::r9_*` (petición y lote) | R22 | `reglas::r22_*`, `pipeline::r22_*` (7, con D19) |
| R10-R11 | `reglas::r11_*`, `propuesta::r10_*`, `r11_*` | R23 | `cliente::r23_*` (**sin vinculados registrados: B3**) |
| R12 | `reglas::r12_…`, `cliente::r12_…`, `pipeline::r12_*` | R24 | `pipeline::r24_…` |
| R13 | `pipeline::r13_sin_definida…` | R25 | `pipeline::r25_…`, `r22_poner_a_cero_en_pruebas…` |

## Lo que espero de la campaña (T17, tras el APPROVED)

- Sobre el SHA aprobado (RM1), con la regla `critico` de `rigor.json` y los «Workers» en «Evidencias».
- **RM7 a mano, en una copia** (la herramienta no ve el orden entre colaboradores): (a) el alta del parte de
  delegación después de las líneas ⇒ rojo; (b) `elegir_parte` con los partes **sin filtrar** (R22) en
  `parte_normal`, `_crear_parte` y `_cierres_racha` ⇒ rojo en cada uno; (c) la omisión de R8 después de buscar
  parte y cuenta ⇒ rojo; (d) el vinculado de un delegado al parte de su obra ⇒ rojo.
- Supervivientes previsibles: `print` y argumentos de `prueba_escritura_porcentajes.py`, `_texto`, `logger`,
  `desc[:128]`. Cada uno, test o justificación aceptada por escrito por el humano (RM5: reproduzco uno).

**Propuesta de protocolo (no aplicada):** en `critico`, si la spec trae motivos de omisión nuevos (como R8), un
test de cada motivo **con vinculados**: su paso va por otro camino y aquí se rompió solo con ellos.
