# F-079 · Informe del implementer (`critico`) · 2026-12-02

**Estado: `blocked`**, a la espera de UNA decisión del humano (sección
«Bloqueo»). T1-T5 y T7 hechas, con un commit cada una; T6 a falta de ese test.

## Bloqueo (lo que hay que decidir)

1. **Un test FUERA de la lista cerrada de design §7 cambia.**
   `tests/test_f030_pipeline_incidencias.py::test_f030_r2_ejecutar_las_lineas_se_escriben_igual`
   (l. 344) exige que, con incidencias, las líneas de % salgan **con la misma
   `pos`** que sin ellas (`con.inserts()[:2] == sin.inserts()`). Con R2 (D6 a),
   el titular de la persona 400 va detrás del bloque de la persona 200, que ahora
   lleva sus incidencias: `pos` 320 en vez de 192. Es justo lo que pide F-079,
   pero tasks.md dice «si cambia otro, PARA y se pregunta». No lo he tocado:
   está en rojo.
   - **Propuesta:** comparar sin `pos` (el helper `_sin_pos` ya está en ese
     fichero) y comprobar aparte que cada titular sale en el bloque de su
     persona. Lo que ese test vigila de F-030 (que las incidencias no cambien
     las líneas) se mantiene en todo lo demás.
2. **Para confirmar (ya hecho):** quitar `max_pos` (design §5) obligó a cambiar
   dos líneas de `tests/test_f055_medicion.py`, que tampoco está en la lista: el
   nombre del método en `LECTURAS_PIPELINE` y una fila del parametrize de R1
   (`("max_pos", (1,))` → `("posiciones_de_partes", ([1],))`). Ninguna aserción
   cambia, y lo he tratado con la cláusula de los dobles de §7. Si el humano no
   lo acepta, se revierte y `max_pos` se queda en el cliente sin usarse.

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
  - `conftest.py` (`ClienteFalso`) y `test_pipeline_offline.py`:
    `posiciones_de_partes` con una línea ajena en 64 (la `max_pos` de antes) y
    fuera `max_pos`. Ninguna aserción cambia.
  - `test_f044_mutacion.py` (lista cerrada): el doble `_Cli` hace lo mismo. Las
    `pos` de `test_f044_r24_insertar…` no cambian.
  - `test_f051_pipeline_cero.py` (lista cerrada):
    - `r8_la_editada…` toma la última `pos` del doble y la fija en 128;
    - `r8_si_todas_editan…` cuenta las llamadas a `posiciones_de_partes`.
  - `test_f062_pipeline_rachas.py` (lista cerrada): solo el comentario de la
    l. 899, que nombraba `max_pos`. Sus `pos` no cambian.
  - `test_f030_pipeline_incidencias.py` l. 312 (lista cerrada): sin cambios,
    pasa.
  - `test_f002_fuente_unica.py`: `ANCLAS` gana `"regla-orden"`.
  - `test_f055_medicion.py`: **fuera de la lista**; ver «Bloqueo», punto 2.

## Decisiones de diseño e interpretaciones (para el reviewer)

- **Incidencias «por (fec, rol)»** (design §2.4): las he ordenado por
  `(fec, rol != "ini", id)`, de modo que, el mismo día, el inicio va antes que el
  fin. Por orden alfabético, `fin` saldría antes que `ini` en una incidencia de
  un solo día. Lo cubre `test_f079_r2_incidencias_por_fecha…`.
- **Cierres** dentro del bloque: por `(fec, synckey)`. Design no fija su orden
  entre ellos.
- **`colocar` ordena los bloques por `orden`** él mismo, en vez de fiarse del
  orden en que llegan.
- **Guardas de R8 que no pide la spec, ambas con test:**
  - el final empieza en `max(0, mayor pos)`;
  - un ancla negativa manda el bloque al final.
- **`titular_ide` de la fase V:**
  - los `hmores_ide` de `res.escritas`, que cubren las editadas y las recién
    insertadas tras la relectura;
  - más los de las acciones `ya_registrado`.
- **Orden de la fase V** con un titular desconocido (por ejemplo,
  `EscrituraVinculados` usada sola): `clave_persona(None, 0)`.
- **R16:** la lectura de la fase T va después del alta de partes (paso 9),
  como antes con `max_pos`. Si falla, no se escribe ninguna línea, pero el parte
  recién creado se queda. Es lo mismo que pasaba hasta ahora.
- **`posiciones.py` no importa la infraestructura.** El prefijo `porcentajes:`
  va como literal, y un test comprueba que coincide con `PREFIJO_SYNCKEY`.
- **El orden de las sentencias no cambia:** primero ediciones y puestas a 0,
  luego titulares, `fec` de incidencias, incidencias y cierres. Solo cambia la
  `pos`.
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

De los 4 que pasaban:

- `r15` ×2 y «sin línea» ya se cumplían con el código de antes.
- `r2_incidencias_por_fecha` también pasaba: con aquellos `id`, ordenar por `id`
  coincidía con ordenar por fecha. Le cambié los `id` y pasó a fallar:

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

