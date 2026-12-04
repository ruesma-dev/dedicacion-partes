<!-- progress/review_evidencias_F-053.md -->
Revisión de evidencias desde 8bc61b5 (delta `8bc61b5..a2e761d`; HEAD `a2e761d`)

# F-053 · Review de evidencias (`critico`)

**Veredicto: CHANGES_REQUESTED.** Lo cuenta como ciclo 2 de 2 (el ciclo 1 fue el de la pasada 1 de la principal).
La campaña es real y está bien medida: el recálculo coincide al mutante, las muertes y el RM7 se reproducen, y
`init.sh` sale en verde. Pero **uno de los 8 «equivalentes» no lo es**: el n.º 3 (`registro_pipeline.py:879`).
Lo mata un test de cinco líneas que he escrito y ejecutado en una copia. En `critico`, un superviviente de la
muestra con una justificación falsa es un superviviente sin justificar. Arreglarlo es barato: un test y la campaña
incremental otra vez.

**Principal, en una línea:** APPROVED en la pasada 2 sobre `8bc61b5` (`progress/review_F-053.md`): B1-B5 cerrados.
O6 y O7 los recogió el líder (`e9943d0`) y O8 el implementer (`58c0420`).

**Nivel:** `critico` (declarado en `features.json`). Exige fase RED, cobertura ≥ 90 % y mutación uno por línea, con
el 60 % de los candidatos acotado a [100, 300] y la semilla `20261030`. Pide 0 supervivientes sin aceptación
escrita del humano y RM1-RM7. La capa e2e es informativa.

## Delta revisado como código

- **O8 (`58c0420`)**: el alta del parte de delegación (`sigrid_write_client.py:1187-1188`) corta con
  `delegacion.LARGO_RES_PARTE`, la constante de `config_incompleta` (`delegacion.py:136`). **`stmts_crear_parte`
  no se toca**: sigue con `desc[:128]` en la l. 1130 y `test_f037_copias_partes` está en verde. El import nuevo va en
  el mismo sentido que los que ya había (`cuenta_analitica`, `propuesta_partida`), sin ciclo:
  `delegacion` solo importa de `domain` y `application`. El test nuevo pone la constante a 40 y exige largo 40.
  Su RED está pegada en `impl` («Pasada 3»: `assert 128 == 40`). [x]
- **`35bfb4a`, `ensure_ascii` quitado** (`prueba_escritura_porcentajes.py:305-306`): las filas son `hmoide, mes,
  reside, lineas, can, nuestras`, todo numérico y con claves ASCII. No cambia nada de lo que se imprime. No es código
  defensivo, así que RM6 no aplica. Es un script de diagnóstico, solo de lectura. [x]
- **Tests nuevos** (`test_f053_campana.py`: 13 funciones, 16 casos; `test_f053_cliente.py`: 1): las aserciones son
  concretas y ninguna se debilita. Uno es frágil (O-c, abajo).

## Lo verificado por mí

- **`ARNES_SIN_CACHE=1 bash harness/init.sh`**, ejecutado solo, sin pipes y con HEAD `a2e761d`: **código 0, «ENTORNO
  LISTO», ningún `[KO]`**. Resultados por suite: raíz 2344 passed y 47 skipped (1051 s); api 1949; front 824;
  transfer **2259** (53 s). `COBERTURA [OK] 98.2 % (478/487)`. `TAMAÑO` en verde, pero con **impl 220/220**.
  `CARRIL` y `CAPA E2E` dan N/A. Avisos: F-071 `blocked` y ruff 448. `git status` limpio después.
- **Recálculo puro** con `alcance_de_feature` y `generar_del_alcance` + `seleccionar` (script en mi scratchpad):
  - 1242 líneas en alcance y **307 mutantes**, fichero a fichero igual que el informe (3/2, 15/2, 389/125, 32/10,
    273/53, 75/24, 33/1, 28/3, 217/32, 3/0, 174/55).
  - **190 candidatos y tope 114** (⌈0,6 × 190⌉ en [100, 300]), con la semilla `20261030`.
  - **La muestra que sale es idéntica a la del `.json`**: los 114 mutantes coinciden en fichero, línea, columna,
    operador y texto. El `.json` tiene 106 `muerto` y 8 `superviviente`, con `fiable: true`.
