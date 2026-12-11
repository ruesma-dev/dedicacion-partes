<!-- progress/review_F-090.md -->
Revisión completa (pasada 1)

# F-090 · Review principal (`critico`; habrá pasada de evidencias por la mutación exigida)

**Veredicto: APROBADO** (APPROVED) sobre HEAD `7f88407` (diff `1dca689..HEAD`, el `dev` del que sale la rama).
**0 bloqueos.** Mutación y RM1-RM7: «pendiente: pasada de evidencias». Hay 5 observaciones. O1 y O2 se recogen antes de
la pasada de evidencias: si no, vuelven como bloqueo. O3 y O4 son opcionales. O5 se recoge solo si la campaña no
genera mutantes sobre la condición nueva.

## Nivel de rigor

`critico`, declarado en `features.json`, disparador 2 (design §0): elige `hmores.pos` en `ruesma`, en un parte
compartido con Administración, y el transfer desplegado escribe en modo real. Exige fase RED, cobertura ≥ 90 %,
mutación exigida (60 % de los candidatos, entre 100 y 300; completa si hay 100 o menos) con 0 supervivientes sin
aceptación escrita del humano, y MANUAL con su comando exacto. La capa e2e es informativa.
`harness/rigor.local.json` no existe y el diff no lo toca.

## Lo verificado por mí (no copiado del informe)

- **`ARNES_SIN_CACHE=1 bash harness/init.sh`** en el worktree, sin otra suite a la vez. Código 0, `ENTORNO LISTO`,
  ningún `[KO]` y ninguna línea «(caché: …)». Raíz 2344 passed / 47 skipped (1223 s); api 2054; front 850; transfer
  **2397 passed** (75,76 s). `PUERTA COBERTURA` `[OK]` 100 % (1/1); `TAMAÑO`, `CARRIL` (N/A por nivel) y `CAPA E2E`
  (N/A) en verde. Avisos previos: una `blocked` (F-071) y 464 de `ruff`. `ruff`: limpio en los dos tests nuevos y
  ninguno entre las l. 1949-2002 de `registro_pipeline.py`. El test intermitente de F-059 pasó esta vez. Árbol limpio.
- **La RED es real.** Con `git archive 2ffb784` (el código de antes de T3) en el scratchpad: **16 failed, 13
  passed**, los mismos 16 y las mismas líneas `E` del impl. Los 13 que pasan son R4 con el parte vacío y los 12 de T2.
  El fichero de test de `2ffb784` es el de HEAD (`git diff 2ffb784..HEAD` sobre él, vacío). El dibujo de R3 sale tal
  cual la fila «Hoy» de design §3 (`T1 272 · T2 276 · T4 277 · v4 278 …`); en HEAD sale la fila «F-090», número a
  número, y lo que ya había no se mueve. T2 solo cambió ayudas de T1 (`_maestros`, `_encargado`), ninguna aserción.
  **Ningún test anterior tocado**: el `--stat` del diff sobre `tests/` del transfer solo enseña los dos nuevos.
- **Tres mutantes a mano**, en copias del scratchpad y solo con `test_f090_orden_delegacion.py`:

  | Mutante | Texto exacto | Fallan |
  |---|---|---|
  | mA, «siempre None» | `ancla=(None if hmoide in delegacion` → `ancla=(None if True` | **6**: R11, R13 ×2, R14 ×2, R15 |
  | mB, «conjunto vacío» | `delegacion = {p.ide for p in pf.partes if p.delegacion}` → `delegacion = set()` | **16** |
  | mC, `ide` tomado antes del alta | el mismo conjunto, calculado justo antes del «Paso 9» y leído en `_posiciones_fase_t` | **1**: `r4_el_parte_que_otro_crea…` |

  mA y mB coinciden con la tabla del impl. mC es la sonda de orden de RM7: el orden alta → conjunto lo vigila un test
  de la propia feature.

## Lo que pidió mirar el líder

1. **`_posiciones_fase_t` cumple R1-R19.** El cambio es el de design §2: un conjunto y una condición, firma igual.
   `pf.partes` lleva el parte de delegación del año (l. 1325-1327) si la petición trae una línea de delegado. El alta
   (l. 1640-1650) rellena `p.ide` en ese mismo objeto antes de la l. 1735 (R4; mC lo confirma). El `ide` es `int` en
   los dos lados (`delegacion.py`, `ide=int(p.ide)`; `hmoide=int(p.ide)`), y un `None` no casa con ningún `hmoide`.
   Con `ancla=None`, `_en_hueco` da `None` y `colocar` pone el bloque entero al final, por nombre (`posiciones.py`
   l. 105 y 132-134). La fase V no cambia (`ancla_titular`, `registro_vinculados.py` l. 728) y da R2, R7, R9 y R10.
   Hay una sola llamada a `_posiciones_fase_t` y un `ejecutar` por obra (`app.py` l. 514). El límite de design §3
   (petición sin ningún delegado ⇒ F-079) es el aceptado, no un fallo. R18 y R19: C3 quater y «Cobertura».
