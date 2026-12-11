<!-- specs/F-084-casado-partida-por-nombre/design.md -->
# F-084 · Diseño

## 0. Nivel de rigor

**`critico`**. Disparador 2 de «Niveles de rigor» (`CHECKPOINTS.md`): escribe
en producción en un recurso compartido. La propuesta es la partida que se
escribe en `hmores.paride` (Sigrid, base `ruesma`) si nadie elige otra
(`#regla-partida`, F-074), y el transfer desplegado está en modo real.

## 1. Servicios y límite

- **`dedicacion-transfer`**: toda la regla (`partida_matcher.py`,
  `reglas_vinculados.py`, `registro_vinculados.py`). Sin lecturas nuevas: el
  presupuesto, el tipo del vinculado y la partida del titular ya llegan.
- **`dedicacion-api` y `dedicacion-front`**, solo con D8 (a) o (b): el método
  nuevo `viaje` se añade a la lista de métodos que la api guarda en la subfila y
  a las dos tablas de rótulos. Ni lógica ni columnas. Con D8 (c), ninguno.
- **Copias de `partes`.** `text_match.py` y `partida_catalog.py` no se tocan
  (R19). `partida_matcher.py` **se cambia en su sitio**: es la vía que prevé
  `CLAUDE.md` («quien corrija un fallo en una de ellas avisa al humano…»), y
  dejarla intacta con un módulo nuevo al lado duplicaría el casador dentro del
  propio transfer. Desde F-084 deja de ser copia literal: su cabecera lo dice y
  el líder avisa al humano de que `partes-persistencia` (y `partes-front`, que
  lleva otra copia) tienen el mismo fallo (tasks T10). Hoy las tres son iguales
  salvo los finales de línea (comprobado en `explore` §1).
- Despliegue: transfer → api → front (como F-068). Un transfer nuevo con api
  vieja: la api no guarda las propuestas `viaje` (no hay ningún viaje
  vinculado hoy, explore §4). Api nueva con transfer viejo: nada cambia.

## 2. Causa (caso 0729)

Todo en `match_partida` (detalle y cifras en `explore` §2): (a) el nombre se
busca en `res` + `tex` con plegado y distancia ≤ 1, y un nombre de pila de 4
letras casa con «irán» del texto largo; (b) «INSTALACIONES» casa por prefijo
con «INST.», y eso da el 50 % del rol; (c) «ING.» no es ingeniero, así que el
ámbito es CI+CD; (d) gana la primera de 13 hojas empatadas.

## 3. Cambio en `partida_matcher.py` (capa application)

```python
#: F-084 (R5, D4): abreviaturas de categoría que el casador lee enteras.
ABREVIATURAS_CATEGORIA = {"ing": "ingeniero", "admvo": "administrativo",
                          "ayte": "ayudante"}

def _tokens_categoria(texto) -> list[str]   # _content_tokens + abreviaturas
def _rol_folded(p) -> set[str]              # rol (como hoy) + abreviaturas
def _hits_exactos(nombre, res) -> int       # R1: palabra == palabra de res
def _hits_foneticos(nombre, res) -> int     # R2: _token_en sobre res (R3)
def _puntuadas(categoria, nombre, candidatas, umbral, *, exacto: bool
               ) -> list[tuple[tuple, PartidaMatch]]   # (clave, match)
def _ganadora(puntuadas) -> PartidaMatch | None        # R7, R8
def clave_orden_codigo(cod) -> tuple        # movida desde propuesta_partida
```

- `match_partida(categoria, nombre, candidatas, *, umbral)` **misma firma**:
  `_puntuadas(exacto=True)`; si ninguna sale `auto_nombre`, otra vez con
  `exacto=False` (R2, D3 a); devuelve `_ganadora`.
- Las puntuaciones (1,00 rol + nombre; 0,92 dos palabras del nombre; 0,50 +
  0,40 × rol) y el umbral no cambian. `_rol_exacto` compara con
  `_tokens_categoria` a los dos lados.
