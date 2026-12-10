# F-088 · Excel automático de lo que se manda a registrar en Sigrid

Rigor **`estandar`** (design §0). Petición del humano del 2026-12-10, separada
de F-073 («separa f88») y **cambiada el mismo día**: «en lugar de botón, que
descargue el excel automáticamente en la carpeta descargas, en el momento de
registrar» y «además exporta todo lo que ha registrado, no solo incidencias,
sino el resultado de lo que se manda a registrar para poder revisar luego».
Toca **api y front**; ni el transfer ni Sigrid (design §1). D1 **decidida**
en la (a) por el humano el 2026-12-10 («a»: se descarga al pulsar
«Registrar», sin esperar al resultado). D2-D7 **aprobadas** en la
(a) por el humano el 2026-12-10 («ok a la spec»; design §10).

## 0. Glosario

- **Modal**: la ventana «Registrar en Sigrid» (`pintarModalPreflight`), la
  previsualización del preflight; al pulsar «Registrar», `registroEjecutar`
  pide `registro/ejecutar`, la cierra y enseña un aviso con recuentos.
- **`pf`**: la respuesta del preflight que pinta el modal (`registro.pf`, con
  las obras vueltas a analizar al cambiar una partida ya unidas, F-050).
- **Casillas**: `.chk-pisar` (conflictos y cierres de racha) y `.chk-cero`
  (sobrantes), marcadas al pulsar «Registrar»: lo que viaja a `ejecutar`.
- **Incidencia del registro**: lo del modal que pide atención (R17). No
  confundir con las `CI*` del cuadrante (vacaciones, bajas), que van en R13.

## 1. Front: la descarga al registrar (`app.js`, `registroEjecutar`)

- **R1.** `[D1]` CUANDO el usuario pulsa «Registrar» en el modal (del paquete o
  de un trabajador), el front debe lanzar UNA petición `POST /api/v1/periodos/
  {anio}/{mes}/registro/enviado.xlsx` (con `empresa` por query, `conEmpresa`)
  **justo antes** de pedir `registro/ejecutar` y **sin esperarla**. (capa: unit)
- **R2.** El cuerpo debe ser `{preflight, pisar_claves, cero_claves}`:
  `preflight`, el `pf` recortado (R3); `pisar_claves`, las mismas que viajan a
  `ejecutar`; `cero_claves`, las `clave` de las sobrantes que viajan en
  `sobrantes_a_cero`. Las casillas se leen una sola vez. (capa: unit)
- **R3.** El recorte (`pfParaExportar`, puro) debe conservar de la raíz solo
  `obras` y `sobrantes`, y de cada obra solo `obra`, `ok`, `error`,
  `forzada_pruebas`, `obra_destino`, `partes`, `acciones`, `vinculados`,
  `conflictos`, `incidencias`, `rachas`, `cierres_racha` y `no_coincide`,
  intactas; lo demás (`partidas_obra`…) no viaja; `registro.pf` no cambia. (capa: unit)
- **R4.** **Requisito duro.** `ejecutar` debe salir con el mismo cuerpo que hoy
  y sin esperar al Excel, y su desenlace (cierre del modal, aviso final, corte
  del proxy del hotfix del 2026-11-11, error) debe ser el de hoy, haya ido el
  Excel bien, mal o siga en vuelo. La exportación no pide `registro/preflight`
  ni otro `registro/ejecutar`. (capa: unit)
- **R5.** CUANDO llega la respuesta del Excel, el front debe descargar el
  fichero con el nombre de su `Content-Disposition` (sin él,
  `registro_sigrid.xlsx`), sin salir de la página, aunque el modal ya esté
  cerrado y sin pulsar nada más. (capa: unit)
- **R6.** SI la respuesta del Excel no es 2xx o la red falla, ENTONCES el front
  debe avisar con `toast("No se pudo descargar el Excel del registro:
  <motivo>", true)` (el `error` del JSON, «Error HTTP N» o el del fallo de
  red), sin tocar el registro. (capa: unit)