Hice lo mismo con la guarda `recurso_ide is None` de `_posiciones_fase_t`:
`TypeError` en `test_f079_r3_la_linea_sin_recurso_no_es_una_persona`, restaurado
después.

**T7**: `.venv/Scripts/python -m pytest tests/test_f079_docs.py -q`:

```
FAILED tests/test_f079_docs.py::test_f079_r18_regla_26_con_su_ancla_una_vez
FAILED tests/test_f079_docs.py::test_f079_r18_ancla_vigilada_por_f002 - Asser...
4 failed in 0.22s
```

## Salida de `bash harness/init.sh` (2026-12-02, HEAD `7228aaa`)

```
2344 passed, 47 skipped in 940.47s (0:15:40)          (suite raíz: verde)
FAILED tests/test_f030_pipeline_incidencias.py::test_f030_r2_ejecutar_las_lineas_se_escriben_igual
1 failed, 413 passed, 1 warning in 9.67s
[KO] servicio transfer (services/dedicacion-transfer): pytest en rojo
[KO] PUERTA COBERTURA: 65.5% de 145 líneas cambiadas cubiertas (95/145, umbral 90% …)
[OK] PUERTA TAMAÑO: F-079 dentro de los topes (requirements 142/150, design 250/250)
[OK] PUERTA CARRIL: N/A (F-079 es de nivel critico: no declara límites)
[OK] CAPA E2E: N/A (ningún servicio declara el bloque e2e)
```

**Rojo por el bloqueo, punto 1.** La suite del transfer para en el primer fallo,
así que la PUERTA COBERTURA mide con la suite cortada al 17 % y su 65,5 % no
sirve. `test_f059_r9` (sensible a la carga) no falló.

## Evidencias

| Evidencia | Valor real |
|---|---|
| Tests F-079 | 92 passed (52 + 9 + 27 + 4), `pytest tests/test_f079_*.py` |
| Suite del transfer, sin el test bloqueado | **2113 passed**, 1 deselected, 36,96 s (bajo `coverage run`); con ese test, 1 failed |
| Suite raíz (`init.sh`) | 2344 passed, 47 skipped, 940 s |
| Cobertura de las líneas cambiadas | Medida a mano (`coverage run` de la suite del transfer sin el test bloqueado; `coverage report -m`): `posiciones.py` 100 %, `registro_vinculados.py` 100 %, `registro_models.py` 100 %. Las únicas líneas sin cubrir de `registro_pipeline.py` (146-148, 826, 1553) y del cliente (255, 259, 672, 734, 907) caen fuera de los hunks de F-079; la única que caía dentro (la guarda `recurso_ide is None`) tiene test desde `18ebb6e`. Falta la cifra de la puerta, que depende del bloqueo |
| Mutación | **No lanzada**: va en la pasada de campaña, tras el APPROVED (implementer.md). T11 sin hacer |
| Capa e2e | N/A (`CAPA E2E: N/A`) |

## Pendiente

- **Decisión del humano** sobre el «Bloqueo». Después hacen falta tres cosas:
  - cambiar `test_f030_r2` y cerrar T6;
  - `bash harness/init.sh` en verde (T13), para tener la cifra real de la
    PUERTA COBERTURA;
  - en la pasada de campaña, `python -m harness.mutacion --feature F-079` (T11).
- **MANUAL (humano, modo pruebas, nunca un agente) T8-T10**: los comandos exactos
  están en `tasks.md`. Resumen:
  - **T8:** `curl -s http://localhost:8006/health` debe dar
    `"modo_pruebas": true` y la 0404. Antes de registrar, en Git Bash:
    `cd services/dedicacion-transfer && .venv/Scripts/python prueba_escritura_porcentajes.py estado --ano 2032 --mes 5`
    debe dar `existe=False`. Registrar 3 trabajadores con vinculados en 05/2032
    y repetir `estado`: cada titular con sus vinculados, por orden alfabético.
  - **T9:** un vinculado nuevo del segundo trabajador. Su línea tiene que quedar
    con una `pos` intermedia y todas las demás tienen que conservar su `ide` y su
    `pos`.
  - **T10:** abrir el parte en la pantalla de Sigrid y comprobar que se ve en el
    mismo orden que da `pos`. Si no coincide, PARA.
  - **No lanzar `limpiar --confirmar` sin el OK del humano.** Los resultados van
    en `progress/manual_F-079.md`.
- **T12 (líder, al desplegar):**
  - `git -C C:/Users/pgris/PycharmProjects/azure-apps pull --rebase`;
  - refrescar `dedicacion.md` desde `docs/INTEGRACION.md` (§1 y §7) en un commit
    aparte;
  - sin push.
- **Fuera de alcance** (requirements §7): reordenar lo ya escrito (octubre), las
  líneas ajenas, intercalar bloques nuevos entre los que ya hay por orden
  alfabético, la api, el front y `partes`.
