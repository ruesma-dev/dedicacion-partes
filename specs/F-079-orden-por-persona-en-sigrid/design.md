<!-- specs/F-079-orden-por-persona-en-sigrid/design.md -->
# F-079 · Diseño

## 0. Nivel de rigor

**`critico`** (D4). Disparador 2 de «Niveles de rigor» (`CHECKPOINTS.md`):
escribe en producción en un recurso compartido. Cambia la `pos` de lo que el
transfer inserta en `hmores` (Sigrid, base `ruesma`; el parte lo comparten
Administración y `partes`), y el transfer desplegado está en modo real desde
el 2026-10-01.

Requisitos en `requirements.md`; datos en `progress/explore_F-079.md`.
D1-D8 **decididas** el 2026-12-02: la (a) en todas («ok a todo», §9).

## 1. Servicio, límite y contrato

- **Solo `dedicacion-transfer`**, que es quien elige la `pos` de cada
  inserción. La api ya manda el nombre del trabajador y su `registro_id` en
  cada línea (`LineaEntrada.nombre`, `registro_sigrid.py:294`): ni la api ni
  el front cambian.
- **Contrato** api ↔ transfer sin cambios (R17). Sin variable nueva:
  `PASO_POS` (64) sigue siendo el paso al final. Se despliega solo el
  transfer.
- **Qué se puede y qué no** (requirements §0): sí para todo lo que el
  transfer inserta; no, sin `UPDATE` de `pos`, para lo ya escrito (D1) ni
  para lo ajeno (D2). Lo copiado por Administración ya sale bien: se edita
  en su sitio (F-051) y lo nuevo va detrás de su persona (R4, R7).

## 2. Algoritmo

### 2.1 Dos fases, una lectura cada una

- **Fase T** (`registro_pipeline.py`, paso 10, tras crear los partes que
  falten): titulares (`a_insertar`), incidencias (`inc_escribir`) y cierres.
- **Fase V** (`EscrituraVinculados._insertar`): los vinculados, tras
  escribir y releer los titulares (F-044 R24, sin cambios).
- Cada fase hace **una** `posiciones_de_partes` de los partes donde inserta,
  en lugar de los `max_pos` de hoy (uno por parte y fase). Sin inserciones,
  no lee (R15). La fase V lee después de la T y ve los titulares recién
  insertados como ancla: no hace falta reservar sus `pos` (§10).

### 2.2 Anclas (`posiciones.py`)

- **Fase T**, persona `X` (su `recurso_ide`) en el parte `h`, con `R(X)` los
  `registro_id` de sus líneas en la petición. Ancla = la mayor `pos` de las
  líneas de `h` que cumplen una de estas:
  - `reside == X` y hora `M*` o `synckey` `porcentajes:…`;
  - `synckey` `porcentajes:vin:{r}:…` con `r` en `R(X)`.
  Cuenta la línea al 0 % copiada que esta ejecución va a editar: su sitio es
  el de la persona. Las diarias de Administración (`H*`, `CI*` sin `synckey`)
  no cuentan: llevarían el bloque al medio de las diarias.
- **Fase V**, titular `r` (persona `X`) en `h`. Ancla = la mayor `pos` de las
  líneas con:
  - `ide == titular_ide[r]` (la editada, que puede conservar una `synckey`
    ajena, F-051 D11, o la ya registrada);
  - `synckey == "porcentajes:{r}"`;
  - `synckey` `porcentajes:vin:{r}:…`.
  Con D6 (b), suman las de `reside == X` con `synckey porcentajes:inc:`.

### 2.3 Colocar (`colocar`, pura)

Entrada: las líneas leídas del parte, los bloques ya ordenados (§2.4) y
`paso` (`PASO_POS`). Cada elemento `e` pesa `1 + reserva(e)`, donde
`reserva(e)` es el número de sus vinculados con acción `escribir` y sin
`linea_cero` (R6; en la fase V, 0). Para cada bloque, en orden:

1. **Con ancla `a`** y línea siguiente `s` (la menor `pos > a` entre leídas y
   ya asignadas), `W` = suma de pesos y `paso_h = min(paso, (s − a) // (W +
   1))`. Si `paso_h ≥ 1`, el elemento `i` va a `a + paso_h · (1 + pesos de
   los anteriores)`. Un solo elemento sin reserva cae en el punto medio,
   como hace Sigrid.
