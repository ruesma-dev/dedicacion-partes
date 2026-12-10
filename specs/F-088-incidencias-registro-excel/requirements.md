# F-088 · Exportar a Excel las incidencias desde el modal «Registrar en Sigrid»

Rigor **`estandar`** (design §0). Petición del humano del 2026-12-10 («que las
incidencias al registrar se puedan exportar a un Excel con un botón en el
momento desde el modal»), separada de F-073 («separa f88»). Toca **api y
front**; ni el transfer ni Sigrid (design §1). Requisitos escritos con la (a)
de cada decisión D1-D7 (design §10), que están **abiertas**: si el humano
elige otra opción, la spec se rehace antes de implementar. Cada requisito
lleva su `[Dn]` cuando depende de una.

## 0. Glosario

- **Modal**: la ventana «Registrar en Sigrid» de hoy (`pintarModalPreflight`),
  la previsualización del preflight. Se cierra al pulsar «Registrar»: después
  solo queda un aviso con los recuentos.
- **`pf`**: la respuesta del preflight que pinta el modal (`registro.pf`, con
  las obras que se vuelven a analizar al cambiar una partida ya unidas, F-050).
- **Casillas**: las `.chk-pisar` (conflictos y cierres de racha) y `.chk-cero`
  (sobrantes) del modal, marcadas o no **en el momento de pulsar**.
- **Incidencia del registro** `[D2]`: lo del modal que pide atención (R12). No
  confundir con las incidencias `CI*` del cuadrante
  (`ARCHITECTURE.md#regla-incidencia`): de esas solo entran las que no se
  escriben.

## 1. Front: el botón (`services/dedicacion-front/static/js/app.js`)

- **R1.** `[D1]` El pie del modal debe llevar, a la izquierda de «Cancelar», el
  botón «Exportar incidencias (Excel)» (`#btn-exportar-incidencias`, clase
  `btn secondary`). (capa: unit)
- **R2.** `[D5, D6]` CUANDO el usuario pulsa el botón, el front debe hacer UNA
  sola petición, `POST /api/v1/periodos/{anio}/{mes}/registro/incidencias.xlsx`
  con la `empresa` por query (`conEmpresa`, como el resto) y el cuerpo
  `{preflight, pisar_claves, cero_claves}`: `preflight`, el `pf` recortado
  (R3); las dos listas, los `value` de las casillas `.chk-pisar` y `.chk-cero`
  marcadas en ese momento. (capa: unit)
- **R3.** El recorte (`pfParaExportar`, función pura) debe conservar de la raíz
  solo `obras` y `sobrantes`, y de cada obra solo `obra`, `ok`, `error`,
  `acciones`, `vinculados`, `conflictos`, `incidencias`, `rachas`,
  `cierres_racha` y `no_coincide`, con sus valores intactos; lo demás (p. ej.
  `partidas_obra` y `partidas_postventa`, el catálogo de la obra) no viaja. No
  modifica el `pf` del modal. (capa: unit)
- **R4.** **Requisito duro.** Pulsar el botón NUNCA debe pedir
  `registro/preflight` ni `registro/ejecutar`, ni cerrar el modal, ni cambiar
  las casillas, `registro.pf` ni el botón «Registrar». (capa: unit)
- **R5.** CUANDO la respuesta llega bien, el front debe descargar el fichero
  recibido con el nombre de su `Content-Disposition` (sin él,
  `incidencias_registro.xlsx`), sin salir de la página. (capa: unit)
- **R6.** MIENTRAS la petición está en vuelo, el botón debe estar desactivado y
  decir «Exportando…»; al terminar, bien o mal, vuelve a «Exportar incidencias
  (Excel)» y activo. (capa: unit)
- **R7.** SI la respuesta no es 2xx o la red falla, ENTONCES el front debe
  enseñar el aviso de error de siempre (`toast(mensaje, true)`) con el `error`
  del cuerpo JSON o, sin él, «Error HTTP N» (fallo de red: su mensaje), sin
  descargar nada y con el modal abierto. (capa: unit)
- **R8.** MIENTRAS se vuelve a analizar alguna obra (`registro.analizando` no
  vacío, F-050), pulsar el botón no debe pedir nada y debe avisar «Espera a
  que termine de analizar la obra». (capa: unit)

## 2. api: el endpoint (`interface_adapters/api/routes.py`)

- **R9.** `[D7]` CUANDO recibe `POST /api/v1/periodos/{anio}/{mes}/registro/
  incidencias.xlsx` con un cuerpo válido, la api debe responder 200 con el
  libro (`application/vnd.openxmlformats-officedocument.spreadsheetml.sheet`)
  y `Content-Disposition: attachment; filename="<nombre>"`, con el nombre de
  `export.nombre_fichero_incidencias` de `config/config.yaml` formateado con
  `anio`, `mes` y la `empresa` del filtro (la del selector o la por defecto,
  como `export.xlsx`). (capa: unit)
- **R10.** **Requisito duro.** `[D6]` El endpoint no debe llamar al transfer,
  ni a `sigrid-api`, ni a `RegistroSigrid` (ni `preflight` ni `ejecutar`), ni
  escribir en PostgreSQL (ningún `commit`): solo lee el periodo, los
  trabajadores del mes y sus incidencias para poner nombres (R14). (capa: unit)
