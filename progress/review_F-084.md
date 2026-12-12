<!-- progress/review_F-084.md -->
Revisión completa (pasada 1)

# F-084 · Review principal (`critico`; habrá pasada de evidencias por la mutación exigida)

**Veredicto: RECHAZADO** (CHANGES_REQUESTED) sobre HEAD `662faa6` (diff `531f878..HEAD`).
**2 bloqueos, ninguno en el código de producción**: cumple la spec y no hay que tocarlo. **B1**: el documento del
ecosistema sí describe los métodos de la propuesta; la spec lo da por no afectado con un motivo falso. **B2**: dos
mutantes míos, no equivalentes, sobreviven a la suite entera del transfer. Además, 4 observaciones.

## Nivel de rigor

`critico`, declarado en `features.json`; disparador 2 (design §0): decide `hmores.paride` en `ruesma`, con el transfer
desplegado en modo real. Exige fase RED, cobertura ≥ 90 %, mutación con 0 supervivientes sin test o aceptación escrita
del humano, y MANUAL. La capa e2e es informativa. `harness/rigor.local.json` no existe.

## Lo verificado por mí

- **`ARNES_SIN_CACHE=1 bash harness/init.sh`**, sin otra suite a la vez: código 0, `ENTORNO LISTO`, ningún `[KO]` y
  ninguna línea «(caché: …)». Raíz 2344 passed / 47 skipped (1452,59 s); api 2059; front 851; transfer 2551.
  `PUERTA COBERTURA` 100 % (87/87, umbral 90 %); `TAMAÑO` en los topes; `CARRIL` y `CAPA E2E`, N/A con motivo.
  `test_f059_ejecucion.py` pasó a la primera: no puedo confirmar ni descartar que sus fallos sean por la carga.
- **La RED es real.** Con `git archive` de los commits en rojo: T1 (`bed8601`) 24 failed / 4 passed; T3 (`8e99be3`)
  36 / 33, los dos de la 0729 incluidos; T5 (`e49dd46`) 40 / 11. Iguales que el impl. La de T7 y T8 solo la he leído.
- **El casador, contra un oráculo propio** escrito desde `requirements.md`: 4.000 casos al azar (con `tex`, abreviaturas
  y empates), 0 diferencias y 0 que dependan del orden de las hojas. R11: hoja a hoja, sin `tex` ni abreviaturas, da
  lo mismo que `dev`, puntuación incluida (4.000 casos, 460 casan).
- **R20 es exacta.** Comparadas las funciones de los tests con `ast`: cambian las 8 que nombra, la constante `SQL` que
  comparten las dos de `test_f068_sql.py`, y las ayudas `_h` y `_l` (parámetros con defecto 0). Nada más.
- **R19**: las dos huellas son las de `f1040c7` y las de todas las copias de trabajo (`.gitattributes` fija LF).
- **Ningún esquema limita el método**: `propuesta_metodo` es texto en api y transfer; las dos listas cerradas llevan `viaje`.
  `ruff`, sin avisos nuevos. Nada lanzado contra Sigrid.

### Mutantes a mano (copia desechable; tests de F-084 del transfer, base 149 passed)

| Mutante | Fallan |
|---|---|
| m1, fonética solo si la exacta no da ninguna (D3 b) | 3 |
| **m2**, tras un empate exacto por nombre, repetir con la fonética | **0: sobrevive** (B2) |
| **m3**, en el empate, comparar `res or tex` en vez de `res` | **0: sobrevive** (B2) |
| m4, la última buscada solo entre hojas activas (D14 b) | 1 |
| m5 y m6 (no evaluados en la campaña), `propuesta_partida.py:110`: `* 100` → `// 100`; `+ l.mes` → `- l.mes` | 2 y 2 |
| m7, el origen con todas las líneas del mes | 1 |
| m8, el viaje sin mirar su historial | 1 |
| m9 y m10, la del titular antes que la de viajes; vehículos antes que el titular | 11 y 1 |
| m11, varias de viajes ⇒ la del titular | 3 |
| m12 y m13, `reglas_vinculados.py:314` → `is not None`; «VEHICULOS» como palabra suelta | 9 y 7 |

### Los 5 mutantes propuestos como equivalentes: las cinco demostraciones se sostienen

Ejecutadas las cinco, con la salida que dicen. La aceptación es del humano; esto es solo mi comprobación.

1. `partida_matcher.py:205`, `strict`: `claves` sale de `puntuadas` sin filtro; miden siempre lo mismo.
2. `propuesta_partida.py:110`, `* 101`: mismo orden y sin claves repetidas con meses 0-12. Vale porque `mes` es un mes.
3. `reglas_vinculados.py:314`, `not n`: `PartidaNodo` no define `__bool__` ni `__len__`.
4. E1: con rol exacto, toda palabra de la categoría está en el rol y `_score_rol` da 1,0. Es una prueba general, no solo
   de la muestra. Además, 60.000 presupuestos al azar con el casador entero: 0 diferencias.
