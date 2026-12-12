<!-- progress/current.md -->
# Trabajo en curso

**F-084 EN REVISIÓN (`in_review`) desde el 2026-12-12**: partida propuesta = la última del parte anterior; casado exacto y después fonético, solo `res`; abreviaturas, empates y gastos de viaje. Spec aprobada por el humano el 2026-12-12 («ok»), D1-D14 decididas (design §8); ese día añadió `test_f068_r11_lotes_de_recursos` a la lista de R20 («ok»). Rama `feature/F-084-casado-partida-por-nombre`, copia de trabajo `../porcentajes-f088` (reutilizada). Rigor `critico`; toca el transfer y dos tablas de rótulos (api y front); el método `viaje` se documenta en `docs/INTEGRACION.md` y en `azure-apps/dedicacion.md` (la spec decía que no hacía falta; corregido en la review). T1-T10 y T13 hechas (`progress/impl_F-084.md`, `progress/mutacion_F-084.md`); el líder añadió a R8 el desempate por `ide`, que ya está en el código. **Review principal APROBADA el 2026-12-12** en la pasada 2 (`progress/review_F-084.md`; la 1.ª pidió el documento del método `viaje` y dos tests, T14 y T15, sin tocar producción). MANUAL M1-M2 HECHAS por el líder, cumplen (457 de 466, `progress/manual_F-084.md`). **Falta:** review de evidencias (lanzada el 2026-12-12) y PARADA 2. Lo del humano, en «⚠».

**F-090 CERRADA (`done`) el 2026-12-11, SIN DESPLEGAR** (OK del humano a la PARADA 2: «ok»; resumen en `progress/history.md`). Spec aprobada ese día («a», D1 = (a): la postventa va en F-091, `pending`); reviews principal y de evidencias APROBADAS; mutación sin supervivientes; MANUAL T8 hecha por el líder, cumple. **Queda del humano:** push de `dev` y de `azure-apps` (`49cdd0e`, `7badbb9`), desplegar solo el transfer (`.\d.local.ps1 transfer`) **antes de registrar diciembre**, y T9 (en «⚠»): en el parte de delegación, cada obra seguida (delegado y sus auxiliares) y al final, sin meterse entre otra obra ni en meses anteriores. Orden aprobado por el humano («ok»); causa y datos en `progress/explore_F-090.md`. Solo el transfer, rigor `critico`. **Spec escrita el 2026-12-11** (`specs/F-090-orden-parte-delegacion/`, 19 requisitos, aprobada): un cambio de una condición en `_posiciones_fase_t`. **D1** (el mismo defecto en el parte de postventa y en los cierres de racha) va aparte, en **F-091** (`pending`, dada de alta en esta rama). Comandos de la prueba MANUAL en `progress/manual_F-090.md` (escribe en la 0404: OK expreso). Debe estar desplegada antes de registrar diciembre. Rama `feature/F-090-orden-parte-delegacion`, copia de trabajo `../porcentajes-f088`.

**F-077 APARCADA el 2026-12-11 por el humano** («la feature de km quiero verla con negocio»): terminada, revisada y con la prueba en local hecha en su rama (`feature/F-077-importes-en-euros-por-persona`, worktree `../porcentajes-f077`); le falta el OK a la PARADA 2. Aquí, en `dev`, sigue `todo`. No se integra ni se despliega sin ese OK.

**F-089 CERRADA (`done`) y DESPLEGADA el 2026-12-11** (api `r20261211-1147`, revisión `ca-dedicacion-api--r20261211114656`, `Healthy` y 100 % del tráfico; push de `dev` y despliegue lanzados por el humano, comprobado por el líder) (OK del humano a la PARADA 2: «ok»; resumen en `progress/history.md`). Solo la api: «Origen de la partida» y la Parte de cada trabajador en el Excel del registro. Sin prueba MANUAL ni `azure-apps`. Misma copia de trabajo que F-088 (`../porcentajes-f088`).

**F-088 CERRADA (`done`) el 2026-12-10 y DESPLEGADA el 2026-12-11** (api `r20261211-0955` y front `r20261211-0954`; revisiones `ca-dedicacion-api--r20261211095508` y `ca-dedicacion-front--r20261211095404`, `Healthy` y 100 % del tráfico; lanzado por el humano, comprobado por el líder; `dev` y `azure-apps` subidos) (OK del humano a la PARADA 2: «ok»; resumen en `progress/history.md`). **MANUAL M1 HECHA por el líder el 2026-12-11 sin escribir en Sigrid, cumple** (`progress/manual_F-088.md`; sin probar el aviso final de un registro que escribe). Sus dos hallazgos los corrige F-089. Worktree `../porcentajes-f088`, cuatro *junctions* sin versionar a los venv: quitarlas con `rmdir` antes de borrar el worktree.

**F-087 CERRADA (`done`) el 2026-12-10 y DESPLEGADA el mismo día** (api `r20261210-1006`, revisión `ca-dedicacion-api--r20261210100643`, `Healthy` y 100 % del tráfico; push de `dev` y despliegue lanzados por el humano, comprobado por el líder) (OK del humano a la PARADA 2: «ok»; resumen en `progress/history.md`). Solo la api: columna «Comentarios» en el Excel. Sin «Sincronizar Sigrid» (no cambia nada de Sigrid ni de la BBDD). Worktree `../porcentajes-f087`: cuatro *junctions* sin versionar a los venv; quitarlas con `rmdir` antes de borrar el worktree.

**F-085 SPEC APROBADA el 2026-12-09** («hazlo», D1-D6 en (a)): `spec_ready` en su rama `feature/F-085-casillas-vinculados-en-el-editor` (worktree `../porcentajes-f085`, commit `d337d6d`); aquí, en `dev`, sigue `todo` hasta integrar su rama. Se implementa después de F-077.

**F-073 REDEFINIDA el 2026-12-11 por el humano** (sigue `todo`, sin spec): el Excel del registro se completa con la comparativa de lo mandado contra lo que de verdad quedó escrito, releído en Sigrid (detalle y decisiones por cerrar en su entrada de `harness/features.json`). Lo ya desplegado de F-088 no cambia.

**F-070 CERRADA (`done`) y DESPLEGADA el 2026-12-04** (front `r20261204-1512`, `ca-dedicacion-front--r20261204151208`, `Healthy` y 100 % del tráfico, comprobado por el líder; lanzado por el humano) (OK del humano a la PARADA 2: «ok»; resumen en `progress/history.md`). Solo el front: bloque superior fijo y scroll solo en la zona de trabajadores. **MANUAL M1 HECHA por el humano el 2026-12-04, cumple** («funciona todo bien», `progress/manual_F-070.md`). **Queda del humano:** push de `dev` y de `azure-apps` (`eb3f4e8`) y Ctrl+F5 en producción. Worktree `../porcentajes-f070`: tres *junctions* sin versionar a los venv de la copia principal; quitarlas con `rmdir` antes de borrar el worktree.

**F-086 CERRADA (`done`) el 2026-12-06 y DESPLEGADA el 2026-12-07** (transfer `r20261207-0031`, api `r20261207-0034` y front `r20261207-0036`; revisiones `ca-dedicacion-transfer--r20261207003138`, `ca-dedicacion-api--r20261207003405` y `ca-dedicacion-front--r20261207003613`, `Healthy` y 100 % del tráfico, modo real; lanzado por el humano, comprobado por el líder; `azure-apps/dedicacion.md` `d8c5320`, pendiente de push del humano) (OK del humano a la PARADA 2: «ok»; M1 y M2 hechas por el líder a petición del humano, cumplen; resumen en `progress/history.md`). Solo el transfer: la lectura de líneas del mes con el parte de delegación en dos ramas, mismas filas y el tiempo de antes. Worktree `../porcentajes-f086` con *junctions* sin versionar a los venv; quitarlas con `rmdir` antes de borrar el worktree.

**F-053 CERRADA (`done`) el 2026-12-05 y DESPLEGADA el 2026-12-07** (transfer `r20261207-0031`, api `r20261207-0034` y front `r20261207-0036`; revisiones `ca-dedicacion-transfer--r20261207003138`, `ca-dedicacion-api--r20261207003405` y `ca-dedicacion-front--r20261207003613`, `Healthy` y 100 % del tráfico, modo real; lanzado por el humano, comprobado por el líder; `azure-apps/dedicacion.md` `d8c5320`, pendiente de push del humano) (OK del humano a la PARADA 2: «ok», con la aceptación de los 4 equivalentes; resumen en `progress/history.md`). Sobre todo el transfer (rótulo en api y front): los delegados van al parte de delegación del año de GG. **Queda del humano:** MANUAL M4 y M5 (en «⚠»; M1-M3 hechas por el líder, M6 cerrada por el humano el 2026-12-09) y el aviso a `partes`. T18 hecha (`d8c5320`). Worktree `../porcentajes-f053` con *junctions* sin versionar a los venv; quitarlas con `rmdir` antes de borrar el worktree.

**F-079 CERRADA (`done`) el 2026-12-03 y DESPLEGADA el mismo día** (transfer `r20261203-1728`, `ca-dedicacion-transfer--r20261203172822`, `Healthy` y 100 % del tráfico; lanzado por el humano, comprobado por el líder el 2026-12-04; tag en `azure-apps` `eb3f4e8`) (OK del humano a la PARADA 2 y **aceptación escrita de los 7 supervivientes de la herramienta y de E3, E5 y E6 como equivalentes**: «ok acepto mutantes», 2026-12-03). Solo el transfer: lo insertado va en bloques por persona; ninguna `pos` existente cambia. Reviews principal y de evidencias APROBADAS (`progress/review_F-079.md`, `progress/review_evidencias_F-079.md`). `azure-apps/dedicacion.md` `5090748` (cabecera «pendiente de desplegar»; pendiente de push del humano). **MANUAL T8 y T9 HECHAS el 2026-12-03 por el líder a petición del humano (modo pruebas, 0404, 05/2032; cumplen, `progress/manual_F-079.md`).** **Queda del humano:** T10 (mirar en la pantalla de Sigrid el parte PT32/00004; en «⚠»), push de `dev` (el humano subió `dev` y `azure-apps` el 2026-12-03; desde entonces `dev` lleva el alta de F-083 y estas pruebas) (el transfer ya está desplegado).
- **Hallazgos:** Sigrid enseña el parte por `hmores.pos`. Hoy el transfer inserta al final: titulares, incidencias y, en otra fase, vinculados. Administración ya reordenó a mano 312 de 898 líneas nuestras de octubre (10 de 37 partes), con las personas por orden alfabético.
- **Lo aprobado:** solo el transfer cambia, y el contrato no. Lo que inserta va en bloques por persona (titular, sus vinculados, sus incidencias), detrás de su ancla si ya está en el parte y cabe; si no, entero al final, personas por orden alfabético. Ninguna línea existente, nuestra o ajena, cambia de `pos`; idempotencia como hoy.
- **Decisiones D1-D8: DECIDIDAS el 2026-12-02**, la (a) en todas (design §9).
- **MANUAL T8 y T9 HECHAS (2026-12-03, líder, `progress/manual_F-079.md`); T10 pendiente del humano.** Lo que se pedía: en modo pruebas (obra `0404`, 05/2032), con transfer, api y front locales desde `porcentajes-f079` (`python main.py` desde la carpeta de cada servicio). Antes de nada `curl -s http://localhost:8006/health` debe dar `"modo_pruebas": true` y obra `0404` (si no, PARA). Antes y después de cada paso, en Git Bash: `cd services/dedicacion-transfer && .venv/Scripts/python prueba_escritura_porcentajes.py estado --ano 2032 --mes 5` (solo lectura). Pasos exactos y lo esperado: `specs/F-079-orden-por-persona-en-sigrid/tasks.md` T8 (parte vacío), T9 (vinculado nuevo de una persona ya registrada) y T10 (la pantalla de Sigrid sigue la `pos`; si no, PARA). Resultado en `progress/manual_F-079.md`.
- **`azure-apps` (T12):** nada que subir aún; al desplegar el transfer, el líder refresca `dedicacion.md` desde `docs/INTEGRACION.md` en commit aparte (pull --rebase antes; push del humano).
- **`init.sh`:** el rojo del 2026-11-30 (`test_f059_r9`, sensible a la carga) no se repitió: verde el 2026-12-02 en HEAD `1e2e2f1`.

