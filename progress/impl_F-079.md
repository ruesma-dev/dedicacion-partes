# F-079 · Informe del implementer (`critico`) · 2026-12-02

**Estado: terminada, para `in_review`.** T1-T7 y T13 hechas, con un commit cada
una; `init.sh` en verde. Quedan T11 (pasada de campaña) y las MANUAL T8-T10.

## Decisiones del humano (2026-12-02, «ok» a las dos consultas)

1. **`test_f030_pipeline_incidencias.py::test_f030_r2_ejecutar_las_lineas_se_escriben_igual`**,
   que está fuera de la lista cerrada de design §7, se ha adaptado (T6, `1e2e2f1`).
   Con R2 (D6 a), el titular de la persona 400 va detrás del bloque de la 200, que
   lleva sus incidencias: `pos` 320 en vez de 192.
   - Las líneas de % se comparan ahora sin `pos`, con el helper nuevo
     `_quitar_pos`. El `_sin_pos` que ya había quita `obra`, no `pos`, así que no
     lo he tocado: lo usan otros tests.
   - Una aserción nueva ordena los inserts por `pos` y exige
     `200:{1, inc 7 ini, inc 7 fin}` y después `400:{2, inc 8 ini, inc 8 fin}`.
   - Las demás aserciones del test siguen igual.
2. **`test_f055_medicion.py`: aceptado.** Son dos líneas: el nombre del método en
   `LECTURAS_PIPELINE` y una fila del parametrize de R1
   (`("max_pos", (1,))` → `("posiciones_de_partes", ([1],))`). No cambia ninguna
   aserción.

## Hecho

El transfer elige la `pos` de lo que inserta en bloques por persona: cada
titular, sus vinculados detrás y al final sus incidencias y cierres. El bloque va
detrás del ancla de la persona si cabe entero; si no, va al final, con los
bloques ordenados por nombre. Hay una lectura agrupada de posiciones por fase, en
lugar de los `max_pos`. Ninguna `UPDATE` lleva `pos`, la api y el front no se
tocan y el contrato no cambia.

## Ficheros

- `services/dedicacion-transfer/application/services/posiciones.py` (nuevo):
  `Bloque`, `clave_persona`, `ancla_persona`, `ancla_titular` y `colocar`, todo
  puro.
- `domain/models/registro_models.py`: `PosicionLinea`.
- `infrastructure/sigrid/sigrid_write_client.py`: `posiciones_de_partes`
  (`IN` en trozos de `LOTE_PARAMETROS`, medida); **fuera `max_pos`**; cabecera.
- `application/pipelines/registro_pipeline.py`: en el paso 10, el destino de cada
  inserción se calcula antes y se añade `_posiciones_fase_t`. `_ejecutar_vinculados`
  pasa `orden_persona` y `titular_ide`.
- `application/pipelines/registro_vinculados.py`: `__init__` (dos argumentos
  opcionales); `_insertar` usa `_posiciones` (una lectura, `ancla_titular`,
  `colocar`).
- `docs/ARCHITECTURE.md`: regla 26 `#regla-orden`, la descripción de `ejecutar` y
  la fila del transfer en «Acceso a datos». `docs/INTEGRACION.md`: §1 (fila
  `sigrid-api`, «Desde F-079», y F-079 en «Desde») y §7 («Que Administración
  reordene a mano»).
- Tests nuevos: `test_f079_posiciones.py` (52), `test_f079_sql.py` (9),
  `test_f079_pipeline.py` (27) y `test_f079_docs.py` (4).
- Tests anteriores tocados, cada uno con su motivo:
  - `conftest.py` (`ClienteFalso`), `test_pipeline_offline.py` y el doble `_Cli`
    de `test_f044_mutacion.py` (lista cerrada): `posiciones_de_partes` con una
    línea ajena en 64 (la `max_pos` de antes) y fuera `max_pos`. Ninguna
    aserción ni `pos` cambia.
  - `test_f051_pipeline_cero.py` (lista cerrada):
    - `r8_la_editada…` toma la última `pos` del doble y la fija en 128;
    - `r8_si_todas_editan…` cuenta las llamadas a `posiciones_de_partes`.
  - `test_f062_pipeline_rachas.py` (lista cerrada): solo el comentario de la
    l. 899. `test_f030…` l. 312 (lista cerrada) no cambia; `test_f030_r2` sí,
    ver «Decisiones del humano», punto 1.
  - `test_f002_fuente_unica.py`: `ANCLAS` gana `"regla-orden"`.
  - `test_f055_medicion.py`: fuera de la lista; aceptado (punto 2).

## Decisiones de diseño e interpretaciones (para el reviewer)

- **Incidencias «por (fec, rol)»** (design §2.4): las he ordenado por
  `(fec, rol != "ini", id)`, de modo que, el mismo día, el inicio va antes que el
  fin. Por orden alfabético, `fin` saldría antes que `ini` en una incidencia de
  un solo día. Lo cubre `test_f079_r2_incidencias_por_fecha…`.
