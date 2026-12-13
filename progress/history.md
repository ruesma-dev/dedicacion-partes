<!-- progress/history.md -->
# Histórico del arnés

Registro append-only. El líder mueve aquí el resumen de cada feature terminada.

---

## 2026-08-19 · F-001 · Primera suite de tests de `dedicacion-api`: la regla del 100 %

Rama `feature/F-001-tests-estados-api` · `sdd: false` · rigor `estandar` ·
**APROBADO** por el reviewer · 5 commits locales (`5a1b54d` … `12be01e`).

**Qué cambió.** Tres ficheros nuevos bajo `services/dedicacion-api/tests/`
(`__init__.py`, `conftest.py` con el `sys.path.insert` en un único sitio, y
`test_estados.py` con 21 tests). **Cero ficheros de producción modificados**:
`domain/estados.py` se leyó, no se tocó.

**Qué se verificó (salida real).** `bash harness/init.sh` → ENTORNO LISTO,
exit 0, con `[OK] servicio api (services/dedicacion-api): pytest en verde` —
antes de F-001 esa línea era un AVISO de «sin directorio de tests». Suite: 21
passed en 0,10 s; `domain/estados.py` al 100 % (26/26 sentencias). Fase RED:
7 roturas deliberadas de `estados.py` en copia aislada, 7 cazadas; el
reviewer la reprodujo con los mutantes del generador real (16 muertos de 17,
y el único superviviente es el mutante equivalente que el implementer ya
había identificado y justificado por escrito). ruff sigue en los mismos 164
avisos de deuda previa; los ficheros nuevos salen limpios.

**Las dos puertas nuevas, verificadas de forma independiente.** Era la
primera vez que se ejercían en este repositorio. La puerta de cobertura salió
`N/A (F-001 no cambia líneas Python de producción frente a dev)` y la campaña
de mutación generó 0 mutantes. El reviewer no se fio del informe: leyó
`harness/alcance.py` (`DIRECTORIOS_EXCLUIDOS` incluye `tests` **como segmento
de ruta a cualquier profundidad**, pensado para monorepos) y
`harness/cobertura.py` (el `N/A` es una rama declarada que imprime su motivo,
distinta de aprobar en silencio), recalculó el alcance y añadió una prueba de
control. Conclusión: comportamiento correcto por diseño, no una puerta
esquivada. **La puerta de cobertura sigue sin estrenarse con datos reales**:
lo hará la primera feature que toque producción (F-002 o F-003).

**Decisiones tomadas.** `conftest.py` en vez de repetir el `sys.path.insert`
en cada test como hace el transfer. Dos casos de épsilon de más (99,995 % y
100,005 %) además de los que pedía el criterio: son los únicos que distinguen
`<=` de `<`, y así quedó demostrado al romper el código. Se cubrió también
`calcular_desviacion`, que el criterio no nombraba. Los 11 avisos de ruff que
introdujeron los ficheros nuevos se corrigieron en el acto (`7760080`), para
que la deuda previa no creciera con esta feature.

**Deuda que deja apuntada (declarada por ambos subagentes, no corregida).**
F-001 amplía de 4 a 6 los ficheros de cobertura versionados: añade
`services/dedicacion-api/.coverage` y `coverage.json`, siguiendo el
precedente de la raíz y del transfer. Ninguno está en `.gitignore`, así que
el portero ensucia `git status` cada vez que se ejecuta. Lo correcto es lo
contrario: ignorarlos y sacarlos del índice con `git rm --cached`. Como el
`.gitignore` lo deja el instalador del arnés, por la regla de propagación el
arreglo va también a `arnes-base`. Convertido en **F-009**.

**Propuestas de automejora del reviewer, pendientes de decisión del humano.**
(1) `CHECKPOINTS.md` C4 bis no dice qué hacer cuando *toda* la feature cae en
`DIRECTORIOS_EXCLUIDOS` (cobertura N/A y mutación 0 a la vez): propone hacer
regla explícita la mutación sobre el fichero que los tests nuevos cubren.
(2) `.claude/agents/reviewer.md`: cuando el alcance salga vacío, añadir como
paso el control positivo (generar mutantes del fichero de producción cubierto
y ejecutarlos contra la suite). (3) La caché del portero puede enseñar un
`[OK]` de un servicio sin que la suite se haya ejecutado en esa sesión: el
protocolo del reviewer debería obligar a lanzarla a mano. Las tres valen para
cualquier proyecto ⇒ van a `arnes-base`. Convertidas en **F-010**.

**Corrección menor anotada.** El «Cómo reproducirlo» del informe del
implementer manda `ruff` con el intérprete del venv del api, donde ruff no
está instalado. Con el de la raíz funciona.

Informes: `progress/impl_F-001.md`, `progress/review_F-001.md`,
`progress/mutacion_F-001.md`.

## 2026-08-19 · F-009 · Higiene: los artefactos de cobertura no se versionan

Rama `feature/F-009-higiene-coverage-gitignore` · `sdd: false` · rigor
`estandar` · **APROBADO** por el reviewer · 3 commits (`0aa68ed` … `d9d3e68`),
más `c5b258d` en el repositorio `arnes-base`.

**Qué cambió.** Los seis artefactos de cobertura versionados (`.coverage` y
`coverage.json` de la raíz, de `dedicacion-api` y de `dedicacion-transfer`)
salen del índice y entran en `.gitignore`. Ni una línea de Python tocada.

**Qué se verificó (salida real).** `git ls-files | grep coverage` no devuelve
nada. `bash harness/init.sh` ejecutado **dos veces seguidas** deja
`git status --porcelain` **vacío**, que era el criterio de aceptación central.
El portero sigue en verde y ni la puerta de cobertura ni la caché de suites se
resienten: las dos leen esos ficheros **del disco**, no de git, y los ficheros
se siguen generando.

**Por qué se hizo ahora.** Había estorbado tres veces en una sola tarde: en
F-001 se acabaron añadiendo dos artefactos más «por seguir el precedente»; en
F-002 y F-003 la campaña de mutación paralela —que exige árbol limpio— tuvo
que lanzarse con `--workers 1`; y el reviewer de F-003 llegó a interpretar el
árbol sucio como un posible rojo del portero.

**La propagación a `arnes-base`, que es lo más valioso.** El implementer no
copió la regla: encontró la causa. `GUIA_INSTALACION.md` ya mandaba añadir
`coverage.json` y `.coverage` al `.gitignore`, pero **como paso manual**, en
dos sitios distintos (al actualizar desde 1.1.0 y desde 1.2.x). En
`porcentajes` nadie lo hizo, que es exactamente lo que le pasa a un paso
manual. El commit `c5b258d` de `arnes-base` lo convierte en **mecanismo**: la
regla pasa al bloque gestionado por el instalador (`harness/gitignore.arnes`),
con patrones sin anclar para que cubran la raíz y cualquier servicio de un
monorepo. Ningún proyecto nuevo heredará el problema.

**Puertas.** Cobertura y mutación salieron **N/A justificado** (cero líneas de
Python de producción en el alcance), verificado por el reviewer leyendo
`harness/alcance.py:112-124` y recalculando, con prueba de control incluida.
La fase RED no podía ser un test unitario: fue la traza real de
`init.sh` + `git status` ensuciándose antes y saliendo limpio después, y el
reviewer la **reprodujo**.

**Aviso vivo para el líder.** Las ramas de F-002 y F-003 todavía tienen esos
seis ficheros trackeados y los modifican. Al mergearlas, git puede
**reintroducirlos**: hay que comprobar `git ls-files | grep coverage` después
de cada merge.

Informes: `progress/impl_F-009.md`, `progress/review_F-009.md`.

## 2026-08-20 · F-003 · Las columnas `sigrid_*` de `asignacion` no están en el ORM

Rama `feature/F-003-orm-columnas-sigrid` · `sdd: true` · rigor `critico` ·
**APROBADO** por el reviewer (2ª pasada) · mergeada a `dev` en `0499153`.

**Qué cambió.** `_ALTERS` —la lista de `ALTER TABLE` escrita a mano en
`application/registro_sigrid.py`— desaparece. Las seis columnas `sigrid_*`
pasan al ORM, que queda como **única fuente de verdad**, y el DDL
complementario se **deriva** de él en `infrastructure/db/esquema.py`,
ejecutado desde `main.py` junto a `create_all` y **fuera de `build_app`**.

**Efecto colateral deliberado y valioso:** construir la app ya no abre
conexión a PostgreSQL. Antes, el constructor de `RegistroSigrid` lanzaba el
DDL, así que importar la aplicación exigía base de datos: por eso el servicio
no podía tener tests de API. Ahora puede.

**Verificado (salida real).** 84 tests en el api (63 de F-003 + 21 de F-001),
cobertura de líneas cambiadas **94,4 %** (51/54), **14 mutantes y 0
supervivientes**. La primera campaña dejó **2 supervivientes reales** y el
implementer escribió los tests que faltaban hasta matarlos, en vez de
justificarlos. Fase RED real: **41 failed + 20 errors** antes de existir
`esquema.py`. ruff: 164 → 162.

**T8 · verificación MANUAL contra la base real, EJECUTADA el 2026-08-20.**
Es la que de verdad cerraba la feature, porque la base local tiene datos y las
seis columnas ya creadas a mano: el resultado correcto era que no pasara nada.

| Paso | Resultado real |
|---|---|
| Fotografía previa | 14 columnas, **30 filas** en `asignacion` |
| Primer arranque (`python main.py`) | `Esquema verificado en BBDD 'dedicacion': 0 sentencias DDL aplicadas` |
| Segundo arranque | `0 sentencias DDL aplicadas` ⇒ **idempotente** |
| Fotografía posterior | 14 columnas, **30 filas** — idénticas |

Ningún `EsquemaNoDerivable`, ningún dato tocado.

**Queda fuera (T8 bis):** la traza de extremo a extremo —que un registro real
deje `sigrid_estado='registrado'` con su `sigrid_parte_cod`— exige escribir en
Sigrid vía `dedicacion-transfer`. Los `UPDATE` están verificados
**compilados** contra el dialecto PostgreSQL, no ejecutados.

**Nota de proceso.** La 1ª review fue CHANGES_REQUESTED **por el rastro del
líder**, no por el código: `progress/current.md` describía la sesión anterior
y no listaba T8 con su comando, que es donde `CHECKPOINTS.md` C4 la exige. El
reviewer lo argumentó bien: si la feature se cierra con `current.md` diciendo
que no hay nada en curso, T8 es exactamente la verificación que nadie ejecuta
nunca.

Informes: `progress/impl_F-003.md`, `progress/review_F-003.md`,
`progress/mutacion_F-003.md`.

## 2026-08-20 · Retiradas F-007 y F-010 (se hacen en `arnes-base`)

Decisión del humano. Las dos eran mejoras del **arnés genérico**, no de este
proyecto, y se abordan directamente en el repositorio `arnes-base`:

- **F-007** · dos defectos del instalador: arrastra su propio `.pytest_cache/`
  y los `__pycache__/` del payload, y no copia el `.gitattributes`.
- **F-010** · cinco automejoras del protocolo detectadas revisando F-001 y
  F-002: `CHECKPOINTS.md` no contempla la review de una fase; el reviewer
  debería hacer control positivo cuando el alcance de mutación salga vacío;
  la caché del portero puede enseñar un `[OK]` sin ejecutar la suite; un
  superviviente declarado «equivalente» debería traer demostración
  **ejecutable** y el reviewer reproducirla; y quitar código defensivo para
  matar un mutante obliga a verificar el invariante **en quien construye el
  dato**.

**No se pierden**: quedan escritas aquí y en los informes de review que las
originaron (`progress/review_F-001.md` §10, `progress/review_F-002_fase1.md`
§10, `progress/review_F-002_fase2.md` §11). Quien las implemente en
`arnes-base` tiene ahí el razonamiento completo y el caso real que las motivó.

**Reordenado el backlog** en la misma decisión: **F-008 (despliegue en Azure)
sube a prioridad 3**, justo detrás de F-002, para poder hacer pruebas en un
entorno desplegado.

## 2026-08-20 · Dos defectos del arnés detectados al cerrar F-004 (van a `arnes-base`)

Salieron al quedar F-004 en `blocked` por un rojo de `harness/init.sh` que
**no tenía nada que ver con la feature**. El diagnóstico es del implementer de
F-004 (`progress/impl_F-004.md`) y lo confirmó el líder.

**1. `init.sh` confunde «no hay tests» con «los tests fallan».** Si el
directorio `tests/` de un servicio existe pero no contiene ningún test,
`pytest` termina con **código 5** («no tests ran»), y la sección 7 bis trata
cualquier salida distinta de 0 como rojo. El caso real: al cambiar de rama,
git se llevó los `.py` de `services/dedicacion-front/tests/` —que solo
existen en la rama de F-008— pero dejó el directorio con `__pycache__`
dentro, así que el árbol tenía un `tests/` **vacío de tests pero existente**.
Arreglo propuesto: tratar el código 5 como el aviso que ya existe («sin
directorio de tests»), no como fallo.

**2. La caché de suites cruza ramas, y eso es más grave.**
`.arnes_cache/suite_front.ok` guardaba el hash del árbol del front **de la
rama de F-008**, donde sí hay tests, y por eso el rojo estuvo camuflado un
tiempo dando un `[OK]` heredado de otra rama. Es exactamente el riesgo que ya
había señalado el reviewer de F-001 («la caché puede enseñar un `[OK]` sin
que la suite se haya ejecutado»), ahora con un caso real: **el portero puede
dar verde por una suite que se ejecutó en otro sitio.**

**Desbloqueo aplicado aquí** (no toca el arnés): borrar el residuo
`services/dedicacion-front/tests/` con solo `__pycache__` dentro, su
`.pytest_cache` y la entrada de caché `suite_front.ok`. `init.sh` vuelve a
**ENTORNO LISTO** y el front recupera su aviso legítimo de «sin directorio de
tests» —legítimo porque su suite vive en la rama de F-008, sin mergear—.

**El arreglo de fondo va a `arnes-base`**, junto a lo que se retiró con F-007
y F-010: los dos defectos son del arnés genérico y los sufrirá cualquier
proyecto que trabaje con varias ramas.

## 2026-08-20 · F-004 · README del monorepo y arranque local en orden

Rama `feature/F-004-readme-monorepo` · `sdd: false` · rigor `documental` ·
**APROBADO** por el reviewer · commits `605c2d9` (README + test) y `fed6f9b`
(informe).

**Qué cambió.** `README.md` en la raíz (177 líneas), que no existía: qué es el
sistema y su flujo, los tres servicios con su puerto y **enlace** a su README
(sin duplicarlos), el arranque local en el orden que funciona, cómo comprobar
que va, qué NO hacer, el mapa del repositorio y el estado real del proyecto.
Más `tests/test_f004_readme.py`, que ata el README al código para que no se
pudra en silencio — no lo exigía el nivel `documental`, y el implementer lo
entregó igual.

**Se escribió con hechos, no con suposiciones**: el 2026-08-20 se levantó el
sistema entero en local por primera vez y se verificó cada paso antes de
documentarlo. El reviewer comprobó **una por una** todas las afirmaciones
verificables contra el código, no contra el informe, y no encontró ni una
discrepancia. La trampa conocida —el api expone su salud en
**`/api/v1/health`**, no en `/health`— quedó documentada con aviso propio y
con un test que impide que se degrade.

**El bloqueo que hubo, y que no era de la feature.** El implementer entregó su
trabajo commiteado pero marcó `blocked` por un rojo de `harness/init.sh`
ajeno: `services/dedicacion-front/tests/` existía con **solo `__pycache__`
dentro** —restos de la rama de F-008, donde sí hay tests—, así que `pytest`
devolvía código 5 («no tests ran») y el portero lo trataba como fallo. **Hizo
lo correcto al no arreglar `init.sh` por su cuenta**: el defecto es del arnés
genérico y arrastra propagación a `arnes-base`, así que paró y preguntó. El
líder borró el residuo y el portero volvió a ENTORNO LISTO. Los dos defectos
del arnés que esto destapó están anotados arriba, en la entrada del mismo día.
## 2026-08-20 · F-013 · Una línea sin partida no se escribe en silencio

Rama `feature/F-013-linea-sin-partida-confirma` · `sdd: false` · rigor
`critico` · **APROBADO** por el reviewer · 8 commits sobre `dev`.

**Qué cambió y por qué.** Cuando el casado de partida fallaba en obra normal,
el pipeline ponía `paride = 0`, dejaba un aviso informativo y **escribía la
línea igual**. En el preflight real del periodo 2026-07, ejecutado el
2026-08-20, eso eran **2.132,28 €** de una jefa de obra (Arriaza García,
Raquel · obra `0025` · `MJEFO` · `can=0.385` · `pre=5538.39`) colgando de la
obra **sin imputar a ninguna partida**, y nadie se enteraba. Por decisión del
humano, ahora **avisa y espera confirmación**, igual que la sobrecarga del
100 % que introdujo F-002.

**No se inventó mecanismo**: se reutilizó el `Conflicto` con motivo propio de
la Regla B de F-002, así que **F-013 no toca `dedicacion-api` ni
`dedicacion-front`** — verificado en el diff: 12 ficheros, ninguno de esos dos
servicios.

**Verificado (salida real, reproducida por el reviewer).** Cobertura de las
líneas cambiadas **100 % (24/24)**; **7 mutantes, 7 muertos, 0
supervivientes**, campaña reejecutada; **232 tests** en el transfer; portero
en verde. Fase RED auténtica: **26 tests fallando** antes de tocar el código,
con las líneas de las trazas contrastadas una a una por el reviewer.

**La interacción entre avisos, que era lo delicado.** Una misma línea puede
caer a la vez en «sin partida», «sobrecarga del 100 %» y pisado. Se decidió
enseñar **todos** los avisos, cada uno con su clave, porque cada uno es una
decisión distinta del usuario. Cubierto con 6 tests de interacción con la
sobrecarga, 3 con el pisado, 2 de postventa (uno de control positivo) y dos
de premisa que impiden que un escenario pase por el motivo equivocado.

**La guarda muerta de T5, con la lección de F-002 aplicada.** El commit
`89e0d29` quitó dos guardas defensivas para matar mutantes. Siguiendo la
recomendación §11.2 de la review de la Fase 2 de F-002, el reviewer **no** se
conformó con ver el mutante muerto: verificó el invariante **en quien
construye el dato** y confirmó que las dos guardas eran genuinamente
inalcanzables.

Informes: `progress/impl_F-013.md`, `progress/review_F-013.md`,
`progress/mutacion_F-013.md`.

## 2026-08-20 · F-002 · Fijar las reglas P4 y P5: postventa y conflicto

Rama `feature/F-002-reglas-postventa-conflicto` · `sdd: true` · rigor
`critico` · **tres reviews aprobadas**: fase 1, fase 2 y **cierre**
(`review_F-002_fase1.md`, `review_F-002_fase2.md`, `review_F-002_cierre.md`).
Mergeada a `dev` en `985054e`.

**El problema que resolvía.** El repositorio se contradecía sobre dos reglas
que deciden qué se escribe en Sigrid, con el README diciendo una cosa y los
docstrings otra. Ninguna de las dos versiones podía darse por buena sin
preguntar.

**Cómo se cerraron las dos decisiones.**
- **D1 (postventa)**: el humano confirmó obra `POSTV2` fija y partida por
  obra, y **se verificó con una lectura real** (consulta C2): 86 partidas de
  obra en el presupuesto, todas hojas, con `cod` y `res` en campos separados,
  así que el emparejamiento por **código exacto** que ya hacía el código era
  el correcto. El `'postventa-2'` de los docstrings era **falso**.
- **D2 (conflicto)**: el humano contestó con una **tercera opción** que no
  existía en el repositorio —varias partidas por trabajador sí, pero la suma
  del mes no pasa de 1—, lo que obligó a **volver a la PARADA 1** y rediseñar.
  La vieja P4 se partió en dos reglas: **identidad** (recurso + mes + código
  de hora + **partida**) y **capacidad** (el 100 % del trabajador), esta
  última avisando y esperando confirmación, y viajando como un `Conflicto`
  más para **no tocar `dedicacion-api` ni `dedicacion-front`**.

**Lo que se verificó, con salida real.** Fase 1: cobertura 96,8 %, 9 mutantes
y 0 supervivientes. Fase 2: **187 tests** en el transfer (eran 90), cobertura
**99,1 %**, 34 mutantes y **1 superviviente demostrado equivalente** con una
prueba ejecutable —la primera campaña dejó **8** y se atacaron los ocho, uno
de ellos destapando un fallo real: el `contexto` de un conflicto mostraba
líneas de **otro trabajador**—. Y **dos defectos reales corregidos**: el doble
`DELETE` del mismo `hmores.ide` (R13) y el filtro de `resolver_postventa` que
decía quedarse con las hojas y no lo hacía.

**T13 y T14, ejecutadas contra Sigrid real el 2026-08-20.** El preflight de
julio (13 obras, 4 líneas a escribir, 0 conflictos) y **la primera escritura
real de este sistema en el ERP**: `hmores.ide = 403039`, parte `PT26/00296`
creado, obra de pruebas `0404`. Volcados en `progress/sigrid_F-002.md`.

**Dos avisos que sobreviven al cierre, ambos con dueño en F-014.** Sigue viva
la fila de prueba en Sigrid; y **la Regla B nunca se ha ejercitado contra
Sigrid real**, porque el parte de la obra destino no existía y no había líneas
`M*` previas con las que chocar. Está probada offline, pero conviene que
alguien mire con atención el primer preflight real que sí tenga líneas previas.

**Lo que costó dos rechazos, y no fue el código.** Las reviews de la fase 1 y
del cierre se rechazaron por el **rastro documental**, siempre del líder: un
`current.md` que decía «no se ha tocado ni una línea de código» con siete
commits hechos, y —lo más grave— **el volcado de T13 perdido al resolver un
merge**, porque el líder reescribió `progress/current.md` entero sin darse
cuenta de que llevaba dentro evidencia que no estaba en ningún otro sitio. Se
recuperó del commit `01bf62a`. Lección: **un fichero de rastro puede contener
información única; resolver su conflicto reescribiéndolo la destruye en
silencio.**

## 2026-08-21 · F-015 · Alta en el Portal Ruesma: tarjeta y usuarios del grupo

`sdd: true` · rigor `documental` · **APROBADO** en la 2ª pasada de la review de
cierre · trabajada en `dev` (ver «Nota de método» abajo).

**El problema.** El sistema llevaba un día desplegado y funcionando en Azure,
pero **nadie podía llegar a él**: no había tarjeta en el Portal Ruesma desde la
que entrar, y la Enterprise App tiene **asignación requerida**, así que quien
no estuviera en el grupo `dedicacion-portal-users` no obtenía token **aunque
tuviera cuenta de Ruesma**. Solo estaba dado de alta el humano.

**El hallazgo de la spec, que cambió el trabajo.** No había que pedirle la
tarjeta a nadie: `front-portal` es un repositorio del propio humano y dar de
alta una app es **editar `public/assets/js/catalog.js` y desplegar**. La spec
salió en **104 líneas** porque el humano la pidió corta para hacerla juntos.

**Qué se hizo.** Entrada añadida al catálogo en la categoría *Obra*, icono
`chart` —`compare` ya lo usa «Comparativos» y confundiría un cuadrante de
porcentajes con una comparativa—, apuntando al FQDN del front y restringida
por el grupo. El humano la commiteó (`4d7cfa8` en `front-portal`), la desplegó
y dio de alta a **8 personas**. `docs/INTEGRACION.md` §5 y su copia
`azure-apps/dedicacion.md` explican cómo se llega, quién puede entrar y cómo
dar acceso a alguien nuevo, **sin listar a nadie**: son datos personales y
cambian, así que queda el comando para consultarlos.

**Una duda cerrada con evidencia en vez de con fe.** La spec advertía de que,
sin licencia Entra ID P1, la «asignación requerida» se ignora **en silencio** y
entraría cualquiera del tenant. Se comprobó: `appRoleAssignmentRequired = True`.
Era una duda buena — de haber sido falsa, se habría dado por protegido algo que
no lo estaba.

**El objectId del grupo no está en este repositorio.** Vive solo en el catálogo
de `front-portal`, que es donde el mecanismo del portal lo exige. Verificado con
`git grep` y con el guardián de secretos (53 tests).

**Los cuatro remates que costaron un rechazo, todos del líder.** El que más
daño hacía: la **cabecera** de `azure-apps/dedicacion.md` seguía diciendo que
la tarjeta y el alta «están pendientes» cuando llevaban un día en producción.
El cuerpo estaba bien, pero quien abre ese documento lee el recuadro, y sacaba
la conclusión contraria a la verdad. Los otros tres: `current.md` describiendo
una sesión ya pasada, `features.json` apuntando a una **rama inexistente**, y
una tarea sin marcar.

**Nota de método.** F-015 se trabajó **directamente en `dev`**, contra la regla
de una rama por feature. Se decidió a conciencia —no toca una línea de código
de este repositorio y se hizo intercalada con el despliegue en vivo, donde el
árbol tenía que estar en `dev` para corregir los scripts sobre la marcha— y
`features.json` lo **declara** en vez de mentir. El reviewer señaló que un
commit de F-008 (`a59b1b5`) está igual: es **deriva de método**, no un descuido
puntual. No es la norma y no debe volverse costumbre.

Informes: `progress/spec_F-015.md`, `progress/review_F-015.md`.

## 2026-08-21 · F-008 · Infraestructura y despliegue en Azure

`sdd: true` · rigor `critico` · **APROBADO** en la 3ª pasada de la review de
cierre (las fases 1–6 ya tenían la suya, `progress/review_F-008.md`).

**Qué se consiguió.** El sistema pasó de correr solo en un portátil a estar
**desplegado y en uso**: tres Container Apps en `rg-dedicacion-dev`, base
propia `dedicacion` en el servidor compartido, secretos en Key Vault por
identidad gestionada, Easy Auth con grupo de asignación requerida, y tarjeta en
el Portal Ruesma (esto último, F-015). El transfer **sigue en modo pruebas**.

**Tres hallazgos que salieron de escribir la spec, no de desplegar.** Los tres
eran defectos reales del código que nadie buscaba:

1. **`dedicacion-api` creaba la base de datos y el rol en cada arranque**,
   conectándose como **administrador del servidor**. Contra
   `psql-albaranes-rs9k2`, compartido con otros cuatro proyectos, eso es
   exactamente lo que el ecosistema prohíbe por escrito. Ahora
   `AUTO_CREATE_DATABASE` está apagado por defecto y **ni siquiera abre esa
   conexión** — se vio funcionar en el log del primer arranque en Azure.
2. **Los timeouts encadenados estaban al revés**: el front esperaba 120 s y la
   api 180 s, así que el front se rendía **antes** y el usuario habría visto un
   error de un registro que sí se estaba completando.
3. **El transfer no tenía `Dockerfile`.** Era el único de los tres.

**Cinco bugs más, que solo aparecieron desplegando de verdad.** Ninguno lo
habría cazado un test offline, porque todos son de la interacción real con `az`
y con PowerShell 5.1: el flag `-d` frente a `-n`; **`az ... show` devolviendo
error cuando el recurso no existe** —que con `ErrorActionPreference = "Stop"`
aborta el script, y afectaba a cuatro sitios—; el bloque `DO $rol$` troceado
por `--querytext`; `az keyvault create` no idempotente pese a prometerlo; y el
fallo al escribir `imagenes.json` **después** de haber publicado las tres
imágenes, que dejó el despliegue creyendo que no existían.

**Lo que costó tres pasadas de review, y no fue el código.**

- **Una explicación falsa mía.** Escribí en el script que en PS 5.1 un
  `New-Object` anidado como argumento de un método estático «no resuelve». El
  reviewer lo **reprodujo** y demostró que es falso, con un contraejemplo del
  propio repositorio (`setup_front_easyauth.ps1`, que usa ese constructo y
  funcionó). El arreglo era correcto pero la causa raíz **quedó sin
  identificar**, y ahora el script lo dice así en vez de enseñar una causa
  inventada que alguien copiaría a otro proyecto.
- **El digest del inventario no tenía portero**, justo el campo que se tecleó
  a mano tras el fallo del script. Se podía borrar y la suite seguía verde.
- **La decisión D5 no tenía dueño: nadie.** Viajaba dentro de T30, T30 se movió
  a F-015 y F-015 solo se llevó la mitad. Ahora es **F-016**. Lo que está en
  juego: api y transfer **comparten function key**, así que lo único que impide
  que la api escriba en el ERP es que su código no tiene rutas de escritura.
- **La fuente de verdad contradecía a su propia copia.** `docs/INTEGRACION.md`
  seguía diciendo que faltaba la tarjeta mientras `azure-apps/dedicacion.md` ya
  decía que estaba en uso: **la copia bien y la fuente mal**, al revés de la
  regla que el documento se impone. El reviewer lo había avisado una pasada
  antes y F-015 cerró sin recogerlo.

**Lo que se declara NO verificado, a propósito.** El nivel `critico` exige
decir la verdad, no aparentarla: **R34** (el `/health` del transfer con
`modo_pruebas` y `database`) no se comprobó porque el servicio tiene ingress
interno y no es alcanzable desde fuera — que es justo lo que la decisión D2
buscaba; y **T29** se apoya en la **confirmación del humano, sin volcado**.
Ambas cosas constan en el texto de sus propias tareas, no en una nota al pie.

**Y no se llamó a `registro/ejecutar` desde el entorno desplegado**, por
acuerdo: habría escrito más líneas `PRUEBA-PORC` indistinguibles de la de T14,
que entonces seguía viva.

Informes: `progress/impl_F-008.md`, `progress/review_F-008.md`,
`progress/review_F-008_cierre.md`, `progress/spec_F-008.md`.

## 2026-08-22 · Arnés actualizado a 1.7.3

De **1.5.2** a **1.7.2** y, con el correctivo de abajo, a la **1.7.3** que
nació aquí. Todo en la rama `chore/arnes-1.7.2`. El instalador aplicó
lo genérico (agentes, `harness/*.py`, `rigor.json`, `SPECS.md`, 15 tests
nuevos) y conservó los seis ficheros adaptados; `CHECKPOINTS.md` y
`harness/init.sh` se fusionaron a mano para quedarse con las mejoras genéricas
sin perder lo del monorepo. Portero en verde: **354 tests, 1 skipped**.

Lo que cambia para trabajar aquí:

- **Puerta nueva de tamaño del papeleo** (`init.sh` sección 7 quater, topes en
  el bloque `tamano` de `harness/rigor.json`): requirements 150, design 250,
  `impl_F-XXX.md` 220, `review_F-XXX.md` 140 líneas. Mide **solo la feature en
  curso**: lo viejo queda amnistiado, lo que se retome y edite pasará a
  medirse. Pasarse pone el portero en **rojo**.
- **`nivel_por_defecto` pasa de `critico` a `estandar`.** No afecta hoy: las 14
  features declaran su `rigor` explícitamente. A partir de ahora, `critico` se
  declara, no se hereda.
- **Campañas `estandar` muestreadas a 20 mutantes** con semilla fija; sus
  números **no** son comparables con los de campañas anteriores. Campaña
  entera: `--max-mutantes 0`.
- **El reviewer reejecuta la campaña por debajo de 60 segundos** (antes 5
  minutos) y revisa **incremental** desde el último SHA aprobado, declarándolo
  en la primera línea de su informe. Reglas **RM1–RM6** en `CHECKPOINTS.md` C4
  bis y en `.claude/agents/reviewer.md`.
- **Timeout y workers de mutación se calculan solos**: el timeout se deriva de
  la línea base medida (`timeout_por_mutante_s` es ahora un **suelo**) y los
  workers por defecto bajan a `min(max(1,(núcleos-2)//2),4)`.
- **Códigos de salida nuevos de `harness.mutacion`**: `2` alcance vacío, `3`
  cero mutantes generados (sin informe). Un guion que encadene campañas debe
  tratarlos como fallo.
- **Uno de los dos defectos del arnés que anotamos ya tiene ficha**: pytest
  código 5 («ningún test recogido») contado como verde es el defecto CONOCIDO
  que la 1.7.2 declara **sin arreglar** (F-041 en `albaranes`, rigor
  `critico`). Mientras viva, una campaña de una sola pasada no vale como
  evidencia: contrástala con otra (`--workers 1`). El segundo —la caché de
  suites cruza ramas— sigue sin ficha.
- **Defecto de la 1.7.2 encontrado y corregido aquí**: la puerta de tamaño
  medía también las features `done`, y F-015 declara `branch: "dev"` (se hizo
  en la rama base), así que su review de 546 líneas dejaba `dev` en **rojo
  permanente**. La sección 7 quater descarta ahora el papeleo cerrado, con test
  en `tests/test_tamano.py`. **Portado a `arnes-base` como 1.7.3** por la regla
  de propagación, y reinstalado desde ahí: este repo lleva ya la 1.7.3. El
  commit de `arnes-base` (`a695c32`) está **pusheado** a
  `ruesma-dev/harness-ruesma`.
- `ruff` pasa de 179 a 185 avisos: los seis nuevos son del código del arnés que
  acaba de entrar. Deuda previa, no bloquea.

> Pasado aquí desde `current.md` el 2026-09-30, al pedirlo la review de
> F-022 (C2): `current.md` debe describir solo la sesión activa.

## 2026-09-30 · F-022 · El transfer busca cada obra por código y empresa