- **R11.** SI el cuerpo no es un objeto, no trae `preflight`, `preflight` no es
  un objeto, `preflight.obras` no es una lista, alguna obra o algún elemento
  de sus listas no es un objeto, `sobrantes` viene y no es una lista de
  objetos, o `pisar_claves` / `cero_claves` vienen y no son listas de textos,
  ENTONCES 422 con `error` y sin libro. Las claves desconocidas se ignoran; una
  que falta, o `null`, cuenta como vacía. Periodo inexistente: 404, como
  `export.xlsx`. (capa: unit)

## 3. Qué filas lleva (`application/incidencias_registro.py`) `[D2, D3]`

- **R12.** El sistema debe sacar una fila por cada uno de estos elementos del
  `pf`, y por nada más (ni lo que se escribe sin aviso ni lo ya registrado,
  D3), con este «Tipo»:
  - a. obra con `ok` falso: «Error de la obra», con su `error`;
  - b. acción con `accion` `omitir`: «Omitida», con su `motivo` y, en
    Partida, su `partida_no_valida` si la trae;
  - c. acción `escribir` con `aviso`: «Aviso», con el aviso;
  - d. vinculado (de `vinculados`) `omitir`: «Omitida»; `escribir` con `aviso`:
    «Aviso»; los dos con la columna Vinculado;
  - e. conflicto: «Sin partida», «Sobrecarga» o «Pisar» según su `motivo` (sin
    `motivo`, «Pisar»; otro, «Confirmar» con el `motivo` tal cual), con
    Confirmada;
  - f. incidencia `CI*` (las líneas de `incidencias`, agrupadas por `id` como
    en el modal) con alguna línea `omitir`: «Incidencia no se escribe», una
    fila por `id`, con los `motivo` de esas líneas unidos por « · »;
  - g. cierre de racha `escribir` con `requiere_confirmar`: «Cierre de racha
    por confirmar», con Confirmada; con `accion` distinta de `escribir`,
    `ya_registrado` y `pendiente`: «Cierre de racha no se hace», con su
    `motivo`;
  - h. cada aviso de una racha (`rachas[].avisos`): «Aviso de racha»;
  - i. `no_coincide` con alguna línea: «No coincide con Sigrid», con su
    `motivo` y sus líneas (código, día, parte e `ide`);
  - j. sobrante `confirmable`: «Sobrante en Sigrid», con Confirmada; no
    confirmable: «Sobrante en Sigrid» con su `motivo`. (capa: unit)
- **R13.** Las filas deben ir en el orden del modal: obra a obra en el orden
  del `pf` (su error; cada acción seguida de sus vinculados; conflictos;
  incidencias; avisos de rachas; cierres), después «No coincide con Sigrid»
  y al final las sobrantes. (capa: unit)
- **R14.** Quién: acción, vinculado y conflicto, por su `nombre` (el vinculado,
  además, `tipo_res` o `tipo` y `cod` en Vinculado; el conflicto de un
  vinculado, su `vinculado.tipo` y `vinculado.cod`); lo demás, por
  `recurso_ide` (en un sobrante de vinculado, `vinculado.titular_ide`) con los
  trabajadores del mes, y si no está, «recurso N». La incidencia, por su `id`
  con las incidencias del mes (letra, nombre y «del D al D» delante del
  motivo); si no está, «incidencia N». (capa: unit)
- **R15.** Confirmada debe ser «Sí» si la `clave` del elemento está en
  `pisar_claves` (conflictos y cierres) o en `cero_claves` (sobrantes) y «No»
  si no; en las filas sin casilla, vacía. (capa: unit)
- **R16.** Un elemento con claves que faltan o vienen `null` no debe romper el
  libro: sus celdas quedan vacías. Los dobles de los tests llevan la forma
  serializada real del transfer (`asdict`), con las opcionales a `null` o `[]`
  (`docs/CONVENTIONS.md`, Tests). (capa: unit)

## 4. El libro (`infrastructure/excel/incidencias_registro.py`) `[D4, D7]`

- **R17.** Una sola hoja «Incidencias»: fila 1, el título «INCIDENCIAS DEL
  REGISTRO · <Mes Año> · antes de registrar: aún no se ha escrito nada en
  Sigrid»; fila 2, la cabecera «Obra», «Nombre obra», «Trabajador»,
  «Vinculado», «Destino», «Tipo», «%», «Cód. hora», «Partida», «Parte»,
  «Motivo», «Confirmada»; desde la 3, una fila por incidencia. (capa: unit)
- **R18.** Formato: «%» como fracción (`can`, o la suma de `nuevas[].can` en un
  conflicto) con `0%` si es entera y `0.00%` si no; Destino «Obra» o
  «Postventa» (vacío si el elemento no lo trae); Motivo con ajuste de texto;
  cabecera con el estilo del export (`exporter.py`), autofiltro de `A2` a la
  última fila de la `L` y paneles fijos en `A3`. (capa: unit)
- **R19.** SI no hay ninguna incidencia, ENTONCES la fila 3 debe decir «Sin
  incidencias» en la columna A, con el título y la cabecera de siempre.
  (capa: unit)

## 5. Lo que no cambia y la documentación

- **R20.** El preflight, `ejecutar`, `export.xlsx`, el resto del modal y el
  transfer deben comportarse como antes: ningún test anterior cambia (lista
  CERRADA, tasks). (capa: unit)
- **R21.** `docs/ARCHITECTURE.md` (endpoints, `excel/` y la ventana «Registrar
  en Sigrid»), `docs/INTEGRACION.md` §5 y la tabla de endpoints de
  `services/dedicacion-api/README.md` deben nombrar el endpoint nuevo y decir
  que no escribe ni llama al transfer. (capa: unit)