- `_ganadora`: la clave redondeada a 6 decimales, como `_maximo_unico`. Única
  ⇒ esa. Empate con todas las `res` normalizadas (`tm.normalize`) iguales ⇒ la
  de menor `clave_orden_codigo` (R8); si no ⇒ `None` (R7). Puntuación < 0,50 ⇒
  `None`, como hoy.
- `ambito_categoria` usa `_tokens_categoria` (R6). `mayor_inicial` no cambia.
- `clave_orden_codigo` se **mueve** aquí (si no, el import sería circular:
  `propuesta_partida` importa `partida_matcher`). `propuesta_partida` la
  re-exporta con el mismo nombre: sus llamadas y sus tests no cambian.
- `text_match`: solo se usan funciones que ya existen (`normalize`, `_tokens`,
  `phonetic_fold`, `_osa_distance`); no se toca.

## 4. Viajes en `reglas_vinculados.py` y `registro_vinculados.py`

```python
TIPOS_VIAJE = frozenset({"VIAJE"})          # auxrestip.cod, R12
METODO_VIAJE = "viaje"                      # en METODOS_PROPUESTA_PROPIA (R17)
MOTIVO_VARIAS_VIAJES = "varias_viajes"; MOTIVO_SIN_VIAJE = "sin_viaje"

def es_viaje(tipo: str | None) -> bool
def partida_de_viaje(hojas, titular: PartidaTitular
                     ) -> tuple[PartidaElegida | None, str]
```

- `partida_de_viaje` (R12-R15): hojas activas `CI*` con `viaje`/`viajes` en
  `tm._tokens(res)` → una; varias → `desempate_ci4` o `(None,
  varias_viajes)`; ninguna → la del titular si `paride` ≠ 0 → hojas activas
  `CI*` con `tm.normalize(res)` en `{"vehiculo", "vehiculos"}` (una, o la única
  del CI.4) → `(None, sin_viaje)`. Cada `PartidaElegida` lleva su `origen`
  («partida de viajes», «la del trabajador», «vehículos»).
- `PasoVinculados.proponer`: el cierre `ci` llama a `partida_de_viaje(nodos,
  titular)` si `es_viaje(v.get("tipo"))` y, si no, a
  `partida_por_cuenta_o_nombre` como hoy. Así ni la cuenta ni el nombre se
  miran para un viaje (R16). `partida_del_vinculado` **no cambia**: la elegida,
  el titular de R17 y el historial siguen delante.
- `_POR_QUE_SIN_CI` gana los dos motivos en palabras (R18): «la obra tiene
  varias partidas de viajes y el capítulo CI.4 no decide» y «la obra no tiene
  partida de viajes, el trabajador no tiene partida y no hay una sola de
  vehículos».
- `partida_definida_del_vinculado` no cambia: basta con `viaje` en
  `METODOS_PROPUESTA_PROPIA` (R17).

## 5. Ficheros

**Crear** (tests sin red ni BBDD, `services/dedicacion-transfer/tests/`):

| Ruta | Requisitos |
|---|---|
| `test_f084_casado.py` | R1-R10, R19: fixture de la 0729 con `ide` inventados y `tex` con «irán» |
| `test_f084_viajes.py` | R11-R17, R20 (con `conftest._fila`; `tex` donde haga falta) |
| `test_f084_docs.py` | R21 |
| `services/dedicacion-api/tests/test_f084_api.py` | R18 (api) |
| `services/dedicacion-front/tests/test_f084_front.py` | R18 (front), como `test_f053_rotulo.py` |

**Modificar**:

| Ruta | Qué cambia |
|---|---|
| `services/dedicacion-transfer/application/services/partida_matcher.py` | §3 y su cabecera |
| `services/dedicacion-transfer/application/services/propuesta_partida.py` | importa y re-exporta `clave_orden_codigo`; docstring del paso (c) |
| `services/dedicacion-transfer/application/services/reglas_vinculados.py` | §4 |
| `services/dedicacion-transfer/application/pipelines/registro_vinculados.py` | el cierre `ci` (§4) |
| `services/dedicacion-api/application/registro_sigrid.py` | `"viaje"` en `METODOS_PROPUESTA_VINCULADO` |
| `services/dedicacion-api/application/envio_registro.py` | `"viaje": "regla de viajes"` en `TEXTOS_ORIGEN` |
| `services/dedicacion-front/static/js/app.js` | `viaje: "regla de viajes",` en `rotuloOrigen` |
| `services/dedicacion-api/tests/test_f068_api.py` | solo `test_f068_r17_metodos_de_propuesta_de_subfila`: la tupla con `"viaje"` (R20) |
| `docs/ARCHITECTURE.md` | §6 |

**NO se tocan**: `text_match.py`, `partida_catalog.py`, `partida_resolver.py`,
`partida_definida.py`, `registro_pipeline.py`, `sigrid_write_client.py`,
`config/settings.py`, `prueba_escritura_porcentajes.py`, el ORM y la SQL de la
api, `harness/`. Sin SQL nuevo ni en Sigrid ni en PostgreSQL (M3 es una
operación de datos, no código).

## 6. Texto de las reglas (`docs/ARCHITECTURE.md`)

En `#regla-partida`, un punto nuevo tras «El orden (1)…»:

> **El casamiento** (F-084). El nombre del trabajador se compara solo con la
> descripción corta de la partida (`res`), nunca con su texto largo: primero
> palabra a palabra, exacto; si así no casa ninguna hoja, con la tolerancia
> fonética. La categoría casa con el rol como antes, leyendo `ING`, `ADMVO` y
> `AYTE` como ingeniero, administrativo y ayudante (también para el ámbito: CI
> o CI+CD). Si empatan hojas de descripción distinta, el casamiento no propone
> y decide el último parte; si todas se llaman igual (`CAPATAZ`,
> `CAPATAZ _1`), la de código menor.

En `#regla-vinculado`, «Partida», un punto 5 tras el 4:

> 5. **Viajes** (tipo `VIAJE`, F-084): no pasan por 2-4. Tras el historial, la
>    partida de viajes de la obra (hoja `CI*` con «VIAJE» o «VIAJES»; varias,
>    la única del CI.4); si no tiene, la del trabajador; si él no tiene, la de
>    vehículos (`CI*` que se llama «VEHICULOS»). Método `viaje`. «GASTOS
>    DESPLAZADOS» no vale.

Firma: «Decidido por Pablo Gris el 2026-12-03 (D1, D2) y el AAAA-MM-DD
(D3-D10) · F-084, `specs/F-084-casado-partida-por-nombre/`; regla de viajes de
la Dirección de Administración y Control de Costes, correo del 2026-12-03».

## 7. Frontera

**¿Cruza la frontera del proyecto? No** en contrato: ni endpoint, ni tabla, ni
columna, ni variable, ni lectura nueva de Sigrid. El valor `viaje` de
`metodo` viaja solo entre la api y el transfer de este monorepo.
`azure-apps/dedicacion.md` no describe el casado ni los métodos: **no se
actualiza**. Sí cambia qué partida se **propone** (y se escribe si nadie la
cambia), en Sigrid; y `partes`, que no consume nada nuestro, tiene el mismo
fallo en su copia: aviso del líder (T10), no documento.

## 8. Decisiones

Medida: `progress/explore_F-084.md` §3 (octubre y noviembre, 466 líneas de
obra normal; 43 llegan al casamiento; hoy 31 de 43 coinciden con lo escrito).

