# F-088 · Informe del implementer (`estandar`)

Spec aprobada el 2026-12-10 (D1-D7 en la (a)). Rama
`feature/F-088-incidencias-registro-excel` (worktree `porcentajes-f088`).

## Hecho
- **api**: `POST /api/v1/periodos/{a}/{m}/registro/enviado.xlsx` devuelve un
  libro con «Incidencias» y «Se envía a registrar», armado con lo que manda
  el modal (`preflight` recortado, `pisar_claves`, `cero_claves`). Nombre
  `registro_sigrid_AAAAMM_empN_AAAAMMDD-HHMMSS.xlsx`, hora de Madrid
  (`zoneinfo` + `tzdata`). Solo lee periodo, trabajadores e incidencias del
  mes; ni transfer, ni Sigrid, ni registro, ni `commit` (R9).
- **front**: `registroEjecutar` lanza la petición del Excel justo antes de
  `ejecutar` y sin `await`; la descarga llega sola (`<a download>` temporal);
  si falla, `toast` de R6. `ejecutar` sale con el mismo cuerpo de hoy.

## Ficheros
- Nuevos: `services/dedicacion-api/application/envio_registro.py` (filas,
  validación, caso de uso), `services/dedicacion-api/infrastructure/excel/envio_registro.py`
  (libro), `services/dedicacion-api/tests/test_f088_envio_registro.py` (61
  tests), `services/dedicacion-front/tests/test_f088_excel_al_registrar.py` (26).
- Tocados: `routes.py` (ruta y `_ahora_madrid`), `deps.py`
  (`exporter_registro` con defecto), `app.py` (`CuerpoExportInvalido` → 422),
  `domain/errors.py`, `config/config.yaml` (`export.nombre_fichero_registro`),
  `requirements.txt` (`tzdata>=2024.1`; ya estaba en el venv, 2026.6),
  `static/js/app.js` (`CLAVES_PF_OBRA`, `pfParaExportar`,
  `descargarExcelRegistro`, `descargarExcel`, 11 líneas en `registroEjecutar`),
  `docs/ARCHITECTURE.md`, `docs/INTEGRACION.md` §5, README de la api.
- `azure-apps/dedicacion.md` §5: commit **`9528210`** en `azure-apps` (pull
  --rebase limpio antes: «up to date»), **sin push**.
- Commits: `0fd64b3` T1, `7b2a453` T2, `becde3a` T3, `8fa6c8f` T4, `2affd76`
  T5-T6 (juntas: comparten fichero de tests y arnés), `ce370f6` T7-T8.

## Decisiones de diseño
1. Guarda `typeof descargarExcelRegistro === "function"` y `try/catch` en
   `registroEjecutar` (patrón de `pintarBotonRegistro`): los arneses node de
   antes siguen idénticos y ni un error síncrono para `ejecutar`.
2. La ruta valida el cuerpo antes de abrir la base (R10: 422 sin `uow`).
3. `EnvioDelRegistro.ejecutar` devuelve `ResultadoEnvio` (`NamedTuple`) con
   un cuarto campo `pruebas` (R21): la ruta no mira el cuerpo.
4. `CI*` en «Se envía»: «Qué se hará» = líneas por « · », «Aviso / motivo» =
   la incidencia, Cód. hora = su código, Parte = las de sus líneas sin repetir.
   En «Incidencias» (f), «<incidencia>: <líneas>».
5. Cierre en «Se envía»: «racha iniciada el dd/mm (parte P)»; los avisos de
   `rachas` solo en «Incidencias» (h), uno por aviso.
6. Vinculados: en «Incidencias» (d) tras las acciones de la obra; en «Se
   envía», detrás de su acción (R12), como el modal.
7. `can` solo `int`/`float`; destino ausente, vacío; una lista de la obra que
   no es lista, 422. `URL.revokeObjectURL` justo tras `click()`.

