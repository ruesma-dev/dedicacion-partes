# F-088 · Diseño: botón «Exportar incidencias (Excel)» en el modal del registro

## 0. Nivel de rigor

**`estandar`** (el de la ficha; confirmado). No cumple ningún disparador de
«Niveles de rigor» de `CHECKPOINTS.md`: no calcula ni registra dinero (1); no
escribe en Sigrid, ni en PostgreSQL, ni en nada compartido (2: R10, requisito
duro); no toca autenticación, autorización ni secretos (3: ver §7, datos
personales); el endpoint nuevo es interno y solo lo consume nuestro front (4:
se documenta, §9); no cambia ninguna puerta (5). Es un informe de solo
lectura, que el criterio excluye expresamente. Ante la duda, `estandar`.

## 1. Servicios y límite

| Servicio | Qué cambia | Por qué ahí |
|---|---|---|
| `dedicacion-api` | Endpoint nuevo, clasificación de las filas y el libro | Ya tiene openpyxl y el export (`infrastructure/excel/`); es la dueña de los nombres del mes (D5) |
| `dedicacion-front` | El botón del pie del modal, el recorte del `pf` y la descarga | Solo manda lo que el modal tiene y baja el fichero: ni clasifica ni decide nada |
| `dedicacion-transfer` | Nada | La api no le llama para esto (R10) |

Ninguna responsabilidad nueva fuera de la api; nada de otro microservicio.
Sigrid: ni lectura ni escritura. Despliegue: api y front.

## 2. Lo que hay hoy (leído el 2026-12-10)

- `app.js`: `registroPreflight` pide `registro/preflight`, guarda la respuesta
  en `registro.pf` y llama a `pintarModalPreflight(pf)`, que pinta por obra:
  error (`ok` falso), acciones con su `aviso` o su `motivo`, subfilas de
  vinculados, conflictos con casilla `.chk-pisar` (`rotuloConflicto`),
  «Incidencias» (`seccionIncidencias`), «Rachas», «Cierres de rachas» (con
  casilla si `requiere_confirmar`), y al final «No coincide con Sigrid» y las
  sobrantes (`.chk-cero`). El pie: «Cancelar» y «Registrar». Un cambio de
  partida repite el preflight de esa obra (`repreflightPartida`) y lo une con
  `unirPreflight`; mientras, `registro.analizando` no está vacío.
- `registroEjecutar` cierra el modal y enseña un `toast` con recuentos: tras
  registrar **no queda modal** donde poner un botón (por eso D1).
- `RegistroSigrid.preflight` (api) llama al lote del transfer (lee Sigrid;
  minutos en un mes grande) y **escribe en PostgreSQL** (`_borrar_no_validas`
  borra propuestas no válidas): repetirlo para exportar no es inocuo (D6).
- `export.xlsx`: `routes.exportar` → `ObtenerCuadrante` →
  `OpenpyxlExcelExporter.exportar` (estilos en `exporter.py`, textos en
  `contenido.py`); el front lo baja con `window.location.href` (GET).
- El proxy del front (`interface_adapters/web/app.py`) reenvía el cuerpo del
  POST y devuelve el binario con sus cabeceras (`Content-Disposition`
  incluida): no cambia.

## 3. Ficheros

**A crear**

- `services/dedicacion-api/application/incidencias_registro.py` — filas
  (R12-R16) y el caso de uso.
- `services/dedicacion-api/infrastructure/excel/incidencias_registro.py` — el
  libro (R17-R19).
- `services/dedicacion-api/tests/test_f088_incidencias_registro.py` — filas,
  libro y ruta.
- `services/dedicacion-front/tests/test_f088_exportar_incidencias.py` — arnés
  node como `test_hotfix_registro_corte_proxy.py` (importa `JS`, `_funcion`,
  `_node` de `test_f042_sugerencias.py`).

**A modificar**

- `services/dedicacion-api/interface_adapters/api/routes.py` — la ruta (§5).
- `services/dedicacion-api/interface_adapters/api/deps.py` — `Contenedor`
  gana `exporter_incidencias: OpenpyxlIncidenciasExporter =
  field(default_factory=OpenpyxlIncidenciasExporter)`, **con defecto**: los
  tests que construyen `Contenedor(...)` a mano no cambian (R20).
- `services/dedicacion-api/domain/errors.py` y `interface_adapters/api/app.py`
  — `CuerpoExportInvalido(ErrorDominio)` mapeado a 422 en `_HTTP_POR_ERROR`.
