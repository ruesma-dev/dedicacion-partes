<!-- progress/review_evidencias_F-053.md -->
Revisión de evidencias desde 7a5c76a (pasada 3, incremental, delta de D2 bis; `7a5c76a..fac6473`; HEAD `fac6473`)

# F-053 · Review de evidencias (`critico`)

**Veredicto: APPROVED** (pasada 3, HEAD `fac6473`).

- **Campaña 6:** la hizo la herramienta, completa, sobre `57f9c56`. Ese commit ya lleva el código final: después de
  él no cambia nada de producción. El recálculo da la misma muestra, 117 de 117.
- **Muertes nuevas:** las 5 son reales. Reproduje la de la l. 543.
- **Los 4 supervivientes:** son equivalentes. Recorrí todos los caminos de salida del valor mutado. Reproduje dos
  con la suite entera.
- **`init.sh` sin caché:** en verde.

**Condición de cierre (líder, antes de pedir nada al humano).** La sección «⚠» de `current.md` está desfasada:
- **l. 506** sigue pidiendo aceptar «los 7 equivalentes (n.º 1, 2 y 4-8)» de la campaña 4. Ahora son **4**, y uno
  de ellos, `sigrid_write_client:568`, no estaba entre aquellos 7.
- **l. 507** dice que D2 bis está «en curso», pero ya está hecha y aprobada.

La O-d de la pasada 2 tampoco se recogió. No es un defecto del código ni de la evidencia, pero si «⚠» no se
corrige, el humano aceptaría una lista equivocada.

**Pasadas anteriores, en una línea cada una:**
- **Pasada 1:** CHANGES_REQUESTED (ciclo 2 de 2) porque el n.º 3 no era equivalente.
- **Pasada 2:** APPROVED sobre `7a5c76a`.
- **Detalle:** `git show c58e8d7:progress/review_evidencias_F-053.md`.

**Review principal:** APPROVED en la pasada 3, el delta de D2 bis (`2a0322c`, `progress/review_F-053.md`).

**Nivel `critico`** (declarado). Exige:
- fase RED;
- cobertura ≥ 90 %;
- mutación uno por línea: el 60 % en [100, 300], con la semilla `20261030`;
- 0 supervivientes sin la aceptación escrita del humano;
- RM1-RM7.

La capa e2e es informativa.

## Delta revisado

- **Producción: solo `c065819` (D2 bis).** Lo aprobó la principal en su pasada 3. Yo lo he leído para juzgar los
  equivalentes: `es_de_delegacion`, `ParteSigrid.synckey` y `_ES_DELEG`/`_PERIODO_DELEG`. No quita ninguna guarda.
- **Nada de producción después del APPROVED.** `git diff --stat 57f9c56..fac6473` sin `tests/` ni `progress/` solo
  toca `BACKLOG.md` y `features.json`, que pasan a `in_review` (es un cambio de estado). `b36098a` toca docs y la M4.
  `c065819..57f9c56`: en `services/` solo cambian tests.
- **`fb56b73`:** 5 tests, uno por superviviente nuevo de la campaña 5:
  - `:543`, el cierre de racha con el parte renombrado;
  - `:649`, el vinculado en el ámbito de otro mes;
  - `:742`, la partida ajena nombrada por su código;
  - `delegacion:91`, `FrozenInstanceError`;
  - `script:427`, «Parte 2026/12».

  Las aserciones son concretas. Ninguna se debilita.

## Lo verificado por mí

- **`ARNES_SIN_CACHE=1 bash harness/init.sh`** (solo, sin pipes, HEAD `fac6473`): **código 0, «ENTORNO LISTO»,
  ningún `[KO]`.**
  - Suites: raíz 2344 passed, 47 skipped (867 s); api 1949; front 824; transfer **2277**.
  - Puertas: `COBERTURA [OK] 98.2 % (483/492)`. `TAMAÑO` en verde, pero con **impl en 220/220**. `CARRIL` y
    `CAPA E2E`, N/A.
  - Avisos: F-071 `blocked` y ruff 449. Después, `git status` limpio.
- **Recálculo puro en HEAD** (el mismo script):
  - 1275 líneas, **313 mutantes** (fichero a fichero como el informe), **194 candidatos**, tope **117**
    (⌈0,6 × 194⌉).
  - **Muestra idéntica al `.json`**, 117 de 117. Resultado: 113 muertos y 4 supervivientes.
  - Campaña 5 (`b36098a`) frente a campaña 6: la misma regla, semilla, generados, candidatos y muestra. Solo cambian
    **5 veredictos**, los 5 de `fb56b73`, de superviviente a muerto.
  - La l. 127 de `delegacion.py` (`or` → `and`), que es el corazón de D2 bis, está en la muestra y sale muerta.
  - El control de `app.py` da 97 mutantes, así que su cero es legítimo.
- **Campaña no reejecutada:** la 6 tardó 1021,0 s y la 5, 1143,1 s; ambas superan los 60 s. Valen el recálculo,
  RM1-RM7 y las reproducciones siguientes.
- **Reproducciones** en una copia `git archive fac6473` de mi scratchpad. La base es 2273 passed y 4 skipped, y cada
  mutante se restauró:

  | Mutante | Ejecución | Resultado |
  |---|---|---|
  | **`:543`** `ano=k[1]` → `k[2]` (muerte nueva) | su test | **1 failed** |
  | | suite entera | **código 1**, solo ese test |
  | | sin `test_f053_campana.py` | código 0 (2252): antes sobrevivía |
  | **`sigrid_write_client:568`** (equivalente) | suite entera | **código 0**, 2273 passed |
  | **`:1647`** (equivalente) | suite entera | **código 0**, 2273 passed |
  | **RM7 (b1)** sobre el código final | tests de F-053, sin `-x` | **2 failed** |
  | **RM7 (b3)** sobre el código final | tests de F-053, sin `-x` | **2 failed**, uno de ellos `d2bis_el_cierre_de_racha…` |

