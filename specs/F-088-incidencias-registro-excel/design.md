# F-088 · Diseño: Excel automático de lo que se manda a registrar

## 0. Nivel de rigor

**`estandar`**. No cumple ningún disparador de «Niveles de rigor» de
`CHECKPOINTS.md`: no calcula ni registra dinero (1); el Excel no escribe en
Sigrid, ni en PostgreSQL, ni en nada compartido (2: R9, requisito duro); no
toca autenticación, autorización ni secretos (3: datos personales en §7); el
endpoint es interno y solo lo usa nuestro front (4: se documenta, §9); no
cambia ninguna puerta (5). **Ojo**: ahora se toca `registroEjecutar`, la
función que lanza la escritura. Su petición y su desenlace no cambian (R4) y lo
vigilan sus tests de hoy (`test_hotfix_registro_corte_proxy.py`,
`test_f078_paquete_front.py`, `test_f054_modal_cero.py`), que siguen intactos
(R23), más los nuevos de R4. Por eso no se sube a `critico`: la escritura no
cambia. Si el humano prefiere `critico` por el disparador 2, es defendible.

## 1. Servicios y límite

| Servicio | Qué cambia | Por qué ahí |
|---|---|---|
| `dedicacion-api` | Endpoint nuevo, filas de las dos hojas y el libro | Tiene openpyxl y el export (`infrastructure/excel/`) y los nombres del mes (D5) |
| `dedicacion-front` | `registroEjecutar` lanza la descarga; recorte del `pf` | Solo manda lo que el modal tiene y guarda el fichero: no clasifica ni decide |
| `dedicacion-transfer` | Nada | La api no le llama para esto (R9) |

Ninguna responsabilidad nueva fuera de la api. Sigrid: ni lectura ni
escritura (la única escritura sigue siendo la del registro de siempre).
Despliegue: api y front.

## 2. Lo que hay hoy (leído el 2026-12-10)

- `pintarModalPreflight` pinta por obra: error, acciones (`aviso`/`motivo`),
  vinculados, conflictos con `.chk-pisar` (`rotuloConflicto`), «Incidencias»
  `CI*`, «Rachas», «Cierres de rachas» y, al final, «No coincide con Sigrid» y
  sobrantes (`.chk-cero`). Pie: «Cancelar» y «Registrar».
- `registroEjecutar`: lee las casillas, pide `registro/ejecutar` y **espera**;
  al volver, **cierra el modal** y enseña un `toast` con recuentos. Un mes
  grande tarda más de 200 s: el proxy corta (502/504) y el hotfix del
  2026-11-11 cierra el modal, avisa y recarga el cuadrante a los 60 s; **la
  respuesta del registro no llega nunca** (D1).
- `RegistroSigrid.preflight` llama al lote del transfer (lee Sigrid; minutos)
  y **escribe en PostgreSQL** (`_borrar_no_validas`): no se repite (D6).
- `export.xlsx` (GET) lo pinta `OpenpyxlExcelExporter` (`exporter.py`).
- El proxy del front reenvía el POST y devuelve el binario con sus cabeceras.

## 3. Ficheros

**A crear**: `services/dedicacion-api/application/envio_registro.py` (filas,
validación, caso de uso); `services/dedicacion-api/infrastructure/excel/
envio_registro.py` (libro); `services/dedicacion-api/tests/
test_f088_envio_registro.py`; `services/dedicacion-front/tests/
test_f088_excel_al_registrar.py` (arnés node de
`test_hotfix_registro_corte_proxy.py`).

**A modificar**

- `services/dedicacion-api/interface_adapters/api/routes.py` — la ruta (§5).
- `services/dedicacion-api/interface_adapters/api/deps.py` — `Contenedor`
  gana `exporter_registro: OpenpyxlRegistroExporter =
  field(default_factory=OpenpyxlRegistroExporter)`, **con defecto**: los
  tests que construyen `Contenedor` a mano no cambian (R23).
- `domain/errors.py` y `interface_adapters/api/app.py` —
  `CuerpoExportInvalido(ErrorDominio)` → 422 en `_HTTP_POR_ERROR`.
- `services/dedicacion-api/config/config.yaml` — `export.nombre_fichero_
  registro: "registro_sigrid_{anio}{mes:02d}_emp{empresa}_{momento}.xlsx"`.