2. **Si no** (sin ancla, ancla última del parte o no cabe; D7), cada
   elemento va a `fin += paso`. `fin` empieza en la mayor `pos` del parte (0
   si está vacío) y crece de bloque en bloque. Detrás de cada titular quedan
   63 huecos para sus vinculados de la fase V. Con una sola persona, las
   `pos` son las de hoy.

Devuelve `{synckey: pos}`: la `synckey` es única por línea
(`porcentajes:{r}`, `porcentajes:vin:{r}:{rec}`, `porcentajes:inc:{id}:{rol}`
o la del cierre). Cada `pos` asignada cuenta como ocupada para el bloque
siguiente (R8).

### 2.4 Orden de los bloques

- **Entre personas** (D5 a): `clave_persona(nombre, recurso_ide)`.
  - Con nombre: `(0, nombre_normalizado, recurso_ide)`; sin nombre:
    `(1, "", recurso_ide)`.
  - El nombre se normaliza en `posiciones.py` (NFKD sin marcas, mayúsculas,
    espacios recortados). No se importa de `text_match.py`, que es copia de
    `partes`.
  - Las incidencias y cierres toman el nombre de una línea de `X` de la
    petición, si la hay.
- **Fase T** (D6 a): los titulares de `X` por `registro_id`, luego sus
  incidencias por `(fec, rol)` y sus cierres.
- **Fase V**: un bloque por titular, ordenado por la `clave_persona` de su
  persona y luego por `registro_id`. Dentro, sus vinculados por
  `recurso_ide`, como hoy.

## 3. Ficheros a crear (tests sin red ni BBDD)

- `services/dedicacion-transfer/application/services/posiciones.py` (§4).
- `services/dedicacion-transfer/tests/`:
  - `test_f079_posiciones.py`: puras, R1-R9;
  - `test_f079_sql.py`: R14 y R16, con un `_read` doble;
  - `test_f079_pipeline.py`: R1-R3, R6, R7 y R9-R17, con los dobles de
    `conftest.py`;
  - `test_f079_docs.py`: R18, sobre el texto de `docs/ARCHITECTURE.md` y
    `docs/INTEGRACION.md`.

## 4. Funciones y modelos (capa application, puras)

```python
# domain/models/registro_models.py, junto a LineaSigrid
@dataclass(frozen=True)
class PosicionLinea:          # una fila de posiciones_de_partes
    hmoide: int; ide: int; pos: int; reside: int
    hora_codigo: str | None; synckey: str | None

# application/services/posiciones.py
@dataclass(frozen=True)
class Bloque:
    orden: tuple              # clave_persona(...) + desempate
    ancla: int | None         # pos del ancla en ese parte, o None
    claves: tuple[str, ...]   # synckeys en su orden (§2.4)
    reserva: dict[str, int]   # synckey -> vinculados a dejar detrás (R6)

def clave_persona(nombre: str | None, recurso_ide: int) -> tuple: ...
def ancla_persona(lineas, *, recurso_ide: int, registros: set[int]) -> int | None: ...
def ancla_titular(lineas, *, registro_id: int, titular_ide: int | None) -> int | None: ...
def colocar(lineas: list[PosicionLinea], bloques: list[Bloque], paso: int) -> dict[str, int]: ...
```

## 5. Ficheros a modificar

- `infrastructure/sigrid/sigrid_write_client.py`: `posiciones_de_partes`
  (§6). **Quita** `max_pos`, que solo usan los pipelines. La cabecera del
  módulo dice que la `pos` la elige `posiciones.py`.
- `application/pipelines/registro_pipeline.py`, paso 10 (≈ l. 1362-1446):
  - fuera `pos_por_parte` y `max_pos`;
  - `_posiciones_fase_t(...)` arma los bloques por parte, lee una vez y
    llama a `colocar`; cada `stmt_insert_linea` toma la `pos` del diccionario;
  - `_ejecutar_vinculados` pasa a `EscrituraVinculados`:
    - `orden_persona`: `registro_id → clave_persona`;
    - `titular_ide`: `registro_id → hmores.ide`, de `res.escritas` (las
      editadas) y de `pf.acciones` (`ya_registrado`).