5. E21: `ci` se llama una vez, dentro de `partida_del_vinculado`, y nadie la guarda.

## Cambios requeridos (bloqueos)

1. **B1 · `viaje` falta en los dos documentos que listan los métodos, y la spec lo descarta con un motivo falso.**
   `design.md` §7 (l. 203-204) dice «`azure-apps/dedicacion.md` no describe el casado ni los métodos: no se actualiza».
   **Sí los describe**: en `azure-apps` (`8fbca1f`), `dedicacion.md` l. 776-781, «La respuesta da `partida_metodo` con
   los métodos nuevos (`parte_anterior`, `auto_nombre`, `auto_categoria`, `capitulo_ci4`) […]; la api los guarda como
   propuesta de la subfila». Está desde F-068 (`bcc3f71`). Y `docs/INTEGRACION.md` §5 (l. 556-565), que se declara
   «fuente de verdad», da la misma lista y dice que el transfer escribe tal cual «uno de los cinco primeros»: con F-084
   son seis. `CLAUDE.md` pide actualizarlos en el mismo trabajo. Qué hacer:
   - `docs/INTEGRACION.md` §5: una frase «Desde F-084» con `viaje`, sus tres `origen` («partida de viajes», «la del
     trabajador», «vehículos»), que la api lo guarda y que el transfer lo escribe tal cual. En §7, una fila con el
     orden transfer → api → front y lo que pasa con la api vieja (no guarda las `viaje`; design §1).
   - `azure-apps/dedicacion.md`: lo mismo en esos dos sitios, solo ese fichero, tras `git pull --rebase`, en un commit
     aparte cuyo SHA conste en `impl_F-084.md`. Sin push: lo hace el humano.
   - Corregir la premisa en `design.md` §7, `tasks.md` (l. 4), `current.md` (l. 4) e `impl_F-084.md` (l. 217), y
     **decírselo al humano**: aprobó la spec con ese motivo.
2. **B2 · Dos comportamientos de la regla sin test** (`partida_matcher.py`, `match_partida` y `_ganadora`). Con m2 y con
   m3 la suite entera del transfer sigue en verde (2547 passed, 4 skipped en la copia, igual que la base). En `critico`
   un mutante a mano que no es equivalente pide un test. Qué hacer, en `test_f084_casado.py`, sin tocar producción:
   - **m2 (R2 y R7).** Texto: `mejor = _ganadora(puntuadas)` → `mejor = _ganadora(puntuadas) or
     _ganadora(_puntuadas(categoria, nombre, candidatas, umbral, exacto=False))`. Caso: «Encargado», «Martin Lopes», con
     `CI.1` «ENCARGADO 1 (MARTIN)», `CI.2` «ENCARGADO 2 (MARTIN)» y `CI.3` «ENCARGADO (MARTIM LOPEZ)». El código da
     `None`, que es lo correcto; con m2 propone `CI.3`. `r7_tambien_por_nombre` no lo ve porque ahí la fonética empata.
   - **m3 (R7 y R8 con `res` vacía).** Texto: `tm.normalize(m.partida.res) for m` → `tm.normalize(m.partida.res or
     m.partida.tex) for m`. Caso: «Encargado de obra», `CI.2` con `tex` «ENCARGADO (zona norte)» y `CI.1` con `tex`
     «ENCARGADO OBRA (zona sur)», las dos sin `res`. El código propone `CI.1`: cumple R8 a la letra (dos `res` vacías
     son iguales), pero son textos distintos. El test fija lo que se decida; mi lectura es O1.

## Observaciones (no bloquean; se comprueban en la pasada siguiente)

1. **O1 · `partida_matcher.py` l. 207, dos hojas sin `res` cuentan como «iguales».** La spec no contempla ese caso, y
   proponer la de código menor entre dos textos distintos se parece a «la primera», que R7 quiere evitar. No he medido
   si hay hojas así en Sigrid. Qué hacer: preguntar al humano al comunicarle B1. Si quiere lo literal, basta el test
   de B2; si no, sin `res` no hay propuesta, con su enmienda de R7/R8.