- **R7.** `[D1]` Sin botón nuevo: el pie sigue «Cancelar» y «Registrar». (capa: unit)

## 2. api: el endpoint (`interface_adapters/api/routes.py`)

- **R8.** `[D7]` CUANDO recibe `POST …/registro/enviado.xlsx` con un cuerpo
  válido, la api debe responder 200 con el libro (`application/vnd.openxml
  formats-officedocument.spreadsheetml.sheet`) y `Content-Disposition:
  attachment; filename="<nombre>"`: `export.nombre_fichero_registro` de
  `config.yaml` con `anio`, `mes`, la `empresa` del filtro (como
  `export.xlsx`) y `momento`, la fecha y hora de Madrid al recibirla
  (`AAAAMMDD-HHMMSS`). (capa: unit)
- **R9.** **Requisito duro.** `[D6]` El endpoint no debe llamar al transfer, ni a
  `sigrid-api`, ni a `RegistroSigrid` (ni `preflight` ni `ejecutar`), ni
  escribir en PostgreSQL (ningún `commit`): solo lee el periodo, los
  trabajadores del mes y sus incidencias para poner nombres (R19). (capa: unit)
- **R10.** SI el cuerpo no es un objeto, no trae `preflight`, `preflight` o una
  obra no es un objeto, `preflight.obras` no es una lista, un elemento de sus
  listas no es un objeto, `sobrantes` no es una lista de objetos, o
  `pisar_claves` / `cero_claves` no son listas de textos, ENTONCES 422 con
  `error` y sin libro. Claves desconocidas se ignoran; una que falta, o `null`,
  cuenta como vacía. Periodo inexistente: 404. (capa: unit)

## 3. Hoja «Se envía a registrar» (`application/envio_registro.py`) `[D2, D3]`

- **R11.** Por obra, en el orden del `pf`: con `ok` falso, una fila «Error de la
  obra: no se registra» con su `error`; si no, una fila por acción con «Qué se
  hará» «Se escribe» (`escribir`), «Se omite» (`omitir`) o «Ya registrada»
  (`ya_registrado`); otra `accion`, tal cual. (capa: unit)
- **R12.** Detrás de cada acción, sus vinculados (los de `vinculados` con su
  `registro_id`), con el mismo «Qué se hará» y la columna Vinculado. (capa: unit)
- **R13.** Tras las acciones de la obra, una fila por incidencia `CI*` (líneas
  de `incidencias` agrupadas por `id`, como el modal) con lo de cada línea
  unido por « · » («inicio V 03/10: se escribe en el parte P», «fin CIZ 07/10:
  ya registrada»…), y una por cierre de racha («se cierra el dd/mm», «ya
  cerrada el dd/mm», «no se cierra: <motivo>»). (capa: unit)
- **R14.** Al final, una fila por sobrante: «Se pone a 0» si su `clave` está en
  `cero_claves`; «No se toca» si es `confirmable` y no está; «No se puede
  poner a 0» con su `motivo` si no es `confirmable`. (capa: unit)
- **R15.** Columna Confirmación: en una acción cuyo `registro_id` está en los
  `registros` de un conflicto de su obra (trabajador: conflicto sin
  `vinculado`; vinculado: con su mismo `tipo` y `cod`), «<Tipo>: confirmada»
  si su `clave` está en `pisar_claves` y «<Tipo>: sin confirmar» si no (Tipo de
  R17 e), varias unidas por « · »; en un cierre con `requiere_confirmar`, lo
  mismo con «Cierre». El resto, vacía. (capa: unit)
- **R16.** Columnas: «Obra», «Nombre obra», «Trabajador», «Vinculado»,
  «Destino», «Qué se hará», «%», «Cód. hora», «Partida», «Origen de la
  partida» (`partida_origen`), «Parte», «Aviso / motivo» (`aviso` o
  `motivo`), «Confirmación». (capa: unit)
  **Enmienda del 2026-12-10** (humano, tras la review 1: «Rellenar desde la
  obra»): en las filas de acciones de trabajador, que no traen el parte,
  «Parte» se rellena con los `cod` de `obra.partes` de su obra, sin repetir y
  unidos por « · ». Destino de las `CI*` y Trabajador de una incidencia ajena
  al mes se quedan vacíos cuando el transfer no los manda («Dejarlas vacías»).