2. **Los partes que no son de delegación tienen las mismas `pos`.** Fuera del conjunto, la expresión es idéntica a la
   de antes. Ningún parte normal comparte `ide` con el de delegación: las lecturas normales pasan por
   `sin_partes_de_delegacion` (l. 445 y 543), y el mensual de GG y el de la 0404 tienen su test (R13 y R15). mA cae en
   6 tests, y la suite de F-079, sin tocar, sigue en verde. (3 y 4, RED real y tests anteriores intactos: arriba.)

**Las tres desviaciones declaradas, aceptadas.** (1) `HORAS` con `monkeypatch`: el mecanismo que pide design §4, sin
tocar `test_f053_pipeline.py`. (2) `azure-apps` no es copia literal: su fila ya divergía; la de F-090 dice lo mismo, y
quitar el «sin desplegar a 2026-12-03» de F-079 es correcto (desplegada ese día, `current.md` l. 24). (3) «Nada más»:
cierto. La l. 1986 contiene `p.delegacion}` dentro de `_posiciones_fase_t`, así que la comprobación «codigo F-090» del
script distingue la rama (en `1dca689` no está).

**`manual_F-090.md` sigue valiendo con el código final** (leído, no ejecutado: escribe en Sigrid). `_cliente`,
`_peticion_recursos(pipe, obra, recursos, pct, primero, ano, mes)`, `es_de_delegacion`, `ajustes_de` y
`ejecutar(..., usuario=)` existen con esa firma. M1 pone primero el 993321 en la 0702, porque «RECURSO 2080292» <
«RECURSO 537323». M3 cae en el hueco de 64 entre los vinculados de la 0694 y la 0702 (R7). M4 va al final (R5).

## Checkpoints

- **C1** [x] Código 0, sin caché. [x] Existen los siete ficheros.
- **C2** [x] Una sola activa (F-090). [x] Comprometida por el humano (spec aprobada el 2026-12-11). [x] Rama
  `feature/F-090-orden-parte-delegacion`. [x] La l. 4 de `current.md` cuadra con el repositorio; tiene restos (O2),
  como los que F-086 dejó sin bloquear. [x] Las `done`, con su resumen (`init.sh`).
- **C3** [x] Hexagonal: el cambio vive en `application/` y `posiciones.py` sigue puro. [x] Primera línea con la ruta,
  en los tres ficheros. [x] Sin `print`, TODO, secretos ni dependencias; barrido de correos, IPs, GUID y claves sobre
  lo añadido: limpio. [x] Las tres trampas: ni escala, ni postventa a su obra, ni escritura nueva; `synckey` y modo
  pruebas intactos.
- **C3 bis** N/A: no toca `docs/referencia/`.
- **C3 ter** [x] Lo atribuido lleva fecha y origen: el humano («ok» y «a», 2026-12-11) y Administración (correo del
  2026-12-11). La lectura del líder va separada en `explore_F-090.md` («Causa»).
- **C3 quater** [x] `azure-apps` `49cdd0e`: toca solo `dedicacion.md`, en un commit aparte, y su SHA consta en el
  impl. **Sin push**: `main` va 6 por delante de `origin`, y los otros 5 no son de esta feature. El contenido es el de
  la «Frontera»: solo la `pos`, sin endpoint, tabla ni variable.
- **C4** [x] R1-R17 con test trazable y en verde (tabla); R18 y R19 son MANUAL. [x] Sin red ni BBDD. [x] MANUAL T8:
  la l. 4 de `current.md` la nombra y enlaza los comandos, criterio ya aceptado en F-086. T9 y la entrada en «⚠»
  faltan: O1. [x] Dobles cruzados a mano con el cliente real: `posiciones_de_partes(self, hmoides)` y
  `escribir(self, statements)` tienen la firma real. `incidencias_en_ventana(self, resides, *a, **k)` es más laxo,
  como el de `ClienteF053`, del que hereda; las llamadas de producción (l. 500 y `lecturas_lote.py` l. 483 y 498)
  encajan con la firma real. `foto`, `dibujo` y `nuevas` son ayudas de aserción.
- **C4 bis** [x] Nivel declarado. [x] Fase RED con la salida real, reproducida. [x] Cobertura `[OK]` al 100 %: mide
  1/1 porque la condición pertenece a una sentencia que empieza en una línea sin cambiar; mA y mB prueban que se
  ejecutan los dos lados. [x] «Evidencias» con los cuatro números y la fila «Capa e2e» (N/A, impresa por `init.sh`).
  **Pendiente: pasada de evidencias**: los totales de `mutacion_F-090.md` (recálculo, y reejecución si dura menos de
  60 s), el coste por mutante y los workers, «⚠ CAMPAÑA NO VÁLIDA», RM1, RM2, RM5, RM6 y RM7, los supervivientes y su
  análisis, PODADO y la fila de mutación de «Evidencias». **Adelanto de RM7**: F-090 no tiene una puerta delante de un
  colaborador; el único orden entre llamadas es alta → conjunto, y mC lo caza con un test propio. [x] Ningún N/A sin
  motivo.