- `services/dedicacion-api/config/config.yaml` — `export.nombre_fichero_
  incidencias: "incidencias_registro_{anio}{mes:02d}_emp{empresa}.xlsx"`.
- `services/dedicacion-front/static/js/app.js` — §6.
- `docs/ARCHITECTURE.md`, `docs/INTEGRACION.md` §5,
  `services/dedicacion-api/README.md` — R21.
- `azure-apps/dedicacion.md` — el párrafo de §5 (§9), commit aparte.

**NO se tocan**: `application/registro_sigrid.py`, las rutas `registro/
preflight` y `registro/ejecutar`, `infrastructure/excel/exporter.py` y
`contenido.py` (se importan sus estilos, no se cambian), `transfer_client.py`,
todo `dedicacion-transfer`, el proxy del front, `orm_models.py` (sin SQL ni
columnas), `index.html` y la CSS (el pie ya es flex: el botón cabe sin
estilos nuevos).

## 4. api: filas y libro

### 4.1 `application/incidencias_registro.py` (application, puro salvo el caso)

```python
@dataclass(frozen=True)
class FilaIncidencia:
    obra_cod: str; obra_nombre: str; trabajador: str; vinculado: str
    destino: str; tipo: str; can: float | None; hora: str; partida: str
    parte: str; motivo: str; confirmada: str      # "Sí" | "No" | ""

def validar_cuerpo(cuerpo: Any) -> tuple[dict, set[str], set[str]]
    # R11: (pf, pisar, cero) o CuerpoExportInvalido; faltante o null = vacío.
def filas_incidencias(pf: dict, pisar: set[str], cero: set[str],
                      nombres: Mapping[int, str],
                      incidencias: Mapping[int, Incidencia]
                      ) -> list[FilaIncidencia]
    # R12-R16, sin E/S. Un ayudante por bloque (_de_obra, _de_accion,
    # _de_vinculado, _de_conflicto, _de_incidencias, _de_rachas,
    # _de_cierres, _de_no_coincide, _de_sobrante), en el orden de R13.

class IncidenciasDelRegistro:
    def ejecutar(self, uow: UnitOfWork, anio: int, mes: int, cuerpo: Any
                 ) -> tuple[Periodo, list[FilaIncidencia]]
        # validar_cuerpo ANTES de abrir nada; luego _periodo_o_error (404),
        # uow.trabajadores.listar_para_periodo (ide → nombre) y
        # uow.incidencias.de_periodo (id → Incidencia). Sin commit (R10).
```

Textos de Motivo (texto plano; el % en español, «55 %», «33,33 %»):

- Sobrecarga: «ya tiene X % (H1 a %, …), se añade Y % y sumaría Z %, W % por
  encima de la jornada» (`suma_existente`, `contexto`, `suma_total`, `exceso`,
  escala 0-1).
- Pisar: «se edita la línea N (H a %, fec F)[; quedan a 0: …]» (`edita_ide`;
  sin él, el menor `ide` de `lineas`; `a_cero_ides`), como el modal.
- Sin partida: «se escribiría sin partida de imputación».
- Incidencia: «<letra> <nombre> del D al D: <motivos>».
- No coincide: «<motivo>: <código> dd/mm · parte P · línea N; …».

Son el equivalente en Python de `rotuloConflicto` y compañía, no una copia de
su HTML: si el modal cambia de texto, el Excel no se rompe (§7).

Columnas por bloque (lo que no se nombra, vacío): Obra/Nombre obra de
`obra.codigo`/`obra.nombre` (sobrantes y «No coincide»: `obra_cod` si lo
traen); Destino de `destino` (`postventa` → «Postventa», `obra` → «Obra»);
Cód. hora de `hora_codigo` (sobrante: `hora`; incidencia y cierre: `codigo`);
Partida de `partida_cod` (omitida: `partida_no_valida` si la trae; sobrante:
`partida_cod` o «sin partida»); Parte de `parte_cod`.

### 4.2 `infrastructure/excel/incidencias_registro.py` (infrastructure)

```python
class OpenpyxlIncidenciasExporter:
    def exportar(self, periodo: Periodo, filas: list[FilaIncidencia]) -> bytes
```