## Fase RED (trazas reales)
T1 — `.venv/Scripts/python -m pytest tests/test_f088_envio_registro.py -k "r11 or r12 or r13 or r14 or r15 or r16 or r19 or r20" -q`:
```
tests\test_f088_envio_registro.py:23: in <module>
    from application.envio_registro import (
E   ModuleNotFoundError: No module named 'application.envio_registro'
1 error in 0.62s
```
Verde tras implementar: `16 passed in 0.66s`.

T2 — mismo comando con `-k "r17 or r18"` (con `filas_incidencias` devolviendo `[]`):
```
>       [f] = _inc(pf, pisar=["1"], cero=["1"])
E       ValueError: not enough values to unpack (expected 1, got 0)
FAILED tests/test_f088_envio_registro.py::test_f088_r17_a_obra_con_error - Va...
FAILED …::test_f088_r17_e_conflictos_por_motivo
FAILED …::test_f088_r17_i_j_no_coincide_y_sobrantes_al_final_y_el_orden
10 failed, 2 passed, 17 deselected in 1.56s
```
(los 2 que pasaban: columnas en orden y «nada que avisar», que esperan `[]`).
Verde: `29 passed`.

T3 — `-k "r21 or r22"`:
```
>       from infrastructure.excel.envio_registro import OpenpyxlRegistroExporter
E       ModuleNotFoundError: No module named 'infrastructure.excel.envio_registro'
4 failed, 29 deselected in 2.00s
```
Verde: `33 passed`.

T4 — `-k "r8 or r9 or r10"` (resumen de los `E` con `grep | sort | uniq -c`):
```
     22 E  AttributeError: <module 'interface_adapters.api.routes' …> has no attribute '_ahora_madrid'
      1 E  AttributeError: module 'interface_adapters.api.routes' has no attribute 'exportar_envio'
      1 E  KeyError: 'exporter_registro'
      1 E  KeyError: 'nombre_fichero_registro'
      1 E  AssertionError: assert 'tzdata>=2024.1' in '# requirements.txt\nfastapi>=0.115…'
5 failed, 33 deselected, 1 warning, 22 errors in 9.70s
```
Verde: `60 passed` (archivo entero).

T5-T6 — `.venv/Scripts/python -m pytest tests/test_f088_excel_al_registrar.py -q` (front):
```
E       AssertionError: no existe la constante CLAVES_PF_OBRA en app.js
E       AssertionError: assert ['ejecutar'] == ['excel', 'ejecutar']
E         At index 0 diff: 'ejecutar' != 'excel'
25 failed, 1 passed in 8.78s
```
(el que pasaba es R7, «el pie sigue igual»: requisito de no cambiar.) Verde:
`26 passed in 6.36s`.

## Tests por requisito
- R1-R7 (front, 26): `r1_r2_…`, `r3_*`, `r4_*` (matriz de desenlaces, 12),
  `r5_*`, `r6_*`, `r7_el_pie…`. R8 `r8_*` (6); R9 `r9_…` y `_sin_tocar_nada`
  en todas las rutas; R10 cuerpos malos y tipos raros ⇒ 422 sin `uow`,
  nulos/desconocidos/`{}` ⇒ 200, periodo inexistente ⇒ 404.
- R11-R16, R19-R20 sobre `filas_envio`; R17-R18 sobre `filas_incidencias`
  (a-j, lo que no entra, orden, Confirmada, Parte); R21-R22 el libro; R24
  los tres documentos.
- R23: **tests cambiados de otras features: ninguno** (`git diff 8974e7c --
  '*/tests/'` solo toca los dos ficheros nuevos de F-088).

## Salida de `init.sh`
Ronda 3, `bash harness/init.sh` en `793ef59` y de nuevo en `b783b38` (con
los tests de la campaña): **verde, 0 `[KO]`**. En `b783b38`: raíz `2344
passed, 47 skipped in 2984.58s`; api `2032 passed in 421.34s`;
front y transfer en verde (caché). `PUERTA COBERTURA: 100.0% de 415 líneas
cambiadas cubiertas (415/415, umbral 80% (global), nivel estandar)`; `PUERTA
TAMAÑO` dentro; `PUERTA CARRIL: N/A`; `CAPA E2E: N/A`. Avisos previos: F-071
`blocked`, ruff 460 (deuda previa). Rondas 1 y 2: verde (la 2, salvo la
PUERTA TAMAÑO de `requirements.md`, que compactó el líder).