- `application/pipelines/registro_vinculados.py`: `__init__` gana
  `orden_persona` y `titular_ide` (vacíos por defecto). `_insertar` agrupa
  por `(hmoide, registro_id)`, lee una vez, usa `ancla_titular` y `colocar`,
  y no llama a `max_pos`.
- `docs/ARCHITECTURE.md`: regla 26 `<a id="regla-orden">`, con la decisión,
  la fecha y la spec; y en la descripción del transfer, «inserta agrupado
  por persona».
- `docs/INTEGRACION.md`: en §1, la fila `sigrid-api` («Desde F-079 …»); en
  §7, una fila: «que Administración reordene a mano: no pasa nada».
- Tests anteriores: la lista cerrada de §7.

**NO se tocan:**

- la api y el front;
- `reglas_porcentajes.py` (`CAMPOS_CLAVE`, `synckey_*`);
- `stmt_insert_linea` (misma firma), `stmt_editar_*` y `stmt_poner_a_cero`;
- `poner_a_cero.py`, `registro_lote.py` y `config/settings.py`;
- `prueba_escritura_porcentajes.py`: su `estado` ya imprime `ide` y `pos` en
  orden de `pos`;
- las copias de `partes` (`partida_*`, `text_match.py`, `cuenta_analitica.py`,
  `estado_parte.py`);
- el SQL y el ORM de PostgreSQL.

## 6. SQL (Sigrid, base `ruesma`, solo lectura)

```sql
SELECT hmores.hmoide AS hmoide, hmores.ide AS ide, hmores.pos AS pos,
       hmores.reside AS reside, auxhor.cod AS hora, hmores.synckey AS synckey
FROM hmores LEFT JOIN auxhor ON auxhor.ide = hmores.horide
WHERE hmores.hmoide IN (?, …)          -- trozos de LOTE_PARAMETROS
```

- `posiciones_de_partes(hmoides) -> dict[int, list[PosicionLinea]]`: cada
  parte pedido sale, vacío si no tiene líneas.
- Se mide (F-055) como `posiciones_de_partes`; `truncated` es error, por
  `_read`.
- Tamaño: el parte mayor de octubre tiene 372 líneas, y una fase escribe en
  1-3 partes.
- Ninguna escritura nueva: el mismo `INSERT`, con otra `pos`.

## 7. Tests anteriores que cambian (lista CERRADA; si cambia otro, PARA y se pregunta)

| Test | Qué cambia |
|---|---|
| `test_f051_pipeline_cero.py::test_f051_r8_la_editada_no_consume_pos_la_insertada_si` | Usa `cli.max_pos`; pasa a la `pos` final del doble |
| `test_f051_pipeline_cero.py::test_f051_r8_si_todas_editan_no_se_crea_parte_ni_se_lee_pos` | Cuenta `posiciones_de_partes` en vez de `max_pos` |
| `test_f044_mutacion.py`: `_Cli.max_pos` (l. 90) y `test_f044_r24_insertar_en_el_parte_de_su_periodo_tras_el_maximo` (l. 193) | El método del doble; las `pos`, solo si §2.4 reordena |
| `test_f030_pipeline_incidencias.py` (l. 312) y `test_f062_pipeline_rachas.py` (l. 614 y 902) | Solo si el orden por persona cambia esas `pos` |
| `test_f002_fuente_unica.py` | `ANCLAS` gana `"regla-orden"` |

Los dobles `ClienteFalso` (`conftest.py:531`) y `test_pipeline_offline.py:172`
cambian `max_pos` por `posiciones_de_partes` sin parar, si ninguna aserción
cambia, y se listan en el informe.

## 8. Frontera

**¿Cruza la frontera del proyecto? Sí.**

- **Qué cambia:** el valor de `hmores.pos` de las líneas que el transfer
  inserta en Sigrid, recurso compartido con Administración y `partes`. Ni
  endpoint, ni tabla, ni campo, ni variable, ni base nuevos.
- **Documento:** `azure-apps/dedicacion.md`, refrescado desde
  `docs/INTEGRACION.md` (§1, fila `sigrid-api`, y §7) al desplegar. Va en un
  commit aparte en `azure-apps`, tras `git pull --rebase`; el push lo hace el
  humano.
- `partes.md` no se toca, y no hace falta avisar a `partes`: no lee nuestra
  `pos`.

## 9. Decisiones

