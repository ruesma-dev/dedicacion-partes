# F-046 · Diseño: cerrar y reabrir el periodo, solo para ciertos usuarios

**Rigor: `critico`** (D1 a, humano 2026-11-28; el backlog decía `estandar`). Disparador 3
de «Niveles de rigor» (`CHECKPOINTS.md`): **autorización**. La feature decide
quién puede cambiar el estado del periodo
(`interface_adapters/api/routes.py::cerrar_periodo`/`reabrir_periodo`) y
maneja cuentas de Entra (dato personal) en la configuración. Si el humano
mantiene `estandar` (D1 b), la mutación queda informativa y M1/M2 siguen.

Decisiones D1-D8 decididas en la (a) por el humano el 2026-11-28 («ok», §13).

## 1. Servicios y límite

| Servicio | Qué cambia | Por qué ahí |
|---|---|---|
| api | permiso (dominio + caso de uso + 403), quién y cuándo en `periodo`, `puede_cerrar_periodo` en el cuadrante | dueña del dato; la única que se cree `X-Usuario` |
| front | `app.js`: oculta los dos botones según `puede_cerrar_periodo` | solo pinta lo que dice la api (sin lista ni regla) |
| transfer | **nada** | el cierre no toca Sigrid |

El proxy del front (`interface_adapters/web/app.py::_usuario`) **no cambia**:
ya escribe `X-Usuario` desde Easy Auth y descarta el que llegue de fuera
(F-008 R11, `tests/test_f008_identidad.py`). Ningún servicio nuevo.

## 2. Lo que hay hoy (leído el 2026-11-28)

- `routes.py:268-285`: `cerrar_periodo` y `reabrir_periodo` no reciben el
  usuario; llaman a `CambiarEstadoPeriodo().ejecutar(uow, a, m, estado)`.
- `application/use_cases.py:778`: `CambiarEstadoPeriodo` comprueba que existe
  (`_periodo_o_error`, 404) y llama a `uow.periodos.cambiar_estado`.
- `infrastructure/db/repositories.py:443`: pone `estado` y `cerrado_en` (ahora
  al cerrar, nulo al reabrir). `cerrado_en` no lo lee nadie más.
- `deps.py:181`: `obtener_usuario` = `X-Usuario` o `local`.
- `app.js:635-643` (`renderCabecera`): `#btn-cerrar` oculto con el mes cerrado;
  `#btn-reabrir` vive dentro de `#aviso-cerrado` (`index.html:58-62`).
  `cambiarEstadoPeriodo` (`app.js:3746`) ya enseña `err.message` en un toast.
- No hay ningún test de cerrar ni reabrir en ningún servicio.

## 3. Ficheros a crear

- `services/dedicacion-api/domain/permisos.py` — la regla (§6).
- `services/dedicacion-api/tests/test_f046_permiso_cierre_api.py` — R1-R16
  y la parte `.env.example` de R3.
- `tests/test_f046_docs_infra.py` (raíz, como `test_f008_infra_sin_secretos.py`)
  — la parte `infra/` de R3, R21 y R22.
- `services/dedicacion-front/tests/test_f046_permiso_cierre_front.py` —
  R17-R20, con el código real de `app.js` en node (patrón de
  `test_f078_paquete_front.py`: `_funcion`, `_node`).

## 4. Ficheros a modificar