- **Cierres** dentro del bloque: por `(fec, synckey)` (design no lo fija).
  **`colocar` ordena los bloques por `orden`** él mismo.
- **Guardas de R8 que no pide la spec, ambas con test:** el final empieza en
  `max(0, mayor pos)`, y un ancla negativa manda el bloque al final.
- **`titular_ide` de la fase V:** los `hmores_ide` de `res.escritas` (editadas e
  insertadas, tras la relectura) más los de las acciones `ya_registrado`.
- **Orden de la fase V** con un titular desconocido (por ejemplo,
  `EscrituraVinculados` usada sola): `clave_persona(None, 0)`.
- **R16:** la lectura de la fase T va tras el alta de partes (paso 9), como
  `max_pos`: si falla, no se escribe ninguna línea pero el parte nuevo se queda.
- **`posiciones.py` no importa la infraestructura:** el prefijo `porcentajes:`
  va como literal, con un test que lo ata a `PREFIJO_SYNCKEY`. El orden de las
  sentencias no cambia; solo la `pos`.
- **Documento del ecosistema:** la spec cruza la frontera (design §8), pero
  `azure-apps/dedicacion.md` se refresca **al desplegar** (T12, el líder). No he
  tocado `azure-apps`.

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

## Salida de `bash harness/init.sh` (2026-12-02, HEAD `1e2e2f1`), sin ningún `[KO]`

```
2344 passed, 47 skipped in 1944.96s (0:32:24)          (suite raíz)
[OK] servicio api / front: pytest en verde (caché)
2115 passed, 2 warnings in 59.28s
[OK] servicio transfer (services/dedicacion-transfer): pytest en verde
[OK] PUERTA COBERTURA: 100.0% de 145 líneas cambiadas cubiertas (145/145, umbral 90% (del nivel critico), nivel critico; diff desde eba4e9190b, merge-base con dev)
[OK] PUERTA TAMAÑO: F-079 dentro de los topes (requirements 142/150, design 250/250, impl 220/220)
[OK] PUERTA CARRIL: N/A (F-079 es de nivel critico: no declara límites)
[OK] CAPA E2E: N/A (ningún servicio declara el bloque e2e)
```

Avisos que no bloquean:
- F-079 no tiene `spec_aprobada` en `features.json`; el dato lo anota el líder
  (2026-12-02).
- F-071 sigue en `blocked`, lo que no viene de esta feature.
- `ruff` saca 447 avisos, todos deuda previa.

## Evidencias

| Evidencia | Valor real |
|---|---|
| Tests F-079 | 92 passed (52 + 9 + 27 + 4), `pytest tests/test_f079_*.py` |
| Suite del transfer (`init.sh`) | **2115 passed**, 59,28 s |
| Suite raíz (`init.sh`) | 2344 passed, 47 skipped, 1944,96 s |
| Cobertura de las líneas cambiadas | **100 % (145/145)**, línea `PUERTA COBERTURA` |
| Mutación | **No lanzada**: va en la pasada de campaña que lanza el líder tras el APPROVED; T11 sin hacer |
| Capa e2e | N/A (`CAPA E2E: N/A`) |

## Pendiente

- **T11 (pasada de campaña, tras el APPROVED):** `python -m harness.mutacion --feature F-079`
  y el análisis de supervivientes en este informe.
- **MANUAL (humano, modo pruebas, nunca un agente) T8-T10**: los comandos exactos
  están en `tasks.md`. Resumen:
  - **T8:** `curl -s http://localhost:8006/health` debe dar
    `"modo_pruebas": true` y la 0404. Antes de registrar, en Git Bash:
    `cd services/dedicacion-transfer && .venv/Scripts/python prueba_escritura_porcentajes.py estado --ano 2032 --mes 5`
    debe dar `existe=False`. Registrar 3 trabajadores con vinculados en 05/2032
    y repetir `estado`: cada titular con sus vinculados, por orden alfabético.
  - **T9:** un vinculado nuevo del segundo trabajador: su línea con `pos`
    intermedia; las demás conservan `ide` y `pos`.
  - **T10:** el parte en la pantalla de Sigrid sale en el orden de `pos`; si no,
    PARA. Nada de `limpiar --confirmar` sin OK del humano; resultados en
    `progress/manual_F-079.md`.
- **T12 (líder, al desplegar):** `git -C C:/Users/pgris/PycharmProjects/azure-apps pull --rebase`
  y refrescar `dedicacion.md` desde `docs/INTEGRACION.md` (§1 y §7), en commit
  aparte y sin push.
- **Fuera de alcance** (requirements §7): reordenar lo ya escrito, las líneas
  ajenas, intercalar bloques nuevos por orden alfabético, la api, el front y `partes`.