- `services/dedicacion-api/requirements.txt` — `tzdata>=2024.1` (D7: la hora
  de Madrid con `zoneinfo`; en Windows no hay base de zonas sin él, y así no
  depende de la imagen). El venv local de la api (junction a la copia
  principal) necesita `pip install tzdata`.
- `services/dedicacion-front/static/js/app.js` — §6.
- `docs/ARCHITECTURE.md`, `docs/INTEGRACION.md` §5,
  `services/dedicacion-api/README.md` (R24); `azure-apps/dedicacion.md` (§9).

**NO se tocan**: `application/registro_sigrid.py`, las rutas `registro/
preflight` y `registro/ejecutar`, `exporter.py` y `contenido.py` (se importan
sus estilos), `transfer_client.py`, todo `dedicacion-transfer`, el proxy del
front, `orm_models.py` (sin SQL ni columnas), `index.html` y la CSS.

## 4. api: filas y libro

### 4.1 `application/envio_registro.py` (application; puro salvo el caso)

```python
@dataclass(frozen=True)
class FilaEnvio:        # R16: obra_cod, obra_nombre, trabajador, vinculado,
    ...                 # destino, que_se_hara, can, hora, partida, origen,
                        # parte, aviso_motivo, confirmacion
@dataclass(frozen=True)
class FilaIncidencia:   # R18: … tipo, can, hora, partida, parte, motivo,
    ...                 # confirmada ("Sí" | "No" | "")

def validar_cuerpo(cuerpo: Any) -> tuple[dict, set[str], set[str]]   # R10
def filas_envio(pf, pisar, cero, nombres, incidencias) -> list[FilaEnvio]
def filas_incidencias(pf, pisar, cero, nombres, incidencias
                      ) -> list[FilaIncidencia]
    # nombres: Mapping[int, str] (ide → nombre); incidencias:
    # Mapping[int, tuple[int, Incidencia]] (id → (trabajador, incidencia)).
    # Un ayudante por bloque, en el orden de R11-R14 y R17.

class EnvioDelRegistro:
    def ejecutar(self, uow, anio, mes, cuerpo
                 ) -> tuple[Periodo, list[FilaEnvio], list[FilaIncidencia]]
        # validar_cuerpo ANTES de abrir nada; _periodo_o_error (404);
        # uow.trabajadores.listar_para_periodo; uow.incidencias.de_periodo.
        # Sin commit (R9).
```

Textos (texto plano; % en español, «55 %», «33,33 %»), equivalentes en Python
de los del modal, no copia de su HTML: Sobrecarga «ya tiene X % (…), se añade
Y % y sumaría Z %, W % por encima de la jornada»; Pisar «se edita la línea N
(H a %, fec F)[; quedan a 0: …]» (`edita_ide`, o el menor `ide` de `lineas`);
Sin partida «se escribiría sin partida de imputación»; incidencia «<letra>
<nombre> del D al D: …»; líneas `CI*` y cierres como `textoLineaIncidencia` y
`pintarCierresRacha`; No coincide «<motivo>: <código> dd/mm · parte P ·
línea N; …».

Columnas por elemento (lo no nombrado, vacío): Obra y Nombre obra de
`obra.codigo`/`obra.nombre` (sobrantes: `obra_cod`); Destino de `destino`;
Cód. hora de `hora_codigo` (sobrante: `hora`; `CI*` y cierre: su código);
Partida de `partida_cod` (sobrante sin ella: «sin partida»); Parte de
`parte_cod`. La Confirmación de R15 solo **empareja** datos del `pf`
(`conflictos[].registros`, `clave`, `vinculado`): no decide si la línea se
escribirá; eso lo decide el transfer al ejecutar.

### 4.2 `infrastructure/excel/envio_registro.py` (infrastructure)

```python
class OpenpyxlRegistroExporter:
    def exportar(self, periodo: Periodo, momento: datetime, pruebas: bool,
                 envio: list[FilaEnvio], incidencias: list[FilaIncidencia]
                 ) -> bytes
```

Hojas «Incidencias» y «Se envía a registrar» (R21, R22). Reutiliza
`_titulo_y_cabecera` y `_mes` de `exporter.py` (importados, sin cambiarlos).
«%»: `float(can)`, `0%` si `round(can*100, 2)` es entero, si no `0.00%`.
Autofiltro, paneles en `A3`, horizontal y ajustado a ancho como `_rematar`.

## 5. api: la ruta

