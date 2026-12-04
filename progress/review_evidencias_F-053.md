<!-- progress/review_evidencias_F-053.md -->
Revisión de evidencias desde 275d098 (pasada 2, incremental; delta `275d098..7a5c76a`; HEAD `7a5c76a`)

# F-053 · Review de evidencias (`critico`)

**Veredicto: APPROVED** (pasada 2, HEAD `7a5c76a`).
- El n.º 3 está muerto: lo mata de verdad el test nuevo, y lo reproduje.
- La campaña 4 la hizo la herramienta sobre `00ae4b6`, con la misma muestra (114/114). Solo cambia un veredicto,
  el del n.º 3.
- Los 7 supervivientes que quedan son justo los que di por equivalentes.
- `init.sh` sin caché, en verde.

**Condición de cierre, que depende del humano y no del arnés:** su aceptación escrita de los 7 equivalentes y la
decisión D2 bis.

**Pasada 1, en una línea:** CHANGES_REQUESTED (ciclo 2 de 2) sobre `a2e761d`, porque el n.º 3
(`registro_pipeline.py:879`) no era equivalente. El resto quedó verificado entonces: recálculo, 13 muertes, RM1-RM7
y O8. Detalle: `git show 275d098:progress/review_evidencias_F-053.md`.
**Principal:** APPROVED en la pasada 2 (`8bc61b5`, `progress/review_F-053.md`).
**Nivel `critico`** (declarado). Exige fase RED, cobertura ≥ 90 % y mutación uno por línea (60 % de los candidatos,
acotado a [100, 300], semilla `20261030`). En la muestra, 0 supervivientes sin la aceptación escrita del humano;
además RM1-RM7. La capa e2e es informativa.

## Delta revisado

- **Producción intacta.** `git diff --stat 275d098..7a5c76a -- services` solo lista `tests/test_f053_campana.py`.
  Lo demás es `progress/`, más `features.json` y `BACKLOG.md`, que pasan a `in_progress` y vuelven a `in_review`
  (diff neto vacío).
- **`00ae4b6`, `test_f053_r15_postventa_sin_definida_omitida_cubre_sus_partidas`.** El delegado de postventa sin
  definida, omitido por el porcentaje (1,5), sale `("omitir", "postventa", 0)`. Además prueba el efecto D19:
  `coberturas_de` + `cubierta` cubren una línea de otra partida (7001) de ese recurso en la obra de postventa.
  Va más allá de lo pedido y está bien construido.
- **`292b7a2` (O-c).** Fuera el `try/except`; ahora el test exige `fase_preflight(…) is pf`. [x]
- **`a7b606a`, `cb71436` y `7a5c76a`:** la campaña 4, la fila RM7 (e) (O-a), la «Pasada 4» y el estado del líder.

## Lo verificado por mí

- **`ARNES_SIN_CACHE=1 bash harness/init.sh`** (solo, sin pipes, HEAD `7a5c76a`): **código 0, «ENTORNO LISTO»,
  ningún `[KO]`.**
  - Suites: raíz 2344 passed, 47 skipped (886 s); api 1949; front 824; transfer **2260** (+1, el test nuevo).
  - Puertas: `COBERTURA [OK] 98.2 % (478/487)` y `TAMAÑO` en verde (`impl` en 220/220); `CARRIL` y `CAPA E2E`, N/A.
  - Avisos: F-071 `blocked` y ruff 448. Después, `git status` limpio.
- **El n.º 3 muere de verdad.** Lo probé en una copia `git archive 7a5c76a` de mi scratchpad, restaurando todo al
  final:

  | Ejecución | Mutante n.º 3 | Resultado |
  |---|---|---|
  | El test nuevo | sin él | 1 passed |
  | El test nuevo | con él | **1 failed** |
  | El test nuevo, sin la primera aserción (solo el efecto D19) | con él | **1 failed** |
  | El test nuevo, sin la primera aserción | sin él | 1 passed |
  | La suite entera | con él | **código 1, 1 failed** (ese test), 2255 passed |

  Lo caza el test nuevo y solo él; en la pasada 1, sin este test, la suite pasaba en verde.
- **Recálculo puro en HEAD** (mismo script de la pasada 1): 1242 líneas, 307 mutantes, 190 candidatos y tope 114.
  **La muestra coincide con el `.json`, 114 de 114.**
  - Frente al `.json` de la campaña 3 (`275d098`), son iguales la regla, la semilla, los generados, los candidatos,
    `fiable` y la muestra.
  - **El único veredicto que cambia es el de `:879`: superviviente → muerto.** Total, 107/7.
- **Prueba de control de `app.py`:** el fichero entero da 97 mutantes, así que su cero sigue siendo legítimo.
- **Campaña no reejecutada:** tardó 1096,5 s, por encima del umbral de 60 s. Vale el recálculo, más RM1-RM7 y la
  reproducción de arriba.

## C4 bis (pasada 2)

- [x] **Totales verificados** (arriba): 0 timeouts, 0 indeterminados y «Sin veredicto (base rota)» = 0. No lleva
  la cabecera «⚠ CAMPAÑA NO VÁLIDA».
- [x] **La hizo la herramienta, entera** (no hay fila «Modo»). `clasificar_delta` (`harness/mutacion.py:3166`)
  manda medirla entera cuando un test pierde líneas, y `292b7a2` las pierde. Llevan la marca de una ejecución
  nueva:
  - worktrees nuevos (`mutacion_F-053_dss84qwi`);
  - la línea base del api (127,3 s), que la incremental no mide;
  - el timeout de 255 s, que es ⌈127,3 × 2⌉;
  - el aviso «Análisis traído de la campaña anterior», que escribe la propia herramienta (l. 2328).
