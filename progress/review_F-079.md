<!-- progress/review_F-079.md -->
Revisión completa (pasada 1)

# F-079 · Review principal (`critico`; habrá pasada de evidencias por la mutación exigida)

**Veredicto: APROBADO** (APPROVED) sobre HEAD `da2ba39` (diff `eba4e91...HEAD`, merge-base con `dev`). Mutación:
«pendiente: pasada de evidencias». Sin cambios requeridos. O1 y O2, antes de lanzar la campaña (ahorran una vuelta);
O3-O5, antes de la pasada de evidencias. Si no se recogen, vuelven como bloqueo.

## Nivel de rigor

`critico`, declarado, disparador 2 (design §0): elige `hmores.pos` en `ruesma`, compartido y en modo real. Exige
RED, cobertura ≥ 90 %, mutación exigida y muestreada con 0 supervivientes sin aceptación escrita del humano, y MANUAL
con comando exacto; e2e informativa. `harness/rigor.local.json` no existe y el diff no lo toca.

## Lo verificado por mí (no copiado del informe)

- **`ARNES_SIN_CACHE=1 bash harness/init.sh`** (worktree, sin pipes): código 0, `ENTORNO LISTO`, ningún `[KO]` ni
  «caché:». Raíz `2344 passed, 47 skipped`, api `1947`, front `790`, transfer `2115`. `COBERTURA [OK] 100.0%
  (145/145)`, `TAMAÑO` OK, `CARRIL` y `CAPA E2E` N/A. `test_f059_r9`, verde a la primera. Avisos: O3, F-071, ruff.
- **Cobertura contrastada** con `services/dedicacion-transfer/coverage.json` de esa ejecución: las 145 líneas
  ejecutables añadidas (41 pipeline, 21 vinculados, 65 `posiciones.py`, 8 modelo, 10 cliente), todas ejecutadas.
- **RED reproducida** en una copia `git archive` (scratchpad): con `registro_pipeline.py`, `registro_vinculados.py` y
  `sigrid_write_client.py` de `dev` (y un `max_pos` en el doble, solo en la copia) caen **25 de 36** de `test_f079_sql`
  y `test_f079_pipeline`. Los 11 que pasan son invariantes que ya se cumplían (R10-R13, R15, R17, sin recurso) y tres
  casos en que lo de antes coincide con lo pedido (R5 y R7 «sin sitio», R3 con una persona). HEAD: 92 passed.
- **Rupturas a mano, una a una, en la copia** (árbol sin tocar; `test_f079_*` + f030, f044_mutacion, f051, f062):

| Ruptura | Caen | Ruptura | Caen |
|---|---|---|---|
| A1 fase T sin reserva (R6) | 1 | B1 lo asignado no ocupa (R8) | 2 |
| A2 la reserva cuenta el vinculado al 0 % | 1 | B2 el final no avanza | ≥ 4 |
| A3 fase T sin nombre (R3) | ≥ 4 | B3 hueco sin los pesos de reserva (R6) | ≥ 4 |
| A4 incidencias por `id`, no por fecha (R2) | 1 | B4 bloques en orden de llegada (R3) | ≥ 4 |
| A5 fase T sin ancla (R4) | ≥ 4 | B5 ancla V sin el `ide` (R7, `synckey` ajena) | ≥ 4 |
| A6 `titular_ide` sin las escritas (R7) | 2 | B6 ancla negativa como ancla (R8) | 1 |
| A7 `titular_ide` sin las ya registradas | 1 | C1 el parte 0 se lee (R14) | 2 |
| A8 fase V sin la persona (R3) | 1 | C2 fase T lee sin inserciones (R15) | 3 |
| A9 vinculados de un titular al revés (R2) | ≥ 4 | C4 incidencia fuera de su bloque | 5 |
| A10 ancla T sin sus vinculados (R4) | 1 | **C3 fase V lee sin inserciones (R15)** | **0** (O1) |

- **Sondas** (`ClientePos`, en la copia): (1) si falla la lectura de la **fase V**, sube y solo queda la llamada de
  la T: R16 se cumple en V por estructura, sin test (O1). (2) Titular editado como ancla en un hueco de 8: lo nuevo a
  104 y sus vinculados a 101 y 102. (3) Parte vacío, tres personas: Álvarez, Bueno, Zapata, cada uno con lo suyo.
- **Dobles cruzados** con `inspect.signature` (no hay comprobación automática): los cuatro `posiciones_de_partes`
  tienen la firma real `(self, hmoides)`; `por_pos`/`pos_de` son ayudas; `max_pos` no queda en cliente ni dobles.