Rama `feature/F-022-transfer-obra-por-empresa` · `sdd: true` · rigor `critico` ·
**APROBADO** por el reviewer en la pasada 2 (la pasada 1 pidió cambios solo por
el rastro de `current.md`, no por el código). Spec aprobada por el humano el
2026-09-29 con D1-D4; la D5 (el recurso tampoco mira la empresa) pasó a F-026,
que queda como requisito de F-018.

**Qué cambió.** El transfer busca cada obra por código **y** empresa
(`con.emp`), en SQL y en Python, y falla en vez de elegir si hay dos fichas en
la misma empresa. La empresa viaja en cada línea; la pone la api con
`EMPRESA_IMPUTACION` (1 por defecto) hasta que la elija el usuario (F-024).
Una línea sin empresa o de obra de otra empresa se **omite con motivo**; una
petición que mezcla empresas es **422**. Fuera `SIGRID_EMPRESA`. Regla nueva
`docs/ARCHITECTURE.md#regla-empresa`; `azure-apps/dedicacion.md` refrescada.

**Verificado.** `init.sh` en verde (355 passed, 1 skipped); cobertura de líneas
cambiadas 97,4 %; mutación **28/28 muertos**, reejecutada por el reviewer; RED
de T2 reproducida por el reviewer en un worktree aislado; POSTV2 en empresas 1
y 28 en los dos órdenes; ningún assert anterior cambia. **T10 (MANUAL) cumplida
el 2026-09-30** con un preflight real de solo lectura: obra 0658, postventa y
destino `0404` en la empresa 1; y las obras 0009 y 0025 del maestro local, que
son fichas de Porsan, salen omitidas por R11 con datos reales.

**Lo que dejó para después.** ruff pasa de 185 a 193 avisos (estilo de los tests
nuevos, deuda previa). La primera campaña dio dos falsos supervivientes que no
se reproducían con la caché limpia: van como encargo a `arnes-base`, junto con
la contradicción C5/MANUAL (`357522c` en `arnes-base`). El preflight publica
`partidas_postventa` también en obras sin postventa: recogido en F-025.

Informes: `progress/impl_F-022.md`, `progress/review_F-022.md`,
`progress/mutacion_F-022.md`. Detalle de sesión que se retiró de `current.md`:

## F-022 · El transfer busca cada obra por código y empresa

- Rama `feature/F-022-transfer-obra-por-empresa`. Spec aprobada por el humano
  el 2026-09-29 (D1-D4; la D5 pasa a F-026). Implementer terminado
  (`progress/impl_F-022.md`); T1-T9 y T11 hechas, **T10 es MANUAL del humano**
  y está pendiente (abajo).
- **Para pasar a `done` falta solo el commit del humano en `azure-apps`.**
  T10 está cumplida (abajo) y la review está aprobada.
- **Al cerrar**: pasar a `history.md` la sección «Revisión de negocio del
  2026-09-29» (observación 3 de la pasada 2) y anotar ruff 185 → 193.
- Observaciones de la review 1, **recogidas**:
  - En los cortes R3/R11 `obra_destino` publica la obra de entrada con
    `empresa: null`. Queda como criterio en **F-024** (`features.json`).
  - Esta rama toca en `features.json` las entradas de F-018, F-023 y F-026.
    **Al mergear F-023 después**, resolver el conflicto de `features.json`
    fusionando las entradas, sin reescribir el fichero (ver «Hechos»).
  - Automejoras del arnés (C5 contra MANUAL; falsos supervivientes con
    caché previa): por decisión del humano van al **backlog de `arnes-base`**
    como `ENCARGO_pendiente_*.md` (commit `357522c` en `arnes-base`, sin
    push). No se tocan en este repositorio.

Detalle del implementer (desviaciones, todas aceptadas por la review 1):

- Desviación menor (orden, no alcance): `empresa=1` en las LÍNEAS de los
  dobles (`conftest.linea()`, `test_pipeline_offline.lineas_entrada()`) entra
  en el commit de T3 y no en el de T4. Con las reglas nuevas, una línea sin
  empresa se omite, y sin ese dato la suite quedaba en rojo (91 fallos) entre
  T3 y T4. Ningún assert cambia.
- T4: el doble de `conftest.py` conoce ahora la obra `0001` (constante
  `OBRA_SIN_PARTIDA_PV`). `test_f013_la_postventa_sin_partida_se_sigue_omitiendo`
  la usa como origen y, desde F-022, el origen se resuelve también en pruebas
  (R10; design §8, riesgo asumido). Es dato del doble; el test no cambia.
- T6: `RegistroSigrid` exige `empresa_imputacion` (design §4.8, sin valor
  por defecto), así que las tres construcciones de `test_f003_esquema.py`
  pasan `empresa_imputacion=1`. Solo el argumento; ningún assert cambia.
- **T8, desviación que decide el humano.** La copia
  `azure-apps/dedicacion.md` ya divergía del cuerpo de `docs/INTEGRACION.md`
  ANTES de F-022, en 4 bloques ajenos a esta feature: (1) §1, `ruesma_rep`
  «no es una réplica, es la base documental» — corrección hecha en la copia
  por `sigrid-api` (commit `a40684f` de azure-apps, 2026-09-05) que
  `INTEGRACION.md` no tiene; (2) §5, tarjeta del Portal y (3) «Quién puede
  entrar», redactados distinto desde la copia inicial (`08676ac`); (4) §6,
  filas de FQDN que la copia no lleva. Copiar el cuerpo entero habría
  BORRADO la corrección (1). Se hizo lo no destructivo: cabecera (commit
  `f9b3a46`, fecha 2026-09-29) y las tres piezas de F-022 copiadas LITERALES
  de `INTEGRACION.md` (fila `EMPRESA_IMPUTACION`, fila del transfer sin
  `SIGRID_EMPRESA`, párrafo §9). El `diff` del cuerpo ya no tiene ninguna
  diferencia de F-022, pero conserva esos 4 bloques. **Pendiente del humano**:
  revisar y hacer el commit en `azure-apps` (sin commit por el agente), y
  decidir si la corrección de `ruesma_rep` se porta a `INTEGRACION.md` (fuera
  del alcance de F-022).
- T9: campaña completa en serie (`--workers 1`: el fichero sin versionar
  `progress/explore_grafico_parte.md` impide la paralela y no es nuestro).
  Primera pasada (SHA `c4d9c3e`): 29 mutantes, 5 supervivientes; dos de
  ellos (`registro_pipeline.py:109` y `:116`) resultaron FALSOS: aplicados a
  mano en el árbol, los mata `test_f002_r11_modo_pruebas_destino_y_partida`.
  Esa pasada se DESCARTA. Se arreglaron los otros tres (mensaje de obra
  ambigua con el código pedido; test de los datos del script manual), se
  borraron `__pycache__`/`.pytest_cache` y se relanzó: **28/28 muertos, 0
  supervivientes** (SHA `dfe079d`, `progress/mutacion_F-022.md`).

### F-022 · verificación MANUAL pendiente (humano) — T10 / M1

Preflight real, **solo lectura**, con el transfer en modo pruebas (API 8090 y
transfer 8006 en local), sobre un periodo con al menos una línea de
postventa:

    curl -s -X POST http://127.0.0.1:8090/api/v1/periodos/AAAA/MM/registro/preflight -H "Content-Type: application/json" -H "X-Usuario: <usuario>" -d "{}"

Comprobar, en la obra con postventa: `obra_postventa.empresa == 1`,
`obra_destino.codigo == "0404"` y `obra_destino.empresa == 1`. **NO** se lanza
`registro/ejecutar`.

**Resultado real (2026-09-30, lanzado por el humano con
`t10_preflight_f022.ps1`, API y transfer de la rama F-022 en local, transfer
con `modo_pruebas=true`, `obra_pruebas=0404`, base `ruesma`): CUMPLIDA.**

- **2026-07, obra 0658:** línea de postventa con `obra_postventa` = `0404`
  empresa 1 (en modo pruebas la postventa también se desvía) y `obra_destino`
  = `0404` empresa 1. Es la única obra de julio cuya postventa casó con una
  partida de POSTV2.
- **2026-07, obras 0009 y 0025 (fichas de Porsan del maestro local):** sus
  líneas salen **omitidas** con «la obra … es de la empresa 28 y la línea se
  imputa a la empresa 1: no se escribe». Es R11 con datos reales. Antes de
  F-022 esas líneas iban contra la ficha de Porsan. Hasta que F-023 y F-024
  arreglen el maestro, **el usuario verá estas omisiones en el preflight**.
- **2026-08, obras 0455 y 0465:** POSTV2 se resuelve en la empresa 1 **sin
  ambigüedad** (se leen sus partidas), pero las obras no casan con ninguna
  partida («no casa con ninguna partida de POSTV2»). No es de F-022: es el
  universo de postventa de F-025.
- Primera ejecución de agosto: el script dio `OK` **sin haber comprobado
  nada**, porque ninguna línea tuvo destino de postventa. Se corrigió el
  script (ahora dice «NO CONCLUYENTE») y se repitió en julio.
- Hallazgo menor, anterior a F-022: el preflight publica
  `partidas_postventa` también en obras sin líneas de postventa (el catálogo
  `_nodos_pv` se queda en la instancia del pipeline entre llamadas).
  Inofensivo; pendiente de ficha.


## 2026-09-29 · Revisión de negocio: F-022 a F-031 entran al backlog

Negocio revisó la app en uso y salieron fallos y peticiones. Se dan de alta
en la rama `chore/backlog-f022-f031`, ya mergeada en `dev` (`01671a9`, sin push):

- **Fallos de maestros**, diagnosticados con evidencia en
  `progress/explore_maestros_sync.md` y `progress/explore_eusebio.md`:
  - F-022: el transfer busca la obra sin empresa. POSTV2 existe en las
    empresas 1 y 28. **Bloquea F-018.** (F-022 es la feature en review, arriba; F-018 sigue `pending`.)
  - F-023: el sync no lee la empresa y no usa el estado del recurso.
  - F-025: las obras de postventa están CERRADAS y el filtro de estado las
    quita.
  - F-026: el recurso de Eusebio Vindel Duro tiene vacío «Empleado
    asociado» (`res.conide`).
- **Peticiones**:
  - F-024: selector de empresa.
  - F-027: deshacer solo lo propio.
  - F-028: borrar lo que está en pantalla.
  - F-029: selección múltiple y completar hasta el 100 %.
  - F-030: dedicación por días, bajas e incidencias.
  - F-031: MCP para IA.
  - Se amplían F-020 (quitar la columna E del Excel) y F-021 (el filtro
    por obra marca a los asignados en Sesame).
- Las decisiones del humano de ese día están escritas en la descripción de
  cada entrada.
- **Pendiente de negocio:**
  - Si encargados y gruistas se dan de alta sin ficha de empleado a
    propósito (decide cómo se arregla F-026).
  - Objeción, si la hay, a que una obra cerrada se ofrezca solo como
    «Postv-» (F-025).
- **Por lanzar contra Sigrid (solo SELECT):** las tres consultas de
  `progress/explore_eusebio.md`, que confirman la causa de F-026.

## 2026-10-01 · F-023 · Sync de maestros: todas las empresas y activo según el estado del recurso

Rama `feature/F-023-sync-empresa-y-estado-recurso` · `sdd: true` · rigor
`critico` · **APROBADO** por el reviewer en la pasada 3. La pasada 1 aprobó el
código; la 2 aprobó T9 pero pidió cambios porque la D1 seguía abierta en el
rastro (error del líder: la cerró en 2 de sus 4 sitios); la 3, documental.

**Qué cambió (solo `dedicacion-api`).** Obras y trabajadores guardan su
empresa (`con.emp`), con la columna en el ORM y sin DDL a mano. El sync trae
**todas las empresas**; el dedupe por persona no las mezcla y descarta los
recursos de otra empresa que la ficha. **Inactivo = fecha de baja del
concepto del recurso** (`con.fecbaj > 0`, D1 cerrada por el humano con
`progress/explore_estado_recurso.md`, sin lanzar Q1): el tipo 33 no tiene
estados en `conest`, así que la lista de estados queda vacía a propósito. Se
quita el filtro de `emphis`. Preview y sync aplican el mismo criterio.

**Verificado.** 53 tests nuevos offline; cobertura de líneas cambiadas 100 %;
mutación **33/33**, reejecutada por el reviewer; RED real en T1 y en T9.
**T11 (MANUAL) cumplida**: sync real contra la BBDD local, 0 filas activas sin
empresa. **T10 (MANUAL) cumplida con evidencia alternativa, por decisión del
humano (D5)**: no se contrastó la lista de inactivos de negocio; el preview
real excluye **535** recursos por fecha de baja, la misma cifra que midió el
data mart por otra vía. Es más débil que la lista y consta así.

**Pendiente y avisos.** **No se despliega sin F-024**: sin selector, el
cuadrante mezcla empresas (la BBDD local ya las tiene mezcladas tras T11). Las
filas desactivadas conservan `empresa` NULL; su efecto en el filtro va en
F-024. Automejoras al backlog de `arnes-base` (`5724ad4`, `c94c072`,
`9cd66b3`).

Informes: `progress/impl_F-023.md`, `progress/review_F-023.md`,
`progress/mutacion_F-023.md`, `progress/explore_estado_recurso.md`. Detalle de
sesión retirado de `current.md`:

## F-023 · Sync de maestros: todas las empresas y activo según el estado del recurso

- Rama `feature/F-023-sync-empresa-y-estado-recurso`, con `dev` traído
  (`792870f`, incluye F-022). Estado `in_progress`. Spec aprobada el
  2026-09-29; decisiones en `features.json`.
- **Implementer terminado**: T1-T8 y T12 hechas, un commit por tarea más dos
  de ajuste (`5ae53d1` … `19d4f40`); informe `progress/impl_F-023.md`, con
  mutación 33/33 y dos desviaciones menores, aceptadas. **Review APROBADA**:
  campaña reejecutada 33/33, cobertura 100 % (67/67), 0 avisos de ruff nuevos.
- Observaciones de la review, **recogidas**:
  1. R12 y el JOIN a `conest` del recurso quedan inertes (el tipo 33 no tiene
     estados) y la comparación es por subcadena: un `"1"` casaría `"10"`. **Al
     cerrar T9**, el líder corrige el comentario de `config.yaml` (para
     recursos no hay literales; el criterio es la fecha de baja). Simplificar
     R12 sería otra feature, si el humano la quiere.
  2. T11 corregida abajo: las filas **desactivadas** conservan `empresa` NULL
     (el upsert solo escribe las recibidas). Aviso llevado a F-024.
  3. **T9 antes del merge a `dev`**, no solo antes del despliegue: sin el
     criterio, esta rama mete en el maestro ~535 personas de baja como recurso
     que hoy filtra `emphis`.
  - Automejora (C4: comprobar que el resultado esperado de una MANUAL es
    alcanzable) → encargo en el backlog de `arnes-base`.
- **Explorador (D1)** → `progress/explore_estado_recurso.md`: el «rojo» de
  Administración es la **fecha de baja del concepto del recurso**
  (`con.fecbaj > 0`); el tipo 33 no tiene estados en `conest`. **Aceptado por
  el humano el 2026-10-01 y aplicado en T9** (`9b9c1d9`).
- **No se despliega sin F-024** (D4: sin selector, una persona con fichas en
  dos empresas sale dos veces). Mergear a `dev` no despliega.

#### Verificaciones MANUAL (humano) de F-023

- **T9 · D1 — CUMPLIDA (2026-10-01)**: decidida por el humano, sin lanzar Q1:
  inactivo = fecha de baja del recurso. Implementada en `9b9c1d9`:
  `excluir_recurso_con_fecha_baja: true`, lista de estados vacía con
  comentario corregido (observación 1 de la review), `r5` y `r18` adaptados
  con fase RED real, mutación 33/33, `init.sh` en verde. Review pasada 2:
  código y tests **aprobados**; CHANGES_REQUESTED solo porque la D1 seguía
  abierta en otros sitios del rastro (corregido). Pasada 3 (documental):
  APPROVED; sus dos observaciones, recogidas. Automejora → encargo `c94c072` en `arnes-base`.
- **T10 · R19 y D6**: con la API local apuntando a Sigrid,
  `GET http://localhost:8090/api/v1/sync/preview`. Comprobar que no llega
  truncada, que los recursos inactivos que señaló negocio (lista D5, **aún no
  entregada**) salen en `excluidos_por_estado_recurso`, y revisar
  `por_empresa`. Resultado: _pendiente_.
- **T11**: API contra la BBDD local `dedicacion`; comprobar que el esquema
  añade `empresa` a `trabajador` y `obra`; `POST /api/v1/sync` y
  `SELECT empresa, COUNT(*) FROM obra WHERE activa GROUP BY empresa` y
  `SELECT empresa, COUNT(*) FROM trabajador WHERE activo GROUP BY empresa`,
  sin NULL. Las filas desactivadas **sí** pueden quedar con NULL, y es
  correcto (observación 2 de la review). **Resultado real (2026-10-01,
  humano, `t11_sync_f023.ps1`, API de `dev` contra la BBDD local): CUMPLIDA.**
  La columna `empresa` existe en `obra` y `trabajador`; **0 activas con
  empresa NULL** en las dos (obras activas 453 en 19 empresas, 313 de la 1;
  trabajadores activos 179: 171 de la 1, 4 de la 18 y 4 de la 31). Las
  desactivadas (469 obras, 427 trabajadores) quedan con NULL. Sync:
  empleados 179 recibidos, 32 altas, 147 actualizados, 28 desactivados;
  obras 453 recibidas, 6 altas, 447 actualizadas, 167 desactivadas; 6,0 s.
  Preview: 1.358 brutos, **535 excluidos por fecha de baja del recurso**
  (la misma cifra que midió el explorador en el data mart: cruce
  independiente del criterio), 642 sin código M*, 0 por recurso de otra
  empresa, 29 con baja laboral (informativo); no llegó truncado.

## 2026-10-01 · F-024 · Selector de empresa arriba a la derecha, Ruesma por defecto

Rama `feature/F-024-selector-empresa` · `sdd: true` · rigor `estandar` ·
**APROBADO** por el reviewer a la primera. Prioridad subida a 2 por el humano:
sin ella no se despliegan F-022 ni F-023.

**Qué cambió (tres servicios).** API: regla de visibilidad por empresa en el
dominio, un único punto de filtro para cuadrante, fila, guardar, deshacer, las
dos copias, resumen, export y registro; `GET /api/v1/empresas`; parámetro
`empresa` (entero > 0) en las rutas del periodo; cada línea se imputa a la
empresa **elegida** y `EMPRESA_IMPUTACION` pasa a ser la por defecto (D6).
Transfer: el corte por obra de otra empresa publica la obra de origen
resuelta (recogido de la review 1 de F-022); contrato intacto. Front: selector
en la barra superior, empresa en la URL y en cada llamada, marcas «sin
empresa» y «otra empresa», sin lógica de negocio.

**Verificado.** Cobertura 100 % (105/105); mutación 17/17; único assert
anterior cambiado, el de F-022 previsto en el design. **T11** (copia en
`azure-apps`, `f6ef278`) y **T13** (prueba en local: parte visual confirmada
por el humano; parte de API ejecutada por el líder y repetida por el humano
con el mismo resultado) cumplidas. Sin ejercitar con datos reales: el
preflight con la 18 (R19), porque no tiene líneas en julio; lo cubren tests.

**Decisiones de cierre.** **T12 sustituida por F-032**: el humano decide que
los nombres de empresa salgan de Sigrid (`auxemp`) y no de `config.yaml`.
Observación O1 de la review (guardar/deshacer/copiar no comprueban
visibilidad) → criterio de F-031; O2 y O3, descartadas por cosméticas.
Automejora → `arnes-base` (`2182089`). **F-022, F-023, F-024 y F-032 se
despliegan juntas.**

Informes: `progress/impl_F-024.md`, `progress/review_F-024.md`,
`progress/mutacion_F-024.md`, `progress/explore_nombres_empresas.md`. Detalle
de sesión retirado de `current.md`:

## F-024 · Selector de empresa arriba a la derecha, Ruesma por defecto

- Rama `feature/F-024-selector-empresa`. Spec aprobada por el humano el
  2026-10-01 con D1-D7 (`features.json`). Plan confirmado.
- **Implementer terminado**: T1-T10 y T14, un commit por tarea más dos de
  estilo (`1b0bc40` … `2cbe55c`); informe `progress/impl_F-024.md`. Toca los
  tres servicios; contrato API ↔ transfer intacto; único assert anterior
  cambiado, el de F-022 que declara design §7. Mutación 17/17. **Review APROBADA** a
  la primera (`progress/review_F-024.md`): cobertura 100 % (105/105), las ocho
  rutas del periodo con filtro, front sin lógica, contrato intacto.
- Observaciones de la review, **recogidas o descartadas por escrito**:
  - O1 (guardar/deshacer/copiar no comprueban visibilidad) → criterio nuevo
    de **F-031**: un MCP que escriba es un segundo cliente.
  - O2 (`?empresa=99` queda en la URL) y O3 (`cerrar`/`reabrir` ignoran
    `?empresa=`): **descartadas**, cosméticas e inocuas.
  - O4 (el cambio del transfer no genera mutantes): sostenido por la RED de
    T7 y los tests de R20; nada que hacer.
  - Automejora de C4 bis → encargo en `arnes-base`.
- **Mergeada a `dev`** tras la review (T11-T13 bloquean el `done`, no el
  merge).
- **Explorador (T12), terminado**: nombres de las 19 empresas desde tres
  vistas del data mart que coinciden (18 = RUESMA SERVICIOS SL, 31 = UTE
  RUESMA-INESCO TOLEDO; 1 y 28 confirmadas). Informe en el scratchpad del
  líder; se versiona como `progress/explore_nombres_empresas.md` al cerrar
  T12. **Propuesta al humano, pendiente de su respuesta**: poner los 19 en
  `config.yaml` tal cual y dar T12 por cumplida sin consultar sigrid-api.

#### Verificaciones MANUAL (humano) de F-024

- **T11 — CUMPLIDA (2026-10-01)**: el líder, con autorización del humano,
  copió a `azure-apps/dedicacion.md` las cuatro piezas de T10 literales
  (cabecera, fila de `EMPRESA_IMPUTACION`, párrafo de `GET /api/v1/empresas`
  y §9) sin reescribir el resto; commit `f6ef278` en `azure-apps`.
- **T12**: nombres de las empresas con trabajadores activos (18 y 31) en
  `config.yaml` `empresas.nombres`. Hoy lleva solo 1 y 28 (D1). El
  explorador tiene los nombres (arriba), pendiente de que el humano los
  acepte; la alternativa es `SELECT numemp, res FROM dbo.auxemp WHERE numemp
  IN (1, 18, 28, 31)` por sigrid-api. Resultado: _pendiente_.
- **T13 — CUMPLIDA (2026-10-01)**, con un punto sin ejercitar. Parte
  visual: confirmada por el humano en `http://localhost:8080` (selector con
  Ruesma por defecto, cambio a la 18 con `?empresa=18` que sobrevive al
  recargar, marcas de otra empresa). Parte de API: `t13_selector_f024.ps1`
  (solo lectura, sin `ejecutar`), API y transfer de `dev` con modo pruebas:
  `/empresas` da por defecto la 1 y la lista 1, 18, 31; julio 2026 con la 1,
  180 trabajadores (igual sin `?empresa`), líneas de 0009 y 0025 marcadas
  `otra_empresa` (empresa 28) y omitidas en el preflight con
  `obra_destino.empresa == 28`, nada escrito; con la 18, 4 trabajadores y 8
  obras (313 con la 1); 9 trabajadores visibles «sin empresa». **Sin
  ejercitar con datos reales**: el preflight con la 18 (R19, D3), porque la
  18 no tiene líneas en julio; lo cubren los tests de `test_f024_registro_empresa.py`.

> **Aviso de despliegue:** F-022 y F-023 están en `dev` pero **no se
> despliegan sin F-024** (sin selector, el cuadrante mezcla empresas). La
> BBDD local ya tiene maestros de todas las empresas desde T11 de F-023.

## 2026-10-01 · F-032 · Nombres de empresa sincronizados desde Sigrid

Rama `feature/F-032-empresas-desde-sigrid` · `sdd: false` · rigor `estandar` ·
**APROBADO** por el reviewer en la pasada 3. La pasada 1 aprobó código, tests y
campaña; la 1 y la 2 se rechazaron **solo por el rastro del líder** (manual sin
comando exacto ni `azure-apps` pendiente; después, el script citado desde el
scratchpad de la sesión, cuya ruta con UUID dejó `init.sh` en rojo).

**Qué cambió.** Nace de la T12 de F-024: el humano decidió que los nombres del
selector salgan de Sigrid y no de `config.yaml`. El sync de maestros lee el
catálogo `auxemp` (solo lectura) y lo guarda en la tabla `empresa` (ORM, clave
`numemp`, upsert idempotente); el preview informa de las empresas leídas;
`GET /api/v1/empresas` da nombre y `de_baja` de la tabla; fuera
`empresas.nombres`. Una empresa de baja o desactivada con trabajadores activos
se enseña marcada «(de baja)», nunca oculta (decisión del humano). El front
solo pinta la marca. El script de la manual queda versionado en
`scripts/verif_f032_empresas.ps1`.

**Verificado.** 32 tests nuevos; mutación con muestreo estándar, 2
supervivientes reproducidos a mano y cazados con tests; tests de F-024 que
fijaban `empresas.nombres` sustituidos por equivalentes sin cambiar valores
esperados. **Resultado real (2026-10-01, humano, `scripts/verif_f032_empresas.ps1`, api de `dev` con F-032 contra la BBDD local): CUMPLIDA.** Preview: 38 empresas leídas, 0 sin número, ninguna de baja. Sync: empresas 38 recibidas y 38 altas; empleados y obras sin cambios (179 y 453 recibidos). `/empresas`: por defecto 1; 1 = CONSTRUCCIONES RUESMA, 18 = RUESMA SERVICIOS SL, 31 = UTE RUESMA-INESCO TOLEDO; ninguna «Empresa N»; las mismas 3. Selector en el navegador confirmado por el humano. Copia a `azure-apps` hecha (`a16a4e0`).

**Aviso.** El literal de la empresa 1 pasa de «Construcciones Ruesma» a
**«CONSTRUCCIONES RUESMA»** (el de Sigrid). Si cambia `auxemp` en Sigrid, el
sync de maestros falla entero (consta en `azure-apps/dedicacion.md`).
Automejoras → `arnes-base` (`620b83d`, `e964f10`).

**Con F-032 cerrada, F-022, F-023, F-024 y F-032 quedan listas para
desplegarse juntas.**

Informes: `progress/impl_F-032.md`, `progress/review_F-032.md`,
`progress/mutacion_F-032.md`. Detalle de sesión retirado de `current.md`:

## F-032 · Nombres de empresa sincronizados desde Sigrid

- Rama `feature/F-032-empresas-desde-sigrid`. Plan confirmado por el humano
  el 2026-10-01, con la decisión abierta cerrada: una empresa de baja o
  desactivada con trabajadores activos se enseña marcada «(de baja)», nunca
  oculta (`features.json`).
- **Implementer terminado**: 11 commits (`4e4f070` … `106e345`), tabla
  `empresa` desde `auxemp`, preview con las empresas leídas, `/empresas` con
  nombre y `de_baja` de la tabla, fuera `empresas.nombres`; el front solo
  pinta «(de baja)». Mutación con muestreo estándar: 2 supervivientes
  reproducidos a mano y cazados con tests nuevos. Desviación declarada: tests
  de F-024 que fijaban `empresas.nombres` sustituidos por su equivalente
  sobre la tabla, sin cambiar valores esperados. Review pasada 1
  (`progress/review_F-032.md`): código, tests y campaña **bien**;
  CHANGES_REQUESTED solo por el rastro (faltaban aquí el comando exacto de la
  manual y la copia pendiente a `azure-apps`; corregido). Observaciones:
  `resumir_empresas` del preview no hace `strip` del nombre y `sync_en` solo
  se fija al alta, **descartadas por escrito**: el preview es diagnóstico y la
  tabla guarda el nombre limpio; `sync_en` se comporta igual que en
  `trabajador` y `obra`. El cambio de literal de la empresa 1 se avisa al
  humano. Automejora → encargo `620b83d` en `arnes-base`. Pasada 2: rechazada porque el comando de la
  manual apuntaba al scratchpad de la sesión (ruta con UUID: `init.sh` en
  rojo). El script pasa a `scripts/verif_f032_empresas.ps1`. **Pasada 3:
  APPROVED**; su automejora ya estaba en `arnes-base` (`e964f10`).
  **Mergeada a `dev`**; faltan la MANUAL y la copia a `azure-apps` para `done`.

#### Verificación MANUAL (humano) de F-032

1. **Sync real en local.** Arrancar la api de esta rama con `python main.py`
   desde `services/dedicacion-api` (así `create_all` crea la tabla `empresa`).
   Lanzar el script versionado (solo lectura de Sigrid; el sync escribe solo
   en la BBDD local):
   `powershell -ExecutionPolicy Bypass -File scripts/verif_f032_empresas.ps1`
   desde la raíz del repo.
   Hace `GET http://localhost:8090/api/v1/sync/preview` (esperado:
   `empresas.leidas` ≥ 19), `POST http://localhost:8090/api/v1/sync`
   (esperado: bloque `empresas` en la respuesta) y
   `GET http://localhost:8090/api/v1/empresas` (esperado: por defecto 1;
   18 = `RUESMA SERVICIOS SL`; 31 = `UTE RUESMA-INESCO TOLEDO`; ninguna
   «Empresa N»; las mismas 3 empresas que antes). Contraste:
   `progress/explore_nombres_empresas.md`. Resultado: _pendiente_.
2. **Selector en `http://localhost:8080`**: enseña 18 = RUESMA SERVICIOS SL,
   31 = UTE RUESMA-INESCO TOLEDO y **1 = CONSTRUCCIONES RUESMA** (el literal
   cambia al de Sigrid: antes «Construcciones Ruesma» de `config.yaml`). Si
   alguna con trabajadores activos está de baja, sale «(de baja)».
   Resultado: _pendiente_.

#### Pendiente antes del `done` (líder, con autorización del humano)

- **Copia a `azure-apps/dedicacion.md`**, como en F-022 y F-024: cabecera,
  fila de `sigrid-api` de §1, árbol de §2 (tabla `empresa`), párrafo de
  `GET /api/v1/empresas` (`de_baja`) y fila nueva de `auxemp` en «qué se
  rompe». Commit en `azure-apps`. Resultado: _pendiente_.

## 2026-10-02 · Detalle de sesión retirado de `current.md` (F-034, F-026, despliegue)

> Se reescribió `current.md` entero a petición de la review 2 de F-026: había
> crecido a base de parches y se contradecía. Este es el texto retirado, tal cual.

**F-034 en curso** (review APROBADA; faltan T8, T9 y la aceptación de M4 para
`done`). F-032 se cerró el 2026-10-01 (resumen en `history.md`). El arnés es la **1.7.3**.

> **2026-10-01, en curso:** el humano aclara que las OBRAS (incluida la
> postventa) son siempre de Construcciones Ruesma; los trabajadores, de varias
> empresas. F-024 se desplegó con la regla contraria y **los trabajadores de
> la 18 y la 31 no pueden registrar en producción**. Entra **F-034** con
> prioridad 1; spec **aprobada** por el humano con D1-D5 (`edab7d9`);
> plan confirmado. **BLOCKED (2026-10-01)**: el implementer
> paró antes de escribir código porque la lista cerrada de tests que cambian
> (design §6) se quedó corta: 4 tests de F-024 (R17 registro, R10 cuadrante,
> R6 y R6/R13 rutas) cambian como consecuencia directa de R1/R3 y no estaban
> en la lista (`progress/impl_F-034.md`, «Motivo del bloqueo»). El humano acepta
> (2026-10-02): `in_progress` de nuevo; §6 completado (`ba55567`).
> **Implementer terminado** (`ef56e2d` … `573ee1e`, `progress/impl_F-034.md`);
> **review APROBADA** (`progress/review_F-034.md`). Manuales, copia a
> `azure-apps` y aceptación de M4: sección «F-034 · pendiente» más abajo.
> **F-034 está en `dev` pero NO se despliega sola**: va con F-026.
> Se despliega **junto con F-026**.
> **F-026**: decisión del humano 2026-10-01, «no debe buscar por empleado sino
> por recurso»: el sync parte de los RECURSOS activos (sin fecha de baja) con
> código de hora mes; la ficha de empleado es opcional (solo DNI); la api
> manda al transfer el recurso exacto. Spec aprobada por el
> humano el 2026-10-02 con la enmienda (`56cfd3e`): clave = `res.ide` sin
> migración (vaciado de los datos de prueba al desplegar, con autorización
> expresa), vigencia por mes con ventana de bajas, D2 y D4-D7. `dev` (con
> F-034) traído a su rama; **BLOCKED (2026-10-02) en T2**: la lista cerrada de
> tests que cambian (design §7) se queda corta, como pasó en F-034. T1 hecha
> (`3627a6b`); T2 hecha pero guardada en `stash@{0}` para no dejar la rama en
> rojo. El implementer listó de antemano lo que tocarán T2-T9 (A1-A8 en F-023,
> B1 en F-024, C1-C3 dobles): `progress/impl_F-026.md`. **El humano aprueba
> (2026-10-02)** la ampliación y un cambio de método para el resto de F-026
> (cambios de test consecuencia directa de un requisito, declarados en tabla y
> verificados uno a uno por el reviewer; ver `features.json`). `in_progress`
> de nuevo. **Implementer terminado** (`75271a3` … `1bdb08b`,
> `progress/impl_F-026.md`): mutación 50/56 con 6 equivalentes justificados.
> Review pasada 1: **CHANGES_REQUESTED** por un solo punto de evidencia: 5 de
> los 6 supervivientes de `prueba_escritura_porcentajes.py` no son equivalentes
> (duplican `registro_id`/`synckey` o quitan el centinela `recurso_ide: 0`).
> Ciclo 2 hecho (`df7e94c` … `bc4cf86`): test R20 que fija
> `registro_id` únicos y `recurso_ide` 0 en el script; campaña 55/56; queda el
> nº 5 (`900003→900004`, identificador arbitrario) como equivalente, **pendiente
> de aceptación del humano**. **Reviewer, pasada 2, lanzado.** Manuales en «F-026 · pendiente» más abajo. F-034 queda `blocked` solo por su T9, que el
> humano hará junto con las manuales de F-026 (el líder le guía).
> **F-025** tiene la spec aprobada (con D4 cambiada por esta regla) y espera
> turno en su rama. Orden: F-034 + F-026 (un solo despliegue) → F-025.
> **Aviso a usuarios hasta F-025:** no registrar postventa en las obras CP ni
> OT (la cascada vigente de P5 las casa con partidas ajenas y se escribiría en
> real).
> **Pendiente de respuesta del humano:** el plan de correcciones de la review
> del despliegue (`progress/review_despliegue_20261001.md`) y si F-017 se hace
> en real con Administración delante.