## C4 bis (pasada 3)

- [x] **Totales verificados.** 0 timeouts, 0 indeterminados, «Sin veredicto (base rota)» = 0, y no aparece
  «⚠ CAMPAÑA NO VÁLIDA».
- [x] **Coste por mutante:** 1021 × 4 / 117 = 35 s (la campaña 5, 39 s).
- [x] **Completa y hecha por la herramienta.** No lleva fila «Modo» porque `fb56b73` borra 2 líneas de un test, y
  con eso `clasificar_delta` no admite la incremental. Las líneas base son nuevas (`fjleum8z`), con la de la api
  (110,2 s), y el timeout de 221 s es ⌈110,2 × 2⌉.
- [x] **RM1:** SHA completo `57f9c56…`, con el código final. Hasta HEAD no cambia producción, y la campaña 5 midió la
  misma.
- [x] **RM2:** base del transfer 48-58 s; media 8,7 × 4 = 35 s; con la suite entera, 24,3 s (113 de 117 mueren con
  `-x`). Además, 117 × 8,7 = 1018 s, que cuadra con los 1021 s. No hay salto de orden de magnitud.
- [x] **RM3:** las 5 muertes nuevas son observables (inmutabilidad, texto impreso, otro parte elegido, otro motivo,
  otro conflicto). Ningún muerto me parece equivalente.
- [x] **RM5:** reproduje `:568` y `:1647`, los dos vivos con la suite entera.
- [x] **RM6:** no se quitó ninguna guarda.
- [x] **RM7:** el implementer repitió 7/7 sobre el código final, y yo repetí (b1) y (b3), en rojo.
- [x] **Supervivientes:** los 4 tienen análisis completo, con «caminos del valor». Están bien, y falta la aceptación
  escrita del humano (pendiente con dueño).
- [x] **«Evidencias»:** 159 tests de F-053, 4 workers, campañas 5 y 6 y las anteriores, RM7 7/7, capa e2e N/A.

## Los 4 equivalentes: opinión técnica, para el humano (n.º 1-4 de `mutacion_F-053.md`)

| N.º | Mutante | Caminos de salida del valor, recorridos | Opinión |
|---|---|---|---|
| 1 | `registro_pipeline:612` `od is None → not od` | `od` es `destino_normal` (`_obra_destino`, que da una `ObraEntrada`) o lo que devuelve `obra_por_codigo` (`_obra`, l. 328-349: `ObraEntrada` o `None`). La guarda solo elige entre «sin obra GG», que da motivo para todos los años, y leer los partes. Para cualquier valor que pueda llegar, las dos formas valen lo mismo. No toca ningún dato. | Equivalente |
| 2 | `:674` ámbito con `delegacion=False` | Ese `ParteDestino` solo vive en `_ambitos` (un solo llamador). Lo usan el paso 7 (l. 1194-1311) y `conflictos_del_parte` (vinculados, l. 383-475), que solo leen `cerrados`, `ano`, `mes` y `cod`. No se compara, no se guarda y no entra en `pf.partes` (l. 1325). `.delegacion` solo se lee de `pf.partes` (l. 1634, 1640, 1836; vinculados 689; script 429). | Equivalente. Se puede quitar el argumento |
| 3 | `:1647` `existe and ide → or` | Decide si se crea el parte de delegación en `ejecutar`. Lo construyen dos sitios. `parte_de_delegacion` (`delegacion.py:230-239`) da `existe=False` sin `ide`, o `existe=True` con `ide=int(hmo.ide)` ≥ 1; también en el caso reconocido por `synckey`. `_crear_parte_delegacion` (l. 711) pone los dos a la vez, y si falla lanza `RuntimeError` sin tocar `p`. Nadie más escribe esos campos (`estado_parte.py:45` es del parte normal). | Equivalente por invariante |
| 4 | `sigrid_write_client:568` `is not None → verdad` | `_marca_deleg` solo se asigna en la l. 224, como `(… or "").strip() or None`: o es `None` o es texto no vacío. Ningún test ni subclase lo reasigna (grep). Solo elige entre `_mensuales_con_delegacion` y la lectura de siempre. | Equivalente |

**La lección del n.º 3, aplicada:** ninguno de los cuatro cambia un dato que viaje en una acción, ni siquiera en una
omitida.
- El 1, el 3 y el 4 son condiciones cuyo resultado coincide en todo el dominio de valores alcanzables.
- El 2 es un campo de un objeto que nunca sale de la función.

## Pendiente con dueño (no es defecto)

- **Aceptación escrita de los 4 equivalentes · el humano:** `:612`, `:674`, `:1647` y `sigrid_write_client:568`.

## Observaciones (no bloquean)

- **«⚠» de `current.md`:** ver la condición de cierre al principio.
- **`impl_F-053.md` está en 220/220.** Si hay otra pasada, hay que podar antes de añadir.

## Checkpoints del delta

- **C1** [x] `init.sh` sin caché, código 0.
- **C2** [x] F-053 es la única activa (`in_review`), en su rama, y la l. 6 está al día. La sección «⚠» está
  desfasada: es la condición de cierre.
- **C3** [x] El delta posterior a la principal solo trae tests: ruta en la primera línea, sin prints y sin secretos.
- **C3 bis, C3 ter y C4 ter:** como en la principal.
- **C4** [x] Los tests nuevos están en verde y no usan red ni BBDD.
- **C4 bis** [x] (arriba).
- **C5** [x] T17 `[x]` con sus commits (`fb56b73`, `57f9c56`, `ff77230`). Sin temporales.