- **`app.py`, 0 mutantes: el cero es legítimo.** Prueba de control: el fichero entero da 97 mutantes. Las tres
  líneas de su alcance son un import, un comentario y un argumento con nombre. Su declaración está completa y
  `test_f053_r23_build_app…` cubre el cableado.
- **Campaña no reejecutada**: tardó 359,1 s (incremental), 1262,6 s y 1180,1 s, siempre por encima de 60 s. Vale el
  recálculo más RM1-RM7 y las reproducciones siguientes, hechas en una copia `git archive a2e761d` de mi
  scratchpad, con `PYTHONDONTWRITEBYTECODE=1` y restaurando cada mutante. La base de la copia da 2256 passed y
  4 skipped.

## C4 bis (los puntos pendientes de la principal)

- [x] **Totales verificados** (recálculo arriba): 0 timeouts y 0 indeterminados.
- [x] **Incremental** (fila «Modo»): reutiliza de `1deaa72`, que **es antepasado** de `4792ae6`. Entre los dos no
  cambia producción: solo el test y `progress/`. La muestra de control es 11 = max(5, ⌈0,1 × 105⌉) y **toda está
  muerta**: 106 = 94 reutilizados + 11 de control + `script:243`, que muere ahora. Los 8 supervivientes son los 8
  que quedaban de la campaña 2.
- [x] **Coste por mutante**: 359,1 × 4 ÷ 20 = 72 s; 1262,6 × 4 ÷ 115 = 44 s; 1180,1 × 4 ÷ 114 = 41 s. Muy por encima
  de 1 s.
- [x] **Sin «⚠ CAMPAÑA NO VÁLIDA»**, con «Sin veredicto (base rota)» = 0. La línea base corrió en los 4 workers
  (57,6-59,2 s).
- [x] **RM1**: el informe trae el SHA completo, `4792ae6…`. De ahí a HEAD solo cambian un test (`906c78f`),
  `progress/` y `tasks.md`; `git diff 4792ae6..HEAD` fuera de esos tres está vacío. La campaña 1 midió `58c0420`
  (O8 incluido) y la 2 se repitió entera porque `35bfb4a` cambió el script. El código medido es el aprobado más O8,
  su sucesor directo.
- [x] **RM2**: la base ronda los 58 s y la media es 18,0 s × 4 workers = 72 s por mutante; juzgado con la suite
  entera, 39,6 s, con 12 de 20 muertos con `-x`. Campañas 1 y 2: 11,0 × 4 = 44 s y 10,4 × 4 = 42 s, contra una base
  de unos 60 s. No hay salto de orden de magnitud.
- [x] **RM3**: he repasado los 106 muertos y ninguno me parece equivalente. Por ejemplo, `range(2) → range(3)`
  añade un reintento y `delegacion: bool = False → True` convierte en delegación todo parte normal: los dos son
  observables.
- [x] **RM5**: reproduje la muestra **n.º 6** (`registro_pipeline.py:1647`, `and → or`) con la suite entera:
  **código 0, 2255 passed, 4 skipped**. Sobrevive de verdad. Las demostraciones `python -c` de los n.º 1, 4, 5 y 8
  también se reproducen: `True` en los cuatro, y ningún dataclass define `__bool__` ni `__len__`.
- [x] **RM6**: no se quitó ninguna guarda para matar un mutante.
- [x] **RM7**: el implementer declara 6/6 en rojo. Yo repetí cinco mutaciones en la copia, **solo con los tests de
  F-053 y sin `-x`**: (b1) 2 failed; (b3) 1; (c) 1; (d) 2, los dos `r17_…`; y la **(e) de B1**, que pedía la
  principal y que la tabla del implementer no trae. Para (e) quité `_omitir_sin_cuenta(v, r)` en el paso 5 y da
  1 failed, `r8_titular_ya_registrado_vinculado_nuevo_y_parte_cerrado`. Los tres `r8_con_vinculados…` siguen en
  verde porque los cubre `paso.cerrar`, pero la puerta se ve. En todos los casos los fallos son de tests de F-053,
  así que la feature ve el orden por sí misma.
