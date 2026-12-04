<!-- progress/review_evidencias_F-053.md -->
Revisión de evidencias desde 8bc61b5 (delta `8bc61b5..a2e761d`; HEAD `a2e761d`)

# F-053 · Review de evidencias (`critico`)

**Veredicto: CHANGES_REQUESTED** (ciclo 2 de 2; el 1 fue la pasada 1 de la principal). La campaña es real y está
bien medida: el recálculo coincide al mutante, las muertes y el RM7 se reproducen e `init.sh` sale en verde.
**Pero uno de los 8 «equivalentes» no lo es: el n.º 3** (`registro_pipeline.py:879`). Lo mata un test de cinco
líneas que escribí y ejecuté en una copia. En `critico`, un superviviente de la muestra con una justificación falsa
es un superviviente sin justificar. Arreglarlo es barato: un test más y repetir la campaña incremental.

**Principal, en una línea:** APPROVED en la pasada 2 sobre `8bc61b5` (`progress/review_F-053.md`). O6 y O7 los
recogió el líder (`e9943d0`) y O8 el implementer (`58c0420`).
**Nivel:** `critico` (declarado). Exige RED, cobertura ≥ 90 %, mutación uno por línea (60 % de los candidatos
en [100, 300], semilla `20261030`), 0 supervivientes sin aceptación escrita del humano y RM1-RM7. La capa e2e es
informativa.

## Delta revisado como código

- **O8 (`58c0420`)** [x]: el alta del parte de delegación (`sigrid_write_client.py:1187-1188`) corta con
  `delegacion.LARGO_RES_PARTE`, la constante de `config_incompleta` (`delegacion.py:136`).
  - **`stmts_crear_parte` no se toca**: conserva `desc[:128]` en la l. 1130 y `test_f037_copias_partes` está en verde.
  - El import nuevo va en el mismo sentido que los que ya existían y no crea ningún ciclo: `delegacion` solo
    importa de `domain` y `application`.
  - El test pone la constante a 40 y exige un largo de 40. Su RED está en `impl` («Pasada 3»: `assert 128 == 40`).
- **`35bfb4a`, `ensure_ascii` quitado** (`prueba_escritura_porcentajes.py:305`) [x]: las filas son `hmoide, mes,
  reside, lineas, can, nuestras`, todas numéricas y con claves ASCII, así que la salida no cambia. No es una guarda,
  y RM6 no aplica. El script es de diagnóstico y solo lee.
- **Tests nuevos** (13 funciones y 16 casos en `test_f053_campana.py`, más 1 en `test_f053_cliente.py`): las
  aserciones son concretas y ninguna se debilita. Uno es frágil (O-c).

## Lo verificado por mí

- **`ARNES_SIN_CACHE=1 bash harness/init.sh`** (solo, sin pipes, HEAD `a2e761d`): **código 0, «ENTORNO LISTO»,
  ningún `[KO]`**.
  - Suites: raíz 2344 passed y 47 skipped (1051 s); api 1949; front 824; transfer **2259** (53 s).
  - Puertas: `COBERTURA [OK] 98.2 % (478/487)`; `TAMAÑO` en verde, pero con **impl 220/220**; `CARRIL` y `CAPA E2E`,
    N/A.
  - Avisos: F-071 `blocked` y ruff 448. Después, `git status` limpio.
- **Recálculo puro** (`alcance_de_feature`, `generar_del_alcance` y `seleccionar`, con un script en mi scratchpad):
  - 1242 líneas y **307 mutantes**, fichero a fichero como el informe.
  - **190 candidatos, tope 114** (⌈0,6 × 190⌉), semilla `20261030`.
  - **La muestra es idéntica a la del `.json`**: los 114 coinciden en fichero, línea, columna, operador y texto.
  - El `.json` da 106 muertos y 8 supervivientes, con `fiable: true`.
- **`app.py` con 0 mutantes es legítimo.** Control: el fichero entero da 97 mutantes. Sus 3 líneas en alcance son un
  import, un comentario y un argumento con nombre. Su declaración está completa y el test `r23_build_app…` las cubre.
- **Campaña no reejecutada**: todas tardaron más de 60 s (359,1 s, 1262,6 s y 1180,1 s).
  - Vale el recálculo más RM1-RM7 y las reproducciones, hechas en una copia `git archive a2e761d` de mi scratchpad.
  - Cada mutante se restauró después, y la copia corrió con `PYTHONDONTWRITEBYTECODE=1`.
  - Base de la copia: 2256 passed, 4 skipped.

## C4 bis (los puntos pendientes de la principal)

- [x] **Totales verificados**: 0 timeouts y 0 indeterminados. **Coste por mutante**: 359,1 × 4 / 20 = 72 s
  (campaña 1: 44 s; campaña 2: 41 s).