| Fichero | Cambio |
|---|---|
| `dedicacion-api/config/settings.py` | `usuarios_cierre_periodo: str = ""`, con comentario (vacía = nadie) |
| `dedicacion-api/.env.example` | `USUARIOS_CIERRE_PERIODO=local` y su comentario (en Azure, las cuentas reales, nunca aquí) |
| `dedicacion-api/domain/errors.py` | `SinPermisoPeriodo(ErrorDominio)` |
| `dedicacion-api/interface_adapters/api/app.py` | `(SinPermisoPeriodo, 403)` en `_HTTP_POR_ERROR` |
| `dedicacion-api/domain/ports.py` | `cambiar_estado(anio, mes, estado, usuario)` |
| `dedicacion-api/application/use_cases.py` | `CambiarEstadoPeriodo` con usuario y autorizados, permiso primero, log INFO |
| `dedicacion-api/infrastructure/db/orm_models.py` | `PeriodoORM`: `cerrado_por`, `reabierto_en`, `reabierto_por` (nulables) |
| `dedicacion-api/infrastructure/db/repositories.py` | `cambiar_estado` escribe las columnas (R11, R12) |
| `dedicacion-api/interface_adapters/api/routes.py` | las dos rutas reciben `Usuario`; el cuadrante calcula `puede_cerrar_periodo` |
| `dedicacion-api/interface_adapters/api/schemas.py` | `CuadranteOut.puede_cerrar_periodo: bool = False` |
| `dedicacion-api/tests/test_f034_rutas.py` | `CAMPOS_CUADRANTE` + `"puede_cerrar_periodo"` (requirements §6) |
| `dedicacion-front/static/js/app.js` | `state.puedeCerrarPeriodo`; `aplicarCuadrante` y `renderCabecera` (§8) |
| `infra/00_vars_dedicacion.ps1` | `$Global:USUARIOS_CIERRE_PERIODO = ""` (el valor, en la copia local) |
| `infra/create_api_dedicacion.ps1` | la variable en `$entorno` si no está vacía; si lo está, aviso (§9) |
| `infra/README_dedicacion.md` | paso MANUAL de §9 para la app ya creada |
| `docs/ARCHITECTURE.md` | `#regla-cierre` en «Semántica de dominio»; endpoints de `periodos` |
| `docs/INTEGRACION.md` | §3 (variable), §5 (403, `puede_cerrar_periodo`, cadena de identidad) |

## 5. Ficheros que NO se tocan

- `dedicacion-front/interface_adapters/web/app.py` (proxy) y su `config/`.
- `dedicacion-front/templates/index.html`: los botones siguen donde están; solo
  cambia cuándo se ocultan.
- `domain/deshacer.py`: se **reutiliza** `clave_usuario`, no se copia ni se
  mueve.
- `PeriodoOut` / `a_periodo_out` / `domain/models.py::Periodo`: quién cerró no
  sale en ninguna respuesta (R15, D6).
- La tabla `evento`: su `trabajador_ide` es obligatorio y deshacer toma el
  último por trabajador; un evento de periodo no encaja (§11).
- Todo `dedicacion-transfer`, `infra/redeploy_dedicacion.ps1` (no toca
  variables) y `infra/create_front_dedicacion.ps1`.

## 6. Clases y funciones

**domain** — `domain/permisos.py`:

```python
def autorizados_de(texto: str) -> frozenset[str]:
    """Claves (`clave_usuario`) de las cuentas de `USUARIOS_CIERRE_PERIODO`,
    separadas por `,` o `;`; las vacías se descartan (R1)."""

def puede_cerrar_periodo(usuario: str, autorizados: frozenset[str]) -> bool:
    """`clave_usuario(usuario) in autorizados` (R2). Lista vacía => False."""
```

**domain** — `SinPermisoPeriodo(ErrorDominio)`, 403. Mensaje de R6, con el
usuario tal cual llega; nunca la lista.

**application** — `CambiarEstadoPeriodo.ejecutar(uow, anio, mes, estado,
usuario: str, autorizados: frozenset[str]) -> Periodo`:
1. `if not puede_cerrar_periodo(usuario, autorizados): raise
   SinPermisoPeriodo(...)` — antes de leer nada (R8).
2. `_periodo_o_error` (404 de hoy).
3. `uow.periodos.cambiar_estado(anio, mes, estado.value, usuario)`; `commit`.
4. `logger.info("[periodo] %s %02d/%s por %s", "cerrado"|"reabierto", ...)`.

**interface_adapters** — las rutas pasan `usuario: Usuario` y
`autorizados_de(contenedor.settings.usuarios_cierre_periodo)`; se lee de los
`settings` en cada petición (coste nulo, y el doble `_Contenedor` de los tests
ya los trae). El cuadrante añade
`puede_cerrar_periodo=puede_cerrar_periodo(usuario, autorizados_de(...))`.

**infrastructure** — `cambiar_estado(anio, mes, estado, usuario)`: al cerrar,
`cerrado_en=now`, `cerrado_por=usuario`; al reabrir, `cerrado_en=None`,
`cerrado_por=None`, `reabierto_en=now`, `reabierto_por=usuario`. Test con una
sesión falsa que devuelve un `PeriodoORM` (patrón de `test_f026_vigencia.py`).