### ⚠ DESPLEGADO EN MODO REAL (2026-10-01)

- **Despliegue** de F-022, F-023, F-024 y F-032 lanzado por el humano con
  `infra/redeploy_dedicacion.ps1` (el permiso del entorno no dejó lanzarlo al
  líder). Imágenes `transfer:r20261001-1805`, `api:r20261001-1807`,
  `front:r20261001-1808`; las tres revisiones `…--r20261001180529` activas y
  listas. La api aplicó el esquema al arrancar (`ALTER … ADD COLUMN empresa`
  en `trabajador` y `obra`; tabla `empresa` por `create_all`). Ya se ha hecho
  un sync en producción: 536 recursos fuera por fecha de baja, 38 empresas.
- **El transfer escribe DE VERDAD** (`OBRA_PRUEBAS_FORZAR=false`) por orden
  expresa del humano, a sabiendas de F-017, F-026 y F-011 (anotado en F-018).
  **Incidente durante el despliegue:** el humano cambió a real ANTES de
  desplegar y durante un rato corrió el transfer VIEJO en real (revisión
  `--0000001`, sin F-022). Comprobado en los logs: en ese tiempo y después
  solo hubo **preflights**, **ningún `ejecutar`**; no se escribió nada en
  Sigrid.
- **El primer despliegue falló** al escribir `infra/imagenes.json`: causa raíz
  encontrada (en PowerShell `$inventario` pisaba `$INVENTARIO`, la ruta; es la
  misma del fallo del 2026-08-20). Hotfix del líder con autorización del
  humano en `d449a58` (rama `chore/despliegue-20261001`). **Pendiente: review
  de ese hotfix.**
- Documentación al día con el modo real: `CLAUDE.md`, `README.md`,
  `docs/ARCHITECTURE.md`, `docs/INTEGRACION.md` (§8 con el comando para volver
  a pruebas) y su copia en `azure-apps`.

### F-034 · pendiente antes del `done`

- **T8 — CUMPLIDA. Copia a `azure-apps/dedicacion.md`**,
  literal, de las piezas de T7: los puntos de `#regla-empresa` cambiados en
  `docs/ARCHITECTURE.md` y, de `docs/INTEGRACION.md`, la cabecera, la fila
  `EMPRESA_IMPUTACION` de §3 y el párrafo «Una línea sin empresa no se
  registra» de §9 (`git diff d34e4a1 -- docs/`). Commit en `azure-apps`.
  **Resultado: HECHA (2026-10-02)**, commit `b4d5340` en `azure-apps`, marcada
  «aún NO desplegado». (ARCHITECTURE no tiene copia en `azure-apps`.)
- **T9 (humano, R13, D5): preflight en local, solo lectura. Se hará JUNTO con
  las verificaciones de F-026 (decisión del humano 2026-10-02); el líder le
  guía cuando esté listo.** Transfer local
  con `OBRA_PRUEBAS_FORZAR=true` en su `.env`; api y front de esta rama
  (`python main.py` en cada servicio). En `http://localhost:8080/?empresa=18`:
  las obras ofrecidas son las de Construcciones Ruesma; dar a un trabajador
  de la 18 una línea en una de ellas en 2026-09 (solo BBDD local). Después,
  desde Git Bash:
  `curl -s -X POST "http://localhost:8090/api/v1/periodos/2026/9/registro/preflight?empresa=18" -H "Content-Type: application/json" -d "{}"`.
  **Esperado:** `ok: true` por obra, `obra_origen.empresa` = 1 y la acción de
  esa línea `escribir`, no `omitir` por empresa. **No lanzar
  `registro/ejecutar`.** Resultado: _pendiente_.
- **Tras desplegar (humano, no bloquea el `done`):** cuadrante de producción
  con `?empresa=18`: obras de Construcciones Ruesma, **sin pulsar Registrar**.
- **M4 — ACEPTADO. Mutante equivalente.** En
  `RegistroSigrid` `filtro.por_defecto` y `filtro.empresa_obras` salen del
  mismo ajuste (D1), así que cambiar uno por otro no lo distingue ningún test;
  reproducido por el reviewer (RM5). **ACEPTADO por el humano el 2026-10-02.**
- **Despliegue:** junto con F-026 (decisión del humano). No se despliega sola.
- Observación de la review: una corrida de la campaña dio 3 supervivientes
  que no se reprodujeron en copia aislada. Si vuelve a pasar, encargo en
  `arnes-base` (es la misma familia que el de la caché previa de F-022).

### F-026 · pendiente antes del `done`

El humano las hará **junto con la T9 de F-034** (el líder le guía con un
script versionado cuando la review apruebe).

- **T14 (R24), local, vaciado con autorización del humano + sync.**
  `cd infra; .\vaciar_datos_prueba_dedicacion.ps1 -Local` (esperado: solo el
  plan) y `.\vaciar_datos_prueba_dedicacion.ps1 -Local -Confirmar` (pide la
  contraseña de `$env:PGUSER` o `postgres`; esperado: recuento antes, la
  sentencia, recuento 0/0/0/0). API de la rama
  (`cd services\dedicacion-api; .venv\Scripts\python main.py`);
  `GET http://localhost:8090/api/v1/sync/preview` (esperado:
  `empleados.ventana_baja` = día 1 del mes anterior o del ABIERTO más antiguo;
  `posible_misma_persona` con `MO/0061` y `MO/0736`) y
  `POST http://localhost:8090/api/v1/sync`. En la base:
  `SELECT ide, cod, empresa, activo, fecha_baja FROM trabajador WHERE cod IN ('MO/0772','MO/0759','MO/0760','MO/0762','MO/0774','MO/0775','MO/0776','MO/0777','MO/0779','MO/0496') AND empresa = 1`
  (esperado: diez activos, `ide` = su `res.ide`) y
  `SELECT COUNT(*) FROM trabajador WHERE fecha_baja < <ventana_baja>` (0).
  Un recurso con `fecha_baja` en el mes en curso sale en ese mes y no en el
  siguiente. Resultado: _pendiente_.
- **T15 (R25), preflight de SOLO LECTURA** con el transfer local en modo
  pruebas (`OBRA_PRUEBAS_FORZAR=true`; `cd services\dedicacion-transfer;
  .venv\Scripts\python main.py`): dar a Eusebio (`1-MO/0772`) una línea en un
  periodo local y
  `curl -X POST http://localhost:8090/api/v1/periodos/AAAA/MM/registro/preflight -H "Content-Type: application/json" -d "{}"`.
  Esperado: su acción `escribir` con `recurso_ide` = su `res.ide`; ninguna
  omitida por «la línea no trae el recurso del trabajador»; `no_vigentes: []`.
  **NO lanzar `registro/ejecutar`.** Resultado: _pendiente_.
- **T16 (líder, con autorización del humano): copia a `azure-apps/dedicacion.md`**
  de las piezas de T12 de `docs/INTEGRACION.md` (cabecera, avisos, vaciado en
  §2, contrato de la línea en §9, dos filas en cada tabla de §7). Commit en
  `azure-apps`. Resultado: _pendiente_.
- **Despliegue conjunto F-034 + F-026 (D7)**, `infra/README_dedicacion.md` §3
  bis: republicar transfer y api juntos → vaciado en Azure (plan y
  `-Confirmar`, **autorización expresa del humano**) → `sync/preview` → `sync`.
  El transfer desplegado escribe de verdad: **nada de `registro/ejecutar`
  hasta terminar**.
- **Superviviente nº 5 (humano): aceptar por escrito el equivalente**
  `prueba_escritura_porcentajes.py:53` `900003→900004` (ver
  `progress/mutacion_F-026.md`). Resultado: _pendiente_.
- **Observaciones del implementer, propuestas al humano como features
  aparte:** (a) la fila que devuelven guardar y deshacer no conoce el mes: un
  trabajador no vigente con líneas vuelve con el `activo` del ORM hasta
  recargar; (b) el front no enseña `no_vigentes`: esas líneas no se
  registran y el usuario no ve el motivo. (c) Arnés: la mutación con
  `workers > 1` volvió a dar falsos supervivientes (tercera vez: F-022, F-034,
  F-026) → se añade al encargo de `arnes-base` de la caché previa.

## 2026-10-02 · F-034 · Las obras son siempre de Construcciones Ruesma

Rama `feature/F-034-obras-siempre-ruesma` · `sdd: true` · rigor `critico` ·
**APROBADO** por el reviewer a la primera. Nace de la aclaración del humano del
2026-10-01: los trabajadores son de varias empresas, pero las obras (postventa
incluida) son siempre de Construcciones Ruesma; F-024 se había desplegado con la
regla contraria y los trabajadores de la 18 y la 31 no podían registrar.

**Qué cambió.** El selector de empresa filtra solo trabajadores; las obras
ofrecidas son siempre las de la empresa de las obras (`EMPRESA_IMPUTACION`, D1);
cada línea del registro viaja con esa empresa, no con la elegida. El transfer no
cambia. Un primer implementer se bloqueó porque la lista cerrada de tests que
cambian se quedó corta (4 casos); el humano la amplió.

**Verificado.** Suites relanzadas sin caché por el reviewer (api 368, front 21,
transfer 317); cobertura 100 %; mutación con 15 mutantes manuales (14 muertos y
**M4 equivalente, aceptado por el humano**). **T8** (copia a `azure-apps`,
`b4d5340`) y **T9** cumplidas: preflight local con la 18 elegida, la línea de
MO/0003 en una obra de Ruesma sale para escribir; parte visual confirmada.

**Pendiente.** En `dev`, sin desplegar: va con F-026. Tras desplegar, mirar el
cuadrante de producción con `?empresa=18` sin pulsar Registrar.

Informes: `progress/impl_F-034.md`, `progress/review_F-034.md`,
`progress/mutacion_F-034.md`. Sección retirada de `current.md`:

## F-034 · Obras siempre de Construcciones Ruesma (`blocked` solo por T9)

- En `dev` (`d6656ad`). Review APROBADA; T8 (copia a `azure-apps`, `b4d5340`)
  hecha; M4 aceptado por el humano el 2026-10-02.
- **T9 (humano), se hace junto con T14/T15 de F-026.** Transfer local con
  `OBRA_PRUEBAS_FORZAR=true`; api y front de la rama (`python main.py` en
  cada servicio). En `http://localhost:8080/?empresa=18` las obras ofrecidas
  son las de Construcciones Ruesma; dar a un trabajador de la 18 una línea en
  una de ellas y, desde Git Bash,
  `curl -s -X POST "http://localhost:8090/api/v1/periodos/AAAA/MM/registro/preflight?empresa=18" -H "Content-Type: application/json" -d "{}"`.
  **Esperado:** `ok: true`, `obra_origen.empresa` = 1 y la acción de esa línea
  `escribir`, no `omitir` por empresa. **No lanzar `registro/ejecutar`.**
  Resultado: _pendiente_.
- **Tras desplegar (humano, no bloquea el `done`):** cuadrante de producción
  con `?empresa=18`: obras de Construcciones Ruesma, **sin pulsar Registrar**.

## 2026-10-02 · F-026 · El sync parte del recurso (el caso Eusebio Vindel Duro)

Rama `feature/F-026-recursos-sin-ficha-empleado` · `sdd: true` · rigor
`critico` · **APROBADO** por el reviewer en la pasada 3 (la 1 pidió evidencia:
5 «equivalentes» que no lo eran; la 2, solo el rastro de `current.md`, que se
reescribió entero).

**Decisiones del humano.** «No debe buscar por empleado sino por recurso»;
«solo deben aparecer empleados que no estén inactivos y que tengan código hora
mes»; sin migración (lo de producción son pruebas: se vacía al desplegar);
un recurso dado de baja en el mes sigue visible ese mes. Y un cambio de método
para los tests anteriores (consecuencia directa de un requisito, declarados en
tabla y verificados fila a fila por el reviewer), tras un segundo bloqueo por
la lista cerrada de tests.

**Qué cambió.** El sync parte de `res` (persona, código M*, vigente según la
ventana de bajas); la ficha de empleado solo aporta el DNI; la clave del
trabajador es el `res.ide`; vigencia por mes en cuadrante y registro
(`no_vigentes`); la api manda `recurso_ide` y el transfer ya no lo elige por
`res.conide`. Script `infra/vaciar_datos_prueba_dedicacion.ps1` (plan por
defecto, `-Confirmar`, una sola `TRUNCATE … CONTINUE IDENTITY`, solo la base
`dedicacion`).

**Verificado.** Suites sin caché (api 440, transfer 329/330, front 21);
mutación 55/56 con el **nº 5 equivalente, aceptado por el humano**. MANUAL con
`scripts/verif_f034_f026.ps1` tras el vaciado local: los diez recursos del
diagnóstico activos; Eusebio (MO/0772) sale para escribir con su recurso
2798037; activos por empresa 183/8/1/4. Copia a `azure-apps`: `67d0364`.

**Pendiente.** Desplegar con F-034 y vaciar los datos de prueba en Azure con
autorización expresa. Propuestas al humano como features aparte: la fila de
guardar/deshacer no conoce el mes, y el front no enseña `no_vigentes`.

Informes: `progress/impl_F-026.md`, `progress/review_F-026.md`,
`progress/mutacion_F-026.md`. Sección retirada de `current.md`:

## F-026 · El sync parte del recurso (en curso)

- Rama `feature/F-026-recursos-sin-ficha-empleado` (lleva `dev` con F-034).
  Spec aprobada con la enmienda del humano del 2026-10-02 (clave = `res.ide`
  sin migración; vaciado de los datos de prueba al desplegar; vigencia por
  mes) y con el cambio de método para los tests anteriores (`features.json`).
- Implementer: `progress/impl_F-026.md`. Review: `progress/review_F-026.md`
  (pasada 1, un punto de evidencia resuelto en el ciclo 2; pasada 2, código y
  campaña 55/56 correctos, cambios solo en este fichero; **pasada 3, APROBADA**).
- **Script versionado para T9 + T14 + T15 juntas:**
  `powershell -ExecutionPolicy Bypass -File scripts/verif_f034_f026.ps1`
  (desde la raíz; antes, el vaciado local con autorización y transfer + api
  locales; el script crea un periodo y dos asignaciones de prueba SOLO en la
  BBDD local y lanza dos preflight; nunca `ejecutar`). Esperado:
  `RESULTADO: OK`.
- **Pendiente antes del `done`:**
  - **Superviviente nº 5 (humano):** aceptar por escrito el equivalente
    `prueba_escritura_porcentajes.py:53` `900003→900004`
    (`progress/mutacion_F-026.md`). Resultado: _pendiente_.
  - **T14 (R24) — CUMPLIDA.** **Resultado real (2026-10-02, humano, `scripts/verif_f034_f026.ps1`, transfer
  local en modo pruebas, api y front de `dev` con F-034 y F-026, tras el vaciado
  local): CUMPLIDA.** Vaciado local: 35/60/12/606 → 0/0/0/0.
    Los 10 recursos del diagnóstico activos en la 1; activos por empresa 183 / 8 / 1 / 4
    (1 / 18 / 25 / 31). Texto original:
    `cd infra; .\vaciar_datos_prueba_dedicacion.ps1 -Local` (esperado: solo el
    plan) y `.\vaciar_datos_prueba_dedicacion.ps1 -Local -Confirmar` (pide la
    contraseña de `$env:PGUSER` o `postgres`; esperado: recuento antes, la
    sentencia, recuento 0/0/0/0). API de la rama
    (`cd services\dedicacion-api; .venv\Scripts\python main.py`);
    `GET http://localhost:8090/api/v1/sync/preview` (esperado:
    `empleados.ventana_baja` = día 1 del mes anterior o del ABIERTO más
    antiguo; `posible_misma_persona` con `MO/0061` y `MO/0736`) y
    `POST http://localhost:8090/api/v1/sync`. En la base:
    `SELECT ide, cod, empresa, activo, fecha_baja FROM trabajador WHERE cod IN ('MO/0772','MO/0759','MO/0760','MO/0762','MO/0774','MO/0775','MO/0776','MO/0777','MO/0779','MO/0496') AND empresa = 1`
    (esperado: diez activos, `ide` = su `res.ide`) y
    `SELECT COUNT(*) FROM trabajador WHERE fecha_baja < <ventana_baja>` (0). Un
    recurso con `fecha_baja` en el mes en curso sale en ese mes y no en el
    siguiente. Resultado: _pendiente_.
  - **T15 (R25) — CUMPLIDA.** Eusebio (MO/0772) sale `escribir` con
    `recurso_ide` 2798037 (su `res.ide`); `no_vigentes: []`. Texto original:
    **preflight de SOLO LECTURA** con el transfer local en modo
    pruebas (`OBRA_PRUEBAS_FORZAR=true`;
    `cd services\dedicacion-transfer; .venv\Scripts\python main.py`): dar a
    Eusebio (`1-MO/0772`) una línea en un periodo local y
    `curl -X POST http://localhost:8090/api/v1/periodos/AAAA/MM/registro/preflight -H "Content-Type: application/json" -d "{}"`.
    Esperado: su acción `escribir` con `recurso_ide` = su `res.ide`; ninguna
    omitida por «la línea no trae el recurso del trabajador»;
    `no_vigentes: []`. **NO lanzar `registro/ejecutar`.** Resultado: _pendiente_.
  - **T16 (líder, con autorización del humano): copia a
    `azure-apps/dedicacion.md`** de las piezas de T12 de `docs/INTEGRACION.md`
    (cabecera, avisos, vaciado en §2, contrato de la línea en §9, dos filas en
    cada tabla de §7). Commit en `azure-apps`. **HECHA**: `67d0364` en `azure-apps`.
- **Observaciones de las reviews, recogidas o descartadas por escrito:**
  - Frase de `infra/README_dedicacion.md` §3 bis («sus líneas llevarían un
    `emp.ide`… que el transfer omite (P1)»): **corregida** (tras el sync esas
    líneas son de trabajadores no vigentes y van a `no_vigentes`).
  - `ruff I001` (orden de imports) en 4 ficheros de test nuevos:
    **descartada** como deuda de estilo; `ruff` no bloquea (193 avisos previos)
    y tocar los tests ahora obligaría a otra pasada de review. Entra en F-006
    (sanear suites).
  - Fila tras guardar/deshacer sin conocer el mes, y el front sin enseñar
    `no_vigentes`: **propuestas al humano como features pequeñas**, pendientes
    de su decisión.
  - Automejoras (RM5: «que la suite pase con el mutante prueba que sobrevive,
    no que sea equivalente»; `init.sh` compruebe que la cabecera de
    `current.md` nombra la `in_progress`) → encargo `69df67b` en `arnes-base`.
  - Falsos supervivientes con `workers > 1` (tercera feature seguida) →
    añadido al encargo de `arnes-base` (`affff93`).

## 2026-10-02 · Despliegue de F-034 y F-026

Lanzado por el humano con `infra/redeploy_dedicacion.ps1` (los tres servicios):
`transfer:r20261002-1705`, `api:r20261002-1706`, `front:r20261002-1708`; la api
añadió `trabajador.fecha_baja` al arrancar; el transfer conserva el modo real.
**Vaciado de los datos de prueba** de la base `dedicacion` con autorización
expresa del humano: el script falló contra Azure (`az … -p` en Windows pasa por
`cmd.exe` y corrompe la contraseña; el reintento sin cifrar lo rechaza
`pg_hba`, como debe) y se hizo a mano con `psql` (`PGPASSWORD`,
`PGSSLMODE=require`) con las mismas tres sentencias: 312/376/7/207 → 0/0/0/0.
**Sync**: preview con 196 trabajadores, ventana de bajas 2026-09-01, 1.034
excluidos por baja anterior, un posible duplicado avisado (MO/0061 y MO/0736),
38 empresas. El humano confirma que Eusebio Vindel Duro aparece. Corrección del
script: F-035.

## ⚠ Despliegue conjunto F-034 + F-026 (pendiente; lo lanza el humano)

`infra/README_dedicacion.md` §3 bis: republicar transfer y api juntos →
vaciado de los datos de prueba en Azure (`infra/vaciar_datos_prueba_dedicacion.ps1`,
plan y `-Confirmar`, **autorización expresa del humano**) →
`GET /api/v1/sync/preview` → `POST /api/v1/sync`. El transfer desplegado
escribe de verdad: **nada de `registro/ejecutar` hasta terminar**. Lo lanza
el humano (el permiso del entorno no deja desplegar al líder).

## 2026-10-03 · F-035 · El vaciado contra Azure sin pasar la contraseña por `cmd.exe`

Rama `feature/F-035-vaciado-psql-azure` · `sdd: false` · rigor `estandar` ·
**APROBADO** por el reviewer en la pasada 3. Nace del despliegue del
2026-10-02: `az … -p <clave>` pasa por `cmd.exe` (`az` es un `.cmd`) y
corrompe la contraseña.

**Qué cambió.** `vaciar_datos_prueba_dedicacion.ps1` usa `psql` también en
Azure (FQDN por `az … show`, `PGPASSWORD` y `PGSSLMODE=require` solo durante la
llamada), lee la contraseña de `PG-PASSWORD` del Key Vault (salida de `az`,
nunca argumento; `Read-Host` de respaldo) y tiene `-SoloRecuento`, que cuenta
sin escribir. Los avisos son condicionales: contraseña que no coincide frente a
regla de firewall de la IP. `crear_base` y `add_secrets` rechazan contraseñas
con `" & | < > ^ % )` antes de llamar a `az`. Revisión del resto de `infra/` en
`infra/README_dedicacion.md` §6 bis.

**Ciclos.** Review 1: cambios pedidos solo por la tabla reproducible de la
campaña manual; el humano añadió `)` a la clase (hallazgo del reviewer). MANUAL
1 fallida por la contraseña tecleada (10 caracteres frente a 14 en el Key
Vault), no por el script: el humano aprobó leerla del Key Vault (ciclo 3).

**Verificado.** 418 passed; mutación del arnés N/A (solo muta Python): campaña
manual de 31 mutantes sobre los `.ps1`, 0 supervivientes, reproducida por el
reviewer (`progress/mutacion_manual_F-035.md`). **MANUAL 2 cumplida**
(2026-10-03): contra Azure, sin pedir contraseña, recuento 0/0/1/196 y entorno
limpio. Cinco tests anteriores cambiados, todos declarados.

Informes: `progress/impl_F-035.md`, `progress/review_F-035.md`,
`progress/mutacion_manual_F-035.md`. Sección retirada de `current.md`:

## F-035 · El vaciado contra Azure sin pasar la contraseña por `cmd.exe`

- **Plan aprobado por el humano el 2026-10-02** (PARADA 1). Criterios en
  `harness/features.json`. Resumen: el vaciado usa `psql` también en Azure
  (FQDN por `az … show`, `PGPASSWORD` + `PGSSLMODE=require` solo durante la
  llamada); conmutador nuevo `-SoloRecuento` (cuenta y sale, sin escribir);
  `crear_base` y `add_secrets` rechazan contraseñas con `" & | < > ^ %` y
  `)` (este último aprobado por el humano tras la review 1)
  antes de llamar a `az`; resultado de la revisión de `infra/` en
  `infra/README_dedicacion.md`.
- **Fuera:** volver a vaciar producción, cambiar la contraseña de
  `dedicacion_app`, firewall o cualquier cosa del servidor, `azure-apps`.
- **Tests anteriores que cambian (declarados, tabla en `impl_F-035.md`):**
  tres de `tests/test_f026_vaciado.py`: `…solo_en_la_base_dedicacion` (Azure
  pasa a psql) y, por el conmutador nuevo `-SoloRecuento` aprobado en el plan,
  `…parametros_confirmar_y_local` y `…sin_confirmar_sale_antes_de_conectar`.
  El plan solo nombraba el primero; los otros dos son consecuencia directa de
  `-SoloRecuento` (método aprobado por el humano: declarados y verificados
  fila a fila por el reviewer).
- **Estado:** review 1 → **CAMBIOS PEDIDOS** (`progress/review_F-035.md`):
  código y tests correctos; bloquea solo C4 bis, la campaña manual de 19
  mutantes no está como tabla reproducible. **Ciclo 2 hecho** (`301dfed`,
  `cffd850`, `eb224b5`): `)` en la clase de caracteres, con test y README;
  tabla en `progress/mutacion_manual_F-035.md` (21 mutantes, 0
  supervivientes, script incrustado). **Review 2: APROBADO** (tabla
  reproducida 23/23 por el reviewer) y **mergeada en `dev`**.
- **MANUAL 1 (2026-10-03, humano): FALLA** con `password authentication
  failed`, pero **no por el script**: comparadas en memoria, la contraseña
  tecleada (10 caracteres) no es la del Key Vault (14). El servidor y el FQDN
  responden; el aviso de firewall salió aunque el error era de contraseña.
- **Ciclo 3 aprobado por el humano (2026-10-03):** en Azure la contraseña se
  lee de `PG-PASSWORD` del Key Vault (salida de `az`, nunca argumento), con
  `Read-Host` de respaldo; el aviso de firewall solo ante tiempo agotado o
  `no pg_hba.conf entry`. **Ciclo 3 hecho** (`5a1eb13`…`89f1dac`, 418 passed;
  mutación manual 31 mutantes, 0 supervivientes). Cambian además dos tests
  propios de F-035 (`…r1_fqdn_por_show_de_solo_lectura`,
  `…r3_el_error_de_azure_apunta_a_la_ip_propia`), declarados en la tabla de
  `impl_F-035.md` con los tres de F-026. **Review 3: APROBADO** (33/33
  mutantes reproducidos) y mergeada en `dev`. Observación recogida: si
  PG-PASSWORD llevara caracteres no ASCII, PS 5.1 podría decodificar mal la
  salida de `az`; la MANUAL 2 lo comprueba con la contraseña real. **Para el
  `done` solo falta la MANUAL 2.**
- **Observaciones de la review 1, recogidas:** `)` → aprobado y en el ciclo 2;
  criterio 6 de `features.json` → ya dice «tres tests»; automejora (tabla
  manual en fichero propio) → `arnes-base`, encargo de mutantes manuales
  declarativos, commit `e9bc34a`.
- **Observación del implementer, no aplicada (fuera del plan):** en
  `crear_base_dedicacion.ps1` los pasos 1-2 corren antes de pedir las
  contraseñas, así que una contraseña rechazada llega tras ellos. **Propuesta
  al humano el 2026-10-02**, pendiente de su decisión (sería otra feature).
- **MANUAL (humano, NO escribe nada):** desde una consola nueva con `az login`:
  ```powershell
  cd C:\Users\pgris\PycharmProjects\porcentajes\infra
  $env:Path = "C:\Program Files\PostgreSQL\16\bin;$env:Path"
  . .\00_vars_dedicacion.ps1 ; . .\00_vars_dedicacion.local.ps1
  .\vaciar_datos_prueba_dedicacion.ps1 -Local -SoloRecuento
  .\vaciar_datos_prueba_dedicacion.ps1 -SoloRecuento
  Test-Path Env:PGPASSWORD ; Test-Path Env:PGSSLMODE
  ```
  Esperado: las dos cuentan filas sin «password authentication failed» y
  terminan en «SOLO RECUENTO: hecho, no se ha escrito nada»; el último
  comando da `False False`. Tras el ciclo 3, la de Azure ya no pide contraseña.
  Resultado: MANUAL 1 fallida (ver arriba); repetición _pendiente_.

## 2026-10-03 · F-025 · Obras de postventa sacadas de los capítulos de POSTV2

Rama `feature/F-025-obras-postventa-postv2` · `sdd: true` · rigor `critico` ·
**APROBADO** por el reviewer en la pasada 2 (la 1 pidió cambios solo en el
rastro de `current.md`: cabecera, «Lo siguiente» y condiciones de despliegue).

**Decisiones del humano.** D2 = B (la cascada de P5 no imputa a partidas
ajenas: fuera CP→CP.1, OT→CI.7.5); D4: solo la POSTV2 de Construcciones Ruesma
(las obras son siempre de la empresa de las obras, F-034); D6: la POSTV antigua
fuera; D8 = A (2026-10-03, tras revisar la spec contra F-034/F-026: la
obra-capítulo queda fuera; ocho tests de F-002 cambian).

**Qué cambió.** El transfer calcula el universo de postventa por petición
(`POST /api/postventa/universo`, sin arrastrar el catálogo entre llamadas) y P5
casa solo por código exacto o prefijo + letras. La api lo pide en el sync y
guarda `obra.admite_postventa`; una obra cerrada se ofrece solo como `Postv-`.
El cuadrante publica `ofrecible` y guardar rechaza líneas nuevas no ofrecibles.
El front pinta el catálogo con esas marcas.

**Verificado.** Transfer 379, api 509, front 28, raíz 418; cobertura 164/164;
mutación en serie 57/57 (la campaña en paralelo dio tres falsos supervivientes:
encargo de `arnes-base`). MANUAL del humano: **M1** 83/73, `0656` `0660` `0669`
`0689` solo `Postv-`, `CP` `OT` `191105` fuera, cuadrante igual con la 1 y la 18;
**M2** `Postv-0656` casa con el capítulo 0656 (`ide` 381828), sin partidas en la
obra sin postventa, `no_vigentes` vacío. `azure-apps`: `897587f`.

**Pendiente.** Desplegar (transfer antes o con la api, sync, retirar el aviso
de CP/OT). Detalle menor: el script de verificación muestra mal las tildes de
los nombres en la consola de PowerShell 5.1 (solo salida, no datos).

Informes: `progress/impl_F-025.md`, `progress/review_F-025.md`,
`progress/mutacion_F-025.md`, `progress/spec_F-025_revision.md`. Sección
retirada de `current.md`:

## F-025 · Obras de postventa desde los capítulos de POSTV2 (en curso)

- **Spec** (`specs/F-025-obras-postventa-postv2/`): aprobada el 2026-10-01
  (`d49348c`; D2 = B, la cascada de P5 no imputa a partidas ajenas; D4: solo la
  POSTV2 de Construcciones Ruesma; D6: la POSTV antigua fuera), revisada tras
  F-034/F-026 (`progress/spec_F-025_revision.md`) y reaprobada el 2026-10-03
  con **D8 = A** (la obra-capítulo queda fuera; `0e005fe`).
- **Implementación** (`progress/impl_F-025.md`): T1-T12 hechas. Tras el
  ciclo 2: transfer 379, api 509, front 28, raíz 418 en verde; cobertura
  164/164; mutación en serie 57/57 muertos (`progress/mutacion_F-025.md`). Tests anteriores cambiados: solo los
  de design §7.1 (tabla en el informe, §3). Falsos supervivientes de la
  campaña en paralelo → encargo de `arnes-base` (`0ecafc2`).
- **Review 1 (2026-10-03) → CAMBIOS PEDIDOS solo por este fichero**
  (`progress/review_F-025.md`): código, tests, `#regla-p5` y mutación bien.
  Corregido aquí: cabecera, «Lo siguiente» y condiciones de despliegue.
- **Observaciones de la review 1, recogidas en el ciclo 2** (implementer):
  `depurar_obras` compara el `ide` sin convertir (con `_entero`, más test);
  `_entero` deja de ser privado si lo usa otro módulo; y los 15 avisos nuevos
  de ruff de las líneas de F-025 se corrigen. **Hecho** (`c588879`,
  `e640f67`, `89f0d30`, `7fda87a`): test nuevo del `ide` en texto;
  `entero_o_none` público en `domain/normalizacion.py`; ruff 215 → 198;
  campaña en serie 57/57 muertos. **Review 2: APROBADO** (`a7779aa`).
- **Quedan para el `done`:** T10 (commit en `azure-apps`), T13 y T14, con su
  resultado real aquí. Después, desplegar con las tres condiciones de abajo.
- **MANUAL (humano, NUNCA `registro/ejecutar`)**, con api y transfer LOCALES
  desde esta rama y la api contra la BBDD local; desde la raíz:
  - **T10**: `git -C C:\Users\pgris\PycharmProjects\azure-apps diff dedicacion.md`,
    revisar y hacer el commit en `azure-apps` (**pendiente en `azure-apps`**).
  - **T13 (M1)**: `powershell -ExecutionPolicy Bypass -File scripts/verif_f025_postventa.ps1 -Paso M1`
    → esperado `RESULTADO M1: OK` (83/73, `0656` `0660` `0669` `0689` solo
    postventa, `CP` `OT` `191105` fuera). Resultado: _pendiente_.
  - **T14 (M2)**: `powershell -ExecutionPolicy Bypass -File scripts/verif_f025_postventa.ps1 -Paso M2 -Anio AAAA -Mes MM`
    → esperado `RESULTADO M2: OK`. Resultado: _pendiente_.
