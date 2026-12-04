<!-- progress/review_evidencias_F-053.md -->
Revisión de evidencias desde 8bc61b5 (delta `8bc61b5..a2e761d`; HEAD `a2e761d`)

# F-053 · Review de evidencias (`critico`)

**Veredicto: CHANGES_REQUESTED** (ciclo 2 de 2; el 1 fue la pasada 1 de la principal). La campaña es real y está
bien medida: el recálculo coincide mutante a mutante, las muertes y el RM7 se reproducen e `init.sh` sale en verde.
**Pero uno de los 8 «equivalentes» no lo es: el n.º 3** (`registro_pipeline.py:879`). Lo mata un test de cinco
líneas que escribí y ejecuté en una copia, y en `critico` eso lo deja como superviviente sin justificar. El arreglo
es barato: un test y repetir la campaña incremental.

**Principal:** APPROVED en la pasada 2 sobre `8bc61b5` (`progress/review_F-053.md`). O6 y O7 los recogió el líder
(`e9943d0`) y O8 el implementer (`58c0420`).

**Nivel `critico`** (declarado). Exige RED, cobertura ≥ 90 %, mutación uno por línea con el 60 % en [100, 300] y
semilla `20261030`, 0 supervivientes sin aceptación escrita del humano y RM1-RM7. La capa e2e es informativa.

## Delta revisado como código

- [x] **O8 (`58c0420`)**: el alta del parte de delegación (`sigrid_write_client.py:1187-1188`) corta con
  `delegacion.LARGO_RES_PARTE`, la misma constante que `config_incompleta` (`delegacion.py:136`).
  **`stmts_crear_parte` no se toca**: sigue con `desc[:128]` (l. 1130) y `test_f037_copias_partes` da verde.
  El import nuevo va en el mismo sentido que los existentes y no crea ciclo. Su test pone la constante a 40;
  la RED está en `impl` («Pasada 3», `assert 128 == 40`).
- [x] **`35bfb4a`, `ensure_ascii` quitado** (script, l. 305): las filas (`hmoide, mes, reside, lineas, can,
  nuestras`) son solo números con claves ASCII, así que la salida no cambia. No es guarda: RM6 no aplica.
- [x] **Tests nuevos** (14 funciones, 17 casos): aserciones concretas y ninguna debilitada. Uno es frágil (O-c).

## Lo verificado por mí

- **`ARNES_SIN_CACHE=1 bash harness/init.sh`** (solo, sin pipes, HEAD `a2e761d`): **código 0, «ENTORNO LISTO»,
  ningún `[KO]`**. Raíz 2344 passed y 47 skipped (1051 s), api 1949, front 824, transfer **2259**.
  `COBERTURA [OK] 98.2 % (478/487)`; `TAMAÑO` en verde con `impl` en **220/220**; `CARRIL` y `CAPA E2E`, N/A.
- **Recálculo puro** (`alcance_de_feature`, `generar_del_alcance`, `seleccionar`; script en mi scratchpad): 1242
  líneas y **307 mutantes** (fichero a fichero como el informe), **190 candidatos, tope 114** (⌈0,6 × 190⌉).
  **La muestra es la misma que la del `.json`**: 114/114 en fichero, línea, columna, operador y texto (106/8).
- **`app.py` sin mutantes**: cero legítimo. El control con el fichero entero da 97; sus tres líneas en alcance son
  un import, un comentario y un argumento con nombre, y las cubre `r23_build_app…`.
- **Campaña no reejecutada**: tardó 359,1 s, 1262,6 s y 1180,1 s, siempre por encima de 60 s. Valen el recálculo,
  RM1-RM7 y las reproducciones, todas en una copia `git archive a2e761d` en mi scratchpad (base de esa copia:
  2256 passed, 4 skipped). Cada mutante se restauró al terminar.

## C4 bis (lo que dejó pendiente la principal)

- [x] **Totales**: 0 timeouts y 0 indeterminados. **Coste por mutante**: 359,1 × 4 / 20 = 72 s; en las campañas 1
  y 2, 44 s y 41 s.
- [x] **Incremental**: reutiliza `1deaa72`, que es **antepasado** de `4792ae6`, y entre los dos no cambia producción.
  Control 11 = max(5, ⌈0,1 × 105⌉), **todo muerto**: 106 = 94 + 11 + `script:243`.