## Verificaciones MANUAL pendientes
T9 (M1, humano), local y en modo pruebas, pasos exactos en `tasks.md` T9:
registrar con una casilla marcada ⇒ en segundos aparece
`registro_sigrid_AAAAMM_empN_<fecha-hora>.xlsx` en Descargas sin pulsar nada;
las dos hojas cuadran con el modal; el aviso final del registro, el de
siempre. Anotar si el navegador pide permiso de descargas automáticas
(riesgo de design §7). Resultado en `progress/manual_F-088.md`.

## Fuera del alcance / pendiente
- Lo realmente escrito en Sigrid, la copia en la nube y el segundo plano:
  F-073.
- Push de la rama y de `azure-apps` (`9528210`): del humano.
- Ruff: los ficheros nuevos, limpios; en `routes.py` queda el `B008` del
  `Body(...)` (mismo patrón que las rutas de registro de antes). Dos líneas
  de 80-81 caracteres en `envio_registro.py` (139 y 621), no señaladas por
  la review: sin tocar.

## Ronda 2 (tras la review 1, CHANGES_REQUESTED)
Commits: `14c3d64` T12, `73c1141` T13, `b80b2f3` T14 (tareas nuevas en
`tasks.md`). Solo cambian `application/envio_registro.py` y el test de F-088;
ningún otro test (R23). Los cambios 2 y 3 de la review los hizo el líder.
- **T12 (cambio 1).** Dobles con lo que **publica** el adaptador del transfer:
  `_accion` con `clave`, `_linea_inc` solo `CLAVES_INCIDENCIA` (+`fec_antes`
  en `editar`, +`ajena`), `_cierre` sin `_CIERRE_PRIVADO`, `_conflicto` sin
  `vinculado` nulo. Importar el transfer no es viable (mismos paquetes
  `application`/`domain`/`interface_adapters`, otro intérprete; F-062 lo une
  por contrato JSON): el test **lee con `ast`** sus constantes y los campos de
  `AccionLinea`, `AccionVinculado`, `AccionIncidencia`, `Conflicto`,
  `ParteDestino` y `CierreRacha`; el filtro (3 líneas) es copia fiel. Si la
  forma cambia, falla `test_f088_r20_los_dobles_tienen_la_forma_que_publica_el_transfer`.
  `envio_registro.py` deja de leer `recurso_ide` y `destino` de las `CI*`:
  Trabajador vacío si la incidencia es ajena al mes y Destino vacío, en las dos
  hojas (`r13_incidencias_agrupadas…`, `r17_f…` con la ajena 778).
- **T13 (enmienda de R16).** «Parte» de cada acción de trabajador = los `cod`
  de `obra.partes`, sin repetir, por « · » (`_partes_obra`); los vinculados,
  su `parte_cod`. Se toma literal: también entra el parte de postventa de la
  obra si viene en `partes` (el test lo fija: `PT/0001 · PV/0002`).
- **T14 (observación 3).** Barato: `validar_cuerpo` ensaya las dos hojas sin
  nombres ni incidencias del mes (no cambian qué se lee del `pf`) antes de
  abrir la `uow`; un `TypeError`/`AttributeError` es `CuerpoExportInvalido`
  (422). Seis casos: `registros: 5`, `id: [1]`, `avisos: 3`, `clave: ["x"]`
  en un cierre, `recurso_ide` objeto, `a_cero_ides: 7`.
- **Observaciones 2 y 4:** sin código. La 2 (anotar navegador y permiso; si
  no descarga, sospechar el `revokeObjectURL` inmediato) está en la MANUAL
  M1 de `current.md`. La 4 (la ruta no recibe `usuario`): no se usa en el
  libro; meterlo sería código muerto.