- **Condiciones de despliegue** (D3, `docs/INTEGRACION.md` §7, impl §7):
  1. El **transfer antes o junto con la api**: la api nueva pide el universo
     al transfer en el sync y, con el transfer viejo, el sync da 502.
  2. **Sync justo después**: la api añade `obra.admite_postventa` (DEFAULT
     false) al arrancar y, hasta el primer sync, ninguna obra ofrece `Postv-`
     y las líneas de postventa guardadas salen como no ofrecibles.
  3. Con ese despliegue **se retira el aviso de CP/OT** de «Producción, hoy».

## 2026-10-03 · Despliegue de F-025

Lanzado por el humano con `infra/redeploy_dedicacion.ps1` (los tres servicios,
orden fijo transfer → api → front, que es el que exige F-025):
`transfer:r20261003-1444`, `api:r20261003-1446`, `front:r20261003-1447`; la api
añade `obra.admite_postventa` al arrancar; el transfer conserva el modo real.
Preview de producción (2026-10-04): 526 obras, `admiten_postventa` 83,
`solo_postventa` 73, `motivo_postventa` nulo; 196 trabajadores. `azure-apps`
actualizado en el mismo trabajo.

## 2026-10-04 · F-027 · Deshacer solo lo propio

Rama `feature/F-027-deshacer-por-usuario` · `sdd: false` · rigor `estandar` ·
**APROBADO** por el reviewer a la primera.

**Decisión del humano (A).** Solo se deshace si el último cambio pendiente del
trabajador en el mes es del usuario actual; si es de otro, se bloquea (deshacer
restaura la fila entera: deshacer uno anterior borraría en silencio lo del
otro).

**Qué cambió.** `DeshacerUltimaModificacion` rechaza con `DeshacerAjeno` (409,
motivo con el nombre del otro); `puede_deshacer` por usuario en cuadrante y
filas (SQL: autor del `max(id)` pendiente por trabajador); normalización del
usuario en `domain/deshacer.py`; `#regla-deshacer` en ARCHITECTURE; cadena de
identidad en INTEGRACION (y `azure-apps`, `e4a304c`). Front sin cambios: el
botón depende de `puede_deshacer` y Ctrl+Z llama a la API, cuyo 409 enseña el
motivo. **El criterio 5 se reescribió tras la PARADA 1** para reflejar ese
comportamiento de Ctrl+Z (antes decía que Ctrl+Z dependía de `puede_deshacer`).

**Verificado.** api en verde con 25+ tests nuevos de dos usuarios; cobertura
33/33; mutación en serie 8/8 (el superviviente `frozen` se mató con un test,
como en F-025). Observación fuera de alcance, previa a F-027: no hay bloqueo de
fila entre leer el último pendiente y restaurarlo (dos peticiones simultáneas).

Informes: `progress/impl_F-027.md`, `progress/review_F-027.md`,
`progress/mutacion_F-027.md`. Sección retirada de `current.md`:

## F-027 · Deshacer solo lo propio

- **Plan aprobado por el humano el 2026-10-04 con la decisión A**: solo se
  deshace si el último cambio pendiente del trabajador en el mes es del
  usuario actual; si es de otro, se bloquea con mensaje que lo nombra.
  `puede_deshacer` por usuario. Solo api. Criterios en `features.json`.
- **Fuera:** deshacer un cambio que no sea el último, deshacer por línea,
  historial visible.
- **Estado:** implementación terminada (`progress/impl_F-027.md`): regla A
  en `DeshacerUltimaModificacion` (409 `DeshacerAjeno`, como «nada que
  deshacer»), `puede_deshacer` por usuario, normalización en
  `domain/deshacer.py`, `#regla-deshacer` en ARCHITECTURE e INTEGRACION
  (`X-Usuario` decide quién deshace). 25+ tests con dos usuarios; mutación en
  serie 8/8 muertos (`progress/mutacion_F-027.md`). Tests anteriores
  cambiados solo por firma o doble (tabla en el informe). Front sin cambios:
  Ctrl+Z llama a la API y el 409 enseña el motivo (criterio 5 reescrito con
  ese comportamiento). **Review lanzada** → `progress/review_F-027.md`.
- **`azure-apps`:** copia de la cadena de identidad en `dedicacion.md`,
  confirmada por el líder (`e4a304c`, «pendiente de desplegar»).
- **MANUAL:** ninguna antes del `done` (lo cubren los tests con dos
  usuarios). Tras desplegar, se puede mirar con dos personas.
 El arnés es la **1.7.3**.

## 2026-10-05 · Despliegue de F-027

Lanzado por el humano con `infra/redeploy_dedicacion.ps1 -Solo api`:
`api:r20261005-0915` (transfer y front sin cambios: `r20261003-1444` y
`r20261003-1447`). Sin columnas nuevas ni sync. `azure-apps` actualizado en el
mismo trabajo. Comprobación con dos personas: pendiente (en `current.md`).

## 2026-10-05 · F-025 confirmada en producción

El humano confirma que, tras el sync («Actualizar Sigrid»), el cuadrante de
producción ofrece `Postv-0656`. Se retira el aviso a usuarios de no registrar
postventa en las obras CP ni OT: con D2 = B la cascada de P5 ya no las casa con
partidas ajenas.

## 2026-10-05 · F-029 · Selección múltiple y completar hasta el 100 %

Rama `feature/F-029-seleccion-multiple-completar-100` · `sdd: true` · rigor
`estandar` · **APROBADO** por el reviewer en la pasada 2 (la 1 pidió solo
rastro: T7 sin marcar y «Lo siguiente» desfasado). Adelantada por el humano por
delante de F-021: usa el filtro «Filtrar obra…» de hoy; Sesame queda para F-021.

**Decisiones del humano (D1-D6 = A).** Destino elegido en un diálogo entre las
entradas del catálogo que casan con el filtro; normal o `Postv-` según la
entrada; el no vigente no se toca y la obra no ofrecible da 422 para todo el
lote; botón «Completar al 100 %» y tecla C; lo que falta a 0,01 con la épsilon
compartida; solo se tocan los seleccionados visibles.

**Qué cambió.** api: `POST /api/v1/periodos/{anio}/{mes}/completar`, una
transacción, un evento `COMPLETAR` deshacible por trabajador (regla F-027),
`#regla-completar`. Front: Ctrl/Shift+clic, Esc, contador, diálogo, tecla C.
Teclado anterior intacto. Nada en Sigrid.

**Verificado.** Cobertura 84/84; mutación en serie 20/20 (dos `frozen` muertos
con un test; un falso superviviente también en serie → encargo de
`arnes-base` `58403df`); ningún test anterior cambiado; `azure-apps`
`a593bd4`. **T9 cumplida por el humano** en local: «está todo ok, podemos
desplegarlo». Aclarado al humano: el deshacer tiene historial completo por
trabajador y mes (solo lo propio, sin rehacer).

Informes: `progress/impl_F-029.md`, `progress/review_F-029.md`,
`progress/mutacion_F-029.md`. Sección retirada de `current.md`:

## F-029 · Selección múltiple y completar hasta el 100 % (en curso)

- **Elegida por el humano el 2026-10-05** por delante de F-021, de la que
  dependía. La spec trabaja con el filtro de obra que YA existe en el front;
  la selección automática desde Sesame sigue siendo de F-021.
- **Estado:** spec entregada (`631273c`, `specs/F-029-seleccion-multiple-completar-100/`):
  api `POST /periodos/{a}/{m}/completar` por lote (un evento `COMPLETAR`
  deshacible por trabajador) + front con Ctrl/Shift, diálogo y botón. Lista
  cerrada de tests anteriores que cambian: **ninguno** (comprobado con un
  prototipo desechable). **Aprobada por el humano el 2026-10-05 con D1-D6 =
  A**, cerradas en todos sus sitios (`8d5172d`).
- **Implementación terminada** (`progress/impl_F-029.md`): T1-T6, T8, T10
  (`b09e333`…). Cobertura 84/84; mutación en serie 20/20 muertos tras matar
  dos `frozen` con un test (`progress/mutacion_F-029.md`); un falso
  superviviente en serie → encargo de `arnes-base` (`58403df`). Ningún test
  anterior cambiado. **Review 1: CAMBIOS PEDIDOS solo por el rastro** (T7
  sin marcar en `tasks.md` y «Lo siguiente» desfasado), corregidos por el
  líder; código, tests, mutación y docs revisados y bien. **Review 2:
  APROBADO.** Para el `done` solo falta la T9 del humano; la rama NO se
  mergea a `dev` hasta entonces (puede traer ajustes de usabilidad).
- **Condición del humano: NO se despliega hasta que pruebe la usabilidad en
  local** (T9, `tasks.md`: api y front locales desde la rama, BBDD local, sin
  Sigrid; clics, diálogo, tecla C, Ctrl+Z y regresión del teclado).
- **T7 (líder): hecha**, párrafo de §5 copiado literal a
  `azure-apps/dedicacion.md`, commit `a593bd4` («sin desplegar»).
- **T9 MANUAL (humano), pendiente:** pasos (a)-(e) en `tasks.md` T9 y
  arranque en `progress/impl_F-029.md` § «Cómo probarlo en local»: en Git
  Bash, `cd services/dedicacion-api && .venv/Scripts/python main.py` y, en
  otra, `cd services/dedicacion-front && .venv/Scripts/python main.py`;
  abrir `http://localhost:8080`. NO pulsar «Registrar en Sigrid».
  Mirar además (observación de la review 1): Ctrl/Shift+clic con el editor
  abierto repinta la tabla y el foco puede saltar. Resultado: _pendiente_.

## 2026-10-06 · F-037 · Rastro de spec retirado de `current.md` (review 1)

## F-037 · El registro genera el asiento analítico de la obra (en curso)

- **Pedida por el humano el 2026-10-05** a partir del correo de Juan Romero
  «ARBOL ANALITICO OBRAS» (2026-09-29): cuentas analíticas por centro de
  coste de la obra; ejemplo, asiento con 6XX desglosado al 100 % en
  `0702.CP0004`. Escritura en Sigrid: rigor crítico, solo el transfer.
- **Exploración** (`progress/explore_F-037.md`): Sigrid YA genera el asiento
  analítico de cada parte (documento `ANA`, uno por obra y mes, lo lanza
  Administración por lotes): debe a `hmores.caaide` de cada línea, haber a
  `res.caaconide`; el 6XX lo pone la nómina. **El transfer escribe hoy
  `caaide = 0`**, así que sus líneas no entrarían en el ANA. Cero líneas
  `porcentajes:` en Sigrid a día de hoy.
- **Spec entregada** (`5dd3d75`), recomendada D1 = A: el transfer rellena
  `caaide` (`<obra>.CIMOxx` del tipo de hora) y no escribe asientos.
  **Espera al humano / Juan Romero** con D1-D11 abiertas
  (requirements §6).
- **Ajustada con la respuesta de Juan del 2026-10-05** (`4c3d7d1`): la
  cuenta analítica sale del TIPO DE HORA del recurso (540 de 540 líneas
  manuales), no de la partida; el centro (`hmores.cenide`) ya lo escribe
  bien el transfer; «Contabiliza parte…» deja el parte en `con.est = 10`
  (502 partes con ANA desde 2025). T0 bloquea: preguntas a Juan sobre el
  botón, MPRL (`CIMO16` o `CIMO04`) y escribir en un parte contabilizado.
- **Decisiones del humano (2026-10-05) aplicadas** (`52e1c02`): la cuenta
  sale del recurso con la regla de `partes` F-021 (`reshor.caaide`,
  subcuenta en el centro de la obra destino); un parte contabilizado va a
  un **complementario** (en Sigrid no hay convención: 9 casos de dos partes
  por obra y mes, sin enlace). **Abiertas para el humano:** D8, D10, D12,
  D13, D14 y **D15** (copiar `cuenta_analitica.py` de `partes` = ampliar la
  lista cerrada de `CLAUDE.md`, decisión expresa).
- **2026-10-06: aprobada por el humano con A en D8, D10 y D12-D15**
  (`3e6c7c4`); `CLAUDE.md` amplía la lista cerrada con `cuenta_analitica.py`
  (`b7ef1e6`). «Lo aprendido en partes» en design §13: la F-031 de `partes`
  (`feature/F-031-asiento-analitico`, en curso allí) añade el respaldo de la
  partida (R3) y entiende «cerrado» como estado ≠ 1. **Pendiente del humano:**
  D16 (qué estado manda al complementario) y si se espera a que la F-031 de
  `partes` llegue a su `dev` antes de copiar (sin ella, R3 queda `blocked`).
- **Riesgo vivo:** el transfer desplegado escribe en real; lo que se
  registre antes de F-037 queda con `caaide = 0` y fuera del ANA.
- **Fuera del proyecto (aviso al humano):** `partes-persistencia` también
  escribe `caaide = 0` en sus líneas `partes:`.

- **2026-10-06, nueva instrucción del humano:** no esperar a que la F-031 de
  `partes` llegue a su `dev`: revisarla en su rama y copiarla ADAPTADA, porque
  porcentajes y partes escriben en el MISMO parte. La condición de entrada de
  `tasks.md` (`655dbdc`) queda anulada.
- **Spec reescrita como copia adaptada de la F-031 de `partes`** (`497f224`;
  revisión de su rama en `progress/explore_F-037_partes_F-031.md`): copia
  literal de `estado_parte.py` y `cuenta_analitica.py` (rama `9b202e9`, sin
  cambios hasta `5ff4d91`) con test anti-divergencia; elección del parte,
  complementario, relectura, conflictos y avisos idénticos; corrige
  `siguiente_cod_pt` y el alta de `hmo` sin `emp`. **Pendiente del humano:**
  D13 reabierta (título `Parte <obra>` como partes), D17 (carrera entre
  servicios al crear el parte) y D18 (`estado_parte.py` a la lista cerrada).
- **2026-10-06: el humano aprueba D13 = `Parte <obra>`, D17 y D18**
  (`3fe200a`); `CLAUDE.md` con `estado_parte.py` en la lista (`32c33ad`).
- **Implementación terminada** (`progress/impl_F-037.md`, T1-T10 y T15,
  `6f97dc2`…`40b9feb`): copia literal de `partes` `9b202e9` con test
  anti-divergencia; mutación en serie 85/85 (y 25/25 en las copias sin el
  test de copias; 13 huecos reales cerrados con tests). Tests anteriores:
  solo los dobles y la ancla de la lista cerrada. Desviaciones declaradas en
  el informe §3 (p. ej. `partes_existentes` se queda porque la usa el script
  de prueba). **Review lanzada** → `progress/review_F-037.md`.
- **T14 (líder): hecha**, piezas de INTEGRACION copiadas a `azure-apps`
  (`5416cd1`, «sin desplegar»).
- **T11 (humano): pendiente.** Pasar a la sesión de `partes` el aviso de la
  carrera al crear el parte (D17) y del hueco de `OrigenSubcuenta` sin test
  de inmutabilidad. INTEGRACION §7 ya dice «`partes` está avisado»: será
  cierto antes del `done`.
- **Observación del implementer para el humano:** preexistente, la capacidad
  no se evalúa en un periodo sin ningún parte (dos líneas nuevas del mismo
  recurso que sumen > 1 no avisan). Se le propone abrirla como feature.
- **MANUAL (humano):**
  - **T12, solo lectura:** transfer de la rama con `OBRA_PRUEBAS_FORZAR=true`
    y api local; en un periodo de prueba con un MENC o MJEFO y un MPRL:
    `curl -s -X POST "http://localhost:8090/api/v1/periodos/AAAA/MM/registro/preflight" -H "Content-Type: application/json" -d "{}"`.
    Esperado: MENC/MJEFO `escribir` con `caa_cod` `0404.CIMO03`/`CIMO02` y
    `caa_origen` `recurso`; MPRL con `caa_ide` 0 y aviso de `.CIMO16`; en
    `partes[]` el `estado`, `complementario` y `aviso`. NO `ejecutar`.
    Resultado: _pendiente_.
  - **T13:** escritura en modo pruebas en la 0404 con autorización expresa
    y Administración avisada (pasos en `tasks.md`). Resultado: _pendiente_.

## 2026-10-06 · Despliegue de F-029

Lanzado por el humano con `infra/redeploy_dedicacion.ps1 -Solo api,front` desde
una copia de trabajo de `dev` (`porcentajes-despliegue`, para no subir F-037,
en curso en su rama): `api:r20261006-1140`, `front:r20261006-1141`; transfer
sin cambios (`r20261003-1444`, modo real). Sin DDL ni sync. `azure-apps`
actualizado en el mismo trabajo.

## 2026-10-06 · F-037 · El registro rellena la cuenta analítica de la obra

Rama `feature/F-037-asiento-analitico-obra` · `sdd: true` · rigor `critico` ·
**APROBADO** por el reviewer en la pasada 2 (la 1 pidió solo rastro).

**Qué se descubrió.** Sigrid ya genera el asiento analítico de cada parte
(`ANA`, botón «Contabiliza parte…», que deja el parte en Imputado) desde
`hmores.caaide` de cada línea; el 6XX lo pone la nómina. El transfer escribía
`caaide = 0`, así que sus líneas no entraban en el `ANA`.

**Qué cambió.** El transfer rellena `caaide` con la regla de `partes` (cuenta de
la ficha de horas del recurso o, si no, de la partida C[ID], en el centro de la
obra destino) y NO escribe asientos. Copia adaptada de la F-031 de `partes`
(mismo parte): copia literal de `estado_parte.py` y `cuenta_analitica.py`
(`9b202e9`, lista cerrada de `CLAUDE.md`) con test anti-divergencia; elige el
parte igual que `partes` (cerrado = estado ≠ En registro), crea o reutiliza el
complementario `Parte <obra>` con alta protegida (D17) y evalúa duplicados y
conflictos contra todos los partes del periodo. Corrige de paso
`siguiente_cod_pt` y el alta de `hmo`, que no filtraban por empresa.

**Decisiones del humano.** D1-D18 (2026-10-05 y 2026-10-06): sin asientos; la
cuenta sale del recurso («mira en partes»); parte cerrado → complementario;
copiar adaptada la F-031 de `partes` en curso («se usa el mismo parte
realmente»); D13 `Parte <obra>`; D17 alta protegida; D15/D18 copias.

**Verificado.** Cobertura 219/219; mutación en serie 85/85 (y 25/25 en las
copias sin el test de copias). T12 (preflight local) cumplida. T13 en modo
pruebas, autorizada: `PT26/00343` creado con dos líneas en `0404.CIMO03`,
contabilizado por Administración («ha funcionado perfectamente») y borrado por
el humano. **Aplazado por el humano:** probar el complementario en real.
`azure-apps`: `5416cd1`.

Informes: `progress/impl_F-037.md`, `progress/review_F-037.md`,
`progress/mutacion_F-037.md`, `progress/mutacion_F-037_copias.md`,
`progress/explore_F-037.md`, `progress/explore_F-037_partes_F-031.md`.
Sección retirada de `current.md`:

## F-037 · El registro genera el asiento analítico de la obra (en curso)

- **Qué es** (pedida el 2026-10-05; correo de Juan Romero «ARBOL ANALITICO
  OBRAS»): Sigrid YA genera el asiento analítico de cada parte (`ANA`, botón
  «Contabiliza parte…», que deja el parte en Imputado); el 6XX lo pone la
  nómina. El transfer escribía `hmores.caaide = 0` y sus líneas no entraban en
  el `ANA`. **F-037 rellena `caaide` y no escribe asientos** (D1 = A).
- **Spec aprobada** (D1-D18 decididas el 2026-10-05 y 2026-10-06; resumen en
  `history.md` al cerrar): copia ADAPTADA de la F-031 de `partes`, porque los
  dos escriben en el MISMO parte. Copia literal de `estado_parte.py` y
  `cuenta_analitica.py` (rama de `partes` `9b202e9`; lista cerrada de
  `CLAUDE.md` ampliada, `b7ef1e6` y `32c33ad`); complementario `Parte <obra>`
  (D13); alta protegida (D17); cualquier estado ≠ En registro es cerrado (D16).
- **Implementación** (`progress/impl_F-037.md`, `6f97dc2`…`40b9feb`): cobertura
  219/219; mutación en serie 85/85 (y 25/25 en las copias sin el test de
  copias). Tests anteriores: solo dobles y la ancla de la lista cerrada.
- **Review 1 (2026-10-06): CAMBIOS PEDIDOS solo por el rastro** (este fichero y
  la `acceptance` de `features.json`), corregidos por el líder; código, tests,
  mutación y docs dados por buenos hasta `ac125cb`. **Review 2: APROBADO.**
  NO se mergea a `dev` hasta cumplir T12 y T13 (para que un despliegue
  desde `dev` no lleve F-037 sin verificar en Sigrid).
- **T14 (líder): hecha**, copia a `azure-apps` `5416cd1` («sin desplegar»).
- **T11 (aviso a `partes`):** `partes` YA recogió la carrera y el alta
  protegida de D17 (su commit `9ea7c59`). **Falta avisarles** del hueco de
  `OrigenSubcuenta` sin test de inmutabilidad (lo pasa el humano). Además su
  DA11 cambiará la cabecera de las copias: pondrá en rojo
  `test_f037_copias_partes.py::…ref_vigilada` y habrá que **recopiar** y mover
  `COMMIT_COPIADO` (design §12: «texto, se recopia»).
- **Observación del implementer, propuesta al humano como feature:** la
  capacidad no se evalúa en un periodo sin ningún parte (dos líneas nuevas del
  mismo recurso que sumen > 1 no avisan). Preexistente.
- **MANUAL (humano), API y transfer LOCALES desde esta rama:**
  - **T12, solo lectura.** Transfer con `OBRA_PRUEBAS_FORZAR=true` y api con
    `TRANSFER_BASE_URL=http://127.0.0.1:8006`; periodo de prueba local con un
    MENC o MJEFO y un MPRL:
    `curl -s -X POST "http://localhost:8090/api/v1/periodos/AAAA/MM/registro/preflight" -H "Content-Type: application/json" -d "{}"`.
    Esperado: MENC/MJEFO `escribir` con `caa_cod` `0404.CIMO03`/`CIMO02` y
    `caa_origen` `recurso`; MPRL con `caa_ide` 0 y aviso de `.CIMO16`; en
    `partes[]` `estado`, `complementario` y `aviso`. **NO `ejecutar`.**
    **Resultado (2026-10-06, humano, octubre 2026, 7 obras forzadas a 0404):
    CUMPLIDA.** 11 acciones `escribir`: MENC → `0404.CIMO03` y MJEFO →
    `0404.CIMO02`, `caa_origen` `recurso`; MPRL → sin cuenta,
    `caa_motivo` `obra_sin_cuenta` y aviso «la obra 0404 no tiene la cuenta
    analitica .CIMO16». Parte de 0404 2026-10 inexistente: se crearía
    `PT26/00343`, `complementario` falso, sin cerrados (el camino del
    complementario se ejercita en T13). La MPRL trae además el conflicto
    `sin_partida` de F-013 (preexistente, no de F-037).
  - **T13 — AUTORIZADA por el humano el 2026-10-06 («autorizo»).** Paso 1
    hecho por el humano (`ejecutar` con `trabajador_ide` 2750167): creado
    `PT26/00343` (con.ide 2848891, est 1, «Parte CUBIERTA NAVE 14 - JOHN
    DEERE (PRUEBA-PORC)», fec 20261031, obra 828942, centro 828943); 2 líneas
    (`porcentajes:124` y `:125`, hmores 408963-408964, MENC 0,5 × 6.000 =
    3.000 cada una) con `cenide` 828943 y `caaide` 829178 = `0404.CIMO03`,
    `tex` PRUEBA-PORC. Leído por el líder (solo lectura). Siguiente: paso 3
    (Administración contabiliza `PT26/00343`).
  - **T13, ESCRITURA en modo pruebas (0404).** Condición previa: autorización
    expresa del humano para esta acción y Administración avisada. Pasos:
    1. `curl -s -X POST "http://localhost:8090/api/v1/periodos/AAAA/MM/registro/ejecutar" -H "Content-Type: application/json" -d "{\"trabajador_ide\": <ide>}"`
       (mes sin actividad en 0404). Esperado: la línea `registrado`.
    2. Lectura, desde `services/dedicacion-api` con `PYTHONPATH=.`:
       `.venv/Scripts/python -c "from config.settings import get_settings; from infrastructure.sigrid.sigrid_client import SigridApiClient as C; print(C(get_settings()).leer(\"SELECT hmores.caaide, cc.cod AS cuenta, pt.cod AS parte, pt.est, hmores.cenide, hmores.tot FROM hmores JOIN con pt ON pt.ide = hmores.hmoide LEFT JOIN con cc ON cc.ide = hmores.caaide WHERE hmores.synckey = 'porcentajes:<id>'\"))"` (Git Bash; `<id>` = el `registro_id` de la línea: el transfer desplegado escribe en real y `LIKE` traería líneas reales).
       Esperado: `caaide` ≠ 0, `cuenta` `0404.CIMOxx`, `cenide` el de 0404,
       parte `est` 1.
    3. Administración pulsa «Contabiliza parte…»: parte en `est` 10 y `ANA` con
       debe a `0404.CIMOxx` por `tot` y haber a `CP.<persona>`; confirma que la
       línea se ve como una tecleada.
    4. Otra línea del mismo mes (paso 1 con otro trabajador): va a un
       complementario `Parte 0404 …` nuevo, que se contabiliza aparte.
    5. Limpieza, desde `services/dedicacion-transfer`:
       `.venv/Scripts/python prueba_escritura_porcentajes.py limpiar` (dry-run)
       y luego `… limpiar --confirmar`; Administración anula los `ANA` y el
       complementario.
    Resultado: _pendiente_.


## 2026-10-06 · Recopia de las copias de `partes` (e85ef0e)

La F-031 de `partes` añadió a `estado_parte.py` y `cuenta_analitica.py` una
cabecera de dependencia con porcentajes (su commit `e85ef0e`, «T28», solo
docstring; su DA11, prevista en nuestro design §12: «texto, se recopia»).
`test_f037_copias_partes.py::…ref_vigilada` lo detectó y dejó `dev` en rojo.
Se recopiaron los dos ficheros y `COMMIT_COPIADO` pasa a `e85ef0e`; la regla
no cambia. Suite del transfer en verde.

## 2026-10-06 · Aviso de `partes` (F-031): confluencia con F-037

Recibido del humano: `partes` cambió la cabecera de `estado_parte.py` y
`cuenta_analitica.py` (solo docstring, `e85ef0e`; ya recopiado en `c906219`),
su F-031 está mergeada en su `dev`, y su `stmts_crear_parte` es ahora idéntico
en texto y parámetros al nuestro (`40b9feb`). Se cambia `REF_VIGILADA` de
`test_f037_copias_partes.py` a `dev` (la rama de la F-031 ya no existe), se
anota la confluencia del alta en su docstring y en INTEGRACION §7 (y su copia
en `azure-apps`): si se cambia el alta, se avisa a `partes`.

## 2026-10-06 · Rastro retirado de `current.md` (review 1 de F-039)

## F-039 · Obras VAR desde la 29 y fuera las de 6 dígitos (en curso)

- **Pedida por el humano el 2026-10-06** (texto literal y datos leídos en
  Sigrid en la descripción de `features.json`). Primera del backlog.
- **Spec entregada** (`a9056b4`): el transfer calcula el universo VAR
  (`POST /api/var/universo`) y valida la partida en el preflight; la api
  descarta las obras de 6 dígitos en el sync y guarda cada partida como
  fila de `obra` (`VAR-29`). **Aprobada por el humano el 2026-10-06** (D1-D6;
  D4 final: código que CONTENGA 6+ dígitos seguidos, 240 obras).
- **Implementación terminada** (`progress/impl_F-039.md`, `…`→`e69ff2a`):
  mutación en serie 60/60; tests anteriores cambiados solo los de design §7.1
  (dobles `_fila` y `UniversoFalso`, ANCLAS). **Review lanzada** →
  `progress/review_F-039.md`.
- **T9 (líder): hecha**, copia a `azure-apps` `f01156f` («sin desplegar»).
- **MANUAL (humano, NADA escribe en Sigrid)**, transfer y api LOCALES desde
  esta rama (api con `PG_HOST=localhost`), desde la raíz:
  - **T12 (M1):** `powershell -ExecutionPolicy Bypass -File scripts/verif_f039_var.ps1 -Paso M1`
    → `excluidas_por_codigo = 240`, `entradas_var = 1`, `VAR-29` activa en
    el cuadrante, sin `VAR` normal ni obras de 6+ dígitos;
    `RESULTADO M1: OK`. Resultado: _pendiente_.
  - **T13 (M2):** `powershell -ExecutionPolicy Bypass -File scripts/verif_f039_var.ps1 -Paso M2 -Anio AAAA -Mes MM`
    → grupo de la obra `VAR`, `escribir`, `paride = 417055`, `partida_cod
    = "29"`, `partida_metodo = "var"`; `RESULTADO M2: OK`. Resultado: _pendiente_.
  - **T14 (M3, usabilidad):** además el front local; buscar «29» y «arroyo»
    → `VAR-29`; no salen `VAR` ni `150414`; Completar al 100 % hacia
    `VAR-29`; «Registrar en Sigrid» enseña la partida fija «29» (cerrar SIN
    registrar). Resultado: _pendiente_.
  - **Despliegue:** orden transfer → api → front (la api nueva llama a
    `POST /api/var/universo`).
- **En paralelo, por decisión del humano:** specs de **F-040** y **F-041**
  aprobadas en sus copias `PycharmProjects/porcentajes-f040` y
  `PycharmProjects/porcentajes-f041` (sus `.venv` son uniones a los de aquí);
  se implementan después de F-039.
- **F-040, spec lista** (copia `porcentajes-f040`, `2469852`): espera al
  humano con D1-D6. Hallazgo: el exportador ACTUAL saca notación científica
  en el Resumen («0702 = 1E+2%», por `Decimal.normalize()`) y ningún test lo
  ejecuta; F-040 lo corrige.
- **Recopia de `partes` (2026-10-06):** su `e85ef0e` (cabecera de
  dependencia, solo docstring) puso `dev` en rojo; recopiado y
  `COMMIT_COPIADO` movido (`c906219`).
- **Backlog reordenado por el humano el 2026-10-06:** F-040 (Excel como el
  modelo de Juan, absorbe F-020) primera, F-038 (cuadro de mando = el Excel
  navegable con filtros) segunda, F-039 tercera. No hay F-041.

### Lo siguiente, por prioridad

`BACKLOG.md` tiene el orden completo (reordenado por el humano el
2026-10-05: F-028, F-021, F-029 y F-030 delante de F-020; F-037 nueva y
primera). **F-029 espera a que el humano decida desplegar.** Ahora **F-037**
(asiento analítico, cerrada, pendiente de desplegar); **F-040** (Excel como el
modelo de Juan), **F-038** (cuadro de mando), **F-039** (spec lista); después F-028, F-021, F-030, **F-036**
(solo spec de momento), F-031, F-033 y, detrás, F-017, F-018…

## 2026-10-06 · F-039 · Obras VAR desde la 29 y fuera las de 6 dígitos

Rama `feature/F-039-obras-var-y-seis-digitos` · `sdd: true` · rigor `critico` ·
**APROBADO** en la pasada 2 (la 1 pidió solo rastro). Decisiones del humano
D1-D6 (2026-10-06): VAR deja de ofrecerse como obra normal; entradas `VAR-NN`;
«desde la 29» = número inicial ≥ 29; D4 final: se ignora toda obra cuyo código
CONTENGA 6 o más dígitos seguidos (240); líneas existentes en obras que
desaparecen se quedan marcadas; cada entrada es una fila de `obra`.

**Qué cambió.** El transfer calcula el universo VAR (`POST /api/var/universo`)
y valida la partida (`var_paride`) en el preflight; la api lo pide en el sync y
el preview, descarta las obras de 6+ dígitos y guarda cada partida como fila
`VAR-NN` (ide negativo, tres columnas nuevas) que se registra en la obra VAR
con su partida fija; el front pinta la partida fija. Cobertura 181/181,
mutación en serie 60/60. MANUAL del humano: M1 (240 excluidas, `VAR-29`
activa), M2 (preflight a VAR con partida 29) y M3 (usabilidad, «todo ok»).
`azure-apps`: `f01156f`.

Informes: `progress/impl_F-039.md`, `progress/review_F-039.md`. Sección
retirada de `current.md`:

## F-039 · Obras VAR desde la 29 y fuera las de 6 dígitos (en curso)

- **Qué es** (pedida el 2026-10-06; spec `specs/F-039-obras-var-y-seis-digitos/`,
  aprobada con D1-D6): las partidas de la obra VAR desde la 29 se ofrecen como
  obras propias `VAR-NN` (universo en el transfer, `POST /api/var/universo`;
  registro en VAR con la partida fija); VAR deja de ofrecerse como obra normal;
  se ignoran las obras cuyo código contiene 6+ dígitos seguidos (240).
- **Implementación** (`progress/impl_F-039.md`): cobertura 181/181, mutación en
  serie 60/60; tests anteriores, solo los de design §7.1. **Review 1: CAMBIOS
  PEDIDOS solo por este fichero**, corregidos por el líder; código, tests,
  mutación y docs dados por buenos hasta `3b531ac`. **Review 2: APROBADO.**
  Para el `done` solo faltan las MANUAL T12-T14 del humano; no se mergea a
  `dev` hasta entonces.