## 4. Hoja «Incidencias» (`application/envio_registro.py`)

- **R17.** Una fila por cada uno de estos elementos, y por nada más: a. obra con
  `ok` falso, «Error de la obra»; b. acción `omitir`, «Omitida» (Partida:
  `partida_no_valida` si la trae); c. acción `escribir` con `aviso`, «Aviso»;
  d. vinculado `omitir`, «Omitida», o `escribir` con `aviso`, «Aviso»; e.
  conflicto, «Sin partida», «Sobrecarga» o «Pisar» por su `motivo` (sin él,
  «Pisar»; otro, «Confirmar»); f. incidencia `CI*` con alguna línea `omitir`,
  «Incidencia no se escribe», una por `id`; g. cierre `escribir` con
  `requiere_confirmar`, «Cierre de racha por confirmar», o con `accion` que no
  es `escribir`, `ya_registrado` ni `pendiente`, «Cierre de racha no se hace»;
  h. aviso de una racha, «Aviso de racha»; i. `no_coincide` con líneas, «No
  coincide con Sigrid» (sus líneas en Motivo); j. sobrante, «Sobrante en
  Sigrid». Orden: obra a obra como el `pf`; «No coincide» y sobrantes al
  final. (capa: unit)
- **R18.** Columnas: «Obra», «Nombre obra», «Trabajador», «Vinculado»,
  «Destino», «Tipo», «%», «Cód. hora», «Partida», «Parte», «Motivo»,
  «Confirmada»: «Sí»/«No» según `pisar_claves` (e, g) o `cero_claves` (j),
  vacía en el resto. (capa: unit)

## 5. Comunes y el libro (`infrastructure/excel/envio_registro.py`)

- **R19.** Quién: acción, vinculado y conflicto por su `nombre` (vinculado:
  `tipo_res` o `tipo` y `cod` en Vinculado); lo demás por `recurso_ide`
  (sobrante de vinculado: `vinculado.titular_ide`) con los trabajadores del
  mes, o «recurso N»; la incidencia por su `id` con las del mes (letra,
  nombre, «del D al D»), o «incidencia N». (capa: unit)
- **R20.** Un elemento con claves que faltan o `null` no rompe el libro: sus
  celdas quedan vacías. Los dobles llevan la forma serializada real del
  transfer (`asdict`, opcionales a `null` o `[]`; `CONVENTIONS.md`). (capa: unit)
- **R21.** `[D2, D7]` Dos hojas, «Incidencias» y «Se envía a registrar», en ese
  orden. Fila 1 de cada una: «<HOJA> · <Mes Año> · enviado a registrar el
  dd/mm/aaaa a las hh:mm (hora de Madrid): lo pedido, no el resultado en
  Sigrid», y «· MODO PRUEBAS» detrás si alguna obra trae `forzada_pruebas`.
  Fila 2, la cabecera; desde la 3, los datos. (capa: unit)
- **R22.** «%» como fracción (`can`; en un conflicto, la suma de
  `nuevas[].can`) con `0%` si es entera y `0.00%` si no; Destino «Obra» o
  «Postventa»; las columnas de motivo con ajuste de texto; cabecera con el
  estilo de `exporter.py`, autofiltro de `A2` a la última fila y columna,
  paneles en `A3`. Hoja vacía: «Sin incidencias» o «Nada que registrar» en
  `A3`. (capa: unit)

## 6. Lo que no cambia y la documentación

- **R23.** El preflight, `ejecutar` (api y transfer), `export.xlsx` y el resto
  del modal, como antes: ningún test anterior cambia (tasks). (capa: unit)
- **R24.** `docs/ARCHITECTURE.md`, `docs/INTEGRACION.md` §5 y el README de la
  api deben nombrar el endpoint y decir que no escribe ni llama al transfer. (capa: unit)
