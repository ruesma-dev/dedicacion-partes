# F-079 · Informe del implementer (`critico`) · 2026-12-02

**Estado: `in_review`. Review principal APROBADA; O1, O2 y O5 recogidas; pasada de
campaña (T11) hecha, sin supervivientes por aceptar.** Quedan las MANUAL T8-T10.

## Decisiones del humano (2026-12-02, «ok» a las dos consultas)

1. **`test_f030_…::test_f030_r2_ejecutar_las_lineas_se_escriben_igual`** (fuera de
   la lista de §7), adaptado (T6, `1e2e2f1`): compara sin `pos` (helper nuevo
   `_quitar_pos`; `_sin_pos` quita `obra` y lo usan otros) y exige, por `pos`,
   `200:{1, inc 7}` y luego `400:{2, inc 8}`. El resto, igual.
2. **`test_f055_medicion.py`: aceptado** (nombre del método en `LECTURAS_PIPELINE`
   y la fila `("max_pos", (1,))` → `("posiciones_de_partes", ([1],))`; ninguna
   aserción cambia).

## Observaciones de la review recogidas (O1, O2, O5; O3 y O4 las recogió el líder)

- **O1 (`3d07a31`):** R15/R16 en la fase V. `test_f079_r6_el_vinculado_al_cero…`
  afirma `lecturas_pos == [[777]]`, y en `test_f079_r16_…_fase_v` falla la 2.ª
  lectura: sube y solo queda la llamada de la T. Sabotajes (restaurados): sin
  `if not destinos` (C3) → `E  assert [[777], []] == [[777]]` en `r6_el_vinculado_al_cero`;
  RM7 (lectura V tras `escribir`) → 11 fallan, entre ellos `r16_…_fase_v`.
- **O2 (`f7a2261`):** `test_f079_r2_el_titular_va_antes_aunque_su_registro_id_sea_mayor`
  (99999999) mata E1 (`'porcentajes:inc:7:ini' != 'porcentajes:99999999'`), y
  `test_f079_r2_las_incidencias_antes_que_el_cierre_de_la_persona` (incidencia del
  3-4/11 y cierre F-062 del 31/10, mismo parte) mata E2. No puede haber misma fecha:
  la incidencia es del mes registrado y el cierre, del último día del anterior
  (probado a mano). E3, E5 y E6: equivalentes, ver «Pasada de campaña».
- **O5 (`d3ed37e`):** los 6 de `test_f079_pipeline.py` corregidos (C408, imports
  arriba sin `noqa`). ruff da 439 en `dev` y 441 en HEAD: los +2 son los UP045 de
  `registro_models.py` l. 286-287, que se dejan como el resto del fichero.

## Hecho

Lo insertado va en bloques por persona (titular, vinculados, incidencias, cierres),
tras su ancla si cabe o al final por nombre; una lectura de posiciones por fase en
lugar de `max_pos`. Ninguna `UPDATE` lleva `pos`; api, front y contrato, igual.

## Ficheros

- `services/dedicacion-transfer/application/services/posiciones.py` (nuevo, puro):
  `Bloque`, `clave_persona`, `ancla_persona`, `ancla_titular` y `colocar`.
  `domain/models/registro_models.py`: `PosicionLinea`.
- `infrastructure/sigrid/sigrid_write_client.py`: `posiciones_de_partes`
  (`IN` en trozos de `LOTE_PARAMETROS`, medida); **fuera `max_pos`**; cabecera.
- `application/pipelines/registro_pipeline.py`: en el paso 10, el destino de cada
  inserción se calcula antes y se añade `_posiciones_fase_t`. `_ejecutar_vinculados`
  pasa `orden_persona` y `titular_ide`.
- `application/pipelines/registro_vinculados.py`: `__init__` (dos argumentos
  opcionales); `_insertar` usa `_posiciones` (una lectura, `ancla_titular`).