**F-046 DESPLEGADA el 2026-11-30** (cerrada el 2026-11-28; api `r20261130-0948` y front `r20261130-0949`, `Healthy` y 100 % del tráfico; variable `USUARIOS_CIERRE_PERIODO` puesta por el humano antes de la api, 4 cuentas; las tres columnas de `periodo` añadidas al arrancar, visto en el log). Cerrar y reabrir el periodo solo para esas cuentas. `azure-apps` `76c5629` (desplegada) pendiente de push del humano. **Queda del humano:** M2 (un autorizado ve «Cerrar periodo» y otro usuario no, Ctrl+F5) y M1 local (opcional tras desplegar).

**F-078 DESPLEGADA el 2026-11-30** (cerrada el 2026-11-27; mismo despliegue que F-046: api `r20261130-0948` y front `r20261130-0949`). El botón «Registrar en Sigrid» registra el paquete (2+ seleccionados visibles o, con 0-1, todos los visibles). **Queda del humano:** MANUAL T9 (en «⚠»). `azure-apps` `76c5629` pendiente de push.

**F-071 BLOQUEADA el 2026-11-27 por decisión del humano** («vamos a dejar esta bloqueada, igual cambiamos a cegid el origen del dato»). Spec aprobada el mismo día (D2-D8 y D11-D14 en la (a)) en la rama `feature/F-071-trabajador-mes-parcial` (worktree `../porcentajes-f071`, con `dev` unido). Motivo: el origen de las fechas de alta y baja está en duda; Sesame solo las tiene en los contratos y en agosto no había ninguno cargado (revisión de la documentación oficial en `progress/explore_F-071_sesame_api.md` de esa rama). Si pasa a Cegid, D1 cambia y la spec se rehace (design §2-§3). **No se retoma sin que lo diga el humano**, aunque `blocked` vaya primero en el orden del protocolo; T1 (Sesame) queda en suspenso.

**F-081 CERRADA el 2026-11-26 y DESPLEGADA el 2026-11-27** (operaciones en las celdas numéricas). Solo el front, lanzado por el humano: `r20261127-0913` (`ca-dedicacion-front--r20261127091315`, 100 % del tráfico; el `app.js` servido lleva `evaluarExpresion`, comprobado por el líder). El primer despliegue (`r20261126-1744`) había salido de `dev` antes del merge, sin F-081 (error del líder). M1 (T11) hecha por el líder en producción el 2026-11-27: cumple, con dos observaciones no bloqueantes y la línea de prueba restaurada (`progress/manual_F-081.md`). `infra/imagenes.json` en `chore/despliegue-f081-20261127`, unido a `dev`. Nada pendiente de F-081 salvo push de `dev` (humano).

**F-080 CERRADA y DESPLEGADA el 2026-11-26** (la caja de obra, una por trabajador y repartida por %). Solo la api: `r20261126-1234` (`ca-dedicacion-api--r20261126123358`, `Healthy`, 100 % del tráfico, comprobado por el líder). M1 dio 4 cajas por obra con importe de un trabajador (PARADA; el humano desplegó igual); M4 cumple (`progress/manual_F-080.md`). `azure-apps/dedicacion.md` `38e57a3` y `07de20d` (pendiente de push del humano). **Pendiente:** teclear 400 € en la caja de ese trabajador, M3 en local y el aviso a `partes` (en «⚠»).

**F-076 CERRADA el 2026-11-24 y DESPLEGADA el mismo día** (OK del humano a la PARADA 2: «ok»; M1 hecha por el líder, cumple, `progress/manual_F-076.md`). Lanzado por el humano: api `r20261124-1826` (`Healthy`, 100 % del tráfico, comprobado por el líder, solo lectura); transfer y front sin cambios. Excel de octubre mirado en producción por el líder: cumple (`progress/manual_F-076.md`). Push de `dev` y `azure-apps` hecho por el humano el 2026-11-25.

**F-074 CERRADA el 2026-11-24 y DESPLEGADA el mismo día** (lanzado por el humano: api `r20261124-1616`, transfer `r20261124-1636` y front `r20261124-1637`, las tres `Healthy` con el 100 % del tráfico, comprobado por el líder, solo lectura; `imagenes.json` en `chore/despliegue-20261124`, unido a `dev`). `azure-apps/dedicacion.md` al día (`192b988` y `a1afdda`, subidos por el humano). **El «Sincronizar Sigrid» se había saltado** (último sync en los logs, el 2026-11-10): la postventa salía sin partida y no se habría registrado. Lo pulsó el líder el 2026-11-24 con el OK del humano; T18 hecha por el líder: cumple (`progress/manual_F-074.md`). MANUAL T15-T17 hechas por el líder el 2026-11-25 a petición del humano: cumplen (`progress/manual_F-074.md`). Nada pendiente de F-074.

**F-054 y F-069 DESPLEGADAS el 2026-11-21** (lanzado por el humano: transfer `r20261121-1743`, api `r20261121-1745` y front `r20261121-1749`, las tres `Healthy` con el 100 % del tráfico; «Producción, hoy»). T17 de F-069 y T20 de F-054 hechas: `azure-apps/dedicacion.md` al día (`0e33de3`, pendiente de push del humano). **Pendiente del humano:** Ctrl+F5 y mirar en producción las casillas de km y caja y «Sincronizar Sigrid»; transmitir el aviso a `partes` («⚠ Lo que espera al humano»); decidir qué se hace con lo que queda de pruebas en la 0404 (sección «F-054»). **Backlog reordenado el 2026-11-22** (petición del humano): las diez peticiones de negocio del 2026-11-22 en `todo` y por delante, con prioridad 1-10 en el orden de su lista (F-074, F-075, F-076, F-071, F-046, F-077, F-078, F-073, F-079, F-070); el resto, `pending` desde la 11, en su orden de antes. Respuestas del humano el mismo día: el punto 2 (observaciones) lo cubre F-069, sin alta («creo que sí»; la columna «Observaciones» del Excel, que seguía vacía por F-045 R21, la resuelve F-087 el 2026-12-09: pasa a «Comentarios» con los de la app); F-077 sí cambia lo desplegado de F-069 (D2 sustituida); «resto de» son las líneas agregadas «RESTO POSTVENTA» / «RESTO OBRAS» del Excel (F-045 D6): F-076 las quita y deja cada pestaña solo con lo suyo. F-074, cerrada (línea 4).

**F-054 CERRADA (`done`) el 2026-11-18 y unida a `dev`** (OK del humano al cierre: «ok»). Review 11 APROBADA; MANUAL T19 hecha en modo pruebas (0404, 2032-01; `progress/manual_F-054.md`): sobrantes a 0 en su sitio, mismo `ide`/`pos`, sin `DELETE`, preflight mediana 10,43 s ≤ 11,89 s. Resumen en `progress/history.md`. **Desplegada el 2026-11-21** con F-069; T20 hecha (`azure-apps` `0e33de3`). **Pendiente del humano:** el aviso a `partes` y qué se hace con lo que queda de pruebas en la 0404 (sección «F-054», abajo). **Deuda de entorno:** SQLAlchemy con techo `<2.1` en la api (`990e264`).

**ARNÉS 2026-11-13: actualizado de la 1.7.3 a la 1.10.1** (rama `chore/arnes-1.10.1`, «ok» del humano al plan). Instalador en modo `actualizar`: 70 nuevos, 26 arnés puro pisados con backup, y fusión a mano de los seis `adaptado` (`CLAUDE.md`, `CHECKPOINTS.md`, `harness/init.sh`, `docs/CONVENTIONS.md`, `.claude/settings.json`; `docs/referencia/README.md` sin cambios) sin perder lo del proyecto; quitado el hook `PostToolUse` (`| tail -5` escondía el código de salida). Decisión del humano: `rigor.json` tal cual (mutación informativa en `estandar`, `critico` muestreado, nivel `express`), sin `rigor.local.json`. `bash harness/init.sh` en verde (raíz 2319 passed / 47 skipped). Informe `progress/impl_chore_arnes_1.10.1.md`. F-054 la recogió al unirse a `dev` y F-069 al rebasarse sobre `dev` (2026-11-18). Pendiente del humano: `git -C …/porcentajes push origin dev`.

**HOTFIX 2026-11-11 `hotfix/registro-corte-proxy`: unido a `dev` (`b83482c`) y DESPLEGADO el 2026-11-11** (front `r20261111-1916`, junto con la api `r20261111-1915`, que lleva los hotfixes VP y `/propuestas`; transfer sin cambios en `r20261028-1914`). Si `registro/ejecutar` recibe 502/504 o falla la red: cierra el modal, aviso fijo «el registro sigue en curso… recargo en 60 s», registro bloqueado en sus tres entradas y recarga del mes registrado a los 60 s; otros errores, como antes, y el botón del modal ya no se queda en «Registrando…». 15 tests (RED 13/15), `init.sh` en verde en `dev`; informe `progress/impl_hotfix_registro_corte_proxy.md`. `azure-apps` `c1608f3` (nota de redespliegue, sin cambio de contrato). **Pendiente del humano:** comprobarlo en producción en el próximo registro grande.

**HOTFIX 2026-11-03 `hotfix/propuestas-subfilas`** («si, haz el hotfix A»): tras el hotfix VP las subfilas
salían «automática» aunque el transfer sí proponía (Lourdes García VP0065 → CI.03P.9 `parte_anterior`; David
Silva, todo con propuesta; 73/80 pares VP-obra). Causa (logs de la api): `GET …/propuestas` daba **500**
porque `PropuestasOut` no declaraba `subfilas` (F-044 R9) y `extra="forbid"` la rechazaba; el front lo trata
como «sin datos». Arreglo: `PropuestaSubfilaOut` y `subfilas` en `PropuestasOut`, ruta con
`response_model_exclude_unset` (sin subfilas, la respuesta de siempre); test
`tests/test_hotfix_propuestas_subfilas.py` (RED: 2 failed antes del arreglo). **Desplegado el 2026-11-11** (api
`r20261111-1915`). Además, altas en el backlog: **F-069** (importe mensual de caja y km con casilla:
44 de 45 VP tienen `pre` 0 en `KM` y el registro los omite, «sin importe mensual»; bloquea los km de
octubre) y **F-070** (cabecera fija al hacer scroll). Fuera del hotfix, para otra feature: subfilas en cola
como «buscando partida…» y aviso del front si `…/propuestas` falla.