```python
@router.post("/periodos/{anio}/{mes}/registro/enviado.xlsx", tags=["export"])
def exportar_envio(anio, mes, contenedor: Cont, usuario: Usuario,
                   payload: Any = Body(default=None), empresa: EmpresaQ = None
                   ) -> Response
```

`_filtro(contenedor, empresa)`; `momento = datetime.now(ZoneInfo(
"Europe/Madrid"))`, en un ayudante del módulo que los tests sustituyen; con
`contenedor.uow()`, `EnvioDelRegistro().ejecutar(…)`; libro con
`contenedor.exporter_registro.exportar`; nombre de `cargar_config()["export"]
["nombre_fichero_registro"]` con `momento=f"{momento:%Y%m%d-%H%M%S}"`;
`Response` con el `media_type` y el `Content-Disposition` de `exportar`. **No
toca** `contenedor.registro_sigrid` (R9). Cuerpo `Any` validado a mano para
responder `{"error": …}` con 422, como las demás rutas.

## 6. front (`app.js`)

- `const CLAVES_PF_OBRA = […]` y `pfParaExportar(pf)` (puro, R3).
- `registroEjecutar`: tras leer `pisar` y `sobrantes` (igual que hoy) y
  **antes** del `await api(…ejecutar…)`: `descargarExcelRegistro({preflight:
  pfParaExportar(registro.pf), pisar_claves: pisar, cero_claves:
  sobrantes.map((x) => x.clave)})` **sin `await`**. Nada más cambia en la
  función.
- `function descargarExcelRegistro(cuerpo)`: devuelve la promesa de
  `descargarExcel("/periodos/…/registro/enviado.xlsx", cuerpo)` con un
  `.catch` que hace el `toast` de R6 y nunca relanza (una promesa rechazada
  sin `catch` no puede llegar a `registroEjecutar`).
- `async function descargarExcel(ruta, cuerpo)`: `fetch("/api/v1" +
  conEmpresa(ruta), POST JSON)`; red caída → `Error` con `status` 0; no 2xx →
  `Error` con el `error` del JSON o «Error HTTP N»; bien → `blob()`, nombre de
  `Content-Disposition` (`filename="…"`) o `registro_sigrid.xlsx`, un `<a
  download>` temporal con `URL.createObjectURL`, `click()` y
  `URL.revokeObjectURL`. No usa `api()`, que espera JSON.

**Dónde se guarda.** El fichero va a la **carpeta de descargas por defecto
del navegador** (en Windows, normalmente «Descargas»). Una página web **no
puede elegir ni forzar la carpeta**: si el navegador está configurado para
preguntar dónde guardar, preguntará. Es lo mismo que pasa hoy con «Exportar
Excel».

## 7. Riesgos

- **Bloqueo de descargas automáticas.** La descarga llega segundos después del
  clic (tras el `fetch`), no en el mismo gesto: algún navegador puede pedir
  permiso la primera vez («este sitio quiere descargar archivos») o
  bloquearla. Lo comprueba M1 (T8); si pasa, se permite una vez para el sitio.
- **Lo pedido no es lo escrito**: el libro es el envío (lo que enseñaba el
  modal y lo confirmado), no el resultado; el título lo dice (R21). Una
  acción «Se escribe» con un conflicto «sin confirmar» acabará pendiente; un
  error del transfer al escribir no sale. El resultado real es F-073.
- **Datos personales.** Ahora van **todas** las incidencias `CI*` (bajas
  incluidas) con nombre, por decisión del humano (D2): lo mismo que ya ve en
  el modal y el cuadrante, pero el fichero sale de la app y se queda en el
  equipo. Sin cambio de acceso (Easy Auth + grupo).
- **El cuerpo lo manda el navegador**: se valida (R10) y solo se pinta; la api
  no escribe con él.
- **Carga**: la petición del Excel y `ejecutar` llegan a la vez a la api (una
  réplica); el Excel solo lee tres consultas de PostgreSQL y no espera a
  nadie. El recorte de R3 quita el catálogo de partidas, que en un mes entero
  pesaba varios MB.
- **Dos textos del mismo hecho** (modal en JS, Excel en Python): pueden
  divergir en la redacción; los datos son los mismos.

## 8. Alternativas descartadas

- **Descargar al volver `ejecutar`** (D1 b, descartada por el humano el
  2026-12-10): con un registro grande el proxy
  corta y la respuesta no llega (hotfix del 2026-11-11): justo el registro
  que más interesa revisar se quedaría sin Excel. Además exigiría mandar el
  resultado a la api y sería ya el informe de F-073.