- [ ] **Supervivientes, 0 sin justificar**: el análisis del **n.º 3 es incorrecto** (ver más abajo). Los otros 7
  están bien justificados y les falta la aceptación escrita del humano, que es un pendiente con dueño, no un defecto.
- [x] **«Evidencias»**: los cuatro números, los workers (4), las tres campañas y la capa e2e N/A (`CAPA E2E: N/A`,
  ningún servicio declara el bloque).

## Las 13 muertes

Reproduje dos, en la copia:
- **N.º 3 de la campaña 1** (`registro_pipeline.py:677`, `a.delegado and … → or`):
  - suite entera: **código 1, 1 failed**, `campana::r22_el_que_no_es_delegado_no_cuenta…`;
  - el mismo mutante con `--ignore=tests/test_f053_campana.py`: **código 0, 2239 passed**.

  Era superviviente y ahora lo mata el test nuevo.
- **N.º 16** (`sigrid_write_client.py:1170`, `or 0 → or 1`): 1 failed, `r5_alta_sin_centro_lo_deja_a_cero`.

## Los 8 «equivalentes»: mi opinión técnica, para el humano

| N.º | Mutante | Opinión |
|---|---|---|
| 1 | `:612` `od is None → not od` | Equivalente: `ObraEntrada` (dataclass) o `None`. |
| 2 | `:674` ámbito con `delegacion=False` | Equivalente: el ámbito solo lo leen el paso 7 y `conflictos_del_parte` (`ano, mes, cod, cerrados, del_periodo`), y no entra en `pf.partes` (l. 1325-1327). |
| **3** | **`:879` `{"ide": 0} → {"ide": 1}`** | **NO equivalente. Lo mata un test** (ver más abajo). |
| 4 | `:1204` `dentro is None → not dentro` | Equivalente: `None` o una función. |
| 5 | `:1422` `p is None → not p` | Equivalente: `Propuesta` (dataclass congelado) o `None`. |
| 6 | `:1647` `existe and ide → or` | Equivalente por invariante: `existe ⇔ ide ≥ 1` lo fijan los dos únicos constructores (`delegacion.py:219-228`) y `_crear_parte_delegacion` (l. 711). Reproducido. |
| 7 | `vinculados:684`, la misma guarda | Igual que el n.º 6: sale del mismo `pf.partes`. |
| 8 | `delegacion.py:164` `a is not None → a` | Equivalente: `AjustesDelegacion` (dataclass congelado) o `None`. |

**Por qué el n.º 3 no es equivalente.** El informe dice que «el `ide` que llevara no llega a ninguna salida». Es
falso cuando la línea se omite **después** de resolver su destino.

- `ReglasPorcentajes.decidir` copia `paride = partida["ide"]` en `resuelta` (l. 550-553). Las omisiones posteriores
  de P3 (porcentaje) y P1 (sin `M*`) la llevan en la `AccionLinea` omitida (`omitir(…, **resuelta)`, D19 de F-054).
- `_partida_delegado` solo pisa las acciones que se escriben (l. 924-934), así que una omitida conserva el `paride`.
- `coberturas_de` (`reglas_obra_cero.py:58-72`) lee `a.paride` de **todas** las acciones, y `cubierta` acepta
  `c.paride in (0, paride)` para la postventa.
- Con el mutante, el delegado de postventa omitido deja de cubrir las otras partidas de su recurso en la obra de
  postventa: aparecerían como **sobrantes** en «traer de Sigrid».

Test del reviewer (solo en mi copia): `linea(1, A, es_postventa=True, propuesta_paride=None, porcentaje=1.5)`
⇒ `(a.accion, a.destino, a.paride) == ("omitir", "postventa", 0)`. Resultados: **sin mutante, verde. Con el
mutante, 1 failed. Con el mutante y la suite entera sin ese test, código 0 (2255 passed)**, que es el superviviente
del informe.