- `docs/ARCHITECTURE.md`: regla 26 `#regla-orden`, `ejecutar` y «Acceso a datos».
  `docs/INTEGRACION.md`: §1 (fila `sigrid-api`) y §7 («Que Administración reordene»).
- Tests nuevos: `test_f079_posiciones.py` (53), `test_f079_sql.py` (9),
  `test_f079_pipeline.py` (30) y `test_f079_docs.py` (4).
- Tests anteriores tocados, cada uno con su motivo:
  - `conftest.py`, `test_pipeline_offline.py` y `_Cli` de `test_f044_mutacion.py`:
    `posiciones_de_partes` con una línea ajena en 64 (la `max_pos` de antes).
  - `test_f051_pipeline_cero.py` (lista cerrada): `r8_la_editada…` fija la `pos`
    en 128 y `r8_si_todas_editan…` cuenta las llamadas a `posiciones_de_partes`.
  - `test_f062_pipeline_rachas.py`: solo el comentario de la l. 899. `test_f030_r2`:
    «Decisiones del humano», punto 1.
  - `test_f002_fuente_unica.py`: `ANCLAS` gana `"regla-orden"`.
  - `test_f055_medicion.py`: fuera de la lista; aceptado (punto 2).

## Decisiones de diseño e interpretaciones (para el reviewer)

- **Incidencias «por (fec, rol)»** (design §2.4): por `(fec, rol != "ini", id)`,
  el inicio antes que el fin el mismo día (alfabético pondría `fin` antes).
  Lo cubre `test_f079_r2_incidencias_por_fecha…`.
- **Cierres** dentro del bloque: por `(fec, synckey)` (design no lo fija).
  **`colocar` ordena los bloques por `orden`** él mismo.
- **Guardas de R8 que no pide la spec, ambas con test:** el final empieza en
  `max(0, mayor pos)`, y un ancla negativa manda el bloque al final.
- **`titular_ide` de la fase V:** los `hmores_ide` de `res.escritas` (editadas e
  insertadas, tras la relectura) más los de las acciones `ya_registrado`.
- **Fase V con titular desconocido** (`EscrituraVinculados` sola): `clave_persona(None, 0)`.
- **R16:** la lectura T va tras el alta de partes (paso 9), como `max_pos`: si falla, el parte nuevo se queda.
- **`posiciones.py` no importa la infraestructura** (prefijo literal, atado por test
  a `PREFIJO_SYNCKEY`). El orden de las sentencias no cambia; solo la `pos`.
- **Ecosistema:** `azure-apps/dedicacion.md` se refresca **al desplegar** (T12,
  el líder; design §8). No he tocado `azure-apps`.

## Fase RED (trazas reales; comando desde `services/dedicacion-transfer`)

**T1**: `.venv/Scripts/python -m pytest tests/test_f079_posiciones.py -q`, con
`posiciones.py` en esqueleto (firmas que lanzan `NotImplementedError`):

```
E       NotImplementedError
50 failed, 2 passed in 2.04s
```

Pasaban los 2 que no tocan la lógica: el módulo no importa la infraestructura y
el prefijo es `porcentajes:`.

**T2**: `.venv/Scripts/python -m pytest tests/test_f079_sql.py -q`:

```
FAILED tests/test_f079_sql.py::test_f079_r14_un_in_con_los_partes_parametrizados
FAILED tests/test_f079_sql.py::test_f079_r14_en_trozos_de_lote_parametros - A...
FAILED tests/test_f079_sql.py::test_f079_r14_max_pos_ya_no_existe - Assertion...
FAILED tests/test_f079_sql.py::test_f079_r16_truncada_o_fallida_sube[cuerpo0-200]
9 failed in 1.17s
```

**T3**: `.venv/Scripts/python -m pytest tests/test_f079_pipeline.py -q -rA`, con
el pipeline de antes (`max_pos`, por concepto):

