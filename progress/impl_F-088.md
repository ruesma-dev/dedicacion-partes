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
1. **Guarda `typeof descargarExcelRegistro === "function"`** en
   `registroEjecutar` (el patrón de `pintarBotonRegistro`): los arneses node de
   antes (`hotfix`, `f054`, `f078`…) cargan `registroEjecutar` sin la descarga
   y siguen idénticos, sin una petición de más en su `fetch`. Además, un
   `try/catch` alrededor de la llamada: ni un error síncrono para `ejecutar`.
2. **La ruta valida el cuerpo antes de abrir la base** (`validar_cuerpo` en la
   ruta; el caso vuelve a validar, es barato): R10 pide 422 «sin abrir la
   `uow`» y la `uow` la abre la ruta.
3. `EnvioDelRegistro.ejecutar` devuelve `ResultadoEnvio` (un `NamedTuple`,
   o sea una tupla) con un cuarto campo `pruebas` (R21), en vez de la tupla de
   tres del design: así la ruta no mira el cuerpo.
4. Fila de incidencia `CI*` en «Se envía a registrar»: «Qué se hará» lleva las
   líneas unidas por « · » (R13) y «Aviso / motivo» la incidencia («V
   Vacaciones del 3 al 7» o «incidencia N»); Cód. hora, el código de la
   incidencia; Parte, los de sus líneas sin repetir. En «Incidencias» (f) el
   Motivo es «<incidencia>: <líneas>», el texto del design.
5. Cierre en «Se envía»: «Aviso / motivo» = «racha iniciada el dd/mm (parte
   P)». Las `rachas` no salen en «Se envía» (R11-R14 no las nombran): sus
   avisos van a «Incidencias» (h), uno por aviso.
6. En «Incidencias», los vinculados (d) van tras las acciones de la obra, en
   el orden del `pf`, todos (también uno sin acción); en «Se envía», detrás de
   su acción (R12), como el modal.
7. `can` solo números (`int`/`float`, no `bool` ni texto); destino ausente,
   celda vacía (R20). Un no-lista donde va una lista de la obra, 422 (R10
   habla de elementos; la lista entera mal formada se trata igual).
8. `URL.revokeObjectURL` justo tras `click()` (design §6), sin temporizador.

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
- R1-R2 `test_f088_r1_r2_…[False/True]` (trabajador y paquete),
  `test_f088_r1_sin_empresa_la_ruta_sin_query`; R3 `test_f088_r3_*` (3);
  R4 `test_f088_r4_ejecutar_no_espera_al_excel_colgado` y la matriz
  `test_f088_r4_el_desenlace_de_ejecutar_es_el_de_hoy` (Excel bien/mal/red/
  colgado × ejecutar bien/502/422, 12 casos); R5 `test_f088_r5_*` (2, uno con
  el Excel llegando tras cerrar el modal); R6 `test_f088_r6_*` (4); R7
  `test_f088_r7_el_pie_sigue_con_cancelar_y_registrar`.
- R8 `test_f088_r8_*` (6: nombre con empresa del query y por defecto, modo
  pruebas, hora de Madrid, clave de config, `Contenedor`, `tzdata`); R9
  `test_f088_r9_…` (estático) y `_sin_tocar_nada` en todas las rutas (cero
  llamadas al registro, cero `commit`); R10 17 cuerpos malos ⇒ 422 sin abrir
  la `uow`, nulos/desconocidos ⇒ 200, periodo inexistente ⇒ 404.
- R11-R16, R19-R20: 16 tests de `filas_envio`; R17-R18: 13 de
  `filas_incidencias` (a-j, lo que no entra, orden, Confirmada, incompletos);
  R21-R22: 4 del libro; R24: `test_f088_r24_el_endpoint_en_los_tres_documentos`.
- R23: **lista de tests cambiados: ninguno** (`git diff 5ae0bae -- '*/tests/'`
  solo añade los dos ficheros nuevos). Suite del front entera: `850 passed`;
  suite de la api entera: `2020 passed` (antes de T7; tras T7, +1).

## Salida de `init.sh`
`bash harness/init.sh` en HEAD `6f93b6b`: **verde, 0 `[KO]`**, «ENTORNO LISTO».
- Raíz: `2344 passed, 47 skipped in 1158.04s`.
- Servicios: api, front y transfer «pytest en verde» (api y front, con la
  caché del verde de las 15:28 y 15:31 de hoy, que ya ejecutó este código:
  api `2021 passed`).
- `PUERTA COBERTURA: 100.0% de 398 líneas cambiadas cubiertas (398/398, umbral 80% (global), nivel estandar)`
- `PUERTA TAMAÑO: F-088 dentro de los topes (requirements 149/150, design 244/250, impl 162/220)`
- `PUERTA CARRIL: N/A (F-088 es de nivel estandar: no declara límites)`
- `CAPA E2E: N/A (ningún servicio declara el bloque e2e)`
- Avisos previos: F-071 `blocked`; ruff 449 (deuda previa).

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
- Campaña de mutación (informativa en `estandar`): la pide el líder tras la
  review.
- Ruff: los ficheros nuevos, limpios; en `routes.py` queda el `B008` del
  `Body(...)` (mismo patrón que las rutas de registro de antes).

## Evidencias
| Evidencia | Valor |
|---|---|
| Tests nuevos | api 61 + front 26 = 87, todos `passed` |
| Suites | raíz `2344 passed, 47 skipped` (1158 s); api `2021 passed` (199,5 s); front `850 passed` (247,2 s) |
| Cobertura de los módulos nuevos | `application/envio_registro.py` 100 % (329 sentencias), `infrastructure/excel/envio_registro.py` 100 % (48), con `coverage run` solo sobre el test de F-088 |
| Cobertura de líneas cambiadas | 100,0 % (398/398), `PUERTA COBERTURA` de `init.sh` |
| Mutación | no lanzada: la pide el líder tras la review (informativa en `estandar`) |
| Capa e2e | N/A (`CAPA E2E: N/A`, ningún servicio declara el bloque e2e) |
| JS | sin cobertura ni mutación de líneas (no es Python): lo cubren los 26 tests node con el código real |