- **T9 (líder): hecha**, copia a `azure-apps` `f01156f` («sin desplegar»).
- **MANUAL (humano, NADA escribe en Sigrid).** Arranque, en ventanas aparte y
  desde esta rama: `python main.py` con la `.venv` de cada servicio en
  `services/dedicacion-transfer` y en `services/dedicacion-api` (la api con
  `PG_HOST=localhost`). Luego, desde la raíz:
  - **T12 (M1):** `powershell -ExecutionPolicy Bypass -File scripts/verif_f039_var.ps1 -Paso M1`
    → `excluidas_por_codigo = 240`, `entradas_var = 1`, `VAR-29` activa en el
    cuadrante, sin `VAR` normal ni obras de 6+ dígitos; `RESULTADO M1: OK`.
    **Resultado (2026-10-06, humano): CUMPLIDA.** Preview: brutas 923, total
    289, `excluidas_por_codigo` 240, `entradas_var` 1, `obra_var` VAR, motivos
    nulos. Sync local: obras 289 recibidas, 240 desactivadas. Cuadrante:
    `VAR-29` (ide -417055, activa), sin VAR normal, sin `150414`, 0 obras
    activas con 6+ dígitos. `RESULTADO M1: OK`.
  - **T13 (M2):** `powershell -ExecutionPolicy Bypass -File scripts/verif_f039_var.ps1 -Paso M2 -Anio AAAA -Mes MM`
    (periodo de prueba LOCAL) → grupo de la obra `VAR`, `escribir`,
    `paride = 417055`, `partida_cod = "29"`, `partida_metodo = "var"`;
    `RESULTADO M2: OK`. **Resultado (2026-10-06, humano): CUMPLIDA.** Periodo
    2026-10, trabajador 2750167: grupo VAR (ide 683806) `escribir`, `paride`
    417055, `partida_cod` 29, método `var`, `caa_cod` `0404.CIMO03` (modo
    pruebas: centro de la 0404; en real, el de VAR); `no_vigentes` vacío.
  - **T14 (M3, usabilidad):** además `python main.py` en
    `services/dedicacion-front` y abrir `http://127.0.0.1:8080`; buscar «29» y
    «arroyo» → `VAR-29`; no salen `VAR` ni `150414`; Completar al 100 % hacia
    `VAR-29`; «Registrar en Sigrid» enseña la partida fija «29» (cerrar SIN
    registrar). Resultado: _pendiente_.
  - **Despliegue:** orden transfer → api → front.
- **Observaciones de la review 1, recogidas:** `registro_sigrid.py` da 0
  mutantes automáticos (lo cubren dos mutantes a mano) y la 1.ª campaña dio
  dos falsos supervivientes → encargo de `arnes-base` (falsos supervivientes /
  generador).

## 2026-10-06 · F-040 · El Excel como el modelo de Juan Romero

Rama `feature/F-040-excel-modelo-juan` (copia `porcentajes-f040`) · `sdd: true`
· rigor `estandar` · **APROBADO** en la pasada 2 (la 1 pidió reforzar el test
del «sin -0», que no lo fijaba). Absorbe F-020. Decisiones del humano D1-D6 = A
(2026-10-06): descripción completa en el Resumen, combinadas con el valor en
todo el grupo (el autofiltro saca el grupo entero; no se puede ordenar), bandas
blanco/`DDEBF7` y línea gruesa, cabecera en la fila 2 sin «Obra(código)», solo
Detalle y Resumen, convenio de la app (`Postv-`, `VAR-NN`). Corrige la notación
científica del exportador anterior («1E+2%»). Api 619 en verde, ningún test
anterior cambiado, cobertura 100 %, mutación en serie 20/20. **M1 cumplida**:
el humano generó y revisó el Excel real de 2026-10 («perfecto»).

Informes: `progress/impl_F-040.md`, `progress/review_F-040.md`. Sección
retirada de `current.md`:

## F-040 · El Excel como el modelo de Juan Romero (en curso)

- **Qué es** (pedida el 2026-10-06; absorbe F-020): hojas Detalle (agrupado
  por trabajador, celdas combinadas con el valor en todo el grupo para que el
  autofiltro saque el grupo entero, bandas blanco/`DDEBF7`, línea gruesa bajo
  cada trabajador, cabecera en la fila 2, sin «Obra(código)») y Resumen («código
  descripción = NN% + …»). Corrige la notación científica del exportador actual
  («1E+2%»). Spec `specs/F-040-excel-modelo-juan/`, aprobada con D1-D6 = A
  (`c16af41`).
- **Implementación terminada** (`progress/impl_F-040.md`, `fad6334`…`b429b81`):
  api 619 en verde (33 nuevos), ningún test anterior cambiado; cobertura 100 %;
  mutación en serie 20/20. **Review 1: CAMBIOS PEDIDOS** (un test que decía
  fijar el «sin -0» y no lo fijaba); ciclo 2 hecho (test reforzado con el XML,
  mutante a mano muerto, `obra_ide` determinista). **Review 2: APROBADO.**
  Para el `done` solo falta la M1 del humano.
- **Para la M1 (observación de la review):** openpyxl enseña vacías las
  combinadas al releer; el XML sí las tiene: el humano lo mira en Excel.
- **`azure-apps`: no cambia** (no describe el Excel; R21).
- **MANUAL (humano, M1, solo lectura):**
  - Muestra inventada ya generada: `%TEMP%/f040/f040_muestra.xlsx`.
  - El real, desde esta copia y con la BBDD local (la api en el 8090; si la de
    F-039 está arrancada, pararla antes): `cd C:/Users/pgris/PycharmProjects/porcentajes-f040/services/dedicacion-api`
    y `.venv/Scripts/python.exe main.py`; en otra ventana
    `curl.exe -o "$env:TEMP/f040.xlsx" "http://127.0.0.1:8090/api/v1/periodos/AAAA/MM/export.xlsx?empresa=1"`
    y abrirlo. Recorrer los 7 puntos de design §6: abre sin reparación;
    filtrar por empleado saca todas sus filas; filtrar por obra enseña quién y
    su estado; filtrar por estado ≠ OK; bandas y línea gruesa; Resumen con
    «código nombre = NN%»; impresión horizontal a una página de ancho con
    cabecera repetida. Mirar la combinada cuya primera fila oculta el filtro.
    Resultado: _pendiente_.
- **Al fusionar con F-039:** la línea `VAR-29` se trata como una obra normal y
  está probada con datos inventados; si F-039 trae un test que lea el xlsx, se
  ajusta en el merge (design §8).


## 2026-10-06 · Merge de F-040 en `dev` con la api en rojo (corregido)

El líder mergeó F-040 en `dev` (`f34b2da`) con la suite de la api en ROJO:
encadenó `init.sh | grep … && git commit && git merge`, y el `grep` salió con 0
aunque había un `[KO]`. Cayó `test_f039_registro_var.py::test_f039_r21_el_excel_lleva_el_codigo_de_la_entrada`,
que leía el Excel con el formato anterior (F-039 y F-040 se desarrollaron en
paralelo; el design §8 de F-040 lo preveía). Ajustado al formato de F-040 sin
perder exigencia en `chore/f039-test-excel-f040` (`fde8ade`; tabla en
`impl_F-040.md`) y `init.sh` en verde con código de salida 0 (api 689, raíz
418). Lección guardada en la memoria del líder. Nada se desplegó ni se subió
en rojo.

## 2026-10-07 · Despliegue de F-037, F-039 y F-040

Lanzado por el humano con `infra/redeploy_dedicacion.ps1` (los tres servicios,
orden transfer → api → front) desde `dev`: `transfer:r20261007-0851`,
`api:r20261007-0852`, `front:r20261007-0853`. El transfer conserva el modo
real. La api añade al arrancar las tres columnas de `obra` de F-039. Pendiente
de confirmar: sync y preview (240 excluidas, `VAR-29`). `azure-apps`
actualizado en el mismo trabajo.

## 2026-10-07 · F-041 · El filtro de obra casa con el texto visible

Rama `feature/F-041-filtro-obra-postventa` (copia `porcentajes-f041`) · `sdd:
true` · rigor `estandar` · **APROBADO** en la pasada 2 (la 1 pidió solo rastro).
Decisiones del humano D1-D4 = A (2026-10-06): fuera el alias «postventa», casado
por línea, ocultar chips queda para F-021, tests de lógica en node. Una sola
función con el texto visible del chip para la columna, el buscador global y
las candidatas de «Completar al 100 %». Solo front; ningún test anterior
cambiado; campaña manual de 20 mutantes sobre `app.js`, 0 supervivientes. **T6
cumplida** por el humano en local («perfecto»).

Informes: `progress/impl_F-041.md`, `progress/review_F-041.md`,
`progress/mutacion_manual_F-041.md`. Sección retirada de `current.md`:

## F-041 · Filtro de obra con el texto visible (en curso)

- **Qué es** (pedida el 2026-10-06): el filtro de obra, el buscador global y las
  candidatas de «Completar al 100 %» casan con el texto tal como sale en el
  chip (`Postv-…`), por línea y sin mayúsculas ni tildes. Causa real: el
  buscador global no casaba con `Postv-` y la columna mezclaba chips. Spec
  `specs/F-041-filtro-obra-postventa/`, aprobada con D1-D4 = A (`9b5fc46`).
- **Implementación terminada** (`progress/impl_F-041.md`, `a448ffc`…`e57675f`):
  solo front; ningún test anterior cambiado; la herramienta de mutación no muta
  JavaScript → campaña manual de 20 mutantes, 0 supervivientes
  (`progress/mutacion_manual_F-041.md`). **Review 1: CAMBIOS PEDIDOS solo por
  este fichero** (MANUAL incompleta y restos caducados), corregidos por el líder
  trayendo `dev` a la rama; código, tests y campaña sin objeciones hasta
  `d2bc7f9`. **Review 2: APROBADO.** Para el `done` solo falta la T6 del humano.
- **MANUAL (humano, T6, en local, nada contra Azure):**
  1. Api local de siempre: `cd C:/Users/pgris/PycharmProjects/porcentajes/services/dedicacion-api`
     y `.venv/Scripts/python main.py` (8090).
  2. Parar cualquier otro front en el 8080 y arrancar el de esta copia:
     `cd C:/Users/pgris/PycharmProjects/porcentajes-f041/services/dedicacion-front`
     y `.venv/Scripts/python main.py`.
  3. Abrir `http://127.0.0.1:8080`, **Ctrl+F5**, y un periodo con líneas `Postv-`.
  4. En «Filtrar obra…», letra a letra: `p`, `po`, `pos`, `post`, `postv`,
     `postv-`, `postv-0656`. Esperado: con `pos` salen los que tienen alguna
     `Postv-` (y quien tenga «pos» en el nombre de una obra); desde `post`, solo
     postventa; con cada letra, la lista igual o más corta.
  5. Esc, y lo mismo en el buscador global (tecla `/`): el mismo comportamiento.
  6. `postventa` en «Filtrar obra…»: nadie (D1 = A).
  7. Un trozo del nombre de una obra con tilde, sin ella y en mayúsculas
     (`DEPOSITO`): casa igual.
  8. Alguien con una obra normal y una `Postv-` de otra: `<nombre de la normal>
     postv` (p. ej. `naves postv`) ya NO sale en la columna (D2), sí en el
     buscador global.
  9. Con `postv` en «Filtrar obra…», Ctrl+clic en dos filas y **C**: el diálogo
     sale precargado con `postv` y solo ofrece entradas `Postv-`. **Cerrar con
     Esc, SIN completar** (es el único paso que abre un diálogo que escribe).
  10. «Limpiar»: la tabla queda como antes de filtrar (mismas filas y orden).
  Resultado: _pendiente_.

## 2026-10-07 · F-042 · El desplegable de obras en la última fila

Rama `feature/F-042-ultima-fila-autocompletado` · `sdd: false` · rigor
`estandar` · **APROBADO** a la primera. Causa: el panel `.sugerencias`
(`position: absolute`) quedaba recortado por `.panel { overflow: hidden }` /
`.panel-tabla { overflow-x: auto }` en la última fila. Plan A del humano: el
panel cuelga de `document.body` con `position: fixed`, junto al campo, abre
hacia el lado con más sitio y se recoloca con scroll (en captura) y resize; se
retira al cerrar el editor o re-renderizar. Sin cambios de teclado ni
búsqueda; ningún test anterior cambiado; mutación manual 38 mutantes, 37
muertos y 1 equivalente. Las observaciones 1 y 2 de la review se recogieron en
la MANUAL; la 3 (los `test_f042_r3_*` comparan texto literal) queda como aviso
para la próxima feature que toque el autocompletado. MANUAL cumplida por el
humano en local («todo ok»).

Informes: `progress/impl_F-042.md`, `progress/review_F-042.md`,
`progress/mutacion_manual_F-042.md`. Sección retirada de `current.md`:

### F-042 · El desplegable de obras en la última fila (en curso)

- **Causa** (líder, solo lectura): el panel `.sugerencias` es `position:
  absolute` dentro de la tabla, y `.panel { overflow: hidden }` /
  `.panel-tabla { overflow-x: auto }` lo recortan. En las filas intermedias cae
  sobre las de abajo; en la última no hay nada debajo y no se ve (sí busca).
- **Plan A aprobado por el humano el 2026-10-07** («la A»): `sdd: false`, rigor
  estándar, solo front (`static/js/app.js` y `static/css/styles.css`). El panel
  se coloca respecto a la ventana (`position: fixed`) bajo el campo, se abre
  hacia arriba si no cabe, se recoloca con scroll y resize, y se retira al
  cerrar el editor. Sin cambios de teclado ni de búsqueda. Descartada la B.
- **Estado:** implementada (T1-T4, `12272a9`..`cca97a5`), `init.sh` en verde;
  informe en `progress/impl_F-042.md`, mutación manual en
  `progress/mutacion_manual_F-042.md` (38 mutantes, 37 muertos, 1 equivalente).
  El panel cuelga de `document.body` y, si no cabe por ningún lado, va al lado
  con más sitio y recorta su alto. `dev` traído a la rama (F-045 y F-046 en el
  backlog). **Review APROBADA** (`progress/review_F-042.md`); sus observaciones
  1 y 2 (MANUAL fiel al foco y a lo que guarda, cierre sin paneles huérfanos y
  scroll horizontal) ya están en la MANUAL. Aviso para la próxima feature que
  toque el autocompletado: los `test_f042_r3_*` comparan texto literal a
  propósito, habrá que actualizarlos y decirlo. **Espera la MANUAL del humano.**
- **MANUAL (humano, en local, nada contra Azure):**
  1. Api local: `cd C:/Users/pgris/PycharmProjects/porcentajes/services/dedicacion-api`
     y `.venv/Scripts/python main.py` (8090).
  2. Front de esta rama: `cd C:/Users/pgris/PycharmProjects/porcentajes/services/dedicacion-front`
     y `.venv/Scripts/python main.py` (8080).
  3. `http://127.0.0.1:8080`, **Ctrl+F5**, un periodo abierto.
  4. **Última fila** de la tabla: Enter (el foco ya queda en el campo de obra)
     → escribir parte de una obra → sale el desplegable (en una ventana normal,
     **encima** del campo) → flechas + Enter → el cursor salta al % → teclear un
     % y Enter → vuelve al campo de obra → escribir otra obra → vuelve a salir.
     Ojo: lo elegido **se guarda** en la base local (nada va a Sigrid); se
     deshace después con Ctrl+Z.
  5. Lo mismo con un filtro que deje **una sola fila**, y con la ventana
     pequeña (el desplegable se abre donde haya más sitio y se acorta).
  6. Una fila intermedia: igual que antes.
  7. Con el desplegable abierto, scroll de la página **y** scroll horizontal
     de la tabla: el desplegable acompaña al campo.
  8. Con el desplegable abierto, cerrar el editor (Esc dos veces, «Hecho» o
     clic en otra fila): no queda ningún panel flotando.
  Resultado: **todo ok** (humano, 2026-10-07).

## 2026-10-07 · Despliegue de F-041 y F-042 (solo el front)

Lanzado por el humano con `infra/redeploy_dedicacion.ps1 -Solo front` desde
`dev`: `front:r20261007-1734`, revisión `ca-dedicacion-front--r20261007173423`
en `Running` (comprobado por el líder con `az containerapp show`, solo
lectura). Sin cambios de contrato. Primer intento sin variables cargadas
(«Falta $RG»); en el segundo no se cargó la copia local y `az account set`
falló con la suscripción redactada, pero `az` siguió con la suscripción por
defecto, que era la correcta. `azure-apps` actualizado en el mismo trabajo.

## 2026-10-07 · F-047 · Obras con más de 2.000 partidas («respuesta truncada»)

Rama `feature/F-047-tope-filas-transfer` · `sdd: false` · rigor `critico` ·
**APROBADO** a la primera. Fallo de producción (Bas Leal, 0696, septiembre):
el transfer pedía `max_rows: 2000` fijo y lee el presupuesto entero de la obra
(la 0696 tiene 3.024 partidas). Ahora `SIGRID_MAX_ROWS`, 200.000 por defecto
(«ponle 200k»); el `truncated` sigue siendo error. 10 tests (la fase RED
reproducía el error de producción), mutación automática 2/2 y manual 11
mutantes con M8 equivalente, justificación aceptada por el humano. Un error en
una obra no bloquea las demás, pero el aviso no dice cuál: F-048. MANUAL
cumplida por el humano en local («he probado y funciona»).

Informes: `progress/impl_F-047.md`, `progress/review_F-047.md`,
`progress/mutacion_F-047.md`. Sección retirada de `current.md`:

### F-047 · Obras con más de 2.000 partidas: «respuesta truncada» (en curso)

- **Fallo** (humano, 2026-10-07): Bas Leal, José María, septiembre 2026; el
  preflight de la 0696 sale con «sigrid-api devolvio una respuesta truncada».
- **Causa** (líder, lectura en Sigrid): `_read` del transfer pide `max_rows:
  2000` fijo y `capitulos_de_obra` lee todo el presupuesto de la obra; la 0696
  tiene 3.024 partidas. Igual en 0644, 0668, 0695, 0678, 0713, 0686, 0655, 0407…
- **Plan aprobado por el humano el 2026-10-07** («ponle 200k. apruebo»): tope
  configurable, 200.000 por defecto; el `truncated` sigue siendo error; ver si
  un error en una obra bloquea las demás y proponerlo antes de tocarlo.
  `sdd: false`, rigor crítico (producción), solo el transfer.
- **Estado:** implementada (`7c81b7c`..`b4ae279`, `progress/impl_F-047.md`):
  `SIGRID_MAX_ROWS` del transfer, 200.000 por defecto (infra no la declara:
  vale el defecto); el `truncated` sigue siendo error; 10 tests nuevos (RED
  reproduce el error de producción), init.sh en verde, mutación 2/2 muertos
  más campaña manual 11 mutantes, 10 muertos y **M8 equivalente (alias del
  ajuste): en rigor crítico necesita que el humano acepte la justificación**.
  `azure-apps/dedicacion.md` ya lleva las dos filas nuevas, **sin commit hasta
  desplegar**. **Review lanzada.**
- **Punto 4 (un error en una obra, ¿bloquea las demás?):** NO; cada obra es
  una petición aparte y las demás se escriben. Pero el aviso final solo da
  cuentas («0 escritas» en rojo) sin decir qué obra falló ni por qué; y el
  botón de fila «⇪ Sigrid» manda solo ese trabajador. Se propondrá al humano
  como feature aparte (no se toca en F-047).
- **Riesgo residual:** la lectura del presupuesto de la obra mayor (`BD`, 26.812
  partidas) contra el corte de 230 s del balanceador; no medido.
- **Aviso a `partes`:** su transfer pide `max_rows: 1000` fijo, pero lee
  `obrparpar` por lista de ids, no el presupuesto entero; contárselo al humano.
- **MANUAL (humano, en local, solo lectura; el transfer local en modo pruebas):**
  1. Transfer: `cd C:/Users/pgris/PycharmProjects/porcentajes/services/dedicacion-transfer`
     y `.venv/Scripts/python main.py` (8006). En otra consola
     `Invoke-RestMethod http://localhost:8006/health`: `modo_pruebas` = True.
  2. Api: `cd C:/Users/pgris/PycharmProjects/porcentajes/services/dedicacion-api`
     y `.venv/Scripts/python main.py` (8090).
  3. Front: `cd C:/Users/pgris/PycharmProjects/porcentajes/services/dedicacion-front`
     y `.venv/Scripts/python main.py` (8080); `http://127.0.0.1:8080`, Ctrl+F5.
  4. Septiembre 2026, fila de **Bas Leal, José María**, botón «⇪ Sigrid» de la
     fila: en el modal, la obra **0696** sin «respuesta truncada» y con partida.
  5. **Cancelar** (NO pulsar «Registrar»).
  Resultado: **funciona** (humano, 2026-10-07, «he probado y funciona»).

## 2026-10-07 · Despliegue de F-047 (solo el transfer)

Lanzado por el humano con `infra/redeploy_dedicacion.ps1 -Solo transfer` desde
`dev`: `transfer:r20261007-2029`, revisión `ca-dedicacion-transfer--r20261007202840`
en `Running`. Comprobado por el líder (solo lectura, a petición del humano:
«comprueba que no registra en la 404 sino en la buena»): `OBRA_PRUEBAS_FORZAR`
sigue en `false` y la línea de Bas Leal de septiembre está en la 0696 real
(PT26/00298, CI.1.8, `porcentajes:3599`). En la 0404 hay dos líneas suyas de la
prueba local en modo pruebas (`porcentajes:148` y `:149`, PT26/00344), pendientes
de que el humano las borre. `azure-apps` actualizado en el mismo trabajo.

## 2026-10-08 · F-045 · Excel desglosado: Obras, Postventa y Detalle, con Observaciones

Rama `feature/F-045-excel-obras-postventa` · `sdd: true` · rigor `estandar` ·
**APROBADO** en la pasada 4. Spec con D1-D9 = A; tras la MANUAL T6 el humano
cambió el libro (D1/D2: «Obras», «Postventa» y «Detalle» de F-040, sin
«Resumen») y pidió la columna «Observaciones» (D11 = A, vacía; D12 = A, en todas
las filas). Reviews 1 y 3 rechazadas solo por el rastro del líder (MANUAL contra
un mes sin postventa; D10 «abierta» en design.md): anotado en los encargos de
`arnes-base`. Mutación: falsos supervivientes de entorno (otros procesos
importando la copia); el reviewer la repitió en una copia aislada, 20/20.
MANUAL T6 y M2 cumplidas por el humano («todo ok»). Solo la api.

Informes: `progress/impl_F-045.md`, `progress/review_F-045.md`,
`progress/mutacion_F-045.md`. Sección retirada de `current.md`:

### F-045 · Excel desglosado: obras y postventa (en curso)

- **Qué es** (humano, 2026-10-07): la postventa en una pestaña propia con la
  línea agregada de obras de cada trabajador, y una pestaña de obras con la
  línea agregada de postventa; en cada una, el detalle de lo suyo.
- **Spec aprobada por el humano el 2026-10-08 con D1-D9 = A** («todo A»):
  todos los trabajadores en las dos pestañas; agregada «POSTVENTA / RESTO
  POSTVENTA» y «OBRAS / RESTO OBRAS» al final del grupo, en cursiva, solo si el
  trabajador tiene líneas de la otra parte; VAR en Obras; Total, Desviación y
  Estado del trabajador completo. Solo la api. Rigor estándar.
- **Primera implementación** (T1-T5, T7; `2017b20`..`39aae1f`): review 1
  CAMBIOS PEDIDOS solo por este fichero (MANUAL contra 2026/09 sin postventa),
  review 2 APROBADA (`progress/review_F-045.md`).
- **Cambio del humano en la MANUAL T6 (2026-10-08):** Obras y Postventa «está
  bien», pero el libro pasa a **«Obras», «Postventa» y «Detalle»** (la hoja de
  F-040 sin cambios, al final) y **«Resumen» desaparece** («si», avisado de que
  Juan pidió el Resumen en F-040). Spec revisada (`a135217`) y aprobada con
  D10 = A (se conserva `LineaDetalle.nombre`).
- **Estado:** cambio implementado (T8-T11, `24b2dae`..`020e7cd`,
  `progress/impl_F-045.md` §8): Detalle de F-040 tercera, Resumen fuera, 4
  tests del Resumen borrados (lista cerrada de design §7), 713 tests de la api
  en verde, mutación 14/14 muertos, init.sh en verde. **Review 3: CAMBIOS
  PEDIDOS solo en el rastro** (D10 seguía «abierta» en design.md; el recuento
  de octubre de la MANUAL); corregidos por el líder. MANUAL T6 cumplida.
- **Petición nueva del humano (2026-10-08):** «añade una columna de
  observaciones a la derecha de cada tabla». La app no guarda observaciones:
  el humano elige **A** («a»): columna «Observaciones» vacía, por línea, sin
  combinar, a la derecha de las tres hojas, ancha, con ajuste de texto y dentro
  del autofiltro. Spec ampliada (D11, R20-R21, T12-T16; 9 tests anteriores
  cambian, design §7.2) y **D12 = A** decidida por el humano el 2026-10-08
  («la celda va en todas, vacía»: también en la agregada y en «SIN CARGA»).
  **Estado:** ampliación implementada (T12-T15, `b7e3616`..`33b9011`,
  `progress/impl_F-045.md` §9): columna I vacía en las tres hojas, 715 tests
  de la api en verde, init.sh en verde, cobertura 38/38. Mutación inestable
  (3, 1 y 1 supervivientes distintos en tres campañas; todos mueren a mano):
  procesos ajenos importaban la copia durante la campaña; anotado en el
  encargo de `arnes-base` (`7c5983d`). **Review 4 lanzada.** Después, M2.
- **MANUAL M2 (humano, T16, en local, nada contra Azure):** la columna
  Observaciones.
  1. **Reiniciar la api local** (la arrancada a las 14:01 cargó un `exporter.py`
     mutado): Ctrl+C y `cd C:/Users/pgris/PycharmProjects/porcentajes/services/dedicacion-api`,
     `.venv/Scripts/python main.py` (8090).
  2. `curl.exe -o "$env:TEMP\f045.xlsx" "http://127.0.0.1:8090/api/v1/periodos/2026/10/export.xlsx?empresa=1"`
     y `start "$env:TEMP\f045.xlsx"`.
  3. En las tres hojas, la última columna es «Observaciones», cabecera azul y ancha.
  4. Texto largo en una celda de I de un grupo de varias filas: se ajusta, la
     fila crece y la celda es de una sola fila.
  5. Filtro de Observaciones → «(No vacías)»: solo esa fila. Quitar el filtro.
  6. Vista previa de impresión: una página de ancho, con I dentro y legible.
  Resultado: **todo ok** (humano, 2026-10-08).
- **MANUAL T6 (humano, cumplida; libro Obras, Postventa y Detalle):**
  1. Api local: `cd C:/Users/pgris/PycharmProjects/porcentajes/services/dedicacion-api`
     y `.venv/Scripts/python main.py` (8090).
  2. En PowerShell: `curl.exe -o "$env:TEMP\f045.xlsx" "http://127.0.0.1:8090/api/v1/periodos/2026/10/export.xlsx?empresa=1"`
     y `start "$env:TEMP\f045.xlsx"`. Octubre es el mes de la base local con
     postventa: el Excel de la empresa 1 enseña 11 líneas de 8 trabajadores,
     1 de postventa (`Postv-0626`, de un trabajador que también tiene una
     obra). La base tiene 12, pero una es de otra empresa y no sale.
     Septiembre no tiene ninguna de postventa.
  3. Abre sin aviso de reparación, con las hojas Obras, Postventa y Detalle, en
     ese orden, y sin Resumen.
  4. En las tres hojas, filtrar un Empleado con obras y postventa: sale el
     grupo entero y la Suma de la columna E (barra de estado) da lo mismo.
  5. En Obras, Código = POSTVENTA; en Postventa, Código = OBRAS: solo salen las
     líneas agregadas.
  6. Estado distinto de OK: en octubre todos los que tienen líneas están OK,
     así que solo salen los «SIN CARGA», de una fila cada uno.
  7. Aspecto: bandas, línea gruesa entre trabajadores y la agregada en cursiva.
  8. «Detalle», como el de F-040: título «DETALLE DE DEDICACIÓN · Octubre
     2026», la postventa intercalada con `Postv-`, sin «RESTO …» ni cursiva.
  Resultado: **todo ok** (humano, 2026-10-08), con el libro nuevo.

## 2026-10-08 · Despliegue de F-045 (solo la api)

Lanzado por el humano con `infra/redeploy_dedicacion.ps1 -Solo api` desde `dev`:
`api:r20261008-1509`, revisión `ca-dedicacion-api--r20261008150925` en `Running`
(comprobado por el líder con `az containerapp show`, solo lectura). Sin
contrato nuevo ni variables. `azure-apps` actualizado en el mismo trabajo.
Pendiente: Excel de producción y aviso a Administración (sin Resumen).

## 2026-10-09 · F-049 · Avisos del modal de registro por tipo, repreflight y catálogo siempre

Rama `feature/F-049-avisos-registro-por-tipo` (copia `porcentajes-f041`) ·
`sdd: false` · rigor `estandar` · **APROBADO** en la pasada 5. Parte 1: cada
aviso se rotula por su `motivo` (sin partida, sobrecarga, pisado) con el % de
`nuevas` (antes todos «Pisar … 0 %»). Ampliación aprobada tras la MANUAL: a)
repetir el preflight al elegir partida; b) abrir empieza sin partidas de antes;
c) la partida elegida se ve aunque no esté en la lista; d) el transfer publica
`partidas_obra` aunque todas las líneas lleven partida (antes el desplegable
decía «— sin partida —» y se escribía la elegida antes); e) textos dentro del
recuadro. Hallazgo: `test_f013_r4` (transfer, lee `app.js`) estuvo en rojo
desde el primer commit sin que init.sh lo viera por la caché: las reviews 1 y 2
aprobaron sobre ese rojo (encargo 1.7.12 de `arnes-base`). Review 4 rechazada
solo por el rastro del líder. O5 (doble registro concurrente) y O4 (aviso final)
llevados a F-048; la espera del repreflight, a F-055. MANUAL cumplida por el
humano («todo ok»).

Informes: `progress/impl_F-049.md`, `progress/review_F-049.md`,
`progress/mutacion_F-049.md`, `progress/mutacion_manual_F-049.md`. Sección
retirada de `current.md`:

### F-049 · Avisos del modal de registro por tipo (en curso)

- **Causa** (líder, lectura del código y de Sigrid): `app.js` ~1739-1747 pinta
  todos los conflictos como «Pisar … se borran … y se escribe <%>» sin mirar
  `motivo`, y el % sale de `nueva_can`, que el transfer ya no manda (siempre
  0 %). Caso del humano: GONZALEZ PANIAGUA, 2026-09: en la 0672 era «sin
  partida»; en la 0694, «sin partida» y una sobrecarga (MADM 95 % a mano en
  PT26/00319).
- **Plan aprobado por el humano el 2026-10-08** («si»): solo front, `sdd:
  false`, rigor estándar. Texto por tipo y % de `nuevas`; mismas claves a
  ejecutar.
- **Estado:** implementada (`3ad478b`..`d6d8658`, `progress/impl_F-049.md`):
  rotulado en una función pura con tests en node, campaña manual 33/33
  mutantes muertos (`progress/mutacion_manual_F-049.md`), init.sh en verde.
  **Review 1: CAMBIOS PEDIDOS** (`progress/review_F-049.md`): falta el nº de
  fallos por mutante en la tabla manual (implementer relanzado); O1 al
  informe; O2 y O3 ya en la MANUAL; O4 (el aviso final dice «repite y marca
  pisar» para todo) llevado a F-048. Cambio 1 y O1 recogidos por el
  implementer (`81dbbd8`: nº de fallos de los 33 mutantes, iguales a los del
  reviewer; campaña en serie, 1 worker, 299 s). **Review 2 APROBADA**
  (`progress/review_F-049.md`).
- **Ampliación aprobada por el humano el 2026-10-08** («si»), tras su MANUAL:
  a) al elegir partida se repite el preflight (conservando casillas); b) abrir
  el registro empieza sin partidas elegidas de antes; c) la partida elegida se
  enseña aunque no esté en la lista; d) transfer: `partidas_obra` siempre que
  haya líneas de obra, aunque todas lleven partida manual (hoy sale vacío y el
  desplegable dice «— sin partida —» mientras se escribiría la elegida antes);
  e) el aviso amarillo no se sale del recuadro. Despliegue: transfer y front.
  **Estado:** ampliación implementada (T4-T7, `24bef2f`..`ae7d467`,
  `progress/impl_F-049.md`): RED→verde en transfer y front, mutación 7/7
  (Python) y 32/32 (manual JS/CSS), init.sh en verde. `test_f013_r4` del
  transfer (lee `app.js`) llevaba en rojo desde T1, oculto por la caché de
  init.sh (las reviews 1 y 2 aprobaron sobre ese rojo); ajustado con
  justificación (informe, decisión 3); anotado en el encargo 1.7.12 de
  `arnes-base` (`7b6701a`). Lo que se salía era sobre todo el rótulo de la
  casilla (decisión 2). **Review 3: CAMBIOS PEDIDOS** (`progress/review_F-049.md`):
  `test_f013_r4` debe prohibir los tres motivos fuera de `rotuloConflicto`
  (hecho en `f32e4d3`, con su mutante muerto y la suite del transfer sin
  caché); los `acceptance` a)-e) y la cabecera de este fichero,
  corregidos por el líder; O5 (doble registro concurrente) llevado a F-048; O6
  aceptada. **Review 4: CAMBIOS PEDIDOS solo en el rastro** (quedaba «F-045
  (en curso)» en «Lo siguiente»); corregido por el líder, que además ha traído
  `dev` a la rama (O7: cierre y despliegue de F-045). **Review 5 APROBADA**
  (`progress/review_F-049.md`). **Espera la MANUAL del humano.**