```
E         {'porcentajes:5': 384} != {'porcentajes:5': 320}
E         {'porcentajes:2': 192} != {'porcentajes:2': 128}
E         {'porcentajes:1': 128} != {'porcentajes:1': 256}
FAILED tests/test_f079_pipeline.py::test_f079_r1_r3_tres_trabajadores_en_bloques_y_por_nombre
FAILED tests/test_f079_pipeline.py::test_f079_r4_persona_ya_en_el_parte_va_detras_de_su_ancla
FAILED tests/test_f079_pipeline.py::test_f079_r5_sin_sitio_tras_su_ancla_va_al_final
FAILED tests/test_f079_pipeline.py::test_f079_r6_reserva_los_vinculados_del_titular_en_el_hueco
FAILED tests/test_f079_pipeline.py::test_f079_r9_cada_parte_con_sus_anclas_y_su_final
FAILED tests/test_f079_pipeline.py::test_f079_r14_una_lectura_de_posiciones_por_fase
E       Failed: DID NOT RAISE RuntimeError          (r16)
10 failed, 4 passed, 1 warning in 3.88s
```

De los 4 que pasaban, `r15` ×2 y «sin línea» ya se cumplían antes, y
`r2_incidencias_por_fecha` no discriminaba (sus `id` iban en orden de fecha). Le
cambié los `id` y pasó a fallar:

```
E       At index 1 diff: 'porcentajes:inc:3:ini' != 'porcentajes:inc:9:ini'
FAILED tests/test_f079_pipeline.py::test_f079_r2_incidencias_por_fecha_y_el_inicio_antes_que_el_fin
```

**T4**: el mismo comando, con la fase T hecha y la V todavía con `max_pos`:

```
FAILED tests/test_f079_pipeline.py::test_f079_r7_vinculado_de_titular_editado_con_synckey_ajena
E         {'porcentajes:vin:1:10': 128} != {'porcentajes:vin:1:10': 164}
FAILED tests/test_f079_pipeline.py::test_f079_r7_vinculado_de_titular_ya_registrado_por_su_ide
FAILED tests/test_f079_pipeline.py::test_f079_r7_vinculado_tras_sus_vinculados_ya_escritos
FAILED tests/test_f079_pipeline.py::test_f079_r7_sin_sitio_tras_su_titular_va_al_final
FAILED tests/test_f079_pipeline.py::test_f079_r3_vinculados_al_final_por_la_persona_de_su_titular
8 failed, 11 passed, 1 warning in 2.83s
```

**T5 (R10-R13, R17)** son invariantes que ya se cumplían antes de F-079, así que
no tienen RED propio. Saboteé a propósito `stmt_editar_linea` (`…, pos = pos`)
para ver que el test lo caza, y lo restauré con `git checkout`:

```
E           assert not <re.Match object; span=(103, 106), match='pos'>
FAILED tests/test_f079_pipeline.py::test_f079_r10_ningun_update_del_cliente_lleva_pos
```

Igual con la guarda `recurso_ide is None` de `_posiciones_fase_t`: `TypeError`
en `test_f079_r3_la_linea_sin_recurso…`, restaurado.

**T7**: `.venv/Scripts/python -m pytest tests/test_f079_docs.py -q`:

```
FAILED tests/test_f079_docs.py::test_f079_r18_regla_26_con_su_ancla_una_vez
FAILED tests/test_f079_docs.py::test_f079_r18_ancla_vigilada_por_f002 - Asser...
4 failed in 0.22s
```

## Pasada de campaña (T11, 2026-12-02, sobre el código aprobado)

**Herramienta** (`python -m harness.mutacion --feature F-079`; detalle y análisis
en `progress/mutacion_F-079.md`):
- **1.ª campaña** (HEAD `f750ea0`): 91 mutantes generados y 49 evaluados, uno por
  línea y sin muestreo (49 ≤ tope 100 del nivel). Resultado: 40 muertos, 9
  supervivientes y 0 timeouts. Tardó 811,7 s con 4 workers, 16,6 s por mutante
  evaluado (50,8 s con la suite entera en cada worker).