- **Lo que pidió mirar el líder** (sin hallazgos bloqueantes):
  - **Ninguna `pos` existente cambia:** el cliente solo gana `posiciones_de_partes` y pierde `max_pos`; los `stmt_*`
    de edición y el `INSERT`, intactos (`r10_ningun_update…` los recorre sobre el cliente real). Ningún `DELETE`.
  - **`synckey` e identidad:** `reglas_porcentajes.py` fuera del diff; `r12_registrar_otra_vez…` no lee ni escribe.
    **Contrato:** ni `interface_adapters/`, ni api, ni front; `r17` compara las claves por el `TestClient` real.
  - **Colocación T y V:** suborden titular `(0, registro_id)` → incidencias `(1, fec, rol≠ini, id)` → cierres `(2,
    fec, synckey)` por `(hmoide, recurso)`; la V, por `(hmoide, registro_id)` con `ancla_titular`, lee tras escribir
    la T. Las `pos` del hueco caen en `(ancla, siguiente)` y `fin` es la mayor ocupada: únicas y > 0 (R8).
  - **Huecos pequeños:** el bloque entero al final (`r5_*`, A5, B3). **Concurrencia:** `ejecutar` no va en lote
    (D6); dos `pos` iguales es el riesgo de hoy con `MAX+64` y `pos` no es única (design §10).
    **Lecturas:** un `IN` por trozo de 500, medido; `truncated`, `ok=false` o HTTP ≥ 400 suben por `_read` (`r16_*`).
    **Tests:** nada escribe en Sigrid (dobles, `http://sigrid.invalid`; `r17` sustituye `SigridWriteClient`).

## Tests anteriores tocados: no se debilitó nada más allá de lo autorizado

`test_f030_r2` (decisión 1 del humano): solo deja de comparar la `pos` de los dos primeros inserts y gana el orden por
persona. `test_f055` (decisión 2): nombre y argumento, misma aserción. Lista cerrada: f051 `r8_la_editada…` pasa a
`[ultima + 64] == [128]` y `r8_si_todas…` cuenta la lectura nueva; f044 y los `ClienteFalso`, solo el doble (una
ajena en 64 = la `max_pos` de antes); f062, un comentario; f002, `ANCLAS`. Ningún otro test cambia.

## Checkpoints

**C1** [x] `init.sh` sin caché, código 0. [x] Los siete ficheros base. **C2** [x] Una activa: F-079 `in_review`
(F-071 `blocked` por el humano). [x] Prioridad 6, la primera `todo`. [x] Rama `feature/F-079-…`. [x] `current.md`
l. 4-10, la sesión activa y lo siguiente; el resto es el registro de pendientes del humano. [x] Ninguna `done` nueva.

**C3** [x] Hexagonal: `PosicionLinea` en `domain`, `posiciones.py` puro (lo vigila `test_f079_posiciones_no_lee…`),
la lectura en `infrastructure`. [x] Ruta en la primera línea de los cinco nuevos. [x] Sin `print`, TODO, secretos ni
dependencias. [x] Trampas: escala, sin conversión; postventa, cada parte aparte (R9); escritura, el mismo `INSERT`.
**C3 bis** N/A: no toca `docs/referencia/`. **C4 ter** N/A: no existe `harness/rutas_sensibles.json`.
**C3 ter** [x] Decisiones con fecha y origen («ok a todo», 2026-12-02; la petición del 2026-11-22 literal); el
supuesto de que la pantalla ordena por `pos` va marcado (design §10) y lo confirma T10.
**C3 quater** (design §8: «Sí»): **pendiente de T12** (líder, al desplegar; `current.md` l. 9), como en F-080. Se
exige con su SHA antes del cierre.

**C4** [x] R1-R18 con test trazable, en verde (tabla). [x] Sin red ni BBDD. [x] MANUAL T8-T10 en `current.md` l. 8,
con `curl …/health`, el `estado --ano 2032 --mes 5` y los pasos de `tasks.md` (O4). [x] Dobles cruzados (arriba).
**C4 bis** [x] Nivel declarado. [x] Fase RED: trazas de T1-T4 y T7 y el sabotaje de T5 en el impl, reproducida.
[x] Cobertura `[OK]` 100 % (145/145), contrastada. **Pendiente: pasada de evidencias:** totales de
`mutacion_F-079.md` (recálculo; reejecución si < 60 s), coste por mutante, «⚠ CAMPAÑA NO VÁLIDA», RM1, RM2, RM5,
RM6, RM7, campaña manual, supervivientes y análisis, PODADO y las filas de mutación y workers de «Evidencias».
[x] «Evidencias» completa salvo la mutación. Capa e2e N/A (`CAPA E2E: N/A`, ningún `(capa: e2e)`). [x] Sin N/A mudos.

**C5** [x] T1-T7 y T13 `[x]` con commit `F-079 Tn:` (T6: `6c3494c`, `1e2e2f1`); T8-T12, MANUAL, campaña y despliegue,
en `current.md`. [x] Sin artefactos sospechosos (O3). [x] `in_review` (O3).

## Trazabilidad requisito → test (prefijo `test_f079_`)