- **MANUAL (humano, en local, sin pulsar «Registrar»):** tres consolas. El
  **transfer con el código de esta copia**, arrancado desde la carpeta del
  transfer de la principal (su `.env` se lee de la carpeta de arranque); la api
  desde la principal; el front desde esta copia.
  1. Transfer: `cd C:/Users/pgris/PycharmProjects/porcentajes/services/dedicacion-transfer`
     y `.venv/Scripts/python C:/Users/pgris/PycharmProjects/porcentajes-f041/services/dedicacion-transfer/main.py`;
     en otra consola `Invoke-RestMethod http://localhost:8006/health`:
     `modo_pruebas` = True. **Si no es True, PARAR y no seguir.**
  2. Api: `cd C:/Users/pgris/PycharmProjects/porcentajes/services/dedicacion-api`
     y `.venv/Scripts/python main.py` (8090).
  3. Front: parar cualquier otro en el 8080;
     `cd C:/Users/pgris/PycharmProjects/porcentajes-f041/services/dedicacion-front`
     y `.venv/Scripts/python main.py`.
  4. (Necesita la base local con septiembre 2026 y GONZALEZ PANIAGUA asignada;
     si no, solo los pasos 8 y 9.) `http://127.0.0.1:8080`, **Ctrl+F5**,
     septiembre 2026, «⇪ Sigrid» en su fila: cada aviso empieza por **Sin
     partida**, **Sobrecarga** o **Pisar**, con su %, ninguno «se escribe 0%».
     En modo pruebas mira la 0404: la sobrecarga de la 0694 no sale en local.
     Marca una casilla que no sea la «Sin partida» de la línea del paso 5.
  5. **a)** En una línea con aviso amarillo «partida no localizada…», elige
     una partida: «Registrar» pasa a «Analizando…» y el modal se repinta sin
     ese aviso ni su casilla «Sin partida»; la partida sigue elegida y la
     casilla del paso 4, marcada.
  6. **d)** Con todas las líneas de esa obra con partida elegida, el desplegable
     enseña la partida con su descripción y la lista entera; F12 → Red → último
     `preflight` → Respuesta: `partidas_obra` de esa obra no está vacío.
  7. **b)** **Cancelar** y abrir otra vez con «⇪ Sigrid» y con «Registrar en
     Sigrid»: vuelve la propuesta automática con su aviso, no la partida del
     paso 5. **Cancelar.**
  8. Los tres tipos: F12 → consola (Chrome pide `allow pasting` antes del
     primer pegado), pegar:

```js
pintarModalPreflight({obras: [{obra: {codigo: "0694", nombre: "Prueba F-049"}, ok: true, partes: [], acciones: [], conflictos: [
 {clave: "sin_partida:1", motivo: "sin_partida", nombre: "GONZALEZ PANIAGUA", recurso_ide: 1, hora_codigo: "MADM", parte_cod: "PT26/00319", nuevas: [{can: 0.05}], lineas: [], contexto: []},
 {clave: "sobrecarga:1|2026-09", motivo: "sobrecarga", nombre: "GONZALEZ PANIAGUA", recurso_ide: 1, hora_codigo: "MADM", parte_cod: "PT26/00319", nuevas: [{can: 0.1}], lineas: [], contexto: [{hora_codigo: "MADM", can: 0.95}], suma_existente: 0.95, suma_total: 1.05, exceso: 0.05},
 {clave: "1|2026|9|5|0", motivo: "pisado", nombre: "GONZALEZ PANIAGUA", recurso_ide: 1, hora_codigo: "MADM", parte_cod: "PT26/00319", nuevas: [{can: 0.6}], lineas: [{ide: 8001, hora_codigo: "MADM", can: 0.4, fecha_int: 20260930}], contexto: []}]}]})
```

     Salen «Sin partida» (5 %), «Sobrecarga» (ya tiene 95 %, sumaría 105 %, un
     5 % por encima) y «Pisar» (se borra la línea 8001, se escribe 60 %).
     **NO tocar «Registrar»; Cancelar.**
  9. **c) y e)** En la consola, pegar:

```js
pintarModalPreflight({obras: [{obra: {codigo: "0694", nombre: "Prueba F-049 c/e"}, ok: true, partes: [], partidas_obra: [], partidas_postventa: [], acciones: [
 {registro_id: 999999, nombre: "PRUEBA", destino: "obra", accion: "escribir", can: 0.5, hora_codigo: "MADM", paride: 99999, partida_cod: "CI.9.99",
  aviso: "partida no localizada para la categoría/nombre: no se escribe sin confirmarlo — elige una partida o marca la confirmación · palabra_larga_sin_espacios_para_ver_que_el_texto_no_se_sale_del_recuadro_xxxxxxxxxxxxxxxxxxxx"}],
 conflictos: [{clave: "x", motivo: "sin_partida", nombre: "GONZALEZ PANIAGUA, MILAGROS", recurso_ide: 1, hora_codigo: "MADM", parte_cod: "PT26/00319", nuevas: [{can: 0.5}], lineas: [], contexto: []}]}]})
```

     El desplegable enseña «CI.9.99 · (no está en la lista)» elegida, no «—
     sin partida —»; el aviso amarillo y la casilla «Sin partida» se parten en
     varias líneas dentro de su recuadro. **No tocar el desplegable ni
     «Registrar»** (lanzaría el registro del periodo contra la 0404).
     **Cancelar.**
  Resultado: **todo ok** (humano, 2026-10-09).

## 2026-10-09 · Despliegue de F-049 (transfer y front)

Lanzado por el humano con `infra/redeploy_dedicacion.ps1 -Solo transfer,front`
desde `dev`: `transfer:r20261009-1045` y `front:r20261009-1046`, revisiones
`…--r20261009104454` en `Running`; el transfer sigue en modo real
(`OBRA_PRUEBAS_FORZAR=false`), comprobado por el líder (solo lectura). Sin
contrato nuevo. `azure-apps` actualizado en el mismo trabajo.

## 2026-10-14 · F-050 · Subfilas por obra con columna Partida y partida propuesta

Rama `feature/F-050-subfilas-partida` (copia principal) · `sdd: true` · rigor
`critico` · **APROBADO** en la review 7. Toca los tres servicios: el transfer
propone la partida (parte anterior en la obra, último parte en otra obra,
casamiento de `partes`) con `POST /api/partidas/propuesta`; la api guarda la
partida elegida por línea (`PUT …/partida`, `GET …/partidas`, `obra_ide` en el
preflight); el front pinta una subfila por obra con la columna Partida y el
mismo selector (buscador, Todas · CD · CI · CP) en el cuadrante y en el modal.
Absorbe F-043. Arreglos de la M2 en T15c-T15f (tabla adaptable, sombreado del
bloque, selector con «Cargando…», encima del modal y nunca minúsculo, la lista
desplazable, repreflight de una obra, desplegable de obras sin el tope de 14 y
Total sin cortar). Cuatro tests fuera de la lista cerrada, aprobados por el
humano. MANUAL: M1 OK; M2 (a)-(i) «todo ok»; M3 en modo pruebas OK: noviembre 2026, GONZALEZ PANIAGUA (1705036), 0694 al 100 %, partida elegida a mano CI.1.5 (`ide` 384155, evento `PARTIDA`) → línea `hmores` 410599 en la 0404, parte PT26/00371, `paride` 384155 (CI.1.5 · ADMINISTRATIVO DE OBRA), `synckey` `porcentajes:180`. La
lentitud de fondo del registro y la propuesta en la columna pasan a F-055.

Informes: `progress/impl_F-050.md`, `progress/review_F-050.md`. Sección
retirada de `current.md`:

### F-050 · Subfilas por obra con columna Partida (en curso)

- **Qué es** (humano, 2026-10-08): cada obra del trabajador en su subfila, con
  una columna Partida a la derecha para elegirla en el cuadrante (el modal de
  registro deja de ser donde se busca, aunque se pueda cambiar ahí); propuesta:
  1) la del parte anterior por obra y empleado, 2) la del último parte en que
  se asignó ese recurso, 3) el casamiento de `partes` (nombre y categoría).
  Absorbe F-043 (buscador predictivo, ordenado y con selector CI/CD). Toca los
  tres servicios; rigor crítico.
- **Spec aprobada por el humano el 2026-10-09** con D1-D10 = A («si») y dos
  precisiones: el modal de registro usa **el mismo selector** que la columna
  Partida (desplegable con buscador, como en `partes`), y el selector lleva
  botones **CD · CI · CP** (y «Todas») para filtrar por mayor (se añade CP).
- **Estado:** spec ajustada a las dos precisiones (2026-10-09): R8, R17,
  R26, R29, design §5 y §11 (D1-D10 DECIDIDAS, A) y MANUAL T16-T17; lista
  cerrada del front recalculada (T12, seis `c_*` de F-049 se borran). El
  mayor se toma de la **raíz** del presupuesto (leído en Sigrid: `categoria`
  de `partida_catalog` clasifica mal dos hojas bajo CD; la copia de
  `partes` tiene el mismo fallo: avisado al humano el 2026-10-09, design §5.1).
  `dev` traído a la rama. Dos bloqueos por tests fuera de la lista cerrada, los dos
  APROBADOS por el humano el 2026-10-09 y añadidos a requirements §6:
  `test_f037_r3_…` (una línea de datos, R20) y `test_f003_r8_…` (el conjunto
  de columnas suma las tres `partida_*`, R12). Hecho: T1-T5 (`686d00a`..
  `3aed309`; transfer 742 passed). **Implementer TERMINADO (2026-10-09):**
  T1-T15 (`686d00a`..`e182915`, `progress/impl_F-050.md`): mutación Python
  158/158 y JS 56/56 muertos (en copias aisladas), cobertura 341/341, `init.sh`
  en verde sin caché (api 768, front 184, transfer 750). T14 hecha por el
  líder: `azure-apps/dedicacion.md` con los endpoints, la variable y el orden
  transfer → api → front (`edaa2b7`, «sin desplegar»). **Review 1: CAMBIOS
  PEDIDOS** (`progress/review_F-050.md`): textos de 7 mutantes JS cortados con
  «…» (implementer relanzado); T19 sin marcar, F-050 duplicada en «Lo
  siguiente» y el rango de commits (corregidos por el líder). Observaciones:
  (g) en M2 para el tiempo del mes entero; una línea omitida por R20 no tiene
  botón de partida en el modal (**el humano aprueba el 2026-10-10 añadirlo:
  R29 bis; T15b hecha por el implementer en `6320474`**; **review 2 APROBADA**,
  sus observaciones recogidas: (g) en T17 y el motivo por texto llevado a
  F-048); postventa en R9 casa
  con `origen.codigo` en `proponer` y con `obra.codigo` en el preflight (hoy
  coinciden; anotado en «Hechos que no conviene volver a descubrir»).
- **MANUAL (humano, en local; transfer en modo pruebas):**
  - **M1 (T16, solo lectura):** en Git Bash,
    `cd C:/Users/pgris/PycharmProjects/porcentajes/services/dedicacion-transfer`
    y `.venv/Scripts/python prueba_escritura_porcentajes.py propuesta --ano 2026 --mes 9 --obra 0694 --recurso 1705036`
    (1705036 = GONZALEZ PANIAGUA, leído en Sigrid); lo mismo con `--obra 0696`.
    Esperado en la 0694: «Propuesta: CI.1.5», método `parte_anterior`, origen
    PT26/00319 · 09/2026; «Por mayor: CD … · CI … · CP …» con `CP.1`-`CP.12`
    en CP; botón preelegido CI; cada lectura < 30 s.
    **Resultado M1 (humano, 2026-10-11): OK.** 0694: propuesta CI.1.5
    (`parte_anterior`, PT26/00319 · 09/2026), 835 hojas (CD 727 · CI 95 · CP 13 ·
    OTRO 0), botón CI; lecturas 6,39 s / 5,26 s / 5,74 s. 0696: CI.1.5 por
    `ultimo_parte` (PT26/00319 y PT26/00350, obras 0694 y 0672), 2.636 hojas
    (CD 2562 · CI 62 · CP 12), botón CI; lecturas 4,30 s / 3,25 s / 0,80 s.
  - **M2 (T17, navegador):** transfer, api y front desde la copia principal
    (`.venv/Scripts/python main.py` en cada servicio); `curl -s http://localhost:8006/health`
    con `"modo_pruebas": true` (si no, PARAR). La api añade al arrancar las
    columnas `partida_*`. Puntos (a)-(i) de `specs/F-050-subfilas-partida/tasks.md`
    T17 (lo de (h) e (i), en sus apartados más abajo): subfilas y columna Partida; selector con buscador, Todas · CD · CI · CP,
    propuesta primera; postventa y VAR; regresión del teclado; el mismo
    selector en el modal (**Cancelar, sin Registrar**); tiempo en la 0696;
    **(g)** cronometrar «Registrar en Sigrid» de todo el mes hasta que sale el
    modal (dato para F-055, observación de la review 1).
  - **M3 (T18):** registro en modo pruebas, **solo con autorización del humano
    en ese momento**.
- **M2 del humano (2026-10-11): fallos; arreglos APROBADOS («ok»):** 1) tabla
  adaptable con scroll horizontal (se cortaba la derecha); 2) fila seleccionada
  igual con subfilas; 3) selector con «Cargando partidas…», sin abrirse dos veces;
  4) en el modal, selector encima del modal; 5) cambiar una partida en el modal
  repite el preflight solo de esa obra (los 502 eran el proxy del front cortando a
  los 120 s preflights del mes entero). Lentitud de fondo → F-055 rediseñada (spec
  en paralelo en `porcentajes-f041`). **Estado:** T15c TERMINADA por el implementer (`85d263f`..`5d75623`,
  `progress/impl_F-050.md`; api acepta `obra_ide` en el preflight, transfer
  sin tocar; mutación Python 160/160 y JS 46/46 en copias aisladas; init.sh
  en verde sin caché: api 774, front 218, transfer 750). `azure-apps` con
  `obra_ide` (`1037904`). **Review 3: CAMBIOS PEDIDOS:** «Registrar» se queda
  en «Analizando…» si de dos repreflights en vuelo falla el primero tras volver el
  segundo (hecho por el implementer en `2078505..2b44319`, con `obra_ide` como `int` en la ruta y el `ok`
  recalculado en `unirPreflight`, observaciones 2 y 3); T17 dice ya «(a)-(h)» (hoy «(a)-(i)», T15f)
  (líder). Observación 1 (la manija de ancho con la tabla encogida) se mira en la
  M2 (h) 1. Hecho hasta `91fdb7a` (api 780, front 221, transfer 750 sin caché;
  mutación Python 164/164 y JS 7/7 en copias aisladas); el 422 de `obra_ide` ya
  en INTEGRACION y `azure-apps` (`36c894a`). **Review 4 APROBADA**; sus
  observaciones: `trabajador_ide` crudo (un 0 quitaría el filtro de `ejecutar`) →
  **F-056** nueva; «tras un error, el bloque de esa obra enseña el análisis
  anterior» y la manija de ancho, a mirar en la M2 (h) 5 y (h) 1.
- **M2 repetida por el humano (2026-10-12): dos fallos** (capturas en el Word
  `Doc1.docx` de Descargas, no versionado): (h)2 la fila seleccionada con
  subfilas sigue mal: la PRIMERA subfila sombrea todas las columnas y las demás
  solo su celda; el humano quiere el comportamiento de la primera en todas (todo
  el bloque del trabajador sombreado); (h)3 el selector se abre minúsculo (solo
  se ve el buscador; ni lista ni botones CD/CI/CP) en una fila cerca del borde
  inferior. Son defectos de T15c (dentro del plan aprobado). **Estado:**
  T15d TERMINADA por el implementer (`552fbfb`..`5bbda9e`, `progress/impl_F-050.md`; (h)2 era el *hover*, no el cursor; (h)3 pasaba en cualquier fila; solo front; mutación JS/CSS 26/26 en copia aislada; M2 (h) 2 y 3 ampliadas en T17). F-055: spec escrita en `porcentajes-f041` (D1-D8), espera al humano.
  **Review 5: CAMBIOS PEDIDOS:** la lista del selector no se puede desplazar
  (al recolocar, medir el alto natural sin `max-height` pone el `scrollTop` a 0;
  y un `scroll` dentro del panel recoloca); test que lo cace en un DOM que recorte
  el desplazamiento; M2 (h) 3 ampliada. T15e hecha por el implementer (`a738252..8fa91d1`; **review 6 APROBADA**; en la M2 mirar también ↓ junto al
  borde inferior con el ratón quieto y que con `ALTO_UTIL` se ven cinco filas; **espera
  que el humano repita la M2 (h) 2 y 3**), también con
  la observación 1 (el bloque repintado bajo el ratón quieto no sale sombreado).
  Observación 2: confirmar en la M2 que con `ALTO_UTIL` se ven cinco filas.
- **M2 repetida por el humano (2026-10-14):** «lo demás ok» salvo dos fallos de
  pantalla (captura `Captura de pantalla 2026-10-14 113142.png`, no versionada):
  1) el desplegable de obras corta en 14 (`.slice(0, 14)`, viene de F-042); 2) la
  columna Total se corta en la fila con «falta 50 %» (VINDEL DURO): T15c la deja
  en su ancho guardado aunque el contenido no quepa. **T15f APROBADA por el
  humano («ok») y lanzada al implementer.** Lo demás que pidió (propuesta en
  segundo plano en la columna con su origen, registrar sin buscar partidas) es
  F-055 (R3-R8, R27, R29-R36), ya aprobada. Tras T15f: review 7 y el humano
  repite M2 (d), (h) 1 e (i).
  **Bloqueo** (test fuera de la lista cerrada: `test_f042_r3_…` fija
  `.slice(0, 14)`) **resuelto por el humano el mismo día** («ok a todo»:
  requirements §6 gana `test_f042_r3_…` y `test_f050_m2_1_…`, este con la opción
  A, encogen antes Asignaciones y Partida; «Completar al 100 %» sin «arriba»).
  **T15f TERMINADA por el implementer** (`61ede15`..`2b40678`,
  `progress/impl_F-050.md` § T15f; solo front; RED→verde con 8 + 8 tests nuevos,
  mutación JS manual 34/34 en copia aislada, `init.sh` en verde sin caché, front
  269). Desviación anotada: en el editor la activa se hace visible con
  `offsetTop` (el DOM de F-042 no tiene `scrollIntoView`). **Review 7 APROBADA**
  (`progress/review_F-050.md`); sus tres observaciones, en T17 (i) 3: Total entero
  en el primer pintado tras Ctrl+F5 (si no, `document.fonts.ready`), ↑ ↓ fluidos
  con el mes entero, y las dos de la review 6 (↓ junto al borde con el ratón
  quieto; cinco filas con `ALTO_UTIL`). **M2 (T17) CUMPLIDA: el humano la repitió el
  2026-10-14, (d), (h) 1 e (i): «todo ok».** Queda T18 (M3, registro en modo
  pruebas en la 0404): se le pregunta al humano si la autoriza ahora.

## 2026-10-14 · Despliegue de F-050 (transfer, api y front)

Lanzado por el humano con `infra/redeploy_dedicacion.ps1` desde `dev`:
`transfer:r20261014-1740`, `api:r20261014-1743` y `front:r20261014-1746`,
revisiones `…--r20261014173903` en `Running`; el transfer sigue en modo real
(`OBRA_PRUEBAS_FORZAR=false`), comprobado por el líder (solo lectura). La api
añade al arrancar las columnas `partida_*` de `asignacion`. `azure-apps`
actualizado en el mismo trabajo.

## 2026-10-17 · F-055 · Registro sin búsquedas de partidas y propuesta del mes en segundo plano

Rama `feature/F-055-preflight-rapido` (copia `porcentajes-f041`) · `sdd: true` ·
rigor `critico` · **APROBADO** en la review de cierre (pasada 5, `1268e60`;
reviews 1 y 3 aprobadas, 2 y 4 rechazadas). Toca los tres servicios: el
registro ya no lee presupuestos ni historiales cuando la línea trae partida
(validación por `ide`); el preflight va en lote, agrupado y en paralelo
(`POST /api/registro/preflight-lote`, `SIGRID_LECTURAS_PARALELAS`, defecto 4
por lote); la propuesta se guarda en `asignacion.propuesta_*` y se calcula en
segundo plano para el mes (`POST /api/partidas/propuesta-lote`, `GET
…/propuestas`, `propuestas_en_curso`) y tras cada escritura para las pendientes
de ese trabajador (D9); orden de la propuesta a → c → b (D10). Cobertura
809/809, mutación 284/284 + 9/9. MANUAL (líder, local, modo pruebas,
09/2026): modal de GONZALEZ PANIAGUA 62,4/27,5 s → 12,7/8,8 s; mes 79,5 →
16,2 s sin 502; repreflight 19,3 → 10,5 s; mes sin propuestas lleno en 16,8 s;
obra nueva 59,1 s (≈ 24 s de CPU del transfer en la propuesta de una línea),
con C8 subido a ≤ 60 s por el humano. T19 sustituida por la prueba del humano
en producción; renuncia al «antes» de producción («lo desplegamos y despues
mido»). Documentación en `azure-apps` `b6e35fa`. **Desplegada el 2026-10-17**: transfer
`r20261017-1306`, api `r20261017-1310`, front `r20261017-1314`; transfer en
modo real. C6 en producción (líder, 2026-10-18, solo preflight y Cancelar):
GONZALEZ PANIAGUA 1,05/0,80 s; mes entero 8,37 s, 59 obras, sin 502;
repreflight 0,81 s.

Informes: `progress/impl_F-055.md`, `progress/review_F-055.md`,
`progress/mutacion_*F-055*.md`. Sección retirada de `current.md`:

### F-055 · Registro sin búsquedas de partidas (en curso: review de cierre)

- **Estado (2026-10-16):** T1, T2b, T2c y T3-T17 hechas por el implementer
  (`progress/impl_F-055.md`): `init.sh` en verde sin cachés sobre `807dd32`
  (transfer 930, api 871, front 291, raíz 418 + 1 skipped), cobertura 100 % de
  795 líneas cambiadas, mutación 284/284 muertos y JS 36/36. **Review 1
  APROBADA** (`progress/review_F-055.md`, `101f5d7`) con O1-O9, recogidas con
  el «si» del humano del 2026-10-16: **T17b** (O3, O5, O7-O9; hecha en `906e35b`,
  init.sh en verde sin cachés; **review 2 RECHAZADA** (`6867360`): mutante
  vivo en `sigrid_write_client.py:623` (`or 0` → `or 1`, `pos` NULL), tabla
  de la mutación manual sin texto exacto y docstring falso de `cerrar()`;
  corregidos en `c997385`-`86f8438` (marca de parada entre trozos, test del
  `pos` nulo, `progress/mutacion_T17b_F-055.md` 9/9); **review 3 APROBADA**, `3a87726`).
  **T18 (líder, 2026-10-17):** C3, C4, C5 y C8 OK; la obra nueva tardó 59.1 s (≈ 24 s de CPU del
  transfer en `propuesta-lote` de una línea) y el humano subió C8 a ≤ 60 s («3, sube el limite y lo
  pruebo en real»); lo de pantalla y O2 los mira el humano en real. Cifras en `impl_F-055.md`.
  Automejora de la review 3, al trabajo del arnés junto a O1: una mutación
  manual de Python también exige tabla con texto exacto, y el reviewer corre
  los mutantes del generador sobre esas líneas; O4 al copiar a azure-apps (T15); O2 lo juzga el humano en su prueba en real (si
  molesta, la api publica qué línea está pendiente); O1 y la automejora de
  `CHECKPOINTS.md` C4 (trazar un R «como hoy» o documental), trabajo aparte
  del arnés tras F-055, portado a `arnes-base`. **Desviaciones de diseño
  aprobadas por el humano el 2026-10-16 («si»):** T6, validación e historial
  en la ronda B (no A); T12, `empresa` = `EMPRESA_IMPUTACION` (no
  `obra_empresa`), como el selector y el registro.
- **Spec:** aprobada el 2026-10-13 («acepto tu propuesta de F-55»); ampliada
  con D9 (propuesta también tras escribir, solo las pendientes de ese
  trabajador) y D10 (orden parte anterior → casamiento → último parte),
  aprobada el 2026-10-14 («sí, pero en reglas hay que cambiar el orden, a c
  b») y validada el 2026-10-15 con Deshacer («d9, solo se recalcula si
  cambias algo de ese trabajador, si es de otro no. ok a todo»).
- **Decisiones del humano durante la implementación (2026-10-15)**, en la lista
  cerrada de `tasks.md`: 1) `test_pipeline_offline.py`, solo su `ClienteFalso`
  gana `validar_partidas` («añade test_pipeline_offline.py a la lista
  cerrada»); 2) `test_f050_partida_linea.py`, solo sus filas falsas con
  `propuesta_*=None`; 3) permiso general para ampliar dobles sin tocar
  aserciones (listados en el informe, «Dobles ampliados»); 4) C2 contado como
  C1: 7 lecturas en real y 8 en pruebas, en ≤ 4 rondas (2-4: «si a todo»).
  Desviación de T1 (design §5.1): la medición va en `_lectura(nombre, …)` y
  `_read` conserva su firma.
- **T2:** hecha en local (script el 2026-10-15; HTTP por el líder el 2026-10-16;
  cifras en `impl_F-055.md`); sin «antes» de producción por renuncia del humano
  (2026-10-17): C6 mide solo el «después» contra ≤ 30 s y mes ≤ 60 s sin 502.
- **T18:** hecha (2026-10-17), ver arriba.
- **T19:** sustituida por el humano el 2026-10-17 («eso es, probarlo en
  produccion»): sin registro en local; C6 en producción tras desplegar
  (preflight de GONZALEZ PANIAGUA y del mes, Cancelar; registrar lo decide él).
- **T15:** hecha por el líder el 2026-10-17, `azure-apps` `b6e35fa`
  (`dedicacion.md`: cabecera, §3 `SIGRID_LECTURAS_PARALELAS` por lote —O4—,
  §5 contratos de F-055 y timeouts, §7 dos filas). Al desplegar, su cabecera
  pasa de «pendiente de desplegar» a los tags publicados.
- **Despliegue (tras cerrar):** transfer → api → front; la api añade al
  arrancar las columnas nulables `propuesta_*`; variable nueva
  `SIGRID_LECTURAS_PARALELAS` (defecto 4). El transfer conserva el modo real.

---

## 2026-10-19 · F-056 · Validar `trabajador_ide` en preflight y ejecutar

Rama `feature/F-056-validar-trabajador-ide` · `sdd: false` · rigor `critico` ·
**APROBADO** por el reviewer en la pasada 2 (la 1, RECHAZADA solo por
papeleo: faltaba el nº de workers de la campaña en «Evidencias»).

**El fallo.** `POST …/registro/preflight` y `…/registro/ejecutar` pasaban
`trabajador_ide` crudo y `registro_sigrid.py` filtraba con `if
trabajador_ide`: un `0`, `""` o `false` quitaba el filtro y `ejecutar`
mandaba el mes entero al transfer (reproducido en la fase RED: con `0`, las
dos obras del mes); un texto daba 500. El front nunca lo mandaba.

**Qué cambió (solo api).** `TrabajadorNoValido` → 422; el `_obra_ide` de
F-050 se generalizó en `_entero_opcional(valor, campo, error)` y las dos
rutas validan `trabajador_ide` lo primero (422 sin analizar ni escribir);
filtro `is not None`. Texto numérico y `11.0` se aceptan, como `obra_ide`;
`0` y negativos son enteros válidos que no casan con nadie.
`docs/INTEGRACION.md` documenta el contrato. Plan aprobado por el humano el
2026-10-19 («si»).

**Evidencias.** 50 tests nuevos; init.sh verde (api 924, front 291, transfer
932, raíz 418 + 1 skipped); cobertura 100 % (10/10); mutación 2/2 muertos (2
workers) y 6 manuales sobre el helper, 6 muertos, reproducidos por el
reviewer junto con 3 suyos.

**Observaciones recogidas.** Validar el resto del cuerpo del registro
(`overrides` no enteros y enteros enormes dan 500; `pisar_claves` y `usuario`
crudos) ⇒ decisión del humano en `current.md`. `azure-apps/dedicacion.md` al
desplegar. Automejora del arnés (workers en C4 bis) ⇒ lista del arnés.

**Desplegada el 2026-10-19** (solo la api, `r20261019-1020`): preflight con
`trabajador_ide` `""`, `false` y `"abc"` ⇒ 422 en producción;
`azure-apps/dedicacion.md` `16dfece`.

---

## 2026-10-19 · F-057 · «Buscando partida…» solo en las líneas pendientes

Rama `feature/F-057-buscando-solo-pendientes` · `sdd: false` · rigor
`estandar` · **APROBADO** por el reviewer en la pasada 1.

**El fallo** (O2 de F-055, comprobada por el líder en producción): con
propuestas en curso, el front pintaba «buscando partida…» en toda línea sin
partida, también en las que la api nunca encola (postventa y memoria «sin
propuesta»; 62 de 302 en 09/2026), hasta que acababa el mes entero.

**Qué cambió.** api: `PropuestasDelMes.pendientes(periodo_id)` lee la misma
cola que llena `_lanzar` (la regla de «pendiente» es la de encolar, no se
copia); `encolar()` da `(en_curso, pendientes)` de una sola foto y `lanzar()`
queda como envoltorio. Cada línea del cuadrante y de las escrituras con fila
(guardar, partida, deshacer, F8) lleva `propuesta_pendiente`, marcada después
de encolar; `GET …/propuestas` añade `pendientes` (triples `trabajador_ide`,
`obra_ide`, `es_postventa`, para no confundir la postventa de la misma obra).
front: «buscando partida…» solo con la marca; cada sondeo la actualiza con
`pendientes`. `docs/INTEGRACION.md` y `ARCHITECTURE.md` al día. No cambia qué
se encola ni cuándo. Plan aprobado por el humano el 2026-10-19 («ok»); las
dos desviaciones (triples, `encolar()`) las aceptó el líder.

**Evidencias.** 19 tests de api y 14 de front nuevos; init.sh verde (api 943,
front 305, transfer 932, raíz 418 + 1 skipped); cobertura 100 % (30/30);
mutación en serie 11 mutantes, 10 muertos y 1 equivalente; 13 mutantes JS
manuales, 13 muertos. MANUAL del líder en local: 09/2026 las 4 encoladas
«buscando» y con propuesta a los 5,3 s sin recargar; 10/2026 las 3 de
postventa «automática» desde el principio y las 10 normales «buscando» → con
propuesta a los 3,3 s.

**Observaciones recogidas.** `azure-apps/dedicacion.md` y orden api → front
al desplegar ⇒ «Pendiente de desplegar» en `current.md`. Supervivientes
falsos de `harness/mutacion_paralela.py` con 4 workers y la automejora de C4
(MANUAL cumplida antes de la review) ⇒ lista del arnés.

**Desplegada el 2026-10-20** (api `r20261020-1342` y front `r20261020-1351`,
en ese orden, por el humano; revisiones `Healthy` al 100 %);
`azure-apps/dedicacion.md` `a4c046c`. Comprobación en producción, del humano.

## 2026-10-21 · F-051 · Pisar las líneas del parte editándolas, nunca borrando

**Qué.** El registro ya no emite ningún `DELETE`: una línea `M*` al 0 % del
recurso en el parte se **edita en su sitio** (`UPDATE` con guarda: recurso,
`M*`, `can` y `synckey` leídas, sin enlaces, parte En registro) en vez de
añadir otra, sin confirmar y con aviso; el pisado confirmado también edita
(con varios choques, el de menor `ide` y los demás a 0); la `synckey` de otro
sistema se conserva y a la de Administración se le pone la nuestra; lo ya
registrado se localiza por `hmores.ide` (que la api guarda y envía), exigiendo
línea `M*` (T18, O2), y si no por `synckey`. El log guarda lo que tenía la
línea. Transfer, api y front (texto del modal: «se edita la línea X (…) y se
escribe N%»). Spec en `specs/F-051-pisar-lineas-cero/`, D1-D15 del humano.

**Cómo se cerró.** Implementer con dos bloqueos por tests ajenos resueltos por
el humano (T3 A, T12 B). Review 1 RECHAZADO (un mutante dado por equivalente
no lo era con `can = 0`; rastro desfasado); review 2 APROBADO; review 3 (T18)
APROBADO. Mutación en serie: 136 mutantes, 0 supervivientes. Cobertura de lo
cambiado 99,2 %. **T15 la hizo el líder** a petición del humano, con las
escrituras en la 0404 autorizadas por él: línea a 0 editada en su sitio (mismo
`ide` y `pos`), pisado que edita, tercera vez «ya registrada», 0 `DELETE`;
0404 limpia al acabar (`progress/manual_F-051.md`). De paso se borraron las
líneas de prueba que quedaban (`porcentajes:148/149` y `:180`).

**Observaciones recogidas.** O4 (un % que redondea a `can` 0) ⇒ feature nueva
**F-058**. Automejora de la review (RM5: la demostración de un mutante
equivalente cubre los extremos del dominio: 0, máximo, nulo) ⇒ lista del
arnés, a portar a `arnes-base`. Pendiente de desplegar (transfer → api →
front) y T16 (`azure-apps/dedicacion.md` y aviso a `partes`).