- **C4 ter** N/A: no existe `harness/rutas_sensibles.json`.
- **C5** [x] T1-T4, T7 y T10 en `[x]`, cada una con su commit `F-090 Tn:`. [x] T6 la hizo el líder en `f487129`, como
  dice `tasks.md`. T5 (la campaña) y T8 y T9 (MANUAL) quedan pendientes por diseño. [x] Sin ficheros sin trackear.
  [x] `features.json`: `in_review`.

## Cobertura (requisito → test `test_f090_…`)

| Req. | Test | Req. | Test |
|---|---|---|---|
| R1 | `r1_el_titular_al_final…` (×4), `r1_dos_lineas…` | R9, R10 | `r9_una_linea_ajena…`, `r10_los_vinculados_que_faltaban…` |
| R2, R3 | `r2_dos_delegados_por_nombre…`, `r3_cada_obra_seguida…` (design §3) | R11, R12 | `r11_la_incidencia…`; `r12_el_ciz…`, `r12_el_cierre…`, `r12_el_ciz_con_el_titular…` |
| R4, R5 | `r4_el_parte_recien_creado…`, `r4_el_parte_que_otro_crea…`; `r5_una_obra_nueva…` | R13, R14 | `r13_el_parte_mensual_igual…`, `r13_el_mensual_de_gg…` + la suite; `r14_apagada…` (×2) |
| R6 | `r6_otro_delegado…`, `r6_otra_linea…`, `r6_titular_borrado…` | R15, R16 | `r15_en_pruebas…`; `r16_sentencias_synckeys_lecturas_y_contrato` |
| R7, R8 | `r7_la_caja…`, `r7_si_no_cabe…`, `r7_detras_del_titular_editado…`; `r8_registrar_otra_vez…` | R17-R19 | los 4 de `test_f090_docs.py`; MANUAL T7 (`49cdd0e`, comprobado aquí) y T8 (pendiente) |

## Cambios requeridos

Ninguno.

## Observaciones (no bloquean; numeradas para recogerlas)

1. **O1 · `current.md`, rastro de la MANUAL.** F-090 no tiene entrada en «⚠ Lo que espera al humano» (l. 521 y
   siguientes), y T9 no aparece en ningún sitio. Qué hacer, antes de la pasada de evidencias: añadir en «⚠» una entrada
   de F-090 con T8 y T9. T8 (M1-M4): desde `services/dedicacion-transfer` de la copia principal,
   `$m | .venv/Scripts/python.exe - $rama estado|mes1|mes2|vinculado|obra`, con el enlace a
   `progress/manual_F-090.md`; escribe en la 0404 y necesita el OK expreso del humano. T9: tras desplegar, registrar
   diciembre con los dos delegados en la misma tanda y mirar el parte de delegación de 2026 (solo mirar). Si en esa
   pasada no está, el punto de MANUAL de C4 sale `[ ]`.
2. **O2 · `current.md` l. 519, un resto.** Dice «**Hoy (2026-12-07):** … en `todo`: F-073, F-075 y F-077», pero hoy
   F-077 está aparcada y F-090 en review. Qué hacer: reescribirla o podarla al tocar O1.
3. **O3 · `docs/INTEGRACION.md` §1, fila `sigrid-api` (opcional).** «Desde F-090, en el parte de delegación…» va
   antes de la frase de F-053 que presenta ese parte (en `azure-apps`, igual). Qué hacer: si se toca, moverla detrás,
   **en los dos documentos a la vez**; el test de R17 sigue en verde. No hace falta para cerrar.
4. **O4 · `docs/ARCHITECTURE.md` l. 183-186 (opcional).** El resumen de `POST /api/registro/ejecutar` no nombra la
   excepción, aunque enlaza a `#regla-orden`, que sí. Qué hacer: si se quiere, añadir «salvo en el parte de
   delegación, donde cada obra va al final (F-090)».
5. **O5 · Para T5.** Si la campaña no genera mutantes sobre la condición (l. 1986 y 1992-1995), la pasada de
   evidencias se apoyará en los de a mano, que en `critico` piden el texto exacto original → mutado y el número de
   fallos. Qué hacer: en ese caso, pasar a ese formato la tabla «Mutantes a mano» del impl (mA, mB y mC, arriba).

Automejora: ninguna nueva (O1 es el patrón ya conocido: la MANUAL va en «⚠» antes de cada review).