- [x] **Coste por mutante:** 1096,5 × 4 / 114 = 38 s.
- [x] **RM1:** SHA completo `00ae4b6…`. De ahí a HEAD solo cambian `progress/`, `features.json` y `BACKLOG.md`.
  Producción es la misma desde `4792ae6`: el código aprobado, más O8, más el script de `35bfb4a`.
- [x] **RM2:**
  - línea base del transfer, 62-70 s; media, 9,6 s × 4 workers = 38 s;
  - con la suite entera, 26,1 s por mutante, con 107 de 114 muertos con `-x` (en la campaña 2, con la misma
    muestra, 27,0 s);
  - 114 × 9,6 = 1094 s, que cuadra con los 1096,5 s del informe.
- [x] **RM3:** el único muerto nuevo es el n.º 3, que no es equivalente (pasada 1). Los demás muertos son los mismos.
- [x] **RM5:** muestra n.º 6 de la pasada 1 (hoy el n.º 5), reproducida viva. La producción no ha cambiado desde
  entonces.
- [x] **RM6:** en el delta solo hay tests; no se quitó ninguna guarda.
- [x] **RM7:** tabla 7/7. La fila (e) coincide con lo que reproduje en la pasada 1 (1 failed,
  `r8_titular_ya_registrado…`).
- [x] **Supervivientes:** quedan 7, con el análisis completo y correcto (releído; la producción no cambia). Solo
  falta la aceptación escrita del humano, que es un pendiente con dueño.
- [x] **«Evidencias»:** 142 tests de F-053, 4 workers, la campaña 4, las previas, RM7 7/7. Capa e2e N/A
  (`CAPA E2E: N/A`).

## Los 8 «equivalentes»: opinión técnica, para el humano

La campaña 4 los numera de otra forma: va la numeración de las dos.

| Pasada 1 | `mutacion_F-053.md` (campaña 4) | Mutante | Opinión |
|---|---|---|---|
| 1 | 1 | `:612` `od is None → not od` | Equivalente: `ObraEntrada` (dataclass) o `None`. |
| 2 | 2 | `:674` ámbito con `delegacion=False` | Equivalente: solo lo leen el paso 7 y `conflictos_del_parte` (`ano`, `mes`, `cod`, `cerrados`, `del_periodo`). No entra en `pf.partes`. |
| 3 | — (muerto) | `:879` `{"ide": 0} → {"ide": 1}` | **No equivalente.** Ya lo mata `test_f053_r15_…_omitida_cubre_sus_partidas`. |
| 4 | 3 | `:1204` `dentro is None → not dentro` | Equivalente: `None` o una función. |
| 5 | 4 | `:1422` `p is None → not p` | Equivalente: `Propuesta` (dataclass congelado) o `None`. |
| 6 | 5 | `:1647` `existe and ide → or` | Equivalente por invariante: `existe ⇔ ide ≥ 1` (`delegacion.py:219-228`, l. 711). Reproducido. |
| 7 | 6 | `vinculados:684`, la misma guarda | Igual que el anterior, sobre el mismo `pf.partes`. |
| 8 | 7 | `delegacion.py:164` `a is not None → a` | Equivalente: `AjustesDelegacion` (dataclass congelado) o `None`. |

## Pendiente con dueño (no es defecto)

- **D2 bis · el humano:** decidir si se reconoce también por `hmo.synckey`. Si eso cambia código, el delta vuelve a
  review y la campaña se mide sobre el SHA final (RM1).
- **Aceptación escrita de los 7 equivalentes · el humano.** Son los n.º 1-7 de `mutacion_F-053.md`.

## Observaciones (no bloquean)

- **O-d (líder, rastro; arreglar antes de pedir la aceptación).** La línea de «⚠» en `current.md` pide aceptar los
  «n.º 1, 2 y 4-8 de `progress/mutacion_F-053.md`». Desde la campaña 4, ese informe los numera **1-7** y no tiene
  4-8. Escríbelo como «n.º 1-7 de `mutacion_F-053.md`»; la tabla de arriba lleva las dos numeraciones.
- **O-b (sigue, no se exige).** Los n.º 15, 17 y 19 de la campaña 1 están fuera de la muestra. Mi opinión,
  la de la pasada 1: 15 y 17 son equivalentes y el 19 tiene test.
- **`impl_F-053.md` en 220/220.** Si D2 bis abre otra pasada, hay que podar antes de añadir.

## Checkpoints del delta

**C1** [x] `init.sh` sin caché, código 0.
**C2** [x] Hay una sola feature activa (F-053, `in_review`), en `feature/F-053-delegados-gastos-generales`.
`current.md` l. 6 está al día; para «⚠», ver O-d.
**C3** [x] Solo tests: la ruta va en la primera línea, sin prints ni secretos.
**C3 bis, C3 ter y C4 ter:** como en la principal.
**C4** [x] El test nuevo está en verde y no usa red ni BBDD.
**C4 bis** [x] (arriba).
**C5** [x] T17 `[x]` con sus commits (`292b7a2`, `00ae4b6`, `a7b606a`); sin temporales.

**Propuesta de protocolo (no aplicada; la de la pasada 1 sigue en pie).** En `critico`, un «equivalente» cuya
única prueba es «el test X sigue en verde» no basta: hay que seguir el valor mutado por todos sus caminos de salida,
también el de las acciones **omitidas**, que se devuelven y se leen después (D19).