**Desplegada el 2026-10-21** por el líder con permiso del humano (transfer
`r20261021-1611`, api `r20261021-1613` y front `r20261021-1615`, en ese
orden; revisiones `Healthy` al 100 %; transfer en modo real);
`azure-apps/dedicacion.md` `223490c`. Comprobación en producción, del humano.

## 2026-10-22 · F-030 · Incidencias en el cuadrante

**Qué.** En la celda del %, si se escribe texto sale un desplegable con las
incidencias de `partes` (catálogo de `auxhor` `CI*` sincronizado de Sigrid);
con un número todo sigue igual. La incidencia lleva un tramo de días del mes,
no cuenta para el 100 % y se registra como el par `CI*` (inicio) / `CIZ`
(fin) con `can = 0` y `synckey porcentajes:inc:{id}:ini|fin`, en la obra y
la partida de la línea de %, sin duplicar una igual del mes en cualquier
obra. Anexo R30 (opción C del humano): cambiar los días de una registrada
**edita la `fec`** de sus dos líneas en Sigrid (`UPDATE` con la guarda de
F-051, el código y la `fec` leída, D16; nunca `DELETE`); quitar una
registrada la deja `quitada` («sigue en Sigrid», D11 B); tipo u obra
distintos = quitar + nueva. Los tres servicios. Spec en
`specs/F-030-dias-bajas-incidencias/`, D1-D16 del humano; F-059 y F-060
salen por D10.

**Cómo se cerró.** Implementer con dos bloqueos por tests ajenos resueltos
por el humano (T4 y T14, opción A: lista cerrada). Review 1 RECHAZADO por R30
(cambiar los días escribía otro par), resuelto con el anexo; review 2
RECHAZADO por papeleo (R48 sin test, rastro); review 3 APROBADO. Mutación en
serie: 6.ª campaña, 406 mutantes, 0 supervivientes. Cobertura de lo cambiado
99,9 %. **T20 la hizo el líder** con las escrituras en la 0404 autorizadas
por el humano: alta del par, `ya_registrado`, cambio de días 5-9 → 6-12 con
los mismos dos `ide` y ninguna línea nueva; 0404 limpia
(`progress/manual_F-030.md`).

**Observaciones recogidas.** El par a medias (la guarda de una línea falla
entre la relectura y el `UPDATE`: esa sale `omitir` y la otra se edita)
**lo aceptó el humano** el 2026-10-22 («2ok»), tal como dice design §12.
Automejora de la review 3 (RM4 con `python -B` o sin `__pycache__` entre
mutantes) ⇒ lista del arnés, a portar a `arnes-base`. Pendiente de desplegar
(transfer → api → front), `azure-apps/dedicacion.md` y aviso a `partes`.

**Desplegada el 2026-10-22** con permiso del humano (transfer
`r20261022-1513`, api `r20261022-1514` y front `r20261022-1516`, en ese
orden, lanzado por el humano; revisiones `Healthy` al 100 %; transfer en
modo real); `azure-apps/dedicacion.md` `3d5c80b`. Sync, comprobación en
producción y aviso a `partes`, del humano.

## 2026-10-23 · F-061 · Búsqueda predictiva en el desplegable de incidencias

Pedida por el humano el 2026-10-22 tras desplegar F-030 (`baj` no
encontraba B: su nombre en Sigrid es «Enfermedad/Acc. no laboral(B)»).
`sdd: false`, rigor estándar; api y front. **Qué hace:** palabras extra por
código en `config.yaml` de la api (`sync.incidencias.palabras_extra`);
`GET /api/v1/incidencias` publica `palabras` y `orden_busqueda` (posición en
la config, `null` sin entrada; la lista sigue por letra); el desplegable
busca por comienzo de palabra en letra, código, nombre y palabras extra, con
siete categorías de orden (letra exacta, código o letra que empieza, nombre
que empieza, palabra del nombre, palabra extra, subcadena de F-030 y, al
final, una errata OSA por palabra tecleada de 4+ letras) y empate por
`orden_busqueda`; el catálogo se recarga tras cada sync con éxito. Una lista
mal escrita no deja arrancar la api.

**Recorrido.** El implementer paró dos veces antes de escribir código; el
humano decidió las dos (2026-10-22 «yes»: cambio mínimo de
`test_f030_r6_…` y empate por el orden de la config; 2026-10-23 «continua»:
campo `orden_busqueda`). Review 1 RECHAZADA: dos mutantes de JS (errata por
letra que falta; subcadena detrás de la errata) sobrevivían a los tests de
node; corregido con dos tests y la O1 (unas `palabras` presentes que no son
lista son error). Review 2 APROBADA. Mutación Python 9/9 muertos; campaña
manual de JS de la review, 24/24. Cobertura de lo cambiado 100 %.

**Observaciones recogidas.** «Una errata por palabra tecleada»: «vacasiones
enfremedad» tolera una en cada una (dicho al humano). Automejora de la
review 1 (mini-campaña manual de mutación cuando la lógica vive en JS u
otro lenguaje sin puerta) ⇒ pendiente de PARADA 1 para `arnes-base`.
Pendiente de desplegar (api → front), `azure-apps/dedicacion.md` y el
MANUAL.

**Desplegada el 2026-10-23** con permiso del humano (api `r20261023-1235`
y front `r20261023-1236`, en ese orden, lanzado por el humano; revisiones
`Healthy` al 100 %; la api arrancó sin errores); `azure-apps/dedicacion.md`
`47c7c3c`. MANUAL, del humano.

## 2026-10-26 · F-062 · Rachas de incidencia como Administración

Pedida por el humano el 2026-10-23. `sdd: true`, rigor crítico; los tres
servicios. **Qué hace:** cada incidencia del cuadrante abre, continúa o
cierra una **racha** (`CI*` + `CIZ`) como la lleva Administración, en vez del
par por mes de F-030 D3. El transfer lee las `CI*`/`CIZ` del recurso en todas
las obras, en una ventana de 12 meses (`INCIDENCIAS_MESES_ATRAS`) más el mes
siguiente, una sola lectura por lote. Sábados y domingos no cortan la racha. A
fin de mes queda abierta y la cierra el mes siguiente; si no la continúa, el
`CIZ` va al último día de M−1 (D14 = B), y si el inicio es anterior a M−1
pide confirmación por línea (D17). Mueve la `fec` de `CIZ` ajenos (de
Administración o de `partes`) con `UPDATE` guardado y la devuelve a su día si
deja de continuarla; nunca `DELETE`. El modal pinta «Rachas», «Cierres de
rachas» y «No coincide con Sigrid». Columna nueva
`incidencia.sigrid_dia_fin_antes`. Evidencia de Sigrid:
`progress/explore_F-062_sigrid.md`.

**Recorrido.** Spec aprobada el 2026-10-24 (D1-D16; D14 = B). Enmiendas del
humano: D17 («si añade», cierre viejo con confirmación) y D18 («metelo», dos
tests de la api a la lista cerrada, tras un `blocked` en T13). Review 1
RECHAZADA con 6 bloqueos: el MANUAL T20 habría escrito el `CIZ` de noviembre
en el parte de octubre (ids de prueba iguales en todos los meses y `<=` en
`rachas.py`, contra R5), T19 no medía, ningún MANUAL comprobaba el modo del
proceso que escribe, más rastro, formato y docs. Arreglados, con O2 aprobada
por el humano (el script no escribe en modo real sin `--permitir-modo-real`)
y los 2 equivalentes de mutación aceptados («ok a 1 y 2»). Review 2 APROBADA.

**Verificado.** `init.sh` en verde (raíz 418 + 1 skipped, api 1164, front
376, transfer 1425); cobertura de lo cambiado 99,8 % de 923; mutación 609
mutantes, 2 equivalentes aceptados, el resto muertos (5 falsos supervivientes
de la campaña paralela, que mueren en serie: defecto del arnés pendiente, O1).
**MANUAL** (`progress/manual_F-062.md`): T19 una lectura más (~1 s) y dentro
del 15 %; T20 (1)-(4) el humano con el script en la 0404 y (5) el líder en
el navegador local a petición expresa del humano: todo cumple y se limpió.

**Fuera / pendiente.** Desplegar (transfer → api → front);
`azure-apps/dedicacion.md` `ff0acb4` pasa a «desplegada» al hacerlo; aviso a
`partes` (lo transmite el humano). Observaciones: los contadores del script
no cuentan incidencias; el preflight del script no imprime `requiere_confirmar`.

**Desplegada el 2026-10-26** con permiso del humano (transfer
`r20261026-0950`, api `r20261026-0955` y front `r20261026-1000`, en ese orden,
lanzado por el humano; revisiones `Healthy` al 100 %; la api añadió
`incidencia.sigrid_dia_fin_antes`); transfer en modo real.
`azure-apps/dedicacion.md` a «desplegada». Aviso a `partes`, del humano.

## 2026-10-26 · F-044 · Los porcentajes también a los recursos vinculados

Pedida por el humano el 2026-10-07 y repetida el 2026-10-08; alcance de
Juan Romero (persona, gasoil, vehículo y teléfono por porcentaje). `sdd:
true`, rigor crítico; los tres servicios. **Qué hace:** el sync trae de
Sigrid el vínculo de cada recurso no persona con su trabajador (campo
extendido «Recurso Asociado», `conext.cod = '5'`; `VP` excluido, D1b) a
`recurso_vinculado`. El cuadrante pinta la columna «Tipo recurso» y una
subfila por vinculado bajo cada línea, con su partida: la hoja CI cuya
cuenta tiene la subcuenta del vinculado (`CI.4.13` teléfono, `CI.4.1`
gasoil, `CI.03P.9` vehículo), o la del trabajador en postventa, VAR y
`CP*`; se puede elegir otra (`PARTIDA_VINCULADO`). Al registrar (desde
2026-10, `sync.vinculados.desde`), cada vinculado va con el mismo % que su
trabajador sobre su importe mensual (`pre` de `reshor`), después de él y en
su parte, con `synckey porcentajes:vin:{registro}:{recurso}`; edita la
línea que ya exista y pide confirmar el pisado como el trabajador (F-051);
nunca `DELETE`. El modal los enseña bajo el trabajador. Evidencia de
Sigrid: `progress/explore_F-044_sigrid.md`.

**Recorrido.** Spec aprobada el 2026-10-25 («ok a todo»; D2 y D4 del
humano). Implementación sobre `dev` con F-062 unida; `blocked` antes de T7
por tres preguntas de tests ajenos, contestadas «si a todo» (lista cerrada
del front y de la api ampliada; nombres `empresa`/`fecha_baja` del design).
Review 1 RECHAZADA solo por el guion y el rastro de T21 (comprobar el
proceso que escribe, quién ejecuta); corregido por el líder. Review 2
APROBADA (`947c285`).

**Verificado.** `init.sh` en verde (api 1308, front 403, transfer 1585);
cobertura de lo cambiado 99,3 % de 1108; mutación 422 mutantes, 415
muertos y 7 equivalentes aceptados por el humano («1 ok»). **T21**
(`progress/manual_F-044.md`) la hizo el líder a petición del humano («haz
tu la prueba»), en local y modo pruebas (0404): sync con 496 vinculados;
trabajador 1972126 al 60/40 con teléfono, gasoil y vehículo ⇒ 8 líneas con
los importes y partidas esperados; repetir ⇒ «ya registrada»; 70/30 ⇒
confirma el pisado y edita las mismas 8 líneas; modal comprobado en el
navegador; limpiado.

**Fuera / pendiente.** Desplegar (transfer → api → front; la api crea
`recurso_vinculado` y `asignacion_vinculado`); T23: `azure-apps/dedicacion.md`
y aviso a `partes` (dedicación escribe y edita líneas de recursos no persona
en los partes compartidos, `synckey porcentajes:vin:…`, sin borrar).
Cerrada por decisión del humano («cierra ya») con el resto de T21 para
después de desplegar: líneas ajenas hechas a mano (`OTEL` con `can = 0`,
`OGAS` al 95 %) y validación de Administración. Observaciones: la respuesta
de `POST /sync` no trae el conteo de vinculados (sí el log); el `resumen` del
preflight cuenta solo las líneas del titular.

## 2026-10-27 · F-064 · El pisado de los vinculados, confirmado por defecto en el modal

Rama `feature/F-064-pisado-vinculados-marcado` · `sdd: false` · rigor
`estandar` · **APROBADO** por el reviewer en la review 2 (`4144ab8`).

**Qué cambió.** Petición del humano tras la segunda prueba de F-044
(«que queden confirmados por defecto y se puedan desmarcar»): en el modal de
registro, la casilla del pisado de cada recurso vinculado sale marcada la
primera vez que se enseña; el humano puede desmarcarla y sigue desmarcada al
repetir el preflight de una obra (cambio de partida); un preflight nuevo
vuelve al valor por defecto. El pisado del trabajador, la sobrecarga, el sin
partida y los cierres de racha siguen desmarcados. Solo `app.js`
(`marcadaPorDefecto(c)`, `registro.vistas`) y tests; transfer y api sin
cambios (cada vinculado sigue necesitando su clave, R20; sin confirmar al
trabajador, sus vinculados se omiten, R18). Nota de enmienda en R31 de F-044
(cita R20 y R31, para no pasar del tope de 150 líneas).

**Recorrido.** `blocked` en la primera vuelta: el valor por defecto mira el
`motivo` y choca con `test_f013_sin_partida.py::test_f013_r4_…` (el front
solo mira el motivo para rotular). El humano eligió la opción 1 («1»):
`marcadaPorDefecto` es la segunda excepción de ese test; único cambio en él.
Review 1 RECHAZADA: campaña manual irreproducible (B1), MANUAL fuera de
`current.md` (B2) y un mutante vivo porque el doble del conflicto del
trabajador no traía `"vinculado": null` como el `asdict` real (B3). Review 2
APROBADA.

**Verificado.** `init.sh` en verde (raíz 418, api 1308, front 414, transfer
1585); campaña manual de 15 mutantes en `app.js`, 15 muertos, reproducida
entera por el reviewer (`progress/mutacion_manual_F-064.md`).

**Fuera / pendiente.** Se despliega con el front de F-044. MANUAL del humano
en el navegador (`current.md`, «⚠ Lo que espera al humano»). Propuesta de
automejora del reviewer, a decidir por el humano: en `docs/CONVENTIONS.md`
(y en `arnes-base`), «un doble que imita la respuesta de otro servicio lleva
su forma serializada real, opcionales a `null` incluidos».

## 2026-10-27 · Despliegue de F-044 y F-064

Lanzado por el humano, uno a uno y en orden transfer → api → front
(`infra/d.local.ps1`): transfer `r20261027-0742`, api `r20261027-0844`, front
`r20261027-0846`; las tres revisiones `Healthy` con el 100 % del tráfico; la
api arrancó sin errores y crea `recurso_vinculado` y `asignacion_vinculado`.
Transfer en modo real. T23 de F-044: `azure-apps/dedicacion.md` (§1, §5, §7 y
cabecera, `29321e1`). Pendiente del humano: «Sincronizar Sigrid» en
producción, la MANUAL B de F-064 (mirar el modal y Cancelar), el resto de
T21 de F-044 y los avisos a `partes` de F-062 y F-044.

## 2026-10-27 · F-063 · Filtrar trabajadores por tipo de incidencia

Rama `feature/F-063-filtro-por-incidencia` · `sdd: false` · rigor `estandar`
· **APROBADO** por el reviewer en la review 1 (`e035123`), sin cambios
requeridos.

**Qué cambió.** Petición del humano del 2026-10-26: en la fila de fichas del
resumen sale una por cada tipo de incidencia del cuadrante del mes (por
código; letra, nombre y nº de trabajadores, sin contar las quitadas ni las
bajas sin carga). Un clic filtra, otro clic o «N trabajadores» lo quita, una
activa a la vez, combinada (Y) con la ficha de estado, el buscador y los
filtros de columna; la activa que se queda sin trabajadores sigue con 0 para
poder quitarla. Solo `app.js` (y el README del front) y sus tests.

**Verificado.** RED con 13 en rojo; 16 tests nuevos; `init.sh` en verde;
campaña manual de 25 mutantes en `app.js`, 24 muertos y 1 equivalente
(M25, el respaldo `|| []` de `tieneIncidencia`: la api siempre serializa
`incidencias`), aceptado por el reviewer
(`progress/mutacion_manual_F-063.md`).

**Fuera / pendiente.** Desplegar el front; MANUAL del humano en el
navegador. Observaciones de la review: la ficha activa a 0 va al final y no
en su sitio por letra (cosmético, a decidir por el humano); la regla «baja
sin carga» está en tres sitios (una función común, fuera de alcance); el SHA
de la campaña manual, completo la próxima vez. Podadas de `current.md` las
secciones de F-044 ya cerradas (O2).

## 2026-10-27 · F-065 · La ficha de incidencia activa a 0, en su sitio por letra

Rama `feature/F-065-ficha-activa-en-su-sitio` · `sdd: false` · rigor
`estandar` · **APROBADO** por el reviewer en la review 1 (`0f56ac8`), sin
cambios requeridos.

**Qué cambió.** Petición del humano (O1 de la review de F-063): la ficha de
incidencia activa que se queda a 0 entra en `tiposIncidenciaDelMes` antes de
ordenar, así que sale en su sitio por letra y nombre y no al final; el
comparador sigue en un solo sitio. Solo `app.js` y sus tests.

**Verificado.** RED con 3 en rojo; 4 tests nuevos y los 16 de F-063 sin tocar;
`init.sh` en verde (front 434); campaña manual de 12 mutantes, 11 muertos y 1
equivalente (N10: la clave interna del mapa; los códigos del catálogo son
`CI%`, nunca una letra), aceptado por el reviewer. Observaciones recogidas por
el líder antes de cerrar: el doble usa un código del dominio (`CIVA`) y el
análisis de N10 cita el invariante (`config.yaml`, `letra_y_nombre`). F-066
queda con prioridad 8, como F-054: el orden del backlog desempata por id, así
que va justo después (O3).

**Fuera / pendiente.** Desplegar el front; MANUAL del humano en el navegador.
También da de alta **F-066** (la regla «baja sin carga» en una sola función,
pendiente, después de F-054).

## 2026-10-27 · Despliegue de F-063 (solo el front)

Lanzado por el humano (`infra/d.local.ps1 front`): front `r20261027-1202`,
revisión `Healthy` con el 100 % del tráfico. Sin cambio de contrato
(`azure-apps` no se toca). F-065, unida a `dev` después de publicar la
imagen, no va dentro: espera al siguiente despliegue del front.

## 2026-10-27 · Despliegue de F-065 (solo el front)

Lanzado por el humano (`infra/d.local.ps1 front`): front `r20261027-1637`,
revisión `ca-dedicacion-front--r20261027163730`, `Healthy` con el 100 % del
tráfico. Sin cambio de contrato (`azure-apps` no se toca). Pendiente la
MANUAL de F-065 (en local).

## 2026-10-28 · F-067 · Casilla para ver u ocultar los recursos vinculados

Rama `feature/F-067-ver-vinculados` · `sdd: false` · rigor `estandar` ·
**APROBADO** por el reviewer en la review 1 (`8423a5a`), sin bloqueos.
Petición del humano del 2026-10-27, propuesta aprobada («si, esta bien»).

**Qué cambió.** Casilla «Recursos vinculados» detrás de las fichas del
resumen (solo si el mes tiene vinculados), marcada por defecto y recordada
con las preferencias de la tabla. Desmarcada, el cuadrante no pinta las
subfilas de vinculado (el `rowspan` cuadra con líneas e incidencias) y los
filtros «Tipo recurso» y «Partida» no las miran. El modal de registro no
cambia (vinculados y su pisado marcado, F-064). Solo `app.js`, `styles.css`
y un test nuevo; ningún test existente cambia.

**Verificado.** RED con 12 en rojo (13 con el de T3, reproducida por el
reviewer); 17 tests nuevos; `init.sh` en verde (front 451). Campaña manual
del JS sobre `7016870ad9b64deab5ae72ef55ef07511e39f8db`: 27 mutantes, 26
muertos, 1 equivalente (N18: la preferencia es siempre booleana en la
aplicación), aceptado por el reviewer.

**Observaciones de la review, recogidas al cerrar.** O3: reescrito el paso 3
de la MANUAL. O1 (N18 se mataría con un `state` sin la clave en
`trabajadoresVisibles`) y O2 (`_filas` con líneas mínimas, suficiente para
subfilas y `rowSpan`): el reviewer las da por buenas tal cual; sin cambio.
O4 (el foco se queda en la casilla, como en «Solo pendientes»):
comportamiento existente, se le cuenta al humano por si quiere otra feature.
Automejora del reviewer (C4 bis: con 0 mutantes automáticos, la evidencia
válida es `mutacion_manual_F-XXX.md` con SHA completo), pendiente de decisión
del humano, junto a la del SHA completo de F-063.

**Fuera / pendiente.** Desplegar el front; MANUAL del humano en el navegador.

## 2026-10-28 · Despliegue de F-067 (solo el front)

Lanzado por el humano (`infra/d.local.ps1 front`): front `r20261028-1049`,
revisión `ca-dedicacion-front--r20261028104852`, `Healthy` con el 100 % del
tráfico. Sin cambio de contrato (`azure-apps` no se toca). MANUAL hecha
por el humano en producción el mismo día: «sale y funciona bien». La
automejora del reviewer (C4 bis) va a `arnes-base` como encargo pendiente
(`de161b4`), por decisión del humano.

## 2026-10-28 · F-068 · La partida del recurso vinculado se propone como la del trabajador

Rama `feature/F-068-propuesta-vinculado-como-titular` · `sdd: true` · rigor
`critico` · **APROBADO** por el reviewer en la review 1 (`0762c25`), sin
bloqueos. Petición del humano del 2026-10-28 (caso de `MO/0601` en la 0678,
subfilas «automática»), spec aprobada con la A en D1-D5. Enmienda de F-044
R15-R16.

**Qué cambió.** Orden nuevo para la partida de un vinculado sin elegida:
la del titular (postventa, VAR, no CI*, como antes); el historial del
vinculado en la obra (`previa_en_obra`, solo `CI*`, ventana del trabajador
con el periodo); la única hoja con su cuenta; con varias, la que mejor case
por nombre; sin ninguna con su cuenta, por nombre entre las `CI*`; en empate,
el capítulo CI.4 (`capitulo_ci4`); si no, sin partida. Una sola regla para
preflight, selector y lote. Transfer: `reglas_vinculados.py`, lectura
`historial_de_vinculados` (una vez por petición y solo si hace falta),
propuesta guardada con los métodos nuevos. Api: `METODOS_PROPUESTA_VINCULADO`
ampliado y `descripcion`/`tipo_res` del vinculado en el contrato (opcionales;
sin ellos, el payload es el de F-044). Front: rótulo `capitulo_ci4`. Cambian 4
tests de F-044 (contrato viejo y texto de `sin_ci`), aceptados por el
reviewer.

**Verificado.** RED por tarea, incluido el caso de la 0678 (CI.4.13 y CI.4.1
con «parte anterior»); `init.sh` en verde (raíz 418, api 1337, front 458,
transfer 1737); cobertura de líneas cambiadas 100 % (126/126). Mutación
Python 54 generados, 53 muertos y 1 equivalente (`registro_vinculados.py:202`,
`elegida_valida` no se lee con `elegida=None`), demostrado por el reviewer en
45 combinaciones y **aceptado por el humano** («acepto como equivalente»).
JS manual sobre `e28dbd2ac4f827fdc870285ae39c5f2bd037bb4b`: 5/5 muertos (N2
y N5 reproducidos por el reviewer).

**Observaciones de la review, recogidas al cerrar.** O1 el visto bueno, dado.
O2 (en rigor crítico el implementer debe traer la demostración ejecutable del
equivalente; `implementer.md` no lo pide) al encargo RM5 de `arnes-base`
(`e04abcf`). O3 precisada la frase de la api vieja con el transfer nuevo en
design §8 e `INTEGRACION.md` (el preflight puede casar por categoría). O4
`MO/0601` y sus vinculados en la MANUAL T13.

**Fuera / pendiente.** Desplegar transfer → api → front; MANUAL T13 (solo
lectura) y T14 (`azure-apps/dedicacion.md`). Las propuestas `ci_tipo` ya
guardadas se quedan (D4-A).

## 2026-10-28 · Despliegue de F-068 (transfer → api → front)

Lanzado por el humano (`infra/d.local.ps1`, en orden): transfer
`r20261028-1914`, api `r20261028-1918` y front `r20261028-1922`; las tres
revisiones `Healthy` con el 100 % del tráfico (comprobado por el líder, solo
lectura). El transfer sigue en modo real. T14: `azure-apps/dedicacion.md`
al día (`bcc3f71`). MANUAL T13 hecha por el humano en producción el mismo
día: «comprobado, sale bien».

## 2026-11-18 · F-054 · Al sincronizar, traer al cuadrante los porcentajes que ya están en Sigrid

Rama `feature/F-054-sync-trae-porcentajes` · `sdd: true` · rigor `critico` ·
**APROBADO** por el reviewer en la review 11 · 136 commits locales (`f91c1fc` … `3741717`) ·
OK del humano al cierre el 2026-11-18 («ok»).

**Qué cambió.**
- **A, solo lectura.** «Sincronizar Sigrid» lee las líneas `M*` de los partes del mes en obra normal, postventa y VAR, más las de los vinculados. Las traduce a la obra y el porcentaje del cuadrante y las enseña en una ventana de una sola tabla. Estados: `solo_sigrid`, `igual`, `distinta` y «no se puede traer», con el motivo y los códigos de obra y partida (D20 y D21). La ventana tiene filtros en la cabecera, orden por columna, marcado y cabecera fija (T23-T27).
- **B, escritura en el registro.** Las líneas del parte que el cuadrante ya no tiene salen en el modal como *sobrantes*. Solo si el humano las marca, el transfer las pone a 0 en su sitio, `can` y `tot` a 0, sin borrarlas y con doble guarda y log del antes.
- **Servicios.** Toca transfer, api y front.

**Verificado.**
- RED por tarea, cobertura de las líneas cambiadas, y campañas de mutación 11 y 12 con 0 supervivientes. RM5 y MANUAL según C4 bis, en la review 10 sobre `5ca4838`.
- MANUAL T10: mediana del preflight 10,34 s.
- MANUAL T18: ventana y aceptación, en local y solo leyendo.
- MANUAL T19, el 2026-11-18, en modo pruebas en la 0404, 2032-01. Las dos líneas sin `synckey` se crearon por sigrid-api a petición del humano. Sin marcar, quedan igual. Marcadas, quedan con `can` y `tot` a 0 y el mismo `ide` y `pos`, sin ningún `DELETE`. Mediana del preflight 10,43 s, por debajo del tope de 11,89 s; la primera medida en frío, 13,0 s, lo supera.
- `bash harness/init.sh` en verde en la rama al cerrar.

**Fuera / pendiente.**
- T20, al desplegar: transfer → api → front, refrescar `azure-apps/dedicacion.md` desde `docs/INTEGRACION.md` y avisar a `partes` de que el transfer pone a 0 líneas `M*` y de vinculados de partes compartidos, sin borrarlas.
- En Sigrid queda el parte de pruebas PT32/00001 de la 0404, con tres líneas `PRUEBA-PORC` y dos sin marca, a 0. Sin limpiar, decisión pendiente del humano.

## 2026-11-20 · F-069 · Cantidad del mes y comentario para km, viaje y caja de obra

Rama `feature/F-069-importe-caja-km` · `sdd: true` · rigor `critico` ·
**APROBADO** por el reviewer en la review 5 (código en la 3, evidencias en la 4) · 52 commits locales (`79fe1bd` … `3b8869b`) ·
OK del humano al cierre el 2026-11-20 («despleguemos»).

**Qué cambió.**
- **Km y viaje (por %):** una cantidad del mes por vinculado (tabla nueva `importe_vinculado`); el transfer la reparte con el % del titular y el km a 0,20 €/km (D10).
- **Caja (por obra):** una cantidad por línea en `asignacion_vinculado`, entera a su obra (`can` 1); 0 no registra nada en esa obra.
- **Comentarios:** en cada línea del titular y de cada vinculado de cantidad; viajan como `tex` (con `PRUEBA-PORC` delante en pruebas) y vuelven al traer de Sigrid sin la marca, que solo conoce el transfer (D17). Un comentario sin cantidad se guarda (D19). Si en una línea ya registrada solo cambia el comentario, el registro hace `UPDATE hmores SET tex` en un lote propio y el último, solo en líneas nuestras con parte En registro (D20).
- **Copiar el mes:** las cantidades llegan «copiado» y no se registran hasta teclear otra o «Revisado»; el comentario solo no revisa (D11, D18). El `PUT …/importes` lleva solo las casillas cambiadas.
- **Servicios.** Toca transfer, api y front. Spec enmendada con D17-D21 el 2026-11-19.

**Verificado.**
- RED por requisito; cobertura de lo cambiado 99,6 % (687/690); campaña de mutación 142 muertos de 159 evaluados, 17 equivalentes justificados (`progress/mutacion_F-069.md`), review 4 de evidencias APROBADA.
- Test que fija el orden de D20 (`5cf50a8`, con RED), a petición del humano en la PARADA 2.
- MANUAL T16, el 2026-11-20, por el líder en modo pruebas en la 0404, 2032-03 y 2032-04 (`progress/manual_F-069.md`): todo cumple.
- `bash harness/init.sh` en verde en la rama al cerrar (raíz 2319 passed / 47 skipped).

**Fuera / pendiente.**
- T17, al desplegar: transfer → api → front; `azure-apps/dedicacion.md` desde `docs/INTEGRACION.md` §5 y §7; aviso a `partes` (el transfer cambia el `tex` de sus líneas ya registradas) y apunte para F-071.
- El `limpiar` de la T16 borró toda la marca `PRUEBA-PORC` del hilo (no filtra por mes), también las tres de la T19 de F-054, sin la decisión del humano; dicho en la PARADA 2. En la 0404 quedan PT32/00001 con dos líneas sin marca a 0 y los partes vacíos PT32/00002 y PT32/00003.

## 2026-11-21 · F-054 y F-069 · Desplegadas

- Lanzado por el humano con `infra/d.local.ps1`, en orden: transfer `r20261121-1743`, api `r20261121-1745` y front `r20261121-1749`, desde `dev` `1d058c1` (`init.sh` en verde antes). Las tres revisiones `Healthy`, `RunningAtMaxScale` y con el 100 % del tráfico (comprobado por el líder, solo lectura). El transfer sigue en modo real.
- T17 de F-069 y T20 de F-054: `azure-apps/dedicacion.md` al día (`0e33de3`: cabecera, §1, §5 y §7); aviso a `partes` en `progress/current.md`, para que lo transmita el humano; apunte de F-069 en la descripción de F-071.
- Pendiente del humano: mirarlo en producción tras Ctrl+F5; el aviso a `partes`; los push de `dev`, `arnes-base` y `azure-apps`.

## 2026-11-24 · F-074 · La partida no se queda en «automática»

Rama `feature/F-074-partida-sin-automatica` · `sdd: true` · rigor `critico` ·
**APROBADO** por el reviewer (código en la pasada 2, evidencias en la 3) · 22 commits locales (`1e808fa` … `e8c2aa3`) ·
OK del humano al cierre el 2026-11-24 («ok» a la PARADA 2, que incluía aceptar los 12 equivalentes).

**Qué cambió.**
- **El registro ya no casa partidas** (cambio de enfoque del humano: «cuando se le da a registrar ya no hay que casar partidas, ya vienen definidas»). El transfer escribe la partida **definida**: elegida, fija VAR, propuesta guardada o, en postventa, la de su obra guardada en el sync (D2). La valida por `ide` y no busca otra; si ya no vale, la omite con `partida_no_valida` y la api borra la guardada (D4); sin partida definida, la línea no se escribe y el modal la lista con su selector (D7). Regla C («sin partida», `paride = 0`) sigue igual (D8).
- **La regla de partida corre solo en segundo plano** (cola, selector, universo del sync), sin cambios en la regla.
- **La celda Partida nunca dice «automática»:** elegida, propuesta con su método, «buscando partida…», «no encuentra partida» con el motivo (D1, D6 b), «sin calcular» o «—».
- **Postventa:** columnas `obra.postventa_partida_*`, guardadas en cada «Sincronizar Sigrid» sin lecturas nuevas.
- **Menos lecturas en el preflight:** fuera presupuestos de origen, historial y cuentas.
- **Servicios:** transfer, api y front (70 ficheros, unas 3.500 líneas añadidas). Spec enmendada el 2026-11-24 (requirements §6, criterios vi y vii) por 72 tests fuera de la lista cerrada.

**Verificado.**
- RED por requisito; cobertura de lo cambiado 100 % (310/310).
- Campaña de mutación: 202 generados, 100 medidos; 4 supervivientes muertos con tests nuevos; 12 equivalentes (10 puros, 2 por dominio: solo los mataría un `ide` 0 de Sigrid), aceptados por el humano (`progress/mutacion_F-074.md`, `progress/review_F-074.md`).
- Review pasada 1 CHANGES_REQUESTED (documentación: cabeceras de módulo, `ARCHITECTURE.md`, nombres de test); pasada 2 APROBADA; pasada de evidencias APROBADA.
- `bash harness/init.sh` en verde sin caché: transfer 2011, api 1692, front 611 tests.