| R | Test(s) |
|---|---|
| R1, R2 | `r1_*` (×4 puras), `r1_r3_tres_trabajadores…`; `r2_*` (1 pura + 2 pipeline); `test_f030_r2` |
| R3 | `r3_*` (×6 puras + 3 pipeline) y `r1_r3…` |
| R4, R5 | `r4_*` (×10 puras + 2 pipeline); `r5_*` (×14 puras + `r5_sin_sitio…`) |
| R6, R7 | `r6_*` (×3 puras + 2 pipeline); `r7_*` (×8 puras + 4 pipeline) |
| R8, R9 | `r8_*` (×3); `r9_*` (pura y pipeline) |
| R10-R13 | `r10_r11_lo_existente…`, `r10_ningun_update…`, `r12_*` (×2), `r13_ningun_delete` |
| R14-R16 | sql `r14_*` (×6), `r16_*` (×3); pipeline `r14_una_lectura…`, `r15_*` (×2, fase T), `r16_…` (fase T) |
| R17, R18 | `r17_*` (×2); docs `r18_*` (×4) y `ANCLAS` de f002 |
| R19-R21 | MANUAL: T12 (líder, al desplegar), T8-T10 (humano) |

## Cambios requeridos: ninguno

## Observaciones (no bloquean ahora; la pasada de evidencias comprueba que se recogieron)

- **O1 · R15 y R16 en la fase V, sin test.** Quitar `if not destinos: return {}` de `registro_vinculados.py`
  `_posiciones` deja la suite en verde (C3). Es equivalente en producción (el cliente no lee con la lista vacía), pero
  R15 y R16 dicen «una fase». Basta `assert cli.lecturas_pos == [[777]]` en `test_f079_r6_el_vinculado_al_cero…` y un
  `test_f079_r16_…_fase_v` con la segunda lectura fallando (sube y solo queda la llamada de la T).
- **O2 · Etiquetas enteras del suborden: supervivientes probables** del mutador de enteros. Sobre el subconjunto de
  arriba sobreviven E1 `(0, a.registro_id)`→1, E2 `(1, a.fecha_int…)`→2 y E3 `(2, c.fecha_int…)`→3
  (`registro_pipeline.py` l. 1394-1400), E5 `clave_persona(None, 0)`→1 (`registro_vinculados.py` `_posiciones`) y E6
  `recurso_ide or 0`→1 (l. 1505). E3, E5 y E6 son equivalentes. **E1 y E2, no del todo:** E1 depende de que
  `registro_id` < `fecha_int`; E2 ordena por fecha incidencias y cierres de una persona en el mismo parte (design
  §2.4: incidencias y luego cierres) y, a igual fecha, compararía `bool` con `str`. Mejor matarlos con un test (un
  `registro_id` > 20261231; una incidencia y un cierre de la misma persona en el mismo parte) que llevarlos al humano.
- **O3 · Rastro.** `features.json` sin `spec_aprobada: "2026-12-02"` (lo avisa `init.sh`) y `BACKLOG.md` versionado
  con F-079 «en curso / implementer»: `init.sh` lo regenera («Review / reviewer») y queda sin commit en el worktree.
- **O4 · MANUAL T8-T10 también en «⚠ Lo que espera al humano»** de `current.md`, como F-078 y F-046, con el `curl` y
  el `estado` tal cual; hoy solo están en la cabecera (l. 8), que se poda al cerrar.
- **O5 · ruff:** el impl dice «447, todos deuda previa», pero F-079 suma 8 (mismo binario sobre `dev` y HEAD):
  `test_f079_pipeline.py` l. 45, 46 y 448 (C408) y 400, 402 y 403 (RUF100, `noqa: E402` sin la regla activa);
  `registro_models.py` l. 286-287 (UP045, como el resto del fichero: aceptable). Corregir el dato del impl.
- **S1 (no se exige):** R6 no reserva sitio tras un ancla que sea un titular editado con vinculados nuevos; en un hueco
  estrecho irían al final (R7 lo permite).

## Para la pasada de campaña y la de evidencias

- **Alcance:** los cinco ficheros de producción del diff. **RM6:** no se mata ningún mutante quitando `a.recurso_ide
  is None`, `if not elementos`/`if not destinos`, `ancla is None or ancla < 0`, `if not b.claves` ni el `if h` del
  cliente: defienden R8, R14 y R15 (B6, C1, C2).
- **RM7:** la lectura va antes de `escribir` en cada fase y la V lee tras escribir la T. La T está afirmada (`r16`,
  C2); la V, solo por la sonda 1 (O1). Recogido O1, basta bajar la lectura de la V tras su `escribir` en una copia.
- **Automejora (para `reviewer.md`, no aplicada):** en la principal de un `critico`, sondear las constantes enteras
  de las tuplas de orden contra el mutador `+1` antes de la campaña: sobreviven casi siempre y sin equivalencia clara.