- [x] **Incremental**:
  - reutiliza de `1deaa72`, que es **antepasado** de `4792ae6`, y entre los dos producción no cambia;
  - control 11 = max(5, ⌈0,1 × 105⌉), **todo muerto**: 106 = 94 reutilizados + 11 de control + `script:243`.
- [x] **Sin «⚠ CAMPAÑA NO VÁLIDA»** y «Sin veredicto (base rota)» = 0. La línea base corrió en 4 workers, a 58 s.
- [x] **RM1**: el SHA completo es `4792ae6…`. Hasta HEAD solo cambian un test (`906c78f`), `progress/` y `tasks.md`;
  fuera de eso, el diff está vacío.
  - La campaña 1 se midió sobre `58c0420` y la 2 se repitió entera porque `35bfb4a` cambió el script.
  - Lo medido es lo aprobado más O8: su sucesor directo.
- [x] **RM2**: base 58 s; media 18,0 × 4 = 72 s; con la suite entera, 39,6 s (12 de 20 muertos con `-x`).
  Campañas 1 y 2: 44 s y 42 s, contra una base de 60 s. No hay salto de orden de magnitud.
- [x] **RM3**: ninguno de los 106 muertos me parece equivalente. Por ejemplo, `range(2→3)` añade un reintento y
  `delegacion=False→True` convierte en delegación cualquier parte normal.
- [x] **RM5**: reproduje el **n.º 6** (`:1647`, `and → or`) con la suite entera: **código 0, 2255 passed**. Sobrevive
  de verdad. Los `python -c` de los n.º 1, 4, 5 y 8 dan `True`: ningún dataclass trae `__bool__` ni `__len__`.
- [x] **RM6**: no se quitó ninguna guarda.
- [x] **RM7** (el implementer declara 6/6 en rojo). Repetí cinco en la copia, **solo con los tests de F-053 y sin
  `-x`**; todos los que caen son de F-053, así que la feature ve el orden por sí misma.
  - (b1): 2 failed. (b3): 1. (c): 1. (d): 2, los dos `r17_…`.
  - **(e) B1**, que pedía la principal y que la tabla del implementer no trae: quito `_omitir_sin_cuenta(v, r)` y cae
    1, `r8_titular_ya_registrado_vinculado_nuevo_y_parte_cerrado`. Los `r8_con_vinculados…` siguen en verde por
    `paso.cerrar`.
- [ ] **0 supervivientes sin justificar**: **el n.º 3 está mal justificado** (ver más abajo). Los otros 7 están bien
  y esperan la aceptación escrita del humano: es un pendiente con dueño.
- [x] **«Evidencias»**: los cuatro números, los workers (4), las tres campañas y la capa e2e N/A (ningún servicio
  declara el bloque).

**Las 13 muertes (reproduje dos):**
- **N.º 3 de la campaña 1** (`:677`, `and → or`): con la suite entera, **código 1, 1 failed**
  (`campana::r22_el_que_no_es_delegado…`). Con `--ignore=tests/test_f053_campana.py`, **código 0, 2239 passed**:
  era superviviente y lo mata el test nuevo.
- **N.º 16** (`sigrid_write_client.py:1170`, `or 0 → or 1`): 1 failed, `r5_alta_sin_centro_lo_deja_a_cero`.

## Los 8 «equivalentes»: mi opinión técnica, para el humano

| N.º | Mutante | Opinión |
|---|---|---|
| 1 | `:612` `od is None → not od` | Equivalente: `ObraEntrada` (dataclass) o `None`. |
| 2 | `:674` ámbito con `delegacion=False` | Equivalente: solo lo leen el paso 7 y `conflictos_del_parte` (`ano, mes, cod, cerrados, del_periodo`); no entra en `pf.partes` (l. 1325). |
| **3** | **`:879` `{"ide": 0} → {"ide": 1}`** | **NO equivalente: lo mata un test** (abajo). |
| 4 | `:1204` `dentro is None → not dentro` | Equivalente: `None` o una función. |
| 5 | `:1422` `p is None → not p` | Equivalente: `Propuesta` (dataclass congelado) o `None`. |
| 6 | `:1647` `existe and ide → or` | Equivalente por invariante (`existe ⇔ ide ≥ 1`, que fijan `delegacion.py:219-228` y la l. 711). Reproducido. |
| 7 | `vinculados:684`, la misma guarda | Como el n.º 6: el mismo `pf.partes`. |
| 8 | `delegacion.py:164` `a is not None → a` | Equivalente: `AjustesDelegacion` (dataclass congelado) o `None`. |

**Por qué el n.º 3 no es equivalente.** El informe dice que el `ide` «no llega a ninguna salida». Sí llega cuando la
línea se omite **después** de resolver su destino:

- `decidir` mete `paride = partida["ide"]` en `resuelta` (`reglas_porcentajes.py:550-553`).
- Las omisiones posteriores, P3 (porcentaje) y P1 (sin `M*`), lo llevan en la acción omitida (`omitir(…,
  **resuelta)`, D19 de F-054).
- `_partida_delegado` solo pisa las acciones que se escriben (l. 924-934).
- `coberturas_de` (`reglas_obra_cero.py:58-72`) lee `a.paride` de **todas** las acciones, y `cubierta` exige
  `c.paride in (0, paride)` en la postventa.

Consecuencia del mutante: el delegado de postventa omitido deja de cubrir las otras partidas de su recurso, que
saldrían como **sobrantes** en «traer de Sigrid».

Test del reviewer (solo en la copia): `linea(1, A, es_postventa=True, propuesta_paride=None, porcentaje=1.5)` ⇒
`(a.accion, a.destino, a.paride) == ("omitir", "postventa", 0)`.

| Ejecución | Resultado |
|---|---|
| Sin mutante | verde |
| Con el mutante | **1 failed** |
| Con el mutante, suite entera sin este test | código 0, 2255 passed: es el superviviente del informe |

## Cambios requeridos (implementer)

1. **Matar el n.º 3 con un test** en `test_f053_campana.py`.
   - Caso: un delegado de postventa sin definida, omitido tras resolver su destino (% fuera de rango o sin `M*`),
     lleva `("omitir", "postventa", 0)`.
   - Mejor aún, comprobar también el efecto D19: con `coberturas_de` y `cubierta`, una línea de otra partida de ese
     recurso en la obra de postventa sigue cubierta.
   - Reproducir en una copia que el mutante muere.
2. **Rehacer la evidencia con la herramienta.**
   - Relanzar la campaña incremental (`python -m harness.mutacion --feature F-053 --workers 4`) para que
     `mutacion_F-053.md`/`.json` digan 107/7 sobre el SHA nuevo, con el n.º 3 muerto y su test.
   - Añadir a la tabla RM7 la fila (e) (O-a).
   - Actualizar «Pasada 3» y «Evidencias» de `impl_F-053.md`, que está en **220/220**: poda lo que añadas.

**Para el líder (rastro):** en «⚠» de `current.md` solo constan D2 bis y las MANUAL. Falta la **aceptación escrita
de los 7 equivalentes** (1, 2 y 4-8), con esta opinión, y la nota de que el n.º 3 sale de la lista porque tiene test.

## Pendiente con dueño (no son defectos)

- **D2 bis · el humano**: reconocer también por `hmo.synckey`. Si eso cambia código, el delta vuelve a review y la
  campaña se mide sobre el SHA final (RM1).
- **Aceptación escrita de los 7 equivalentes · el humano.**

## Observaciones (no bloquean)

- **O-a**: la tabla RM7 de `mutacion_F-053.md` no trae la (e) de la principal. Queda hecha aquí, en rojo.
- **O-b**: los n.º 15 (`registro_models.py:373`, `delegado` por defecto), 17 (`script:274`) y 19 (`script:316`) de
  la campaña 1 salieron de la muestra cuando `35bfb4a` cambió el sorteo (308 → 307). No se exigen. Mi opinión:
  - el 15 es equivalente: `AccionLinea` solo la crea `decidir` y el pipeline fija `delegado` en todas;
  - el 17 es equivalente: `obra_por_codigo` devuelve `ObraEntrada | None`;
  - el 19 ya tiene test.
- **O-c**: `test_f053_t15_preflight_marca_el_parte_de_delegacion` traga `AttributeError` y `TypeError`. Lo que afirma
  no puede salir en verde falso, pero el test escondería una rotura posterior de `fase_preflight`. Mejor completar el
  `SimpleNamespace`.

## Checkpoints del delta

| Punto | Estado | Nota |
|---|---|---|
| C1 | [x] | `init.sh` sin caché |
| C2 | [x] | una activa, la rama correcta, `current.md` l. 6 al día; «⚠», ver «Para el líder» |
| C3 | [x] | O8 respeta las capas y la copia de `partes`; ruta en la primera línea; sin `print` ni secretos en el delta |
| C3 bis, C3 ter, C4 ter | — | como en la principal |
| C4 | [x] | tests nuevos en verde, sin red ni BBDD |
| C4 bis | [ ] | solo por el n.º 3 |
| C5 | [x] | T17 `[x]` con sus commits; sin temporales |

**Propuesta de protocolo (no aplicada):** en `critico`, un «equivalente» cuya demostración es «el test X sigue en
verde» no basta. Hay que recorrer todos los caminos por los que sale el valor mutado, incluidas las acciones
**omitidas**, que se devuelven y se leen después (D19). Una muestra RM5 de uno no lo habría cazado; lo cazó revisar
los 8.