- **`frozen=True` de `Bloque` y `PosicionLinea`, muertos con un test**
  (`test_f079_r8_bloque_y_posicion_son_inmutables`, `500c5aa`: `DID NOT RAISE
  FrozenInstanceError`). **`--incremental`** (HEAD `33936ec`): 14 reevaluados y 35
  reutilizados, 354,0 s. **Total: 42 de 49 muertos, 7 supervivientes.**
- **Los 7, equivalentes razonados** uno a uno y reproducidos EN SERIE (código 0):
  `hmoide_destino` truthy (el 0 no llega; línea de `dev`, solo movida), E3 (los
  cierres siguen últimos), E6 (recurso None omitido, y sus vinculados), `ya_registrado
  or hmores_ide` (solo se asignan juntos, l. 861-862), E5 (mismo valor por defecto
  para todos), `not siguiente` (≥ 1) y `not nuevas` (nunca `[]`). **Ninguno queda
  sin aceptar.** Producción, sin tocar.

**A mano** (`progress/mutantes_a_mano_F-079.md`: script, salida y `git status`
limpio): las rupturas A1-A10, B1-B6, C1-C4, RM6a/b (guardas), RM7 (lectura de la V
tras su `escribir`) y E1-E6. **25 de 28 muertos**; sobreviven E3, E5 y E6.

## Salida de `bash harness/init.sh` (2026-12-02, HEAD `8ddef0d`), sin ningún `[KO]`

```
2344 passed, 47 skipped in 2032.02s (0:33:52)          (suite raíz)
2119 passed, 2 warnings in 87.30s (0:01:27)            (transfer)
[OK] PUERTA COBERTURA: 100.0% de 145 líneas cambiadas cubiertas (145/145, umbral 90% (del nivel critico), nivel critico; diff desde eba4e9190b, merge-base con dev)
[OK] PUERTA TAMAÑO: F-079 dentro de los topes (requirements 142/150, design 250/250, impl 220/220, review 140/140)
[OK] PUERTA CARRIL: N/A · [OK] CAPA E2E: N/A
```

Avisos que no bloquean: F-071 en `blocked` (ajena) y ruff con 441, que son 439 de
deuda previa más los 2 UP045 de O5.

## Evidencias

| Evidencia | Valor real |
|---|---|
| Tests F-079 | 96 passed (53 + 9 + 30 + 4), `pytest tests/test_f079_*.py` |
| Suite del transfer (`init.sh`) | **2119 passed**, 87,30 s |
| Suite raíz (`init.sh`) | 2344 passed, 47 skipped, 2032,02 s |
| Cobertura de las líneas cambiadas | **100 % (145/145)**, línea `PUERTA COBERTURA` |
| Mutación (herramienta) | 91 generados, 49 evaluados: **42 muertos y 7 supervivientes, todos equivalentes razonados**; 0 timeouts; 4 workers; 811,7 s + 354,0 s incremental |
| Mutación (a mano) | 28 mutantes: 25 muertos y 3 equivalentes (E3, E5, E6) |
| Capa e2e | N/A (`CAPA E2E: N/A`) |

## Pendiente

- **MANUAL T8-T10 (humano, modo pruebas, nunca un agente):** comandos exactos en
  `tasks.md` y en «⚠ Lo que espera al humano» de `current.md`.
- **T12 (líder, al desplegar):** `git -C C:/Users/pgris/PycharmProjects/azure-apps pull --rebase`
  y refrescar `dedicacion.md` desde `docs/INTEGRACION.md` (§1 y §7), en commit
  aparte y sin push.
- **Fuera de alcance** (requirements §7): reordenar lo ya escrito, las líneas
  ajenas, intercalar bloques nuevos por orden alfabético, la api, el front y `partes`.