2. **O2 · Un viaje con origen «la del trabajador» puede quedarse con una partida vieja** (R14 con R17). Si cambia la
   **elegida** del titular, `CambiarPartida` borra la propuesta de la subfila y se recalcula: bien. Pero si cambia su
   **propuesta**, al abrir el selector (`partidas_linea.py` l. 118-123, guarda sin `solo_si_vacia`), la del viaje no se
   toca y al registrar se escribe tal cual. Antes de F-084 la de `titular` se derivaba al registrar. El código hace lo
   que dice R17 y hoy no hay ningún viaje vinculado (explore §4). Qué hacer: añadirlo a los riesgos de design §9 y
   decírselo al humano antes de que Administración vincule los 19.
3. **O3 · `current.md`, el rastro.** F-084 no está en «⚠ Lo que espera al humano» (l. 523 y siguientes), y la l. 521
   dice «Hoy (2026-12-11): F-090 en review», que ya está cerrada. Qué hacer: una entrada con M1-M2 (comando y
   resultado, enlazando `progress/manual_F-084.md`), T12, la aceptación de los 5 equivalentes y el orden de despliegue;
   y reescribir la l. 521. Es el patrón de O1 y O2 de F-090.
4. **O4 · `CLAUDE.md` l. 198-199 (opcional).** `partida_matcher.py` ya no es copia literal: proponer la nota al humano.

## Checkpoints

- **C1** [x] Código 0, sin caché. [x] Existen los siete ficheros.
- **C2** [x] Una sola activa. [x] Comprometida por el humano («sube f84 a todo», 2026-12-09). [x] Rama correcta. [x] La
  l. 4 de `current.md` describe F-084; tiene restos (O3), como en F-090. [x] Las `done`, con su resumen.
- **C3** [x] Hexagonal: la regla, en `application/`; las dos columnas, en `infrastructure/`. [x] Primera línea con la
  ruta. [x] Sin `print`, TODO, secretos ni dependencias: barrido de claves, correos, IPs y GUID sobre lo añadido,
  limpio. [x] Las tres trampas: ni escala, ni postventa a su obra, ni escritura nueva.
- **C3 bis** N/A: no toca `docs/referencia/`. **C3 ter** [x] Lo atribuido al humano lleva fecha y origen (design §8).
- **C3 quater** [ ] No puede ser N/A: el motivo escrito («no describe los métodos») es falso. B1.
- **C4** [x] Cada requisito con su test en verde (tabla); R22 es MANUAL. [x] Sin red ni BBDD. [x] MANUAL: `current.md`
  l. 4 enlaza los comandos exactos (criterio de F-086 y F-090); ver O3. [x] Dobles: los tres métodos de
  `ClienteViajes` tienen la firma del cliente real.
- **C4 bis** [x] Nivel declarado. [x] Fase RED. [x] Cobertura. [x] «Evidencias» completa, con los 4 workers. [ ] Mutantes
  a mano sin test: B2. **Pendiente: pasada de evidencias**, el resto de la mutación. Adelanto: alcance y mutantes
  recalculados, iguales (244 líneas, 65 generados, 38 candidatos; los 0 de la api, legítimos: el generador saca 184 y
  150 de esos ficheros enteros). RM1: `d8a6ea4` es antepasado y desde él no cambia producción. RM2: 21,4 s × 4 ≈ 86 s
  contra una base de 90-93 s, coherente. Campaña no reejecutada: 814,8 s según el informe. RM6: se quitó la guarda de
  hojas sin `res` ni `tex`; sin efecto, porque con umbral 0,50 esas no casan. RM7: m8, m9 y m10.
- **C4 ter** N/A: no existe `harness/rutas_sensibles.json`. **C5** [x] T1-T10 y T13 en `[x]`, cada una con su commit; T11
  y T12, del líder, pendientes por diseño. [x] Sin ficheros sin trackear. [x] `features.json`: `in_review`.

## Cobertura (requisito → test `test_f084_…`)

| Req. | Test | Req. | Test |
|---|---|---|---|
| R1-R3 | `r1_*` (6), `r2_*` (3; falta m2), `r3_*` (2) | R16, R17 | `r16_*` (5), `r17_*` (4) |
| R4-R6 | `r4_*` (4), `r5_*` (5), `r6_*` (2) | R18 | `r18_*` en transfer, api y front |
| R7-R10 | `r7_*` (6), `r8_*` (4; falta m3), `r9_*`, `r10_*` | R19, R20 | `r19_*`; comparación con `ast` y suites |
| R11 | `r11_*` (3) | R21 | `r21_*` (5) |
| R12-R15 | `r12_*` (6), `r13_*` (3), `r14_*` (2), `r15_*` (3) | R22; R24-R28 | MANUAL (pendiente); `r24_*` a `r28_*` |

**Automejora (propuesta, decide el humano):** cuando la spec responda «no» a la frontera, que cite la búsqueda hecha en
`INTEGRACION.md` y en el documento de `azure-apps`. B1 se habría visto con buscar ahí `capitulo_ci4`.