Hoja «Incidencias» (R17-R19). Reutiliza `_titulo_y_cabecera` y el estilo de
cabecera de `exporter.py` (importados, sin cambiarlos) y el nombre del mes
(`_mes`). Anchos: 10, 34, 30, 16, 10, 22, 9, 10, 14, 12, 70, 11. «%»:
`float(can)` con `0%` o `0.00%` (entera si `round(can*100, 2)` lo es). Sin
filas: «Sin incidencias» en `A3`. Autofiltro `A2:L<última>`, paneles en `A3`,
horizontal y ajustado a ancho como `_rematar`.

## 5. api: la ruta

```python
@router.post("/periodos/{anio}/{mes}/registro/incidencias.xlsx", tags=["export"])
def exportar_incidencias(anio: int, mes: int, contenedor: Cont,
                         usuario: Usuario, payload: Any = Body(default=None),
                         empresa: EmpresaQ = None) -> Response
```

`_filtro(contenedor, empresa)`; `with contenedor.uow() as uow:`
`IncidenciasDelRegistro().ejecutar(uow, anio, mes, payload)`; libro con
`contenedor.exporter_incidencias.exportar`; nombre con
`cargar_config()["export"]["nombre_fichero_incidencias"].format(anio=…,
mes=…, empresa=filtro.empresa)`; `Response` con el `media_type` y el
`Content-Disposition` de `exportar`. **No toca** `contenedor.registro_sigrid`
ni el cliente del transfer (R10). El cuerpo es `Any` y se valida a mano
(R11) para responder `{"error": …}` con 422, como las demás rutas, y no el
`detail` de FastAPI.

## 6. front (`app.js`)

- `pintarModalPreflight`: el pie pasa a `<button class="btn secondary"
  id="btn-exportar-incidencias">Exportar incidencias (Excel)</button>` +
  «Cancelar» + «Registrar» (R1), y su `click` llama a `exportarIncidencias`.
- `const CLAVES_PF_OBRA = [...]` y `pfParaExportar(pf)` (pura, R3): copia
  superficial con solo esas claves; `sobrantes` solo si vienen.
- `async function exportarIncidencias()` (R2, R4-R8): si
  `registro.analizando.size`, `toast("Espera a que termine de analizar la
  obra", true)` y vuelve; botón a «Exportando…» y desactivado; lee las
  casillas marcadas como `registroEjecutar` (sin cambiarlas); llama a
  `descargarExcel`; `toast(err.message, true)` si falla; `finally` restaura
  el botón. No toca `registro.pf`, `registro.pisar`, `registro.cero`, ni
  `#btn-ejecutar-registro`, ni llama a `cerrarModal`.
- `async function descargarExcel(ruta, cuerpo)`: `fetch("/api/v1" +
  conEmpresa(ruta), {method: "POST", headers JSON, body})`; red caída →
  `Error` con `status` 0; no 2xx → `Error` con el `error` del JSON o «Error
  HTTP N»; bien → `blob()`, nombre de `Content-Disposition` (`filename="…"`)
  o `incidencias_registro.xlsx`, un `<a download>` temporal con
  `URL.createObjectURL`, `click()` y `URL.revokeObjectURL`. No reutiliza
  `api()`, que espera JSON.

## 7. Riesgos

- **Datos personales.** El libro lleva nombres y, en «Incidencia no se
  escribe», el tipo de ausencia (p. ej. una baja) de trabajadores con nombre.
  Es lo mismo que el usuario ya ve en el modal y en el cuadrante, para los
  mismos usuarios (Easy Auth + grupo): no abre acceso nuevo. Pero el fichero
  sale del sistema: lo que circule ya no lo controla la app. A favor de D2 (a)
  frente a (b): solo las incidencias `CI*` con problema, no todas.
- **El cuerpo lo manda el navegador**: se valida (R11) y no se confía en él
  para nada más que pintar; la api no escribe con él. Un `pf` manipulado solo
  produce un Excel falso para quien lo manipuló.
- **Tamaño del cuerpo**: un mes entero (56 obras) con el catálogo de partidas
  podía pesar varios MB; el recorte de R3 lo quita. Sin tope propio.
- **Dos textos del mismo hecho** (modal en JS, Excel en Python): pueden
  divergir en la redacción; los datos (tipo, %, parte, motivo del transfer)
  son los mismos. Aceptado frente a mandar HTML o lógica al front (D5).