**Fuera / pendiente.**
- MANUAL T15-T18 del humano (comandos en `progress/current.md`, «⚠ Lo que espera al humano»).
- Al desplegar, orden **obligatorio** api → «Sincronizar Sigrid» → transfer → front (sin sync, postventa no se registra) y `azure-apps/dedicacion.md` §2, §4, §5 y §7 (líder, commit aparte).
- Aceptado: una línea guardada justo antes de registrar puede salir «buscando…» y no se escribe hasta repetir; una subfila con propuesta «de titular» desfasada va a «sin partida» (H5, seguro).
- Automejoras del arnés propuestas por los reviewers, pendientes de decisión del humano para `arnes-base`.

## 2026-11-24 · F-074 · Desplegada

- Lanzado por el humano con `infra/d.local.ps1`, en el orden obligatorio api → «Sincronizar Sigrid» → transfer → front: api `r20261124-1616`, transfer `r20261124-1636` y front `r20261124-1637`. Las tres revisiones `Healthy`, `RunningAtMaxScale` y con el 100 % del tráfico (comprobado por el líder, solo lectura). El transfer sigue en modo real.
- `azure-apps/dedicacion.md` al día (`192b988`: cabecera, §2, §5 y §7; `a1afdda`: tags). `imagenes.json` en `chore/despliegue-20261124`, unido a `dev`.
- Pendiente del humano: T18 (mirarlo en producción tras Ctrl+F5), MANUAL T15-T17 y los push de `dev` y `azure-apps`.

## 2026-11-24 · F-076 · Excel: «Obras» solo con obras y «Postventa» solo con postventa

Rama `feature/F-076-excel-sin-resto-de` · `sdd: true` (por petición del humano: «lanza spec de la siguiente f76») · rigor `estandar` ·
**APROBADO** por el reviewer en la pasada 2 · OK del humano al cierre el 2026-11-24 («ok»).

**Qué cambió.** Solo `dedicacion-api` (`infrastructure/excel/contenido.py` y `exporter.py`):
- Fuera las líneas agregadas «RESTO POSTVENTA» / «RESTO OBRAS» (sustituye F-045 D3, D4, D6 y D7).
- Cada pestaña solo con los trabajadores que tienen algo de esa parte (una línea al 0 % basta).
- D1 (b): en «Obras» y «Postventa», Total, Desviación y Estado de esa parte; un repartido sale «FALTA» en cada pestaña y «OK» en «Detalle».
- D2 (a): «SIN CARGA» en las dos pestañas; D3 (a): pestaña sin nadie, vacía con cabecera; D5 (a): fuera `agregada`, `AGREGADA_EN_*` y la cursiva. «Detalle» sin cambios.

**Verificado.**
- RED (13 de 15 en rojo, por aserciones); lista cerrada de tests anteriores (24 de F-045 y 1 de F-040) medida por el implementer y por el reviewer.
- Cobertura de lo cambiado 100 % (4/4 líneas ejecutables, verificada por el reviewer); mutación informativa 3 de 3 muertos.
- `bash harness/init.sh` sin caché en verde (api 1695, front 611, transfer 2011).

**Fuera / pendiente.**
- MANUAL M1 (T7) hecha por el líder el 2026-11-24, a petición del humano («haz tu m1»): cumple (`progress/manual_F-076.md`).
- Sin desplegar: solo cambia la api (`infra/d.local.ps1 api`); no cruza la frontera.
- La cabecera sigue diciendo «Total empleado» en las pestañas (design §8).
- Incidente al medir la mutación: quitar el worktree temporal vació el `.venv` de la api del árbol principal (enlazado); reconstruido desde `requirements.txt`. Automejoras propuestas para `arnes-base`: aviso de bytes de control en `current.md` y no enlazar venvs del árbol principal en worktrees que se borran.

## 2026-11-24 · F-076 · Desplegada

- Lanzado por el humano con `infra/d.local.ps1 api`: api `r20261124-1826`, `Healthy`, `RunningAtMaxScale` y con el 100 % del tráfico (comprobado por el líder, solo lectura). Transfer (`r20261124-1636`) y front (`r20261124-1637`) sin cambios.
- Sin cambio de contrato; nota de redespliegue en `azure-apps/dedicacion.md`. `imagenes.json` en `chore/despliegue-f076-20261124`, unido a `dev`.

## 2026-11-24 · F-074 y F-076 · Comprobadas en producción

- El «Sincronizar Sigrid» del orden de despliegue de F-074 se había saltado (último en los logs, el 2026-11-10): las 52 líneas de postventa de octubre salían sin partida y no se habrían registrado. Lo pulsó el líder con el OK del humano: «250 empleados (+2/-0), 295 obras (+2/-0)»; después, 52 de 52 con la partida de su obra.
- T18 de F-074 y el Excel de F-076 en producción, por el líder: cumplen (`progress/manual_F-074.md`, `progress/manual_F-076.md`).
- Lección: el paso manual del medio («Sincronizar Sigrid») se pierde si el despliegue se lanza servicio a servicio; el resumen de despliegue debe pedir confirmarlo antes de seguir con el transfer.

## 2026-11-25 · F-074 · MANUAL T15-T17 en local

- Hechas por el líder a petición del humano («puedes hacer tu las verificaciones?»), en local con el transfer en modo pruebas; cumplen las tres (`progress/manual_F-074.md`). Nada escribe en Sigrid: solo preflights (4) y 0 `ejecutar`.
- T15: en octubre, 0 «automática»; 7 «no encuentra partida» con motivo; los modales escriben lo que enseña cada celda y listan las que no tienen partida.
- T16: preflight en lote de 2 obras, de 11 lecturas y 8,2 s a 8 lecturas y 5,3 s (fuera los dos presupuestos y el historial).
- T17: la guardada que no vale sale omitida nombrándola; al recargar, «buscando partida…» y a los 10 s la nueva. La línea de prueba quedó como estaba.
- Con esto F-074 no tiene nada pendiente.

## 2026-11-26 · F-080 · Caja de obra: una por trabajador y repartida con su %, como los km

Rama `feature/F-080-caja-por-trabajador` · `sdd: true` · rigor `critico` · OK del humano a la PARADA 2 («ok») el 2026-11-26.

- **Qué cambió.** `CAJA` pasa a `reparto: pct` en `config.yaml`: una casilla de caja por trabajador con el importe del mes, que el transfer reparte entre sus líneas con su % (también postventa y VAR), como km y viajes. Al copiar el mes, las subfilas de un tipo por % llegan sin cantidad, copiado ni comentario (`_sin_propuesta(lineas, tipos)`). `docs/ARCHITECTURE.md` `#regla-vinculado` al día. Transfer y front sin código: solo tests de regresión (18 api, 10 transfer, 3 front).
- **Decisiones (2026-11-25).** D1, D3-D5 y D7 la (a); D2 sin pasada de restos (no había cajas por obra con importe en producción); D6 retirada. Absorbe el punto (b) de F-077.
- **Verificado.** `init.sh` sin caché en verde (api 1713, front 614, transfer 2021, raíz 2319 + 47 skipped); cobertura 13/13; mutación 9 generados, 3 evaluados, 3 muertos, 0 supervivientes, más 3 a mano. Review principal APPROVED (`bb5798d`) y de evidencias APPROVED (`38c09d2`).
- **Ecosistema.** `azure-apps/dedicacion.md` `38e57a3` (pendiente de push del humano). Aviso a `partes`: las `CO` de caja ya no llevan `can` 1.
- **Pendiente al desplegar.** M1 (líder, solo lectura en producción, justo antes), desplegar solo la api, M3 (local) y M4 (producción).

## 2026-11-26 · F-080 · Desplegada

- Solo la api, lanzado por el humano: `r20261126-1234` (`ca-dedicacion-api--r20261126123358`), `Healthy` y 100 % del tráfico. Sin «Sincronizar Sigrid».
- M1 justo antes: 4 cajas por obra con importe en 2026/11, de un trabajador, 400 € ya repartidos por % (PARADA; el humano desplegó). M4 después: 0 cajas por obra, una casilla de caja por trabajador (`progress/manual_F-080.md`).
- Quedan: 400 € en la caja de ese trabajador, M3 en local y el aviso a `partes`. `azure-apps` `07de20d` con el tag.

## 2026-11-26 · F-081 · Operaciones matemáticas en las celdas numéricas del cuadrante

Rama `feature/F-081-operaciones-en-celdas` · `sdd: true` · rigor `estandar` · spec aprobada y OK del humano el 2026-11-26.

- **Qué cambió.** La celda de % y las casillas de cantidad (km y €) admiten operaciones (`=` opcional, `+ - * /`, paréntesis, coma o punto); se evalúan al confirmar con un evaluador propio de `app.js` (sin `eval`), la celda queda con el resultado a dos decimales y a la api solo llega el número. Errores y % fuera de (0, 100] ⇒ aviso y la celda vuelve a lo último válido. Solo el front; api, transfer y `azure-apps` sin tocar.
- **Verificado.** 94 tests nuevos; front 708, raíz 2319 + 47 skipped, api 1713, transfer 2021; `init.sh` sin caché en verde. Cobertura y mutación N/A (JS). Review principal APPROVED (`0a73b99`), con fuzz de 3.000 expresiones sin discrepancias. Dos desviaciones de design §5 a favor de la letra de R4 y R9/R10, aceptadas.
- **Despliegue.** El primero (`r20261126-1744`) salió de `dev` antes del merge y no la lleva (error del líder, que dio el comando antes de unir). Pendiente: redesplegar el front y M1 (T11).

## 2026-11-27 · F-081 · Desplegada

- Solo el front, lanzado por el humano: `r20261127-0913` (`ca-dedicacion-front--r20261127091315`), 100 % del tráfico; el `app.js` servido lleva `evaluarExpresion`.
- M1 (T11) por el líder en producción, 2026/11 abierto, sin registrar: cumple los cinco pasos de design §8 y el `title` de D7; línea de prueba restaurada (`progress/manual_F-081.md`).
- Observaciones para el humano: una operación no válida que empieza por un número deja la celda en ese número (el prefijo ya contó en vivo; R10 repone «el % de la línea»); un texto en la casilla de km se perdió una vez, probablemente por el repintado de un guardado pendiente.

## 2026-11-27 · F-078 · «Registrar en Sigrid» registra un paquete (seleccionados o visibles)

Rama `feature/F-078-registrar-por-paquetes` · `sdd: true` · rigor `critico` · spec aprobada y OK del humano a la PARADA 2 («ok») el 2026-11-27.

- **Qué cambió.** El botón general registra un paquete: 2+ seleccionados visibles («Registrar seleccionados (M)») o, con 0-1 seleccionados, todos los visibles («Registrar visibles (N)»), nunca un oculto; selección oculta por el filtro ⇒ botón desactivado. Cada trabajador va entero y con sus sobrantes (F-054). La api gana `trabajador_ides` (lista no vacía, excluyente con `trabajador_ide`; vacía o mal formada ⇒ 422); la ruta del mes sigue, sin uso desde el front. El transfer, sin tocar.
- **Decisiones.** D3 (a) y D4 (d) con la frase del humano («quiero que el registrar actual sea el boton registrar seleccionados…»); D1, D2 y D5-D11 en la (a).
- **Verificado.** `init.sh` en verde (también sin caché en la review); api 1848, front 771, raíz 2319 + 47 skipped; cobertura 29/29. Review principal APPROVED (`8ca80b5`): RED con producción de `dev` 121 fallos (46 del riesgo «paquete = mes»), 22 roturas a mano detectadas salvo una equivalente. Mutación 9/9 y 8 a mano muertos. Review de evidencias APPROVED (`7b741b4`).
- **Ecosistema.** `azure-apps/dedicacion.md` `ce8437c` (pendiente de push del humano; «sin desplegar» se quita al desplegar).
- **Pendiente.** MANUAL T9 (humano, modo pruebas) y despliegue de api y front.

## 2026-11-28 · F-046 · Cerrar y reabrir el periodo solo para ciertos usuarios

Rama `feature/F-046-permiso-cerrar-periodo` · `sdd: true` · rigor `critico` (subido desde `estandar` por D1: autorización) · spec aprobada y OK del humano a la PARADA 2 («ok») el 2026-11-28.

- **Qué cambió.** La api solo deja cerrar y reabrir a las cuentas de `USUARIOS_CIERRE_PERIODO` (variable en claro de la Container App, nunca en el repo; vacía = nadie); al resto, 403. `periodo` guarda `cerrado_por`, `reabierto_en` y `reabierto_por`. El cuadrante trae `puede_cerrar_periodo` y el front oculta los dos botones según eso. Proxy y transfer, sin tocar. `infra` (vars, alta y README 3 ter con el paso MANUAL).
- **Decisiones.** D1-D8 en la (a) («ok»): variable de entorno, cuenta de Entra (`X-Usuario`), un permiso para cerrar y reabrir, botones ocultos, registro en la base y en el log, vacía = nadie, `az containerapp update` manual para la app de hoy.
- **Verificado.** `init.sh` en verde; raíz 2344 + 47 skipped, api 1947, front 790; cobertura 33/33. Review principal APPROVED (`201ef89`), sin forma de saltarse el permiso. Mutación 7/7 y 19/19 a mano (texto en `progress/mutantes_a_mano_F-046.md`). Review de evidencias APPROVED (`2cc0c64`).
- **Ecosistema.** `azure-apps/dedicacion.md` `05fc07a` (pendiente de push del humano; «sin desplegar» se quita al desplegar).
- **Pendiente.** MANUAL M1 y M2; al desplegar, la variable antes que la api.

## 2026-11-30 · Despliegue de F-078 y F-046

Lanzado por el humano desde `dev`: antes, `az containerapp update` con `USUARIOS_CIERRE_PERIODO` (4 cuentas, fuera del repo); después api `r20261130-0948` (`ca-dedicacion-api--r20261130094758`) y front `r20261130-0949` (`ca-dedicacion-front--r20261130094946`), las dos `Healthy` y con el 100 % del tráfico, comprobado por el líder. El log de arranque de la api enseña los tres `ALTER TABLE periodo ADD COLUMN IF NOT EXISTS` y el arranque completo. `infra/imagenes.json` con los dos tags entró en `9990501`. `azure-apps` `76c5629`. Pendiente del humano: M2 de F-046 y T9 de F-078.

## 2026-12-03 · F-079 · En Sigrid, las líneas del parte se ven agrupadas por persona

Rama `feature/F-079-orden-por-persona-en-sigrid` · `sdd: true` · rigor `critico` · spec aprobada el 2026-12-02 («ok a todo») y OK del humano a la PARADA 2 el 2026-12-03 («ok acepto mutantes»).

- **Qué cambió.** Solo el transfer elige la `pos` de lo que inserta: bloques por persona (titular, sus vinculados, sus incidencias y cierres), detrás de su ancla si cabe y, si no, enteros al final, personas por nombre. Una lectura de posiciones por fase (`posiciones_de_partes`) en lugar de `max_pos`. Ninguna `pos` existente cambia; ni `UPDATE` de `pos` ni `DELETE`; `synckey`, contrato, api y front, igual.
- **Decisiones.** D1-D8 en la (a). Bloqueo del implementer el 2026-12-02 por dos tests fuera de la lista cerrada: `test_f030_r2` adaptado (sin `pos`, bloque por persona aparte) y el cambio de nombre en `test_f055_medicion.py` aceptado («ok»).
- **Verificado.** `init.sh` en verde (transfer 2119, raíz 2344 + 47 skipped, cobertura 145/145). Review principal APROBADA (`da2ba39`, O1-O5 recogidas) y de evidencias APROBADA (`f828683`). Mutación: 42 de 49 muertos y 7 equivalentes; a mano 25 de 28 y 3 equivalentes; los 10, aceptados por escrito por el humano.
- **Ecosistema.** `azure-apps/dedicacion.md` `5090748` (pendiente de push del humano; «sin desplegar» se quita al desplegar).
- **Pendiente.** MANUAL T8-T10 (humano, modo pruebas, 0404, 05/2032; T10 confirma que la pantalla de Sigrid sigue la `pos`) y desplegar solo el transfer.

## 2026-12-04 · F-070 · La cabecera del cuadrante se queda fija arriba al hacer scroll

Rama `feature/F-070-cabecera-fija` · `sdd: true` (por petición del humano, «lanza espec de f70 y 53») · rigor `estandar` · spec aprobada el 2026-12-04 («ok») y OK del humano a la PARADA 2 el mismo día («ok»).

- **Qué cambió.** Solo el front. La página queda quieta (columna flexible del alto de la ventana): barra, título y botones, buscador y cabecera de la tabla fijos; solo la zona de trabajadores (`.panel-tabla`) se desplaza, en los dos ejes, con el `thead` sticky. AvPág/RePág/Inicio/Fin mueven la zona sin mover el cursor; con ≤ 800 px de alto, sin línea de atajos y márgenes apretados; respaldo: con menos de 240 px de zona, la página vuelve a desplazarse. «Registrar en Sigrid» en tres zonas y su repintado conserva el scroll. `docs/ARCHITECTURE.md` al día.
- **Decisiones.** D1 (todo el bloque superior fijo, scroll solo en la zona: «f70 d1 todo el paquete superior…») y D2 (scroll propio siempre) del humano; D3-D6 en la (a).
- **Verificado.** 33 tests nuevos (`services/dedicacion-front/tests/test_f070_cabecera_fija.py`), fase RED reproducida por el reviewer (29 rojos, 4 que fijan lo de hoy); único test existente enmendado, `test_f054_r48_solo_dos_reglas_sticky`. `init.sh` sin caché en verde (raíz 2344 + 47 skipped; api 1947, front 823, transfer 2119). Review principal: pasada 1 CHANGES_REQUESTED solo por el rastro del líder, pasada 2 APROBADA (`e891f3c`). Cobertura, mutación y e2e: N/A (sin Python de producción; sin capa e2e).
- **Ecosistema.** No cruza la frontera.
- **Pendiente.** MANUAL M1 (T10) del humano en el navegador («⚠» de `current.md`, `progress/manual_F-070.md`) y desplegar solo el front (`infra/d.local.ps1 front`).

## 2026-12-05 · F-053 · Delegados: su reparto va al parte de GASTOS GENERALES del año, cada línea a su obra e imputada a la partida de delegación

Rama `feature/F-053-delegados-gastos-generales` · `sdd: true` · rigor `critico` · spec aprobada el 2026-12-04 («ok»; D1 b, D3 b, D5 b, el resto en la a; D2 bis a el 2026-12-05) y OK del humano a la PARADA 2 el 2026-12-05 («ok», respuesta a la parada que pedía la aceptación escrita de los 4 equivalentes: aceptados).

- **Qué cambió.** Sobre todo el transfer (rótulo en api y front). Un recurso de tipo `auxrestip.cod` en `DELEGADO_TIPOS` (hoy 99, «DELEGADO») va al parte de delegación del año de la obra GG (marca «COSTE DELEGACI» en `con.res` **o** `hmo.synckey porcentajes:delegacion:A`), cada línea con su obra, su mes y la partida de delegación de esa obra (CP.7/CP.07 o cuenta CP0007); sin parte del año, el transfer lo crea (alta propia, condicional con bloqueo, relectura y un reintento); cerrado o ambiguo, se omite con motivo; obra sin partida de delegación, aviso «sin partida». Nadie más elige nunca ese parte (R22: registro, cierres de racha, traer de Sigrid, sobrantes, poner a cero). `docs/INTEGRACION.md` y regla 27 de `ARCHITECTURE.md` al día.
- **Verificado.** 159 tests de F-053; `init.sh` en verde (transfer 2277, api 1949, front 824, raíz 2344 + 47 skipped); cobertura de lo cambiado 98,2 %. Mutación, campaña final sobre `57f9c56`: 117 en muestra, 113 muertos y 4 equivalentes aceptados por el humano (`registro_pipeline:612`, `:674`, `:1647`, `sigrid_write_client:568`); RM7 a mano 7/7. Review principal: pasada 1 con cambios (B1-B5), APROBADA en la 2 (`8bc61b5`) y en la 3 (delta de D2 bis, `2a0322c`). Evidencias: pasada 1 con cambios (el n.º 3 no era equivalente, ciclo 2 de 2), APROBADA en la 2 (`c58e8d7`) y en la 3 (`46564af`).
- **Ecosistema.** `azure-apps/dedicacion.md` (§1, §3, §7, §8) al desplegar (T18), en commit aparte. Aviso a `partes` (lo da el humano): alta de parte nueva que no es la suya y su copia de `estado_parte.py` con el riesgo de diciembre en GG.
- **Pendiente.** MANUAL M1-M6 del humano (`progress/manual_F-053.md`; M1 solo lectura y primera ejecución real de la lectura de D2 bis, M3 escribe en la 0404 con autorización expresa, M6 el parte mensual de GG de diciembre antes de registrar diciembre). Desplegar transfer → api → front.

## 2026-12-06 · F-086 · La lectura de líneas del mes con el parte de delegación vuelve a ir rápida

Rama `feature/F-086-lectura-mes-delegacion` · `sdd: true` · rigor `critico` · spec aprobada el 2026-12-05 («ok»; D1-D3 en la a) y OK del humano a la PARADA 2 el 2026-12-06 («ok»; M1 y M2 las hizo el líder a petición del humano, «haz las pruebas tú»). Origen: prueba de humo de F-053 (M1: la lectura mensual unas 3,5 veces más lenta).

- **Qué cambió.** Solo el transfer (`sigrid_write_client.py`): con marca de delegación, la lectura mensual y la de vinculados van en dos ramas con `UNION ALL` (la del parte por su periodo y obra, `NOT _ES_DELEG`; la de delegación por el periodo y la obra de la línea, `_ES_DELEG`) en vez de un `OR` que obligaba a recorrer `hmores`. Sin marca, el SQL de siempre. Cinco tests de F-053 cambian solo sus aserciones de texto y parámetros (D1).
- **Verificado.** Mismas filas: oráculo SQLite con el SQL de F-053 congelado (R13); 24.000 lecturas aleatorias del reviewer; M1 contra Sigrid (SOLO LECTURA), 30 líneas idénticas, hecha por el implementer, el reviewer principal y el líder. Tiempo (M2): 1,12, 1,16 y 1,27 veces `dev` (umbral 1,5; F-053 rondaba 3,5). `init.sh` en verde (transfer 2.364), cobertura 100 %; mutación automática 2/2 (no muta texto SQL) y campaña a mano de 15 + 9 mutantes del SQL, todos muertos (`progress/review_evidencias_F-086.md`); sin supervivientes. Review principal: pasada 1 solo por el rastro, APROBADA en la 2; evidencias APROBADA a la primera.
- **Ecosistema.** No cruza la frontera. Desplegar el transfer (junto con F-053: transfer → api → front).

## 2026-12-10 · F-087 · El Excel de exportación lleva los comentarios de la app en la columna «Comentarios»

Rama `feature/F-087-comentarios-en-el-excel` · `sdd: false` · rigor `express` al alta, subido a `estandar` por el humano el 2026-12-09 («Subir a estandar») · PARADA 1 aprobada el 2026-12-09 («Línea + vinculados», «Ya, aparcando F-077»), cambio pedido en `human_review` («ponlos en la primera fila, deben salir siempre los comentarios») y OK del humano a la PARADA 2 el 2026-12-10 («ok»).

- **Qué cambió.** Solo la api. La columna I del Excel pasa de «Observaciones» (vacía desde F-045) a «Comentarios» en Obras, Postventa y Detalle: cada fila de obra lleva el comentario de su línea y, un renglón por cada uno, los de sus subfilas de vinculados («<tipo_res|tipo> <cod>: <texto>»); los de las cantidades del mes por % del trabajador (p. ej. el km) van en la primera fila de su grupo, también en la «SIN CARGA». Para eso la lectura de importes del mes trae tipo, `tipo_res` y código del recurso vinculado, y `ObtenerCuadrante` recibe `todos_los_importes` (solo la ruta del export lo pide: el JSON de la app no cambia). README de la api y `docs/ARCHITECTURE.md` al día.
- **Verificado.** `init.sh` en verde (api 1960, raíz 2344 + 47 skipped), cobertura 30/30. Review: APROBADA la primera versión; tras el cambio pedido, pasada 2 CHANGES_REQUESTED (en el Excel real los comentarios del mes salían sin etiqueta: los tests montaban el dato a mano; ciclo 1 de 2) y APROBADA la 3 (`9b7b1ba`), con test por la ruta real del export. Mutación informativa: 18 generados, 16 evaluados, 16 muertos, sin supervivientes (`progress/mutacion_F-087.md`). Prueba local del humano conforme («comentario bien», Excel de 04/2032).
- **Ecosistema.** No cruza la frontera (`azure-apps/dedicacion.md` no describe las columnas del Excel).
- **Pendiente.** Push de `dev` y desplegar solo la api; tag en `infra/imagenes.json`.

## 2026-12-10 · F-088 · Al pulsar «Registrar», el navegador descarga solo un Excel con lo que se manda a registrar y sus incidencias

Rama `feature/F-088-incidencias-registro-excel` · `sdd: true` · rigor `estandar` · separada de F-073 («separa f88», «ponla la siguiente») · spec aprobada el 2026-12-10 («ok a la spec», D1 (a), D2-D7 en la (a)); decisiones tras la review: Parte de las acciones de trabajador desde `obra.partes` en las dos hojas, Destino/Trabajador vacíos si el transfer no los manda · OK del humano a la PARADA 2 el 2026-12-10 («ok»).

- **Qué cambió.** Api y front. `POST /api/v1/periodos/{a}/{m}/registro/enviado.xlsx` genera con openpyxl un libro de dos hojas, «Incidencias» y «Se envía a registrar», con lo que tiene el modal (el `pf` recortado y las casillas `pisar`/`cero`); nombre `registro_sigrid_AAAAMM_empN_AAAAMMDD-HHMMSS.xlsx` en hora de Madrid (`tzdata`). El front lo lanza justo antes de `ejecutar`, sin esperarlo, y lo descarga con un `<a download>` temporal; si falla, aviso y el registro sigue. No llama al transfer ni a Sigrid ni escribe en PostgreSQL; `ejecutar` no cambia. `docs/ARCHITECTURE.md`, `docs/INTEGRACION.md` §5 y README de la api al día.
- **Verificado.** `init.sh` en verde (raíz 2344 + 47 skipped, api 2032), cobertura 415/415. Review principal: pasada 1 CHANGES_REQUESTED (dobles de test con forma distinta a la que publica el transfer: verde falso; ciclo 1 de 2), APROBADA en la 2 y en la 3 (delta). Mutación informativa: 20 de 124, 17 muertos, 2 huecos cerrados con test, 1 equivalente (`progress/mutacion_F-088.md`).
- **Ecosistema.** `azure-apps/dedicacion.md` §5 (`9528210`), subido.
- **Después del cierre (2026-12-11).** Desplegadas api `r20261211-0955` y front `r20261211-0954`. M1 hecha por el líder sin escribir en Sigrid: cumple, con dos hallazgos (`progress/manual_F-088.md`) que corrige F-089 («arregla los 2 defectos»).

## 2026-12-11 · F-089 · Excel del registro: «Origen de la partida» con el texto del modal y la Parte de cada trabajador, solo la suya

Rama `feature/F-089-excel-registro-origen-y-parte` · `sdd: false` · rigor `estandar` · los dos hallazgos de la M1 de F-088; «arregla los 2 defectos» (PARADA 1) y OK del humano a la PARADA 2 el 2026-12-11 («ok»).

- **Qué cambió.** Solo la api (`application/envio_registro.py`). «Origen de la partida» rotula `partida_metodo` (y `partida_origen` si la hay) con los textos de `rotuloOrigen` de `app.js`; un test ata las dos tablas. La Parte de una acción de trabajador sigue la regla `parte_de` del transfer: el delegado, el de delegación de su año; los demás, el mensual de su obra de destino (normal o postventa); vacía si no se sabe. Sustituye en eso a la enmienda de R16 de F-088.
- **Verificado.** `init.sh` en verde (raíz 2344 + 47 skipped, api 2054), cobertura 22/22. Review APROBADA en la pasada 1, con 1105 acciones cruzadas contra el transfer y ningún parte equivocado. Mutación informativa: 25 generados, 15 evaluados, 15 muertos (`progress/mutacion_F-089.md`). Preflight real de 10/2026 (solo lectura), conforme.
- **Límite conocido.** En una «Ya registrada» cuyo parte está cerrado, la Parte es la del periodo, no la de la línea: el transfer no la publica por acción.
- **Desplegada (2026-12-11).** Api `r20261211-1147`.

## 2026-12-11 · F-090 · Parte de delegación: cada obra seguida, con el delegado y sus auxiliares detrás, y al final

Rama `feature/F-090-orden-parte-delegacion` · `sdd: true` · rigor `critico` · petición de Administración por correo el 2026-12-11 (orden obra → recurso principal → auxiliares) · orden aprobado por el humano ese día («ok») · spec aprobada el 2026-12-11 («a»: D1 = (a), la postventa y los cierres van en F-091) · OK expreso a la MANUAL T8 («ok») y OK del humano a la PARADA 2 el 2026-12-11 («ok»).

- **Qué cambió.** Solo el transfer: en `_posiciones_fase_t`, en el parte de delegación no se busca ancla y cada obra nueva va entera al final (titular y sus vinculados); la fase de vinculados y `posiciones.py` no cambian, ni los demás partes. Causa: la api registra obra a obra y ese parte junta todas las obras y meses del año; `ancla_persona` no veía los vinculados de la obra anterior ni el mes. `docs/ARCHITECTURE.md` (`#regla-orden`, `#regla-delegacion`, resumen de `ejecutar`) y `docs/INTEGRACION.md` §1 y §7 al día.
- **Verificado.** `init.sh` en verde (transfer 2397, raíz 2344 + 47 skipped), cobertura 1/1. RED real (16 de 17 de T1 en rojo antes del cambio). Review principal APROBADA (O1-O5 recogidas); mutación: 1 de 1 muerto y 7 mutantes a mano muertos, sin equivalentes (`progress/mutacion_F-090.md`); review de evidencias APROBADA (`progress/review_evidencias_F-090.md`). MANUAL T8 (M1-M4) hecha por el líder en la 0404, modo pruebas, año 2100: cumple (`progress/manual_F-090.md`); quedan 28 líneas `PRUEBA-PORC`.
- **Ecosistema.** `azure-apps/dedicacion.md` `49cdd0e` y `7badbb9`, pendientes de push del humano.
- **Medido para D1.** En la postventa de noviembre, 23 de 57 titulares tienen los auxiliares separados por la misma causa: F-091 (`pending`).
- **Pendiente.** Push de `dev` y de `azure-apps`; desplegar solo el transfer antes de registrar diciembre; T9 (humano): registrar diciembre con los dos delegados en la misma tanda y mirar el parte. Noviembre lo ordena Administración a mano.
- **Desplegada (2026-12-13).** Transfer `r20261213-2013`, api `r20261213-2016` y front `r20261213-2018` (F-084 y F-090 juntas), `Healthy` y 100 % del tráfico, modo real; `azure-apps` `7c977db`.

## 2026-12-12 · F-084 · Partida propuesta: la última del parte anterior, casado por nombre exacto y regla de viajes

Rama `feature/F-084-casado-partida-por-nombre` · `sdd: true` · rigor `critico` · petición del humano el 2026-12-03 (la 0729, partidas de costes directos para los «ING. INSTALACIONES») y regla de viajes de Administración del mismo día · spec aprobada el 2026-12-12 («ok», D1-D14 decididas) · OK del humano a integrar y aceptación de los 5 mutantes equivalentes el 2026-12-12 («ok a amabas cosas»), dados con la review de evidencias en marcha y aplicados al salir APROBADA.

- **Qué cambió.** Transfer: el paso 1 propone la partida de la última línea con `can` > 0 del recurso en la obra (mes, `fec`, `ide`), no la de más horas, también en los vinculados; el casamiento compara primero el nombre exacto y solo después el parecido, solo contra la descripción corta, lee `ING`, `ADMVO` y `AYTE`, y un empate entre descripciones distintas no propone; los vinculados `VIAJE` van a la partida de viajes, a la del trabajador o a vehículos (método `viaje`). Api y front: solo el rótulo «regla de viajes». `docs/ARCHITECTURE.md` (`#regla-partida`, `#regla-vinculado`) y `docs/INTEGRACION.md` §5 y §7 al día.
- **Verificado.** `init.sh` en verde (transfer 2554, api 2059, front 851, raíz 2344 + 47 skipped), cobertura 87/87. Review principal APROBADA en la pasada 2 (la 1.ª pidió documentar `viaje` y dos tests); mutación: 35 de 38 muertos y 5 equivalentes aceptados (3 de la herramienta y 2 a mano); review de evidencias APROBADA, con la campaña repetida. MANUAL M1-M2 (solo lectura, octubre y noviembre): de 453 a 457 coincidencias con lo escrito, de 466, y ninguna propuesta fuera de CI (`progress/manual_F-084.md`).
- **Ecosistema.** `azure-apps/dedicacion.md` `fae53d0`, `a2364cf` y el de la cabecera de F-090, pendientes de push del humano.
- **Pendiente.** Push de `dev` y de `azure-apps`; desplegar transfer → api → front. Aviso a `partes`: el mismo fallo de casado en `partes-persistencia` y `partes-front`. Las propuestas ya guardadas no se recalculan (D10). Antes de vincular los recursos `VIAJE`, ver el riesgo de design §9.
- **Desplegada (2026-12-13).** Transfer `r20261213-2013`, api `r20261213-2016` y front `r20261213-2018` (F-084 y F-090 juntas), `Healthy` y 100 % del tráfico, modo real; `azure-apps` `7c977db`.