RED de ronda 2 (`.venv/Scripts/python -m pytest tests/test_f088_envio_registro.py -q -k …`):
- T12, con `_linea_inc` devolviendo el `asdict` viejo (el doble de la ronda 1)
  y `-k "r13_incidencias_agrupadas or forma_que_publica"`:
```
E       AssertionError: assert 'BETA PRUEBA DOS' == ''
E       AssertionError: assert ['id', 'rol',...', 'ano', ...] == ['id', 'rol',...'paride', ...]
E         At index 4 diff: 'recurso_ide' != 'hora_codigo'
2 failed, 60 deselected, 1 warning in 8.78s
```
  Es el verde falso de la ronda 1: con el doble publicado, el código viejo ya
  daba vacío; quitar las lecturas muertas no cambia el verde (62 passed).
- T13, `-k "r16 or forma_que_publica"`:
```
E         At index 0 diff: ('0101', '', '') != ('0101', '', 'PT/0001 · PV/0002')
1 failed, 3 passed, 59 deselected, 1 warning in 4.78s
```
- T14, `-k tipos_raros`: los 6 en rojo, `E` agrupados: `TypeError` ×6
  (`argument of type 'int' is not iterable`, `unhashable type: 'list'` ×2,
  `'int' object is not iterable` ×2, `unhashable type: 'dict'`);
  `6 failed, 63 deselected, 1 warning in 11.27s`.
Verde: archivo entero `69 passed`.

## Ronda 3 (tras la review 2, APPROVED)
Commits `033741f` T15, `793ef59` T16, `8493a63` (tests de la campaña),
`e1b9d40` (informe de mutación). Producción: solo `envio_registro.py`.
- **T15 (enmienda de R16 en R18, «Sí, también ahí»).** `_fila_accion` recibe
  la Parte: `_partes_obra(o)` para las acciones de trabajador; los vinculados,
  su `parte_cod` (sin cambio). RED con los dobles publicados (`_accion`,
  `_vinculado`, `_parte`), `-k r18_parte`:
```
E         At index 0 diff: ('0101', 'Omitida', '', '') != ('0101', 'Omitida', '', 'PT/0001 · PV/0002')
FAILED tests/test_f088_envio_registro.py::test_f088_r18_parte_de_las_acciones_desde_obra_partes
1 failed, 69 deselected in 37.88s
```
  Verde: archivo entero `70 passed`.
- **T16 (observación 1).** La llamada a `FilaIncidencia` de «Incidencia no se
  escribe», partida en dos líneas como las demás; `70 passed`.
- **Campaña** (abajo): los supervivientes 1 y 2 eran huecos reales; dos tests
  nuevos los matan, reproducido a mano con cada mutante aplicado (422 ≠ 200;
  «55, %»). El 3, equivalente. Detalle en `progress/mutacion_F-088.md`.

## Evidencias
| Evidencia | Valor |
|---|---|
| Tests nuevos | api 72 + front 26 = 98, todos `passed` |
| Suites | ronda 3: raíz `2344 passed, 47 skipped` (2984,6 s, máquina cargada); api `2032 passed` (421,3 s, en `b783b38`); front `850 passed` (sin cambios) |
| Cobertura de líneas cambiadas | 100,0 % (415/415), `PUERTA COBERTURA` de `init.sh` |
| Mutación (informativa) | `python -m harness.mutacion --feature F-088` en `793ef59`: 212 generados, 124 candidatos (uno por línea), 20 evaluados (semilla 20260820): **17 muertos, 3 supervivientes, 0 timeouts**, 1764,9 s, 4 workers. Supervivientes: 2 huecos cerrados con test (`8493a63`), 1 equivalente. Ficheros sin mutantes (`errors.py`, `deps.py`, `routes.py`): declarados |
| Capa e2e | N/A (`CAPA E2E: N/A`) |
| JS | sin cobertura ni mutación de líneas (no es Python): lo cubren los 26 tests node con el código real |