- **Un tipo nuevo del transfer** (un `motivo` de conflicto o una `accion`
  desconocidos): el conflicto sale como «Confirmar» con su `motivo`; una
  acción desconocida no es incidencia (R12 solo nombra `omitir`).
- **Es la previsualización**: el libro lo dice en el título (R17). Lo que pase
  al escribir (obras que fallan, pendientes) no está: es F-073.

## 8. Alternativas descartadas

- **Relanzar el preflight en la api** (D6 b): minutos, lee Sigrid, puede no
  coincidir con lo que se ve y escribe en PostgreSQL.
- **Guardar el último preflight en la api** (D6 c): estado en memoria de una
  réplica, se pierde al reiniciar y mezcla usuarios.
- **Generar el fichero en el front** (D5 c): xlsx exige una librería de front
  nueva (prohibida sin decisión, `CONVENTIONS.md`); CSV no es lo pedido.
- **El front arma las filas y la api solo pinta** (D5 b): la selección de qué
  es incidencia viviría en `app.js`.
- **Botón también al terminar** (D1 b): obliga a no cerrar el modal tras
  registrar y a rehacer el aviso final; con el corte del proxy (hotfix del
  2026-11-11) no hay resultado que exportar; y lo escrito y lo omitido de cada
  registro es el informe completo de F-073.

## 9. Frontera

**¿Cruza la frontera del proyecto? Sí, solo en el contrato documentado**: la
api gana `POST /api/v1/periodos/{anio}/{mes}/registro/incidencias.xlsx`,
interna y **solo para el front**, como `completar` (F-029). Se documenta en
`docs/INTEGRACION.md` §5 y, en la misma feature, en
`azure-apps/dedicacion.md` (`git -C C:\Users\pgris\PycharmProjects\azure-apps
pull --rebase` antes; commit aparte; conflicto ⇒ PARA y `blocked`; push del
humano). No cambian el contrato del transfer, las variables de entorno, la
base, los recursos de Azure ni nada de Sigrid. La clave nueva de
`config.yaml` es un fichero versionado, no una variable.

## 10. Decisiones

| Decisión | Opciones | Recomendado | Decidido |
|---|---|---|---|
| D1 Dónde está el botón | (a) solo en el modal de hoy, la previsualización: exporta lo que enseña en ese momento; lo que pasa al escribir queda para el informe de F-073; (b) además al terminar: el modal no se cierra tras «Registrar», enseña el resultado (omitidas, pendientes, obras que fallan, sobrantes no puestas a 0) y su botón; cambia el cierre y el aviso de hoy, y tras un corte del proxy no hay nada que exportar; (c) solo al terminar | (a) | |
| D2 Qué es «incidencia» | (a) lo que pide atención: obras con error, omitidas, avisos, conflictos por confirmar, incidencias `CI*` que no se escriben, cierres de racha por confirmar o que no se hacen, avisos de rachas, «No coincide con Sigrid» y sobrantes (R12); (b) lo de (a) y además todas las incidencias `CI*` del modal (vacaciones, bajas…) con lo que se hará; (c) solo omitidas y avisos | (a) | |
| D3 Lo que se escribe sin problemas | (a) no va: solo incidencias (lo escrito es el informe completo de F-073); (b) una segunda hoja «Se escribirá» con todas las acciones | (a) | |
| D4 Columnas | (a) las 12 de R17: Obra, Nombre obra, Trabajador, Vinculado, Destino, Tipo, %, Cód. hora, Partida, Parte, Motivo, Confirmada; (b) cuatro: Obra, Trabajador o vinculado, Tipo, Motivo | (a) | |
| D5 Quién genera el Excel | (a) la api con openpyxl: clasifica y pinta; el front solo manda lo que tiene y baja el fichero; (b) el front arma las filas y la api solo pinta; (c) el front genera el fichero (librería xlsx nueva o CSV) | (a) | |
| D6 De dónde salen los datos | (a) de lo que el modal ya tiene (`registro.pf` y las casillas), en el cuerpo; la api no llama al transfer ni a Sigrid ni repite el preflight, y solo lee de PostgreSQL los nombres y las incidencias del mes; (b) la api repite el preflight; (c) la api guarda el último preflight | (a) | |
| D7 Nombre y título | (a) `incidencias_registro_{anio}{mes:02d}_emp{empresa}.xlsx` (en `config.yaml`, como el export) y el título de R17, sin hora; (b) con fecha y hora en el nombre (hora de Madrid: zona horaria en el contenedor) | (a) | |