## 7. Esquema

Tres columnas nulables en `PeriodoORM` (`Text`, `DateTime(timezone=True)`,
`Text`). Sin fichero SQL: `esquema.py::alters_faltantes` deriva el `ALTER
TABLE periodo ADD COLUMN IF NOT EXISTS …` al arrancar (`docs/CONVENTIONS.md`,
«SQL»); el test lo comprueba con la función pura, sin PostgreSQL (patrón
`test_f003_esquema.py`). Afecta solo a la base propia `dedicacion`, no al
servidor compartido.

## 8. Front (`app.js`)

- `state.puedeCerrarPeriodo = false` al arrancar; `aplicarCuadrante`:
  `state.puedeCerrarPeriodo = datos.puede_cerrar_periodo === true` (ausente,
  `null` o `false` ⇒ sin permiso: el front de un despliegue a medias nunca
  ofrece el botón).
- `renderCabecera`: `#btn-cerrar` oculto si `!abierto || !puede`;
  `#btn-reabrir` oculto si `!puede`; `#aviso-cerrado` como hoy. Nada más de la
  cabecera depende del permiso (R20).
- `cambiarEstadoPeriodo` no cambia: el 403 sale por su `toast(err.message,
  true)` (R19; se cubre con test, sin código nuevo).

## 9. Despliegue y configuración en Azure

La variable no es un secreto (no da acceso a nada) pero sí dato personal: va
como variable de entorno **en claro** de `ca-dedicacion-api`, nunca en el
repositorio ni en `progress/`. Las cuentas son el valor exacto de
`X-MS-CLIENT-PRINCIPAL-NAME` de cada uno (el mismo que queda en
`evento.usuario` cuando guardan algo).

- **App ya creada (la de hoy)** — MANUAL del humano, antes de desplegar la api:
  `az containerapp update -n ca-dedicacion-api -g rg-dedicacion-dev
  --set-env-vars "USUARIOS_CIERRE_PERIODO=<cuenta1>,<cuenta2>,<cuenta3>"`.
  Comprobación: `az containerapp show -n ca-dedicacion-api -g
  rg-dedicacion-dev --query
  "properties.template.containers[0].env[?name=='USUARIOS_CIERRE_PERIODO'].value"
  -o tsv`. Crea una revisión con la imagen de siempre (inocuo: no la lee).
- **Después**, el orden fijo de siempre: api y luego front
  (`redeploy_dedicacion.ps1 -Solo api,front`). `redeploy` no toca variables:
  se conservan.
- **Alta desde cero**: `create_api_dedicacion.ps1` la toma de
  `$USUARIOS_CIERRE_PERIODO` (definida vacía en `00_vars_dedicacion.ps1`, con
  valor en la copia local ignorada).

Orden y fallos: api nueva sin variable ⇒ nadie cierra (403 visible, se
arregla con el `update`); front nuevo con api vieja ⇒ nadie ve los botones.
Ninguno de los dos deja cerrar a quien no debe.

## 10. Verificación MANUAL (humano)

- **M1 (local)**. `.env` de la api con `USUARIOS_CIERRE_PERIODO=local`;
  arrancar api y front; en un mes local, «Cerrar periodo» y «Reabrir» se ven y
  funcionan; `psql -h localhost -U dedicacion_app -d dedicacion -c "select
  anio, mes, estado, cerrado_por, reabierto_por from periodo order by anio
  desc, mes desc limit 3"` enseña `local`. Cambiar a
  `USUARIOS_CIERRE_PERIODO=otra.cuenta@ejemplo`, reiniciar la api, Ctrl+F5: los
  dos botones desaparecen y `curl -s -X POST
  http://127.0.0.1:8090/api/v1/periodos/<a>/<m>/cerrar` responde 403 con el
  mensaje de R6.
- **M2 (Azure, al desplegar)**. §9; después, uno de los tres autorizados ve
  «Cerrar periodo» y otro usuario no (Ctrl+F5). Sin cerrar un mes real salvo
  que negocio lo quiera.

## 11. Riesgos y alternativas descartadas

- **La api se cree `X-Usuario`.** El permiso vale lo que vale el ingress
  interno (ARCHITECTURE, «Topología»): no lo empeora ni lo arregla. Por eso el
  proxy no cambia y el test de F-008 que fija la carencia sigue igual.