**HOTFIX 2026-11-03 `hotfix/vinculados-incluye-vp`** (petición del humano al registrar el mes: «no esta
trayendo el recurso kms hechos (VPXXX)… hay que incluirlo. esto es un hotfix»; «los km son un recursos que
funciona exactamente igual que el resto de recursos asociados. se reparten porcentualmente»): F-044 D1b
revisada, `sync.vinculados.tipos_excluidos` de `[VP]` a `[]` en la api; test `test_f044_r1_config_versionada`
(RED antes del cambio) y `docs/ARCHITECTURE.md`. `bash harness/init.sh` en verde. Unido a `dev` el 2026-11-03.
**Desplegado el 2026-11-11** (la misma api `r20261111-1915`); si no se ha hecho, queda «Sincronizar Sigrid» para que los `VP` salgan como subfilas.
`azure-apps/dedicacion.md` (l. ~706) solo describe el efecto genérico de cambiar `tipos_excluidos`, sin su valor: no se toca. (F-054 se cerró y se unió a `dev` el 2026-11-18.)

Los dos hotfixes se trajeron de `dev` a la rama de F-054 el 2026-11-04 (merge de `dev`), para probar T18 y T19 con ellos.

**F-068** cerrada, desplegada y con su MANUAL hecha el 2026-10-28 (sección propia, abajo). **F-067** (casilla «Recursos vinculados» para
ver u ocultar sus subfilas en el cuadrante; solo front) **cerrada (`done`)
el 2026-10-28**: review 1 APROBADA (`8423a5a`), `bash harness/init.sh` en
verde; resumen en `progress/history.md`. **Desplegada el 2026-10-28** (solo el
front, `r20261028-1049`); **MANUAL hecha por el humano el 2026-10-28**
(«sale y funciona bien»). Sin
cambio de contrato: `azure-apps/dedicacion.md` no se toca. **F-065** (la ficha de incidencia activa a 0
se queda en su sitio por letra; solo front) **cerrada (`done`) el
2026-10-27**: review 1 APROBADA (`0f56ac8`), `bash harness/init.sh` en verde;
resumen en `progress/history.md`. **Desplegada el 2026-10-27** (solo el
front, `r20261027-1637`); pendiente su MANUAL («⚠ Lo que espera al humano», entrada F-065). **F-063** (filtrar trabajadores por tipo
de incidencia con fichas como las de estado; solo front) **cerrada (`done`)
el 2026-10-27**: review 1 APROBADA (`e035123`), `bash harness/init.sh` en
verde; resumen en `progress/history.md`. **Desplegada el 2026-10-27** (solo el
front, `r20261027-1202`); pendiente su MANUAL del navegador («⚠ Lo que espera al humano»). **F-044** (los porcentajes también a los
recursos vinculados) y **F-064** (su pisado, marcado por defecto en el modal)
**cerradas y DESPLEGADAS el 2026-10-27** (transfer `r20261027-0742`, api
`r20261027-0844`, front `r20261027-0846`; «Producción, hoy»). F-044 T23 hecha:
`azure-apps/dedicacion.md` al día (`29321e1`). **Pendiente del humano:**
(«Sincronizar Sigrid» ya hecho: el humano confirma el 2026-10-27 que
salen las subfilas de teléfono y demás, «esta bien»); la MANUAL de F-064 en el navegador, solo mirar y
Cancelar («⚠ Lo que espera al humano», manera B); el resto de T21 de F-044
(líneas ajenas hechas a mano —`OTEL` con `can = 0` y `OGAS` al 95 %— y la
validación de Administración); y los **avisos a `partes`** de F-062 y F-044
(«Riesgos para el humano» y «F-044 · spec aprobada», más abajo).
**Para retomar (sesión nueva):** `arnes-base` va 1 commit por delante de
su `origin/main` (`8de97cb`, encargo pendiente; push del humano: `git -C
../arnes-base push origin main`). Las dos propuestas de arnés de la
review 3 de F-054 no piden decisión nueva: ya tienen encargo en
`arnes-base` (mutantes que no compilan: `e7a172b`; campaña manual de C4
bis: `de161b4`). La automejora de la review 7 (que el reviewer reproduzca
las filas de una campaña manual sobre el SHA que declara la campaña, o sobre HEAD solo si el texto
original sigue igual) amplía ese mismo encargo `de161b4`: pendiente de añadirla allí, sin decisión nueva. Otras propuestas de arnés pendientes, en sus secciones:
F-061 (C4 bis para JS), «⚠ Lo que espera al humano» (trabajo del arnés
tras F-055) y «Hechos que no conviene volver a descubrir» (dos defectos de
`init.sh`). **Siguiente:** lo que diga la línea 1 (feature activa) y después el orden de `BACKLOG.md`.

## F-069 · CERRADA (2026-11-20) y DESPLEGADA (2026-11-21)

- Resumen completo en `progress/history.md`; MANUAL T16 en `progress/manual_F-069.md`; reviews en `progress/review_F-069.md`.
- **T17 HECHA el 2026-11-21**: el humano desplegó transfer → api → front y el líder dejó `azure-apps/dedicacion.md` al día (`0e33de3`, cabecera, §1, §5 y §7, con F-054), el aviso a `partes` en «⚠ Lo que espera al humano» y el apunte en la descripción de F-071 (`features.json`). Lo que pedía: `azure-apps/dedicacion.md` al día desde `docs/INTEGRACION.md` §5 y §7 (tabla `importe_vinculado` y columnas nuevas, `PUT …/periodos/{a}/{m}/trabajadores/{ide}/importes` con `revisado`, claves nuevas del contrato del transfer, `tex` sin marca en `existentes`, `tex_nuevo`/`tex_actualizadas` y el `UPDATE` de `tex` de D20, lectura de F-054 ampliada a las `porcentajes:vin:`), commit aparte en `azure-apps` con `git pull --rebase` antes; aviso a `partes` (el transfer cambia el `tex` de sus líneas ya registradas) y apunte para F-071 (design §10).
- Automejoras propuestas por los reviewers, a llevar al humano para `arnes-base`: contrastar «Pendiente del humano: desplegar…» con «Producción, hoy» (review 2); en RM7, un orden que solo dice el design se prueba igual (review 4); el paso destructivo de una MANUAL cita su salida real y su alcance (review 5).

## F-054 · CERRADA (2026-11-18) y DESPLEGADA (2026-11-21)

- Resumen completo en `progress/history.md`; MANUAL T10, T18 y T19 en `progress/manual_F-054.md`.
- **T20 HECHA el 2026-11-21** (desplegada con F-069; `azure-apps` `0e33de3`, también el `partida_cod` de las líneas VAR; aviso a `partes` en «⚠ Lo que espera al humano»). Lo que pedía: orden **transfer → api → front**; refrescar `azure-apps/dedicacion.md` desde `docs/INTEGRACION.md` (commit aparte en `azure-apps`, con `pull --rebase` antes) y avisar a `partes` de que el transfer pone a 0 líneas `M*` y de vinculados de los partes compartidos, sin borrarlas. Texto exacto en `specs/F-054-sync-trae-porcentajes/tasks.md`, T20.
- En la 0404 de pruebas quedan PT32/00001 (2032-01) con 415966-415967 sin marca, a 0, y los partes vacíos PT32/00002 y PT32/00003 (2032-03 y 2032-04); las tres `PRUEBA-PORC` de la T19 de F-054 (414543-414545) las borró el 2026-11-20 el `limpiar` de la T16 de F-069, que no se limita al mes. Quitar el resto (las dos sin marca y los partes vacíos) sigue siendo decisión del humano. En la BBDD local quedan los periodos 01, 03 y 04 de 2032.

## F-068 · CERRADA y DESPLEGADA (2026-10-28), MANUAL hecha

- **Spec:** `specs/F-068-propuesta-vinculado-como-titular/` (requirements
  R1-R23, design, tasks T1-T15). Enmienda de F-044 R15-R16 (anotada bajo su
  R16). Toca **transfer** (regla, lectura `historial_de_vinculados`, propuesta
  guardada con los métodos nuevos), **api** (`METODOS_PROPUESTA_VINCULADO` y
  `descripcion`/`tipo_res` del vinculado en el contrato) y **front** (rótulo
  `capitulo_ci4`). Evidencia, solo lectura y agregada:
  `progress/explore_F-068.md` (solo 5 obras con la cuenta repetida; el
  historial resuelve el 90-100 % de esos pares).
- **Decisiones CERRADAS por el humano el 2026-10-28** («a»: la A en las
  cinco, design §9): D1 capítulo CI.4 por número (`CI.04` = `CI.4`); D2
  historial solo en partidas `CI*`; D3 ventana del trabajador con el periodo
  incluido; D4 las propuestas `ci_tipo` ya guardadas se quedan; D5 con varias
  de su cuenta y ninguna que case por nombre, decide el CI.4.
- **MANUAL** T13 (solo lectura: selector y preflight del caso de la 0678) y
  T14 (despliegue y `azure-apps`).
- **Implementación (implementer, 2026-10-28):** T1-T12 hechas, un commit
  por tarea en la rama; informe en `progress/impl_F-068.md` (RED, desvíos,
  evidencias, mutación en `progress/mutacion_F-068.md` y
  `progress/mutacion_manual_F-068.md`). T13 hecha por el humano en
  producción y T14 hecha (`azure-apps` `bcc3f71`), el 2026-10-28.