- [x] **Sin «⚠ CAMPAÑA NO VÁLIDA»**, «Sin veredicto (base rota)» = 0, y la base corrió en 4 workers (≈58 s).
- [x] **RM1**: SHA completo `4792ae6…`. Desde ahí hasta HEAD solo cambian un test (`906c78f`), `progress/` y
  `tasks.md`; el diff del resto sale vacío. Se midió lo aprobado más O8, su sucesor directo; la campaña 2 se repitió
  entera porque `35bfb4a` cambió el script.
- [x] **RM2**: base ≈ 58 s y media 18,0 × 4 = 72 s; con la suite entera, 39,6 s (12 de 20 muertos con `-x`). Las
  campañas 1 y 2 dan 44 y 42 s contra una base de 60 s. Sin saltos de orden de magnitud.
- [x] **RM3**: ninguno de los 106 muertos me parece equivalente. Dos ejemplos: `range(2→3)` añade un reintento y
  `delegacion=False→True` cambia el trato de todo parte normal.
- [x] **RM5**: reproduje el **n.º 6** (`:1647`, `and → or`) con la suite entera: **código 0, 2255 passed**.
  Las pruebas con `python -c` de los n.º 1, 4, 5 y 8 dan `True`: ningún dataclass trae `__bool__` ni `__len__`.
- [x] **RM6**: no se quitó ninguna guarda.
- [x] **RM7** (6/6 del implementer). Repetí cinco en la copia, **solo con tests de F-053 y sin `-x`**, todas en rojo:
  (b1) 2 failed, (b3) 1, (c) 1, (d) 2, y la **(e) de B1** que pedía la principal (quitar `_omitir_sin_cuenta(v, r)`):
  1 failed, `r8_titular_ya_registrado…`. Todo lo que cae es de F-053: la feature ve el orden por sí misma.
- [ ] **0 supervivientes sin justificar**: el **n.º 3 está mal justificado** (abajo). Los otros 7 están bien y solo
  esperan la aceptación escrita del humano, que es un pendiente con dueño.
- [x] **«Evidencias»**: los cuatro números, 4 workers, las tres campañas y la capa e2e N/A (ningún servicio la declara).

**Muertes, reproduje dos de las 13:**
- **N.º 3 de la campaña 1** (`:677`): suite entera, **1 failed** (`campana::r22_el_que_no_es_delegado…`); con
  `--ignore=tests/test_f053_campana.py`, **código 0 (2239 passed)**.
- **N.º 16** (`sigrid_write_client.py:1170`): 1 failed (`r5_alta_sin_centro…`).

## Los 8 «equivalentes»: opinión técnica, para el humano

| N.º | Mutante | Opinión |
|---|---|---|
| 1 | `:612` `od is None → not od` | Equivalente: `ObraEntrada` (dataclass) o `None`. |
| 2 | `:674` ámbito `delegacion=False` | Equivalente: solo lo leen el paso 7 y `conflictos_del_parte` (`ano, mes, cod, cerrados, del_periodo`); no entra en `pf.partes`. |
| **3** | **`:879` `{"ide": 0} → {"ide": 1}`** | **NO equivalente: lo mata un test (abajo).** |
| 4 | `:1204` `dentro is None → not dentro` | Equivalente: `None` o una función. |
| 5 | `:1422` `p is None → not p` | Equivalente: `Propuesta` (dataclass congelado) o `None`. |
| 6 | `:1647` `existe and ide → or` | Equivalente por invariante: `existe ⇔ ide ≥ 1` (`delegacion.py:219-228`, l. 711). Reproducido. |
| 7 | `vinculados:684`, la misma guarda | Como el n.º 6, sobre el mismo `pf.partes`. |
| 8 | `delegacion.py:164` `a is not None → a` | Equivalente: `AjustesDelegacion` (dataclass congelado) o `None`. |

**Por qué el n.º 3 sí se ve fuera.** El informe dice que el `ide` «no llega a ninguna salida». Sí llega cuando la
línea se omite **después** de resolver su destino:

`decidir` mete `paride = partida["ide"]` en `resuelta` (`reglas_porcentajes.py:550-553`); P3 (porcentaje) y P1
(sin `M*`) omiten con `**resuelta` (D19 de F-054); `_partida_delegado` solo pisa las que se escriben (l. 924-934); y
`coberturas_de` (`reglas_obra_cero.py:58-72`) lee `a.paride` de **todas** las acciones, con `cubierta` exigiendo
`c.paride in (0, paride)`. Con el mutante, ese delegado de postventa deja de cubrir las otras partidas de su
recurso, que saldrían como **sobrantes** al traer de Sigrid.

Test (solo en mi copia): `linea(1, A, es_postventa=True, propuesta_paride=None, porcentaje=1.5)` ⇒ `(accion,
destino, paride) == ("omitir", "postventa", 0)`. Sin el mutante, verde; con él, **1 failed**; con él y la suite
entera sin este test, código 0 (2255 passed), que es el superviviente del informe.

## Cambios requeridos (implementer)

1. **Un test en `test_f053_campana.py` que mate el n.º 3.** Un delegado de postventa sin definida que se omite tras
   resolver su destino (porcentaje fuera de rango, o sin `M*`) tiene que llevar `("omitir", "postventa", 0)`. Si se
   puede, que compruebe también el efecto D19: `coberturas_de` y `cubierta` cubren otra partida de ese recurso en
   la obra de postventa. Reproduce la muerte en una copia.
2. **Rehacer la evidencia con la herramienta.** Lanza otra vez la incremental (`python -m harness.mutacion --feature
   F-053 --workers 4`): `mutacion_F-053.md` y `.json` tienen que dar 107/7 sobre el SHA nuevo, con el n.º 3 muerto
   y su test. Añade la fila (e) a la tabla RM7 y pon al día «Pasada 3» y «Evidencias» de `impl_F-053.md`
   (está en 220/220: poda lo que añadas).

**Para el líder (rastro):** en la sección «⚠» de `current.md` solo constan D2 bis y las MANUAL. Falta la
**aceptación escrita de los 7 equivalentes** (1, 2 y 4-8), con esta opinión.

## Pendiente con dueño (no es defecto)

- **D2 bis · el humano**: decidir si se reconoce también por `hmo.synckey`. Si eso cambia código, el delta vuelve a
  review y la campaña se mide sobre el SHA final (RM1).
- **Aceptación escrita de los 7 equivalentes · el humano.**

## Observaciones (no bloquean)

- **O-a**: falta la fila RM7 (e) en `mutacion_F-053.md`; la ejecuté yo y sale en rojo (arriba).
- **O-b**: los n.º 15 (`registro_models.py:373`), 17 (`script:274`) y 19 (`script:316`) de la campaña 1 salieron de
  la muestra cuando `35bfb4a` cambió el sorteo (308 → 307). No se exigen. En mi opinión el 15 es equivalente (solo
  `decidir` crea `AccionLinea` y el pipeline fija `delegado` en todas), el 17 también (`obra_por_codigo` devuelve
  `ObraEntrada | None`) y el 19 ya tiene test.
- **O-c**: `test_f053_t15_preflight_marca_el_parte_de_delegacion` traga `AttributeError` y `TypeError`. Lo que
  afirma no puede salir en verde falso, pero escondería una rotura posterior de `fase_preflight`. Mejor completar el
  `SimpleNamespace`.

## Checkpoints del delta

**C1** [x] `init.sh` sin caché. **C2** [x] Una activa y la rama correcta; `current.md` l. 6 al día (falta «⚠», ver
«Para el líder»). **C3** [x] O8 respeta las capas y no toca la copia de `partes`; sin prints ni secretos. **C3 bis,
C3 ter y C4 ter:** como en la principal. **C4** [x] Tests nuevos en verde, sin red ni BBDD. **C4 bis** [ ] Solo
por el n.º 3. **C5** [x] T17 `[x]` con sus commits; sin temporales.

**Propuesta de protocolo (no aplicada):** en `critico`, un «equivalente» cuya prueba sea «el test X sigue en verde»
no basta. Hay que recorrer todos los caminos de salida del valor mutado, también los de las acciones **omitidas**,
que se devuelven y se leen después (D19). RM5, que muestrea uno, no lo habría cazado: lo cazó revisar los 8.