- **Cambiar de cuenta de Entra** (cambio de UPN) deja a esa persona sin
  permiso hasta actualizar la variable. Lo evitaría el object id (D3 b), a
  costa de un segundo puente de identidad.
- **Evento de periodo en `evento`** (descartado): obligaría a un
  `trabajador_ide` ficticio y a que deshacer lo esquive.
- **Endpoint `GET /yo` con los permisos** (descartado): una llamada más al
  arrancar; el cuadrante ya trae lo del usuario (`puede_deshacer`).
- **`desconocido`** (el `DEFAULT_USER` del front en Azure) y `local` solo
  pasan si alguien los pone en la lista; en Azure no se ponen (README).

## 12. Frontera

**¿Cruza la frontera del proyecto? Sí.** Cambia lo que el proyecto declara en
`azure-apps/dedicacion.md`: variable de entorno nueva de la api
(`USUARIOS_CIERRE_PERIODO`, §3, nombre sin valores), `X-Usuario` decide además
quién cierra y reabre (cadena de identidad), 403 nuevo en dos rutas internas
(solo las consume nuestro front) y tres columnas en la base **propia**
`dedicacion` del servidor compartido `psql-albaranes-rs9k2` (nada a nivel de
servidor). Se actualiza `azure-apps/dedicacion.md` (copia de
`docs/INTEGRACION.md`): el líder, `git pull --rebase` antes, commit aparte en
`azure-apps`; push del humano.

## 13. Decisiones

| Decisión | Opciones | Recomendado | Decidido |
|---|---|---|---|
| D1 Rigor | (a) `critico` (disparador 3, autorización: mutación exigida y M1/M2 con su resultado); (b) `estandar`, como está en el backlog | (a) || (a), humano 2026-11-28 («ok») |
| D2 Dónde se configuran los autorizados | (a) variable de entorno `USUARIOS_CIERRE_PERIODO` de la api (en claro en la Container App, fuera del repo); (b) tabla en la base `dedicacion` (alta por SQL: no hay pantalla, y es una escritura en la base de producción por cada cambio); (c) rol de aplicación de Entra asignado a los tres y leído de `X-MS-CLIENT-PRINCIPAL` por el proxy (sin lista nuestra; exige tocar el registro de Easy Auth y que el proxy reenvíe roles) | (a) || (a), humano 2026-11-28 («ok») |
| D3 Cómo se identifican | (a) la cuenta que ya llega en `X-Usuario` (UPN de `X-MS-CLIENT-PRINCIPAL-NAME`), comparada con `clave_usuario`; (b) el object id (`X-MS-CLIENT-PRINCIPAL-ID`), con una cabecera nueva del proxy | (a) || (a), humano 2026-11-28 («ok») |
| D4 ¿Cerrar y reabrir, mismo permiso? | (a) sí, una lista («abrir y cerrar solo ciertos usuarios»); (b) dos listas | (a) || (a), humano 2026-11-28 («ok») |
| D5 Qué ve quien no lo tiene | (a) los dos botones ocultos; el aviso «Periodo cerrado: solo lectura.» sigue; (b) visibles y desactivados con `title` «Reservado a los usuarios autorizados». La api, 403 con el mensaje de R6 en los dos casos | (a) || (a), humano 2026-11-28 («ok») |
| D6 Registrar quién cerró y reabrió | (a) `cerrado_por`, `reabierto_en`, `reabierto_por` en `periodo` + log INFO, sin enseñarlo; (b) (a) y además «Cerrado por X el …» en el aviso amarillo; (c) solo el log (Log Analytics, sin histórico en la base); (d) nada | (a) || (a), humano 2026-11-28 («ok») |
| D7 Lista vacía y local sin Easy Auth | (a) vacía = nadie (también `local`); en local se pone `local` en el `.env`; (b) vacía = todos, como hoy (un olvido al desplegar lo abriría a todos) | (a) || (a), humano 2026-11-28 («ok») |
| D8 Configuración en Azure | (a) `create_api_dedicacion.ps1` desde la copia local + paso MANUAL `az containerapp update --set-env-vars` para la app de hoy (§9), en el README; (b) solo el paso MANUAL | (a) || (a), humano 2026-11-28 («ok») |