| Decisión | Opciones | Recomendado | Decidido |
|---|---|---|---|
| D1 Líneas ya escritas (octubre y anteriores, «por item») | (a) No se tocan: solo lo nuevo sale agrupado; Administración las mueve a mano si quiere (ya lo hizo en 10 de 37 partes de octubre). (b) Script de una vez, en seco por defecto y lanzado por el humano, que mueve SOLO nuestras líneas de partes En registro (`UPDATE pos` con guarda). (c) Cada `ejecutar` reordena nuestras líneas del parte | (a) | (a), humano 2026-12-02 («ok a todo») |
| D2 Líneas de otros sistemas en el mismo parte (Administración, `partes`) | (a) Nunca se mueven: nuestros bloques van en los huecos o al final. (b) Renumerar el parte entero, ajenas incluidas: exige autorización expresa y avisar a `partes` | (a) | (a), humano 2026-12-02 («ok a todo») |
| D3 Idempotencia y re-registro | (a) `synckey` e identidad como hoy; `pos` fuera de la identidad; las editadas y las ya registradas no se mueven; lo nuevo de una persona va con su ancla. (b) Además, mover al bloque de su persona las que se editan: rompe `#regla-cero` («conserva su `pos`») | (a) | (a), humano 2026-12-02 («ok a todo») |
| D4 Rigor | (a) `critico`: disparador 2, escribe en producción en `hmores` compartido. (b) `estandar`: solo cambia el número de `pos` de lo que ya se inserta | (a) | (a), humano 2026-12-02 («ok a todo») |
| D5 Orden entre personas que van al final | (a) Alfabético por nombre, como ordenó Administración a mano el parte 2870987. (b) Como hoy, por `registro_id`. (c) Por `recurso_ide` | (a) | (a), humano 2026-12-02 («ok a todo») |
| D6 Orden dentro del bloque | (a) Titular → sus vinculados → incidencias y cierres. (b) Titular → incidencias → vinculados, como hizo Administración a mano con la única `CIE` vista (2870987) | (a) | (a), humano 2026-12-02 («ok a todo») |
| D7 Bloque que no cabe en el hueco de su ancla | (a) Entero al final: el bloque no se parte. (b) Lo que quepa en el hueco y el resto al final | (a) | (a), humano 2026-12-02 («ok a todo») |
| D8 Lo nuevo de una persona que ya está en el parte (titular registrado, editado o de otra llamada, p. ej. la postventa) | (a) Detrás de su ancla si cabe; si no, al final (R4, R5, R7). (b) Siempre al final, en bloques: más simple, pero el vinculado nuevo queda lejos de su titular | (a) | (a), humano 2026-12-02 («ok a todo») |

## 10. Riesgos y alternativas descartadas

- **Supuesto: la pantalla de Sigrid ordena por `pos`.** Las pruebas son
  fuertes (exploración §2) y T10 lo confirma a ojo. Si no es así, **PARA** y
  se vuelve a proponer.
- **Concurrencia:** si Administración intercala en el mismo hueco entre la
  lectura y la escritura, quedan dos `pos` iguales. Sigrid las enseña
  juntas y nada se rompe (`pos` no es única); es el mismo riesgo que hoy con
  `MAX+64`. El transfer sigue en una sola instancia.
- **Huecos pequeños** (de 1 a 5 en los partes reordenados a mano): el bloque
  va al final (D7). Aceptado.
- **Paquetes de F-078, y varias obras en el mismo parte de postventa:** cada
  llamada ordena lo suyo; la persona que ya está en el parte se agrupa por
  su ancla (D8).
- **Descartado: un plan único con reserva para los vinculados.** Obliga a
  saber qué vinculados se insertan antes de la relectura de F-044 R24, y
  duplica `_planear`. La fase V con su propia lectura lo resuelve, con las
  mismas lecturas que hoy.
- **Descartado: meter un bloque nuevo entre los existentes por orden
  alfabético.** Hace falta el nombre de cada `reside` del parte (otra
  lectura de `con`) y huecos entre bloques ajenos. Poco valor: lo nuevo es
  casi siempre de un mes sin registrar o de una persona ya presente (D8).
- **Descartado: renumerar al registrar** (D1 c, D2 b): toca líneas ajenas o
  ya escritas sin decisión expresa.