## Cambios requeridos (implementer)

1. **Matar el n.º 3 con un test** en `test_f053_campana.py`. Un delegado de postventa sin definida, omitido tras
   resolver su destino (porcentaje fuera de rango, o sin `M*`), lleva `("omitir", "postventa", 0)`. Si puede,
   compruebe también el efecto D19: `coberturas_de` y `cubierta` cubren una línea de otra partida de ese recurso
   en la obra de postventa. Debe reproducir en una copia que el mutante muere.
2. **Rehacer la evidencia con la herramienta.** Hay que relanzar la campaña incremental
   (`python -m harness.mutacion --feature F-053 --workers 4`) para que `mutacion_F-053.md`/`.json` digan 107/7 sobre
   el SHA nuevo, con el análisis del n.º 3 corregido (muerto, con su test). Después hay que actualizar «Pasada 3» y
   «Evidencias» de `impl_F-053.md`, que está en **220/220**: lo que se añada se compensa podando.

**Para el líder (rastro, recoger antes de la pasada siguiente):** en «⚠» de `current.md` solo constan D2 bis y las
MANUAL. Falta la **aceptación escrita de los 7 equivalentes** (1, 2 y 4-8), con esta opinión, y la nota de que el
n.º 3 queda fuera porque tiene test.

## Pendiente con dueño (no son defectos)

- **D2 bis · el humano**: reconocer también por `hmo.synckey` el parte que crea el transfer. Si cambia código, ese
  delta vuelve a review y la campaña se mide sobre el SHA final (RM1).
- **Aceptación escrita de los 7 equivalentes · el humano.**

## Observaciones (no bloquean)

- **O-a**: la tabla RM7 de `mutacion_F-053.md` no trae la (e) que pedía la principal. Queda hecha aquí, en rojo.
  Conviene añadir la fila al rehacer la evidencia.
- **O-b**: los n.º 15 (`registro_models.py:373`, `delegado` por defecto), 17 (`script:274`) y 19 (`script:316`)
  de la campaña 1 salieron de la muestra porque `35bfb4a` cambió el sorteo (de 308 a 307 mutantes). No se exigen.
  Mi opinión: 15 y 17 son equivalentes, porque `AccionLinea` solo la crea `decidir` y el pipeline fija `delegado`
  en todas, y porque `obra_por_codigo` devuelve `ObraEntrada | None`. El 19 ya tiene su test.
- **O-c**: `test_f053_t15_preflight_marca_el_parte_de_delegacion` traga `AttributeError` y `TypeError`. No puede dar
  un verde falso en lo que afirma, pero escondería una rotura posterior de `fase_preflight`. Mejor completar el
  `SimpleNamespace`.

## Checkpoints del delta

**C1** [x] `init.sh` sin caché, exit 0. **C2** [x] Una sola activa (F-053, `in_review`), rama
`feature/F-053-delegados-gastos-generales`, `current.md` l. 6 al día (falta lo de «⚠»: ver «Para el líder»).
**C3** [x] O8 respeta las capas y la copia de `partes`; primera línea con ruta en los ficheros nuevos; sin `print`
de depuración ni secretos en el delta. **C3 bis**, **C3 ter** y **C4 ter**: como en la principal (N/A, D2 al día,
sin `rutas_sensibles.json`). **C4** [x] Los tests nuevos están en verde, sin red ni BBDD. **C4 bis** [ ] solo por el
n.º 3 (arriba). **C5** [x] T17 `[x]` con sus commits `F-053 T17: …`; sin temporales.

**Propuesta de protocolo (no aplicada):** en `critico`, un «equivalente» cuya demostración sea «el test X sigue en
verde» no basta. Hay que recorrer **todos** los caminos por los que el valor mutado sale de la función, también las
acciones **omitidas**, que se devuelven y se leen después (D19). RM5 con una muestra de uno no lo habría cazado:
lo cazó revisar los 8.