| Decisión | Opciones | Recomendado | Decidido |
|---|---|---|---|
| D1 Nombre exacto y después fonético | — | — | **Sí**, el humano el 2026-12-03 («primero comparar sin la tolerancia fonética y luego, si no encuentra más, pasar a fonética») |
| D2 El nombre solo contra `res` | — | — | **Sí**, el humano el 2026-12-03 («mete también que compare solo contra descripción corta») |
| D3 Cuándo se repite con la fonética | (a) si en la exacta ninguna hoja casa **por nombre**, aunque alguna case por categoría; (b) solo si la exacta no da ninguna partida (con categoría casi nunca: la fonética quedaría muerta) | (a) | |
| D4 Abreviaturas de categoría | (a) `ING`, `ADMVO`, `AYTE`, en categoría, rol y ámbito (las tres que hay en las 19 categorías de persona; `OFIC.` y `OFICNA` ya casan); (b) solo `ING`; (c) ninguna. Sobre D1+D2, (a) cambia 6 propuestas, 5 a la partida escrita (4 `ADMVO` sin propuesta → `CI.01.05`) | (a) | |
| D5 Empate en el casamiento | (a) siempre sin propuesta (14 cambios, 10 a «no encuentra partida»; coinciden 30 de 43); (b) sin propuesta si las descripciones difieren y, si todas son iguales, la de código menor (10 cambios, 4 sin propuesta; 35 de 43); (c) la primera, como hoy (36 de 43, pero la 0729 da `CI.01.16` a los dos ingenieros por azar del orden) | (b) | |
| D6 ¿Basta una palabra de la categoría por prefijo? | (a) sí, como hoy; (b) umbral estricto (> 0,50); (c) la primera palabra de la categoría debe casar. Con D4 (a), (c) no cambia nada y (b) solo quita una propuesta más | (a) | |
| D7 Nombre en los vinculados | (a) se queda, con D2, hoja a hoja como en F-068; (b) además D1 sobre el conjunto (cambia `puntuar` y un test de F-068); (c) se quita. En 1.023 líneas de vinculado: (a) 0 cambios; (c) 1, a peor | (a) | |
| D8 Regla de viajes | (a) en F-084, con F-044 R17 intacto (titular en CD/CP, postventa o VAR ⇒ con el titular); (b) en F-084 y el viaje a «viajes» aunque el titular vaya a CD/CP (cambia también la partida definida al registrar); (c) en una feature aparte: hoy ningún `VIAJE` está vinculado (19, campo vacío) | (a) | |
| D9 Cómo se reconocen «viajes» y «vehículos» | (a) por `res`: viajes = `CI*` con «VIAJE(S)»; vehículos = `CI*` que se llama «VEHICULO(S)»; varias ⇒ la única del CI.4, si no, sin propuesta; (b) por cuenta: no vale, «VIAJES Y DESPLAZAMIENTOS» lleva `CICO20`, `CICO17` (la de «GASTOS DESPLAZADOS») o ninguna | (a) | |
| D10 Propuestas guardadas antes de desplegar | (a) se quedan (no caducan, F-055); (b) M3: el humano borra en la base `dedicacion` las `propuesta_*` `auto_*` sin elegida de los periodos abiertos y la cola las recalcula; (c) código en la api para invalidarlas | (b) | **(a)**, el humano el 2026-12-12 («d10 a»): R23 y M3 salen |

Con D5 (a), R8 desaparece y R9 espera «sin propuesta». Con D8 (c), §4, R12-R18
y los cambios de api y front salen de F-084. Con D10 (a), R23 y M3 salen.

## 9. Riesgos y alternativas descartadas

- **Riesgo: más líneas sin propuesta** el primer mes de un trabajador en una
  obra (D5). Desde el segundo, el parte anterior manda (423 de 466).
- **Riesgo: una abreviatura nueva** en Sigrid no se reconoce hasta que se
  añada a la lista (D4); queda como hoy, no peor.
- **Descartado: tocar `text_match`** para una comparación exacta: la usa el
  casado de empleados y obras de `partes`; basta con `normalize` y `_tokens`.
- **Descartado: un módulo nuevo** con el casador y la copia intacta (§1).
- **Descartado: viajes por cuenta** (D9 b).