- **Relanzar el preflight o guardarlo en la api** (D6 b, c): minutos, lee
  Sigrid, escribe en PostgreSQL, o estado en memoria que se pierde.
- **Generar el fichero en el front** (D5 c): librería nueva (prohibida sin
  decisión, `CONVENTIONS.md`); CSV no es lo pedido.

**F-073**: con D1 (a), F-088 **absorbe** de F-073 la descarga en el navegador
de un Excel en cada registro, con lo que se manda y sus incidencias. F-073 se
queda con el **resultado real** (escrita, editada, omitida o fallida, con el
parte y la línea de Sigrid), la copia en la nube, el informe guardado y el
registro en segundo plano.

## 9. Frontera

**¿Cruza la frontera del proyecto? Sí, solo en el contrato documentado**: la
api gana `POST /api/v1/periodos/{anio}/{mes}/registro/enviado.xlsx`, interna
y **solo para el front**, como `completar` (F-029). Va en
`docs/INTEGRACION.md` §5 y, en la misma feature, en `azure-apps/dedicacion.md`
(`git -C C:\Users\pgris\PycharmProjects\azure-apps pull --rebase` antes;
commit aparte; conflicto ⇒ PARA y `blocked`; push del humano). No cambian el
contrato del transfer, las variables de entorno, la base, los recursos de
Azure ni Sigrid. `config.yaml` es versionado; `tzdata` es una dependencia de
Python de la api, no un recurso.

## 10. Decisiones

| Decisión | Opciones | Recomendado | Decidido |
|---|---|---|---|
| D1 Cuándo se descarga (sin botón, humano 2026-12-10) | (a) al pulsar «Registrar», con lo que tiene el modal (`registro.pf` y las casillas), lanzada justo antes de `ejecutar` y sin esperarla: llega en segundos aunque el proxy corte el registro; es lo pedido, no lo escrito; (b) al volver `ejecutar`, con lo escrito: no llega si el proxy corta (los registros grandes) y solapa F-073 | (a) | (a), humano 2026-12-10 («a»); lo realmente escrito sigue en F-073 |
| D2 Qué lleva y cómo se organiza (humano: «todo lo que se manda a registrar» y las incidencias) | (a) dos hojas: «Incidencias» primero (lo que pide atención, R17) y «Se envía a registrar» (todas las líneas de trabajadores y vinculados, las `CI*`, los cierres y las sobrantes, con qué se hará, R11-R16); (b) una sola hoja con todo y una columna Tipo/Incidencia para filtrar | (a) || (a), humano 2026-12-10 («ok a la spec») |
| D3 Lo que se escribe sin problemas | (a) va, en «Se envía a registrar» (decisión del humano, «no solo incidencias»); (b) no va | (a) || (a), humano 2026-12-10 («ok a la spec») |
| D4 Columnas | (a) las 13 de R16 en «Se envía a registrar» y las 12 de R18 en «Incidencias»; (b) mínimas: Obra, Trabajador o vinculado, Qué se hará / Tipo, Motivo | (a) || (a), humano 2026-12-10 («ok a la spec») |
| D5 Quién genera el Excel | (a) la api con openpyxl: clasifica y pinta; el front manda lo que tiene y guarda el fichero; (b) el front arma las filas y la api pinta; (c) el front genera el fichero | (a) || (a), humano 2026-12-10 («ok a la spec») |
| D6 De dónde salen los datos | (a) de lo que el modal ya tiene, en el cuerpo; la api no llama al transfer ni a Sigrid ni repite el preflight y solo lee de PostgreSQL nombres e incidencias del mes; (b) la api repite el preflight; (c) la api guarda el último preflight | (a) || (a), humano 2026-12-10 («ok a la spec») |
| D7 Nombre del fichero (uno por registro, para revisar luego) | (a) `registro_sigrid_{anio}{mes:02d}_emp{empresa}_{AAAAMMDD-HHMMSS}.xlsx` con la hora de Madrid de la api (`zoneinfo` + `tzdata`), y la misma hora en el título: no se pisan; (b) la hora del navegador, mandada en el cuerpo (sin dependencia, pero se fía del reloj del equipo); (c) sin hora (el navegador añade « (1)») | (a) || (a), humano 2026-12-10 («ok a la spec») |