- **Mutación:** Python, campaña final 54/53/**1 superviviente equivalente**
  (`registro_vinculados.py:202`, `True` → `False` con `elegida=None`, el
  nº 4 que el humano aceptó en F-044); rigor crítico pide 0, así que
  **aceptado como equivalente por el humano el 2026-10-28** («acepto como
  equivalente»). JS manual: 5/5 muertos.
- **Review 1 APROBADA** (`0762c25`), sin bloqueos. Observaciones recogidas
  (`3a66399`): O1 el visto bueno, dado; O2 al encargo RM5 de `arnes-base`
  (`e04abcf`); O3 frase de la api vieja en design §8 e `INTEGRACION.md`;
  O4 `MO/0601` en la MANUAL T13.

## F-062 · CERRADA y DESPLEGADA (2026-10-26): aviso a `partes` pendiente

Detalle de la implementación, las reviews y el MANUAL: `progress/history.md`,
`progress/impl_F-062.md`, `progress/review_F-062.md` y
`progress/manual_F-062.md` (secciones de F-062 retiradas de aquí al lanzar
la review de F-044). `azure-apps/dedicacion.md` `ff0acb4` y `64486fc`.

**Riesgos para el humano · aviso a `partes`** de F-062 (lo transmite el
humano; aquí no se toca `partes`): desde F-062 dedicación **mueve la `fec`**
de `CIZ` que no son suyos (también con `synckey partes:…`, sin cambiarla y
con guarda) para continuar una racha y la devuelve a su día si deja de
continuarla; **añade** `CIZ` en sus partes (el del inicio de la racha y,
para cerrarla, uno de M−1); y deja rachas **abiertas** a fin de mes, que el
papel de sv4 verá. Nunca borra. Su `partes.md` debería decirlo en su «qué
se rompe».

## F-044 · spec aprobada (2026-10-25); cerrada y desplegada el 2026-10-27

- **Spec:** `specs/F-044-recursos-vinculados/` (requirements 149 líneas,
  design 248, tasks T1-T24). Rigor `critico`; toca **api** (vínculo en el sync,
  subfilas, elegida, contrato, traza), **transfer** (propone, decide y escribe)
  y **front** (columna, subfilas, selector, modal). Evidencia de Sigrid, solo
  lectura y solo agregados, rondas 1 y 2: `progress/explore_F-044_sigrid.md`.
- **Vínculo:** campo extendido «Recurso Asociado» (`conext.cod = '5'`, `valn`
  = `res.ide` del principal). **Partida:** la hoja CI cuya cuenta tiene la
  subcuenta del vinculado; en postventa, VAR y `CP*`, la del titular.
- **Todas las decisiones cerradas** (design §9.1 y §9.2): D1, D2, D4 («es la
  a.»), D7 y D8 con sus citas; D1b, D3, D4b, D5, D6 y D9-D15 con la opción A
  («ok a todo»). D1b se aplica en el sync: `tipos_excluidos: [VP]` no se
  vincula y el preview lo cuenta (R3); con `pre` 0, omitido con motivo (R14).
- **Hecho el 2026-10-26:** `dev` (con F-062) unido a la rama, `in_progress`
  e implementer lanzado (ya terminado: F-044 cerrada); bloqueo antes de T7 resuelto («si a todo»); T1-T20, T22 y T24 hechas. T21 es MANUAL
  del humano en modo pruebas.
- **F-054:** trae solo las `M*` de trabajadores (por recurso, no por prefijo);
  los vinculados no son asignaciones. F-054 lo cerró con D18 = A
  (2026-10-29): de los vinculados no se traían % ni cantidades; desde F-069
  se trae su comentario (R32).
- **Riesgos:** `MESVE` empieza por `M` (R19 y sus tests); la columna nueva
  puede tocar tests del front (el implementer PARA y pide ampliar la lista
  cerrada); **F-062 toca `registro_pipeline.py`**: implementar F-044 sobre
  `dev` con F-062 ya unida.
- **Aviso a `partes`** (lo transmite el humano, no se toca `partes`): desde
  F-044 dedicación escribe y edita en los partes compartidos líneas de
  recursos no persona (`synckey porcentajes:vin:…`), sin borrar nunca.

## F-061 · decisiones del humano a los dos bloqueos del implementer

Bloqueada dos veces antes de escribir código; resueltas las dos (el
detalle de las opciones, en el historial de git de este fichero,
`9110c80` y `ecf6ed8`):

- **2026-10-22, «yes»:** cambio MÍNIMO de la aserción de
  `test_f030_catalogo.py::test_f030_r6_ruta_incidencias_activas_por_letra`
  (lista cerrada de tests ajenos: solo ese); empate por el ORDEN DE LAS
  ENTRADAS de `config.yaml` (B, AT, M, FJ, F, V, H); código y letra que
  empieza, justo detrás de «letra exacta»; errata medida con OSA.
- **2026-10-23, «continua» a la recomendada:** ese orden llega al front
  como campo `orden_busqueda` por incidencia en `GET /api/v1/incidencias`
  (posición en `config.yaml`, `null` sin entrada); la lista sigue por letra
  (F-030 R6 intacta). El cambio autorizado de `test_f030_r6_…` es añadir
  `"palabras"` y `"orden_busqueda"` a cada dict esperado, nada más.

## F-061 · CERRADA y DESPLEGADA (2026-10-23): MANUAL pendiente

- **Propuesta de la review para `arnes-base`** (pendiente de PARADA 1 con
  el humano, no aplicada): en `CHECKPOINTS.md` C4 bis, si la lógica vive en
  JS u otro lenguaje sin puerta de mutación, una mini-campaña manual
  documentada (original → mutado, resultado).

- **Desplegada el 2026-10-23** (api → front; ver «Producción, hoy»).
  `azure-apps/dedicacion.md` `47c7c3c` (cabecera, §5 y §7: `palabras` y
  `orden_busqueda` en `GET /incidencias`, orden api → front, editar la
  lista exige redesplegar la api).
- **MANUAL tras desplegar** (humano): Ctrl+F5 en el front; en la celda del
  % de una línea teclear `baj` ⇒ B, AT y M, con B arriba; `civ` ⇒ V;
  `vacasiones` ⇒ V; después «Sincronizar Sigrid» y comprobar que el
  desplegable sigue saliendo sin recargar la página.

**F-030** (incidencias en el cuadrante)
**cerrada (`done`) y desplegada el 2026-10-22** (permiso del humano, «3
si»; el script lo lanzó el humano, ver «Producción, hoy»);
`azure-apps/dedicacion.md` `3d5c80b`. El arnés era entonces la 1.7.3 (hoy, la 1.10.1).

**Pendiente del humano:** la comprobación de F-051 en producción (Ctrl+F5;
un registro con una línea `M*` al 0 % en el parte la edita en su sitio y el
modal lo avisa; un pisado dice «se edita la línea X (…) y se escribe N%»).
**Aviso a `partes`** (lo transmite el humano; aquí no se toca `partes`):
desde F-051 el transfer de dedicación **edita en su sitio** líneas `M*` de
los partes compartidos (también las que tengan `synckey partes:…`, sin
cambiarla) y no borra ninguna; su `partes.md` debería decirlo.
**F-030 en producción:** el sync ya se lanzó el 2026-10-27 (llena el catálogo de `auxhor`
que usa el desplegable de incidencias); queda comprobarla
(Ctrl+F5; texto en la celda del % ⇒ desplegable; registrar ⇒ el par
`CI*`/`CIZ` en el parte). **Aviso a `partes`** de F-030: dedicación escribe
líneas de incidencia `CI*`/`CIZ` (`can = 0`, `synckey porcentajes:inc:`) en
los mismos partes, no duplica las suyas y, si cambian los días, edita la
`fec` de las nuestras; nunca borra.

## F-030 · CERRADA y DESPLEGADA (2026-10-22)

- Review 3 **APROBADO** (`progress/review_F-030.md`); `init.sh` en verde;
  6.ª campaña de mutación con 0 supervivientes; cobertura 99,9 %. Resumen
  en `progress/history.md`; el detalle de la implementación, los bloqueos
  de T4 y T14 y el anexo R30, en `progress/impl_F-030.md`,
  `progress/impl_F-030_anexo.md` y `progress/spec_F-030.md`.
- **T20 hecha por el líder** en la 0404 con autorización del humano («1
  si»): cambio de días 5-9 → 6-12 sobre los mismos dos `ide`, ninguna línea
  nueva, `ya_registrado` y 0404 limpia (`progress/manual_F-030.md`).
- **El par a medias** (design §12) lo aceptó el humano el 2026-10-22
  («2ok»): sin D17.
- **Desplegada el 2026-10-22** (ver «Producción, hoy»);
  `azure-apps/dedicacion.md` `3d5c80b` (§1, §5 y §7: `auxhor`, el par
  `CI*`/`CIZ`, la edición de su `fec`, las tablas y los campos nuevos).

## F-051 · CERRADA y DESPLEGADA (2026-10-21)

**F-051** (pisar las líneas del parte
editándolas, nunca borrando) cerrada el 2026-10-21 y **desplegada el
2026-10-21** por el líder con permiso del humano («autorizo … despliegue de
f51»), transfer → api → front (ver «Producción, hoy»); T16 hecho
(`azure-apps/dedicacion.md` `223490c`).
Altas nuevas del 2026-10-21: **F-058** (un % que redondea a 0 no se
registra), **F-059** (% por días con el calendario de convenio) y **F-060**
(leer la bandeja de `partes`). El arnés era entonces la 1.7.3 (hoy, la 1.10.1).
## Producción, hoy

- **Desplegado el 2026-12-04 (lo último): F-070**, solo el front, lanzado por el humano con `infra/d.local.ps1 front`: `r20261204-1512` (`ca-dedicacion-front--r20261204151208`), `Healthy`, `RunningAtMaxScale` y 100 % del tráfico (comprobado por el líder, solo lectura). **El 2026-12-03: F-079**, solo el transfer: `r20261203-1728` (`ca-dedicacion-transfer--r20261203172822`), `Healthy` y 100 %. La api sigue en `r20261130-0948`.
- **Desplegado el 2026-11-26: F-080**, solo la api, lanzado por el humano con `infra/d.local.ps1 api`: `r20261126-1234` (`ca-dedicacion-api--r20261126123358`), `Healthy`, `RunningAtMaxScale` y 100 % del tráfico (comprobado por el líder, solo lectura). Transfer y front siguen en lo del 2026-11-21. Sin «Sincronizar Sigrid» (no hacía falta).
- **Desplegado el 2026-11-21: F-054 y F-069**, los tres servicios en orden, lanzado por el humano con `infra/d.local.ps1`: transfer `r20261121-1743` (`ca-dedicacion-transfer--r20261121174338`), api `r20261121-1745` (`ca-dedicacion-api--r20261121174510`) y front `r20261121-1749` (`ca-dedicacion-front--r20261121174904`); las tres `Healthy`, `RunningAtMaxScale` y con el 100 % del tráfico (comprobado por el líder, solo lectura). Código de `dev` `1d058c1` (`init.sh` en verde antes de desplegar). El transfer sigue en **modo real**: desde hoy pone a 0 las sobrantes que el usuario confirme (F-054) y cambia el `tex` de líneas ya registradas (F-069 D20). La api crea al arrancar `importe_vinculado` y las columnas nuevas. `infra/imagenes.json` al día en este commit (sus `digest` no los refresca el script: son los de antes). `azure-apps/dedicacion.md` al día (`0e33de3`). **Pendiente del humano:** Ctrl+F5 y mirarlo en producción.
- **Desplegado el 2026-11-11: hotfixes.** Api `r20261111-1915` (VP como vinculados y `/propuestas`) y front `r20261111-1916` (corte del proxy); transfer sin cambios, `r20261028-1914`. Ya no es lo que corre: lo sustituye el del 2026-11-21.
- **Desplegado el 2026-10-28: F-068**, los tres servicios en orden, lanzado
  por el humano con `infra/d.local.ps1`: transfer `r20261028-1914`
  (`ca-dedicacion-transfer--r20261028191409`), api `r20261028-1918`
  (`ca-dedicacion-api--r20261028191823`) y front `r20261028-1922`
  (`ca-dedicacion-front--r20261028192153`); las tres `Healthy`,
  `RunningAtMaxScale` y con el 100 % del tráfico (comprobado por el líder,
  solo lectura). El transfer sigue en **modo real**. `infra/imagenes.json`
  al día en este commit. T14: `azure-apps/dedicacion.md` al día (`bcc3f71`:
  lectura del historial de vinculados, contrato y orden de despliegue).
  **MANUAL T13 hecha por el humano** en producción el 2026-10-28
  («comprobado, sale bien»).
- **Desplegado el 2026-10-28: F-067**, solo el front, lanzado por el humano
  con `infra/d.local.ps1 front`: `r20261028-1049`, revisión
  `ca-dedicacion-front--r20261028104852`, `Healthy`, `RunningAtMaxScale` y
  con el 100 % del tráfico (comprobado por el líder, solo lectura). Api y
  transfer sin cambios. `infra/imagenes.json` al día en este commit.
  Contrato sin cambios: `azure-apps/dedicacion.md` no se toca. **Pendiente
  del humano:** nada (MANUAL hecha el 2026-10-28, «sale y funciona bien»).
- **Desplegado el 2026-10-27: F-065**, solo el front, lanzado por el humano
  con `infra/d.local.ps1 front`: `r20261027-1637`, revisión
  `ca-dedicacion-front--r20261027163730`, `Healthy` y con el 100 % del
  tráfico (comprobado por el líder, solo lectura). Api y transfer sin
  cambios. `infra/imagenes.json` al día en este commit. Contrato sin
  cambios: `azure-apps/dedicacion.md` no se toca. **Pendiente del humano:**
  Ctrl+F5 y la MANUAL de F-065 (en local).
- **Desplegado el 2026-10-27: F-063**, solo el front, lanzado por el humano
  con `infra/d.local.ps1 front`: `r20261027-1202`, revisión
  `ca-dedicacion-front--r20261027120237`, `Healthy`, `RunningAtMaxScale` y
  con el 100 % del tráfico (comprobado por el líder, solo lectura). Api y
  transfer sin cambios. `infra/imagenes.json` al día en este commit.
  Contrato sin cambios: `azure-apps/dedicacion.md` no se toca. F-065 salió
  en el despliegue siguiente (`r20261027-1637`). **Pendiente del humano:**
  Ctrl+F5 y la MANUAL de F-063.
- **Desplegado el 2026-10-27: F-044 y F-064**, los tres servicios en orden,
  uno a uno, lanzados por el humano con `infra/d.local.ps1
  transfer|api|front`: transfer `r20261027-0742`, api `r20261027-0844` y
  front `r20261027-0846`; revisiones `ca-dedicacion-transfer--r20261027074159`,
  `ca-dedicacion-api--r20261027084418` y `ca-dedicacion-front--r20261027084619`,
  las tres `Healthy`, `RunningAtMaxScale` y con el 100 % del tráfico
  (comprobado por el líder con `az containerapp revision list`, solo
  lectura). La api arrancó sin errores («Application startup complete»;
  `recurso_vinculado` y `asignacion_vinculado` por `create_all`). El
  transfer sigue en **modo real**. `infra/imagenes.json` al día en este
  commit; `azure-apps/dedicacion.md` `29321e1`. **Pendiente del humano:**
  Ctrl+F5 en el front («Sincronizar Sigrid» ya hecho el 2026-10-27), la MANUAL B de F-064 y el **aviso a `partes`** de F-044
  («F-044 · spec aprobada»).
- **Desplegado el 2026-10-26: F-062**, los tres servicios en orden, uno a
  uno, lanzados por el humano con `infra/d.local.ps1 transfer|api|front`
  (envoltorio no versionado, `*.local.ps1`, que carga las variables y llama
  a `redeploy_dedicacion.ps1 -Solo …`): transfer `r20261026-0950`, api
  `r20261026-0955` y front `r20261026-1000`; revisiones
  `ca-dedicacion-transfer--r20261026095009`, `ca-dedicacion-api--r20261026095513`
  y `ca-dedicacion-front--r20261026100012`, las tres `RunningAtMaxScale`,
  `Healthy` y con el 100 % del tráfico. Transfer y api arrancaron sin
  errores; la api aplicó `ALTER TABLE incidencia ADD COLUMN IF NOT EXISTS
  sigrid_dia_fin_antes SMALLINT` (1 sentencia DDL). El transfer sigue en
  **modo real** (`OBRA_PRUEBAS_FORZAR=false`). `infra/imagenes.json` al día
  en este commit. **Pendiente del humano:** Ctrl+F5 en el front; lanzar un
  «Sincronizar Sigrid» si el desplegable de incidencias sale vacío; y el
  **aviso a `partes`** (texto en «Riesgos para el humano»).
- **Desplegado el 2026-10-23: F-061**, api y front en ese orden con
  `redeploy_dedicacion.ps1 -Solo api,front` (lo lanzó el humano): api
  `r20261023-1235` y front `r20261023-1236`, revisiones
  `…--r20261023123457`, las dos `RunningAtMaxScale`, `Healthy` y con el
  100 % del tráfico (`az containerapp revision list`). La api arrancó sin
  errores (`containerapp logs`: «Application startup complete», o sea, la
  lista `palabras_extra` es válida). `infra/imagenes.json` al día en este
  commit. **Ojo:** el script actualiza `tag` y `publicado` pero no el
  `digest` de `imagenes.json` (el front publicado es `sha256:87f7b709…`, el
  fichero sigue con el anterior); deuda de `infra/`, no de F-061.
- **Desplegado el 2026-10-22: F-030**, los tres servicios en orden con
  `redeploy_dedicacion.ps1 -Solo transfer,api,front` (lo lanzó el humano:
  el permiso de la sesión no dejó al líder): transfer `r20261022-1513`,
  api `r20261022-1514` y front `r20261022-1516`, revisiones
  `…--r20261022151217`, las tres `RunningAtMaxScale`, `Healthy` y con el
  100 % del tráfico (`az containerapp revision list`). El transfer sigue en
  **modo real** (`OBRA_PRUEBAS_FORZAR=false`) y transfer y api arrancaron sin
  errores (`containerapp logs`; la api crea `tipo_incidencia` e `incidencia`
  al arrancar). `infra/imagenes.json` al día en este commit.
- **Desplegado el 2026-10-21: F-051**, los tres servicios en orden, por el
  líder con `redeploy_dedicacion.ps1 -Solo transfer|api|front` (permiso del
  humano): transfer `r20261021-1611` (revisión
  `ca-dedicacion-transfer--r20261021161055`), api `r20261021-1613`
  (`…--r20261021161322`) y front `r20261021-1615` (`…--r20261021161520`), las
  tres `RunningAtMaxScale`, `Healthy` y con el 100 % del tráfico (`az
  containerapp revision list`). El transfer sigue en **modo real**
  (`OBRA_PRUEBAS_FORZAR=false`, `az containerapp show`) y arrancó sin errores
  (`containerapp logs`). El script volvió a cortarse tras cada `containerapp
  update` (el `Run-Az` de «Lo que espera al humano»). `infra/imagenes.json`
  al día en este commit; `azure-apps/dedicacion.md` `223490c`.
- **Desplegado el 2026-10-20: F-057**, api y front, en ese orden, lanzado por
  el humano con `redeploy_dedicacion.ps1 -Solo api` y `-Solo front` (esta vez
  sin cortarse): api `r20261020-1342` (revisión
  `ca-dedicacion-api--r20261020134227`) y front `r20261020-1351` (revisión
  `ca-dedicacion-front--r20261020135103`), las dos `RunningAtMaxScale`,
  `Healthy` y con el 100 % del tráfico (comprobado por el líder con `az
  containerapp revision list`). Transfer sin cambios.
  `azure-apps/dedicacion.md` al día (`a4c046c`). **Comprobado por el humano
  en producción el 2026-10-20:** «he revisado en real y funciona todo
  perfectamente».
- **Desplegado el 2026-10-19: F-056**, solo la api: `r20261019-1020`
  (revisión `ca-dedicacion-api--r20261019102033`, `RunningAtMaxScale`,
  `Healthy`, 100 % del tráfico; transfer y front sin cambios). El script volvió
  a cortarse tras el `containerapp update` (el `Run-Az` de «Lo que espera al
  humano»); la revisión se comprobó con `az containerapp revision list`.
  Comprobado por el líder en el navegador (solo preflight): `trabajador_ide`
  `""`, `false` y `"abc"` ⇒ 422 `trabajador_ide no es un entero: …`; `/health`
  200. `azure-apps/dedicacion.md` al día (`16dfece`).
- **Desplegado el 2026-10-17: F-055**, los tres servicios en orden: transfer
  `r20261017-1306`, api `r20261017-1310` y front `r20261017-1314` (revisiones
  `…--r20261017130616`, `…131025` y `…131348`, las tres `RunningAtMaxScale` con
  el 100 % del tráfico; el transfer sigue en **modo real**,
  `OBRA_PRUEBAS_FORZAR=false`, comprobado con `az containerapp show`). La api
  aplicó al arrancar las 5 columnas `asignacion.propuesta_*` («5 sentencias DDL
  aplicadas», sin errores). **C6 CUMPLIDA** (líder en el navegador, a petición
  del humano, «intenta hacerlo tu», 2026-10-18; septiembre 2026, solo preflight
  y **Cancelar**): GONZALEZ PANIAGUA 1,05 y 0,80 s (≤ 30 s; 0672 y 0694 por
  `parte_anterior`, mismas partidas que en local; el modal enseña la 0672 ya
  registrada, línea 409559, y la 0694 omitida por parte PT26/00319 cerrado);
  mes entero 8,37 s, 59 obras, 304 líneas, sin 502 ni obras con error (≤ 60 s);
  repreflight de la 0694 0,81 s. Las propuestas del mes ya estaban calculadas
  al abrirlo (`propuestas_en_curso: false`), así que no se vio «buscando
  partida…». O2 comprobada después pintando el mes en curso en la pestaña del
  líder (sin llamar a la api): 62 líneas dirían «buscando partida…» sin
  encolarse nunca (53 de postventa y 9 de GG) ⇒ **F-057** (humano,
  2026-10-19).
- **Desplegado el 2026-10-14: F-050**, los tres servicios: transfer
  `r20261014-1740`, api `r20261014-1743` y front `r20261014-1746` (revisiones
  `…--r20261014173903`, las tres `Running`; el transfer sigue en **modo real**,
  comprobado con `az containerapp show`): subfilas por obra con columna Partida,
  selector con Todas · CD · CI · CP y partida propuesta. **Pendiente del humano:**
  la comprobación en producción (Ctrl+F5, septiembre 2026; Partida de GONZALEZ
  PANIAGUA en la 0694: selector con CI preelegido; «⇪ Sigrid»: partida y origen
  en cada línea; **Cancelar**). Los `digest` de `infra/imagenes.json` siguen sin
  actualizarse al publicar (punto 2 de «Lo que espera al humano»).
- **Desplegado el 2026-10-09: F-049**, transfer `r20261009-1045` y front
  `r20261009-1046` (ambos `Running`; el transfer sigue en **modo real**,
  comprobado con `az containerapp show`): avisos del modal rotulados por tipo,
  repreflight al elegir partida y catálogo de partidas siempre. **Pendiente
  del humano:** la comprobación en producción (GONZALEZ PANIAGUA, 0694: «Sin
  partida» y «Sobrecarga»; **no confirmar la sobrecarga**, el 95 % ya está a
  mano). El texto de `redeploy_dedicacion.ps1` que dice «SIGUE en modo
  pruebas» está caducado.
- **Desplegado el 2026-10-08: F-045**, solo la api (`r20261008-1509`, revisión
  `Running` comprobada con `az containerapp show`): el Excel lleva Obras,
  Postventa y Detalle (sin Resumen) y la columna Observaciones vacía.
  **Pendiente del humano:** un Excel de producción y avisar a Juan y
  Administración de que desaparece el Resumen.
- **Desplegado el 2026-10-07 (noche): F-047**, solo el transfer
  (`r20261007-2029`): lecturas de hasta 200.000 filas, ya se registra en obras
  con más de 2.000 partidas. Comprobado por el líder (solo lectura): el
  transfer desplegado sigue en **modo real** (`OBRA_PRUEBAS_FORZAR=false`) y
  la línea de Bas Leal (`porcentajes:3599`) está en la **0696 real**, parte
  PT26/00298 (En registro), partida CI.1.8, con cuenta analítica. Las dos
  líneas de Bas Leal en la **0404** (`porcentajes:148` y `:149`, parte
  PT26/00344) son de la prueba LOCAL en modo pruebas (ids de la base local):
  las borró el `limpiar` de F-051 el 2026-10-21 (`progress/manual_F-051.md`).
- **Desplegado el 2026-10-07 (tarde): F-041 y F-042**, solo el front
  (`r20261007-1734`, revisión `Running` comprobada con `az containerapp show`):
  el filtro de obra casa con `Postv-` y la última fila abre el desplegable de
  obras. **Comprobación pendiente del humano** (Ctrl+F5): `pos` en «Filtrar
  obra…» y en `/`; en la última fila, Enter y escribir una obra (Esc dos veces).
  Al lanzarlo salió `The subscription of 'redactado-ver-copia-local' doesn't
  exist`: no se cargó `00_vars_dedicacion.local.ps1` y `az` siguió con la
  suscripción por defecto, que era la buena. Ver «Lo que espera al humano».
- **Desplegado el 2026-10-07: F-037, F-039 y F-040** (transfer
  `r20261007-0851`, api `r20261007-0852`, front `r20261007-0853`, en orden
  transfer → api → front). Desde ya, cada línea registrada lleva la cuenta
  analítica de la obra (F-037), las partidas de VAR desde la 29 se ofrecen
  como `VAR-NN` y se ignoran las obras con 6+ dígitos (F-039, **tras el
  sync**), y el Excel sale como el modelo de Juan (F-040). **Pendiente de
  confirmar por el humano:** sync («Actualizar Sigrid») y preview con
  `excluidas_por_codigo` 240 y `entradas_var` 1; un Excel de producción.
- **Desplegado el 2026-10-06: F-029** (api `r20261006-1140`, front
  `r20261006-1141`): selección múltiple con Ctrl/Shift y «Completar al
  100 %» (tecla C). **Comprobación pendiente:** un trabajador en FALTA,
  Ctrl+clic, C, confirmar la obra → 100 %; Ctrl+Z lo devuelve.
- **Desplegado el 2026-10-05: F-027** (solo la api, `r20261005-0915`): cada
  usuario solo deshace lo suyo. **Comprobación pendiente, con dos personas
  (A y B) en el mismo mes y trabajador:** A guarda → B no ve el botón y su
  Ctrl+Z enseña «La última modificación de este trabajador es de A…»; A
  deshace bien; si B guarda después de A, A ya no puede.
- **Desplegado el 2026-10-03: F-025** (transfer `r20261003-1444`, api
  `r20261003-1446`, front `r20261003-1447`, en orden transfer → api → front).
  Preview de producción: `admiten_postventa` 83, `solo_postventa` 73,
  `motivo_postventa` nulo. **Sync hecho y `Postv-0656` visible en el
  cuadrante** (confirmado por el humano el 2026-10-05): ya se puede
  registrar postventa con normalidad.
- **Desplegado el 2026-10-02: F-034 y F-026**, sobre lo del 2026-10-01 (F-022,
  F-023, F-024, F-032). Imágenes `transfer:r20261002-1705`,
  `api:r20261002-1706`, `front:r20261002-1708`; la api añadió
  `trabajador.fecha_baja` al arrancar. **Datos de prueba vaciados** (312
  asignaciones, 376 eventos, 7 periodos, 207 trabajadores → 0) y **sync
  hecho**: 196 trabajadores (183 / 8 / 4 / 1 en las empresas 1 / 18 / 31 /
  25), ventana de bajas desde el 2026-09-01, 38 empresas. **Eusebio Vindel
  Duro aparece** (confirmado por el humano).
- **El transfer desplegado escribe DE VERDAD** (`OBRA_PRUEBAS_FORZAR=false`)
  por orden expresa del humano (`docs/INTEGRACION.md` §8). Siguen abiertos
  F-017 (partidas sin validar por Administración) y F-011 (varios códigos M*).
- **El script de vaciado ya funciona contra Azure** (F-035, 2026-10-03): usa
  `psql` y lee la contraseña de `PG-PASSWORD` del Key Vault. `-SoloRecuento`
  cuenta sin escribir: el 2026-10-03 dio 0 asignaciones, 0 eventos, 1
  periodo y 196 trabajadores.

## F-028 · Borrar lo filtrado (plan aprobado, va después de F-037)

- Plan aprobado por el humano el 2026-10-06 con **A** (siempre todo lo
  visible). Detalle en la descripción de `features.json`.

## Recursos cerrados en bloque en Sigrid (2026-10-05)

- Correo de Miguel Ángel: recursos que salen en agosto y no en septiembre.
  Causa comprobada en Sigrid: el 2026-08-06 se cerraron en bloque 46 fichas
  de recurso de personas que se fueron en 2024-2025; por la regla de F-026
  cuentan en agosto. **Decisión del humano: opción B** (que Administración
  corrija la fecha de baja en Sigrid) y **spec de la A** como F-036, sin
  implementar de momento.

## Lo siguiente, por prioridad

`BACKLOG.md` tiene el orden completo. Nuevas el 2026-10-08 (pedidas por el
humano): **F-049** (los avisos del modal de registro rotulados por tipo, con su
%; desplegada), **F-051** (pisar las líneas del parte al 0 % que ya existan),
**F-050** (subfilas por obra con columna Partida y partida propuesta; absorbe
F-043) y **F-021** redefinida (velar las etiquetas de las demás obras al
filtrar). **F-044** (recursos vinculados) sube. Del correo de Juan del
2026-10-08: **F-052** (una línea de mensajería por obra en curso y mes, con
la fecha fin de Sigrid) y **F-053** (delegados: parte único, cada línea a su
obra e imputada al CP); F-044 queda en persona, gasoil, vehículo y teléfono
(KM no). Juan quiere registrar **octubre entero desde la app**. F-045 desplegada.
F-049 desplegada. F-050 desplegada. F-055 cerrada y desplegada el 2026-10-17. F-056 cerrada y
desplegada el 2026-10-19. F-057 cerrada el 2026-10-19 y desplegada el
2026-10-20. F-051 cerrada y desplegada el 2026-10-21. F-030 cerrada y desplegada el 2026-10-22. F-061 cerrada y desplegada el 2026-10-23. Orden de lo pendiente: el de `BACKLOG.md`. **Hoy (2026-12-12):** F-084 en revisión; F-090 cerrada, sin desplegar (debe estarlo antes de registrar diciembre); F-077 aparcada por el humano hasta verla con negocio; después, el orden de `BACKLOG.md`.

## ⚠ Lo que espera al humano

- **F-084 (en revisión), en la PARADA 2:** el OK y la aceptación escrita de los 5 mutantes equivalentes (`progress/mutacion_F-084.md`; la review principal comprobó las cinco demostraciones).
  - **Informado el humano el 2026-12-12, por el chat**, de dos cambios posteriores a su OK a la spec, que se repiten en la PARADA 2: el motivo falso de la frontera (B1) y R8 con el desempate por `ide` y con las partidas sin descripción corta.
  - **M1-M2 HECHAS** el 2026-12-12 por el líder, solo lectura, cumplen: 453 → 457 de 466 y ninguna propuesta fuera de CI (comandos y resultado en `progress/manual_F-084.md`).
  - **Al cerrar (T12):** avisar de que `partes` tiene el mismo fallo de casado en sus dos copias de `partida_matcher.py` (`partes-persistencia` y `partes-front`), y proponer la nota de que la nuestra ya no es copia literal en la lista de `CLAUDE.md` (O4 de la review).
  - **`azure-apps`:** `fae53d0`, `a2364cf` y el de la cabecera de F-090 ya en `dev`, pendientes de push del humano (`pull --rebase` y después `push`).
  - **Despliegue, en este orden:** transfer → api → front (design §1).
  - **Antes de que Administración vincule los recursos `VIAJE`:** un viaje guardado con «la del trabajador» no sigue a la propuesta del titular si esta cambia (O2 de la review; design §9).
- **Arnés, propuesta de la review de F-084** (decide el humano; valdría también para `arnes-base`): cuando la spec responda «no» a la frontera, que cite la búsqueda hecha en `INTEGRACION.md` y en el documento de `azure-apps`.
- **F-090 (cerrada, sin desplegar): MANUAL T9** (T8 HECHA el 2026-12-11 por el líder con el OK expreso del humano: cumple; quedan 28 líneas `PRUEBA-PORC` de 1/2100 y 2/2100 en la 0404, limpieza solo con OK expreso).
  - **T8 (M1-M4), ANTES de integrar. ESCRIBE en Sigrid**, solo en la obra 0404, en modo pruebas y en el año 2100: la lanza el humano, o el líder con su OK expreso para esta acción. Requisito: `OBRA_PRUEBAS_FORZAR=true` en el `.env` del transfer local (lo pone el humano). Comandos exactos y lo esperado en `progress/manual_F-090.md`: en PowerShell, desde `C:\Users\pgris\PycharmProjects\porcentajes\services\dedicacion-transfer`, el bloque `$rama`/`$m` de ese fichero y luego `$m | .venv/Scripts/python.exe - $rama estado`, después `mes1`, `mes2` (dos veces), `vinculado` y `obra`. La primera línea debe decir `codigo F-090`. Limpieza (`limpiar --confirmar`), solo con OK expreso.
  - **T9, DESPUÉS de desplegar el transfer** (antes de registrar diciembre): registrar diciembre con **los dos delegados en la misma tanda** y abrir en Sigrid el parte de delegación de 2026; cada obra seguida (delegado y auxiliares), por código, y todo diciembre detrás de noviembre. Solo mirar; resultado en `progress/manual_F-090.md`.
- **Arnés, dos propuestas de la review de evidencias de F-090** (decide el humano; si valen para todos, también en `arnes-base`): (E2) en `harness.mutacion`, la «media por mutante» incluye la línea base: con un mutante sale igual que el tiempo total; que la excluya o que desglose base, mutantes y resto. (E3) `reviewer.md` dice que la pasada de evidencias reescribe `review_F-XXX.md`, pero el líder la pide en `review_evidencias_F-XXX.md` y la `PUERTA TAMAÑO` no la mide; fijar una norma en `leader.md` y `reviewer.md`.
- **F-053 (desplegada el 2026-12-07): MANUAL M1-M6** (M1 y una prueba de humo con el delegado 537323 hechas por el líder el 2026-12-05, solo lectura: CUMPLEN, con la lectura mensual ~3,5 veces más lenta, arreglada en **F-086** (cerrada el 2026-12-06); M2 y M3 (en el año 2100, `PT00/00001` de la 0404) hechas por el líder el 2026-12-07: CUMPLEN; vinculados de delegados verificados (solo lectura); **M6 cerrada por el humano el 2026-12-09** (el mensual de diciembre de GG lo crea Administración); **quedan M4 y M5**) (detalle, comandos exactos y lo esperado en `progress/manual_F-053.md`; todas desde `services/dedicacion-transfer` de la copia principal con su `.venv`, **una vez integrada la rama**; ningún agente las lanza). M1 (solo lectura del estado real de GG: `.venv/Scripts/python.exe prueba_escritura_porcentajes.py delegacion --ano 2026 --permitir-modo-real`, tres `SELECT`, no escribe); M2 preflight en modo pruebas (no escribe); **M3 ejecutar en modo pruebas: ESCRIBE en la 0404 (crea el parte de delegación de pruebas), necesita tu autorización expresa para esa acción**; M4 revisión con Administración y limpieza (sin `limpiar --confirmar` sin tu OK); M5 tras desplegar transfer → api → front, real y sin ejecutar; M6 antes de registrar diciembre de 2026: que exista el parte mensual de GG de diciembre (aviso a Administración, válido ya aunque F-053 no esté desplegada).
- **F-079 (desplegada el 2026-12-03): MANUAL T10** (T8 y T9 hechas por el líder el 2026-12-03, cumplen; `progress/manual_F-079.md`). Abrir en la pantalla de Sigrid el parte **PT32/00004** de la obra 0404 (05/2032) y comprobar que el orden es el de `pos` de la tabla de T8 de `progress/manual_F-079.md` (cada titular seguido de sus vinculados, personas por orden alfabético, la caja `417398` tras la `417396`); si no coincide, PARA y se vuelve a proponer. No se lanza `limpiar --confirmar` sin tu OK (borra TODAS las líneas `PRUEBA-PORC` de todos los meses).
- **F-046 (desplegada el 2026-11-30): MANUAL T11 (M1, local) y T12 (M2, Azure: la variable y el despliegue ya están hechos; falta mirar los botones)**; ninguna cuenta real se copia a `progress/`. Resultado en `progress/manual_F-046.md`.
  - **M1 (local)**: en `services/dedicacion-api/.env`, `USUARIOS_CIERRE_PERIODO=local`; arrancar api y front (`python main.py` desde cada carpeta). En un mes local, «Cerrar periodo» y «Reabrir» se ven y funcionan; `psql -h localhost -U dedicacion_app -d dedicacion -c "select anio, mes, estado, cerrado_por, reabierto_por from periodo order by anio desc, mes desc limit 3"` enseña `local` (la api añade las tres columnas al arrancar). Después `USUARIOS_CIERRE_PERIODO=otra.cuenta@ejemplo`, reiniciar la api y Ctrl+F5: los dos botones desaparecen (el aviso amarillo sigue con el mes cerrado) y `curl -s -X POST http://127.0.0.1:8090/api/v1/periodos/<a>/<m>/cerrar` responde 403 con «Cerrar y reabrir el periodo está reservado a los usuarios autorizados; «local» no lo está.».
  - **M2 (Azure), ANTES de desplegar la api de F-046**: `az containerapp update -n ca-dedicacion-api -g rg-dedicacion-dev --set-env-vars "USUARIOS_CIERRE_PERIODO=<cuenta1>,<cuenta2>,<cuenta3>"` (las cuentas de Entra de los tres autorizados, tal cual salen en `evento.usuario`); comprobar con `az containerapp show -n ca-dedicacion-api -g rg-dedicacion-dev --query "properties.template.containers[0].env[?name=='USUARIOS_CIERRE_PERIODO'].value" -o tsv`; después api y luego front (`.\redeploy_dedicacion.ps1 -Solo api,front`, que conserva la variable). Mirar que un autorizado ve «Cerrar periodo» y otro usuario no (Ctrl+F5), sin cerrar un mes real salvo que negocio lo quiera. Detalle: `infra/README_dedicacion.md`, 3 ter.
  - **`azure-apps`**: `05fc07a` subido; `76c5629` (F-046 y F-078 desplegadas, cabecera con los tags) pendiente de push del humano (`git -C ../azure-apps pull --rebase` y después `push`; su `main` lleva además `cffb01d` de datamart, de otra sesión).
- **F-078 (desplegada el 2026-11-30): MANUAL T9 (M1 de R26), local y en modo pruebas** (`OBRA_PRUEBAS_FORZAR=true` en el `.env` del transfer; los tres servicios con `python main.py` desde su carpeta), en un mes de prueba con tres trabajadores en la misma obra. Antes y después, en Git Bash: `cd services/dedicacion-transfer && .venv/Scripts/python prueba_escritura_porcentajes.py estado --ano A --mes M` (solo lectura). En el front: Ctrl+clic en dos ⇒ «Registrar seleccionados (2)», registrar ⇒ el tercero no cambia; los pasos exactos y lo esperado, en `specs/F-078-registrar-por-paquetes/tasks.md` T9. Resultado en `progress/manual_F-078.md`. **`azure-apps` `ce8437c`** (`dedicacion.md`, `trabajador_ides`): pendiente de push del humano (`git -C ../azure-apps pull --rebase` y después `push`). **Al desplegar F-078** (api y front), el líder quita el «**sin desplegar** a 2026-11-27» de `azure-apps/dedicacion.md` (párrafo «Desde F-078», hacia la línea 521) y pone el tag desplegado, en un commit aparte (observación O2 de `progress/review_F-078.md`).
- **F-080 (desplegada el 2026-11-26; M1 y M4 hechas): lo que queda. Teclear 400 € (comentario «26-11») en la caja del trabajador ide 1372198 de 2026/11 (sus 4 cajas por obra de M1 ya no se ven); MANUAL y pasos al desplegar** (detalle en `progress/impl_F-080.md`). Nada escribe en Sigrid.
  - **M1 HECHA el 2026-11-26: NO da 0, PARADA** (`progress/manual_F-080.md`): 4 cajas por obra con importe en 2026/11, un trabajador (ide 1372198), 400 € repartidos ya por % (160/120/60/60), sin registrar en Sigrid según el cuadrante; la (2) por `sigrid-api` no se hizo (pide la function key). Decide el humano; si despliega, teclear 400 € en su casilla de caja. Texto original de la tarea: **M1 (T9), el líder a petición del humano, justo antes de desplegar, solo lectura en producción** (comando exacto en `specs/F-080-caja-por-trabajador/tasks.md` T9): (1) cuadrante de cada periodo y empresa (1, 18, 25, 31) desde la sesión del navegador del humano en `https://ca-dedicacion-front.ashypebble-3c89c6d6.spaincentral.azurecontainerapps.io`: subfilas `tipo: "CAJA"` con `reparto: "obra"` y la clave `cantidad`, esperado 0; (2) por `sigrid-api`, líneas `CO` de caja con `synckey` `porcentajes:vin:%` desde el 2026-11-21, esperado 0 o confirmación del humano. Si no, PARA (D2, D3).
  - **M3 (T7), local con `OBRA_PRUEBAS_FORZAR=true`:** teclear 300 en «CAJA …» de un trabajador al 60/40 (o con postventa) y «⇪ Sigrid»: el modal dice «180,00 € de 300,00 €» y «120,00 € de 300,00 €»; **Cancelar** (solo preflight).
  - **M4 (T10), producción:** desplegar **solo la api** (`infra/d.local.ps1 api`), sin «Sincronizar Sigrid»; Ctrl+F5; una casilla de caja por trabajador y ninguna «Caja · obra»; si se abre el modal, solo preflight y **Cancelar**.
  - **T8 HECHA (`azure-apps` `38e57a3`, pendiente de push del humano):** cabecera «F-080, pendiente de desplegar» y nota «Desde F-080» en §5; al desplegar, el líder añade el tag. **Aviso a `partes`** (lo da el humano): las `CO` de caja ya no llevan `can` 1, sino el % de cada línea.
  - **F-071 y la caja:** la nota de design §11 (la caja ya no tiene `can` 1 y se reparte sobre el % ajustado) ya está recogida en la spec de F-071 (D10, decidido por el humano el 2026-11-25), en su rama.
- **F-054 y F-069 (desplegadas el 2026-11-21): aviso a `partes`** (lo transmite el humano; aquí no se toca `partes`). Desde el 2026-11-21, en los partes de obra que compartimos: (1) **F-054**: dedicación **pone a 0** (`can` y `tot`, en su sitio, mismo `ide`, sin borrar) líneas `M*` y de recursos vinculados que no corresponden a ninguna obra de la plataforma, solo si el usuario lo confirma línea a línea, nunca en un parte cerrado ni en líneas con `synckey` `partes:…`; (2) **F-069**: escribe las horas de los vinculados de cantidad (`KM`, `CO`, `VI`) con `can` variable y el comentario del usuario en `tex`, y **cambia solo el `tex`** de sus líneas ya registradas (`porcentajes:…`) cuando el usuario cambia el comentario, si el parte sigue En registro (`UPDATE` con guarda, nunca `DELETE`). Su `azure-apps/partes.md` debería decirlo en «qué se rompe».
- **F-063: MANUAL en el navegador (pendiente, nadie la ha ejecutado).** Solo
  mirar la pantalla y pulsar fichas: no escribe nada (vale en producción tras
  desplegar el front, o en local). Los tests la cubren en node; en un
  navegador no se ha visto. Pasos, en un mes con incidencias (p. ej. con
  vacaciones):
  1. En la fila de fichas del resumen, detrás de «N exceso», sale una ficha
     por tipo de incidencia del mes, con borde discontinuo: «letra nombre nº»
     (p. ej. «V Vacaciones 3»), ordenadas por letra. Para una de ellas, contar
     a mano en la columna Obras los trabajadores con alguna subfila de esa
     letra **sin tachar** (las «quitada · sigue en Sigrid» no cuentan; un
     trabajador con dos de ese tipo cuenta una vez): coincide con el nº.
  2. Clic en esa ficha: queda recuadrada (activa) y la tabla enseña solo esos
     trabajadores («Mostrando nº de …» con el nº de la ficha). Otro clic en
     ella: vuelve todo.
  3. Con ella activa, clic en «N OK» (o «falta»…): las dos recuadradas y solo
     los que cumplen las dos. Escribir un nombre en el buscador y luego un
     código en «Filtrar obra…»: se siguen sumando las condiciones.
  4. Clic en otra ficha de incidencia: sustituye a la anterior (una sola
     recuadrada). Clic en «N trabajadores»: se quitan la de incidencia y la de
     estado.
  5. Con una activa, «›» (mes siguiente): el filtro se quita. Un mes sin incidencias:
     ninguna ficha nueva.

- **F-065: MANUAL en el navegador (pendiente, nadie la ha ejecutado; tras la
  de F-063).** Los tests la cubren en node; en un navegador no se ha visto.
  **En local** (front + api contra la BBDD local `dedicacion`), no en
  producción: llevar una ficha a 0 exige quitar una incidencia en el editor,
  y eso escribe en la BBDD de la app (a Sigrid no va nada). Pasos:
  1. Un mes abierto con incidencias de al menos dos letras. En el editor de
     un trabajador, añadir una incidencia de un tipo que el mes no tenga y
     cuya letra quede **entre** las presentes o delante (p. ej. «B» si hay
     «P» y «V»), y guardar: sale su ficha «B … 1» en su sitio por letra.
  2. Clic en esa ficha: queda recuadrada y la tabla enseña solo a ese
     trabajador.
  3. En el editor, quitar esa incidencia y guardar. La ficha sigue
     recuadrada, ahora «B … 0», **en el mismo sitio** (delante de «P» y
     «V»), no al final de la fila; la tabla, vacía.
  4. Otro clic en «B … 0»: desaparece, vuelve la tabla entera y las demás
     fichas siguen en el mismo orden.

- **F-067: MANUAL HECHA por el humano el 2026-10-28** en producción
  (front `r20261028-1049`): «sale y funciona bien».

- **F-064: MANUAL en el navegador (pendiente, nadie la ha ejecutado).** Los
  tests la cubren en node; en un navegador no se ha visto. **Dos maneras:**
  - **(A) En local y en modo pruebas** (la completa). Antes de nada, y
    PARAR si falla cualquiera: (a) `curl http://127.0.0.1:8006/health` ⇒
    `"modo_pruebas":true`, `"obra_pruebas":"0404"`, `"database":"ruesma"`;
    (b) desde `services/dedicacion-api`:
    `.venv/Scripts/python -c "from config.settings import get_settings as g; print(g().transfer_base_url)"`
    ⇒ `http://127.0.0.1:8006`; (c) desde `services/dedicacion-transfer`:
    `.venv/Scripts/python -c "from config.settings import get_settings as g; s=g(); print(s.obra_pruebas_forzar, s.obra_pruebas_cod)"`
    ⇒ `True 0404`; (d) el modal dice «MODO PRUEBAS: se escribirá en la
    obra 0404». Hace falta un trabajador con un recurso vinculado cuya línea
    ya esté en el parte con otro % (p. ej. el de la prueba de F-044,
    `progress/manual_F-044.md`, cambiando su %). Pasos:
    1. «Registrar en Sigrid»: la casilla «Pisar» de cada vinculado
       («<hora> de <tipo> <código> de <trabajador>…») sale **marcada**; la
       del pisado del trabajador, las de sobrecarga y sin partida (de
       trabajador o de vinculado) y las de cierre de racha salen
       **desmarcadas**.
    2. Desmarcar el pisado de un vinculado y cambiar en el modal la partida
       de una línea de esa obra (botón de la columna Partida). Al acabar
       «Analizando…», la casilla desmarcada **sigue desmarcada** y las demás
       como estaban. Cerrar y volver a abrir el modal: vuelve el valor por
       defecto (marcada).
    3. Desmarcar uno otra vez y pulsar «Registrar», con DevTools › Red
       abierto: el cuerpo de `POST …/registro/ejecutar` lleva en
       `pisar_claves` **exactamente** las casillas marcadas (la desmarcada
       no). En Sigrid (0404) ese vinculado queda con su % viejo y el resto
       se escribe: `.venv/Scripts/python prueba_escritura_porcentajes.py
       estado --ano <año> --mes <mes>` desde `services/dedicacion-transfer`
       (solo lectura).
    4. Limpiar como en F-044 (`… limpiar` en seco y `… limpiar --confirmar`,
       sin `--permitir-modo-real`). Ojo: borra también las líneas hechas a
       mano con la marca (aviso O1 de F-044, arriba).
  - **(B) Tras desplegar el front (transfer en modo REAL):** solo el paso 1,
    mirando el modal, y **Cancelar**. Ni cambiar partidas (se guardan en el
    cuadrante) ni «Registrar» (escribe en la obra real).

- **F-062: T19 y T20, MANUAL, HECHAS** (`progress/manual_F-062.md`).
  **Equivalentes de la mutación nº 14 (`rachas.py:113`) y nº 23
  (`rachas.py:528`): ACEPTADOS** por el humano el 2026-10-24 («ok a 1 y
  2»), con la condición de que la campaña nueva los repita y sigan siendo
  equivalentes: **se cumple** (campaña 2 sobre `44841b8`: los mismos dos, aquí
  nº 6 y 7, vivos en serie y con demostración ejecutable original == mutado;
  ningún equivalente nuevo; `progress/mutacion_F-062.md`).

- **O1 de F-056: ¿feature propia para validar el resto del cuerpo del
  registro?** `overrides` no enteros dan 500 (`int(k)`, `int(v)` en
  `routes.py`, preflight y ejecutar); `pisar_claves` y `usuario` llegan crudos
  a `ejecutar` (`list()` de un texto lo trocea en caracteres). Se le suma la
  O1 de la review 1 de F-056: un entero enorme (`10**30`) en `trabajador_ide`
  u `obra_ide` pasa la validación y PostgreSQL da 500 (`integer out of
  range`), no 422; no escribe nada.

- **`Run-Az` de `infra/00_capps_vars_dedicacion.ps1` aborta tras un `update`
  que sí se aplica** (2026-10-17 las tres veces y otra el 2026-10-19 con la
  api de F-056; el 2026-10-20, api y front de F-057, NO se cortó: `az : ` vacío,
  `NativeCommandError` en PS 5.1): el `containerapp update` crea la revisión y
  PowerShell convierte lo que `az` escribe en stderr en error terminante, así que
  `redeploy` para tras el primer servicio. Se desplegó relanzando `-Solo api,front`
  y `-Solo front`, comprobando cada revisión. Propuesta a decidir: que `Run-Az`
  rebaje `ErrorActionPreference` a `Continue` alrededor de la llamada y decida solo
  por `$LASTEXITCODE`.
- **Trabajo del arnés tras F-055** (líder, a proponer): O1 y dos automejoras de
  sus reviews —`CHECKPOINTS.md` C4: trazar un R «como hoy» o documental; una
  mutación manual de Python también exige tabla con texto exacto y el reviewer
  corre los mutantes del generador sobre esas líneas—, portadas a `arnes-base`.
  Más la automejora de la review 1 de F-056: que C4 bis acepte el nº de
  workers de `mutacion_F-XXX.md` (la herramienta ya lo imprime) o que
  init.sh compruebe que «Evidencias» lo lleva (un rechazo de solo papeleo).
  Más el aviso del implementer de F-057: `harness/mutacion_paralela.py` con 4
  workers dio 4 supervivientes falsos (la 2.ª tanda de los workers; a mano y
  en serie mueren), detalle en `progress/mutacion_F-057.md`. Si es defecto de
  la herramienta, vale para cualquier proyecto ⇒ `arnes-base`. **Se repite
  en F-062** (O1 de su review 1): el nº 1 de la campaña 1 y 5 de la api en la
  campaña 2 sobreviven en paralelo y mueren en serie; causa sin localizar,
  podría dar también muertos falsos. Hasta arreglarlo, en `critico` los
  supervivientes se reproducen en serie. Y la automejora de la review 1 de
  F-062 para `reviewer.md`/C4: ejecutar en seco los MANUAL contra las
  funciones puras o leer el script que invocan, y comprobar el modo en el
  proceso que escribe, no en un `/health`. Y la
  automejora de la review de F-057: C4 dice «MANUAL … pendientes de que el
  humano las ejecute», pero aquí el líder las cumple a menudo antes de la
  review (F-055, F-056, F-057); propuesta: «listadas con su comando exacto y,
  si ya se ejecutaron, con quién, cuándo y el resultado real» ⇒ `arnes-base`.
- **Borrar en la 0404 las líneas de las pruebas locales: HECHO** el 2026-10-21 por el `limpiar` de F-051 (Bas Leal `porcentajes:148`/`:149` y la M3 de F-050, `porcentajes:180`).
- **Cargar también la copia local de variables al desplegar.** El orden es
  `. .\00_vars_dedicacion.ps1`, `. .\00_vars_dedicacion.local.ps1` y
  `. .\00_capps_vars_dedicacion.ps1`. Si falta la local, `redeploy` sigue con
  la suscripción por defecto de `az` (el 2026-10-07 acertó por suerte).
  Propuesto al humano: que `redeploy` pare si `SUBSCRIPTION` está redactada.
1. Decidir si se abren como features las dos observaciones de F-026: la fila
   de guardar/deshacer no conoce el mes, y el front no enseña `no_vigentes`.
2. **Correcciones de la review del despliegue del 2026-10-01**
   (`progress/review_despliegue_20261001.md`: digests de `imagenes.json`,
   textos de scripts que aún dicen «modo pruebas», F-017/F-018) y si **F-017**
   se hace en real con Administración delante. Plan propuesto, **sin
   respuesta**.
3. **`git push`** de `dev` en `porcentajes` y de `main` en `arnes-base`.
4. Decidir si la corrección de `ruesma_rep` de `azure-apps/dedicacion.md` se
   lleva a `docs/INTEGRACION.md`.
5. **F-014** y **F-016**, cuando quiera.
6. Decidir si se abre una feature para que `crear_base_dedicacion.ps1` pida
   las contraseñas antes de sus pasos 1-2 (observación del implementer de
   F-035): hoy, una contraseña rechazada llega después de comprobar el
   servidor y, si faltaba, crear la regla de servicios de Azure.

7. **F-037, complementario en real (aplazado por el humano el 2026-10-06):**
   probar con Administración que, con el parte del mes contabilizado, una
   línea nueva va a un complementario `Parte <obra>`. Los tests lo cubren;
   en Sigrid no se ha visto.
8. **F-037, aviso a `partes` (T11):** ya recogieron la carrera (D17, su
   `9ea7c59`); falta pasarles el test de inmutabilidad de `OrigenSubcuenta`.
   Su DA11 pondrá en rojo `test_f037_copias_partes.py::…ref_vigilada`:
   recopiar y mover `COMMIT_COPIADO`.
9. Decidir si se abre como feature lo que vio el implementer de F-037: la
   capacidad no se evalúa en un periodo sin ningún parte (dos líneas nuevas
   del mismo recurso que sumen más del 100 % no avisan). Preexistente.

> `azure-apps` tiene remoto (`origin`, organización `ruesma-dev`) y es un
> repositorio compartido: `pull --rebase` antes de editar (ver `CLAUDE.md`).

## Lo que el sistema sabe hacer, comprobado

- **Corre en local y en Azure.** En local: transfer 8006 → api 8090 →
  front 8080, cada uno desde su carpeta con su venv (`README.md`).
- **Escribe en Sigrid de verdad**: crea el parte si no existe e inserta la
  línea con su `synckey` (T14). Escribe en real desde el
  2026-10-01; en la 0404 de pruebas quedan PT32/00001 (dos líneas a 0, F-054 T19) y dos partes vacíos de la T16 de F-069.
- **Avisa y espera confirmación** en tres casos, cada uno con su clave: pisar
  una línea existente, pasarse del 100 % de un trabajador (F-002) y escribir
  sin partida casada (F-013).
- **El transfer desplegado escribe DE VERDAD desde el 2026-10-01**, por
  decisión expresa del humano (`docs/INTEGRACION.md` §8, con el comando para
  volver a pruebas). Sigue sin validar la imputación a partidas en producción
  (`docs/ARCHITECTURE.md`, F-017).

## Lo que NO está verificado, y consta

- **R34**: el `/health` del transfer con `modo_pruebas` y `database` no se ha
  comprobado en caliente — su ingress es interno y no es alcanzable desde
  fuera, que es lo que la decisión D2 buscaba.
- **T29**: la prueba funcional de extremo a extremo se apoya en la
  confirmación del humano, **sin volcado**.
- **La Regla B nunca se ha ejercitado contra Sigrid real** (F-014).

## Hechos que no conviene volver a descubrir

- **Postventa, dos casados (F-050 R9; desde F-074):** el selector
  (`proponer`) casa la postventa con `origen.codigo` (leído en Sigrid) y el
  universo del sync con `obra.codigo` (el que manda la api); el registro ya
  no casa: escribe la partida de su obra guardada en el sync. Hoy coinciden;
  si alguna vez divergen, la propuesta del selector y la partida de su obra
  que enseña la celda (y que se registra) serían distintas.
- El api expone su salud en **`/api/v1/health`**, no en `/health`. El front,
  con Easy Auth, responde **401** a un `curl` anónimo, y el Portal **302**:
  no son caídas.
- `ruff` **no está instalado** en el venv de `dedicacion-api`.
- **Dos defectos del arnés**, anotados para `arnes-base`: `init.sh` confunde
  «no hay tests» (pytest código 5) con «los tests fallan» —desde la 1.7.2 es
  defecto CONOCIDO con ficha (F-041 en `albaranes`), aún sin arreglar—, y **la
  caché de suites cruza ramas**, que sigue sin ficha.
- **Los scripts de `infra/` solo se prueban ejecutándolos contra Azure**: cinco
  bugs salieron así, ninguno lo habría cazado un test offline.
- **Un fichero de rastro puede contener información única.** Resolver su
  conflicto de merge reescribiéndolo la destruye en silencio: pasó con el
  volcado de T13 y se recuperó del historial.
