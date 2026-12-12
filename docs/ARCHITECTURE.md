<!-- docs/ARCHITECTURE.md -->
# Arquitectura · dedicación (monorepo `porcentajes`)

> Este documento es NORMATIVO: el spec-author diseña contra él y el
> reviewer rechaza lo que lo incumpla. Si no está aquí, no es un requisito.
>
> **Escrito el 2026-08-19 leyendo el código migrado al monorepo y validado
> ese mismo día.** Los dos puntos que quedaban en el aire —el 5 (postventa)
> y el 6 (conflicto)— se cerraron con las decisiones D1 y D2 de F-002, y de
> la segunda salió una regla que el repositorio no tenía: la 7 (capacidad).
> Cada uno lleva su línea de procedencia.

## Qué hace este proyecto

Registra el **porcentaje de dedicación mensual de cada trabajador a cada
obra** y lo lleva a los partes de trabajo de Sigrid. Sustituye a la hoja
`Plantilla_Dedicacion_Ruesma_vXX.xlsx` que Administración mantenía a mano.

Solo entra el personal que en Sigrid cobra **por mes** (código de hora `M*`
en su ficha `reshor`): jefes de obra, encargados, técnicos, administración.
El personal que va por horas se registra en el otro sistema, `partes`, con
sus partes diarios. Los dos escriben en las **mismas tablas** de Sigrid
(`hmo` / `hmores`), cada uno con su propio espacio de `synckey`.

Estado a 2026-08-20: **funciona en local**. El despliegue en Azure está
**escrito y sin ejecutar**: los scripts viven en `infra/` y los ejecuta una
persona (F-008). Qué exponemos y qué consumimos, en
[`docs/INTEGRACION.md`](INTEGRACION.md).

## Decisiones tomadas (2026-08-19)

- **El nombre de dominio es «dedicación».** Los tres servicios se llaman
  `dedicacion-api`, `dedicacion-front` y `dedicacion-transfer`, y la BBDD
  `dedicacion`. Lo que aún diga «porcentajes» dentro del código se alinea en
  su feature.
- **La carpeta del monorepo se queda como `porcentajes`.** Renombrarla no
  aporta nada y rompe rutas y sesiones abiertas. Que el contenedor se llame
  distinto que su contenido es deliberado, no un descuido.
- **La `synckey` se congela en `porcentajes:{asignacion_id}`.** Es un
  identificador funcional que viaja escrito en Sigrid: cambiarlo dejaría
  huérfano lo ya registrado y rompería la idempotencia. No se toca aunque el
  resto del proyecto se llame «dedicación».

## Capas y estructura

Monorepo de tres servicios independientes; cada uno arranca por su
`main.py`, con su `config/` (pydantic-settings sobre su propio `.env`) y su
`requirements.txt`. No hay `.env` ni dependencias en la raíz.

```
navegador
    │
    ▼
services/dedicacion-front   (8080)  SPA Jinja2 + JS vanilla
    │  proxy /api/*  (+ cabecera X-Usuario desde Easy Auth)
    ▼
services/dedicacion-api     (8090)  FastAPI + PostgreSQL `dedicacion`
    │                                  │
    │  HTTP preflight / ejecutar       └──▶ sigrid-api  (LECTURA de maestros)
    ▼
services/dedicacion-transfer (8006) ──────▶ sigrid-api  (ESCRITURA, base `ruesma`)
                                                └──▶ Sigrid (SQL Server on-prem)
```

### `dedicacion-api` — el dueño del dato

Hexagonal estricto:

- `domain/` — entidades (`models.py`), la regla del 100 % (`estados.py`:
  `SIN_CARGA` / `OK` / `FALTA` / `EXCESO`), errores tipados y puertos
  (`ports.py`: `UnitOfWork`, `SigridGateway`).
- `application/` — casos de uso (`use_cases.py`), sincronización de maestros
  (`sync_pipeline.py`, `filtros_maestros.py`) y orquestación del registro
  (`registro_sigrid.py`, que agrupa por obra y llama al transfer).
- `infrastructure/` — `db/` (SQLAlchemy 2, `orm_models.py` como única verdad
  del esquema + `esquema.py`, que deriva de él el DDL del arranque, +
  repositorios),
  `sigrid/` (cliente de `sigrid-api`), `excel/` (export con el modelo de negocio:
  Obras y Postventa agrupadas por trabajador, cada una solo con sus líneas y con el total y el estado de esa parte (sin línea agregada de la otra), y Detalle con todas las líneas, las tres con una columna Comentarios con el de la línea y los de sus vinculados y, en la primera fila de cada trabajador, los de sus cantidades del mes, F-087; y `envio_registro.py`, el libro de lo que se manda a registrar en Sigrid, con las hojas «Incidencias» y «Se envía a registrar», F-088; «Origen de la partida», con los textos de `rotuloOrigen` de `app.js`, y la Parte de cada trabajador, solo la suya, con la regla `parte_de` del transfer, F-089), `transfer/` (cliente HTTP del transfer).
- `interface_adapters/api/` — FastAPI: `routes.py`, `schemas.py`, `deps.py`
  (contenedor de dependencias), `app.py`.

Endpoints bajo `/api/v1`: `health`, `sync` y `sync/preview`, CRUD de
`periodos` (crear/cerrar/reabrir/copiar-anterior; cerrar y reabrir, solo los
autorizados, 403 al resto, [`#regla-cierre`](#regla-cierre)), `cuadrante`
(con `puede_cerrar_periodo` del que pregunta), sustitución
atómica de asignaciones por trabajador, `deshacer` (solo lo propio,
[`#regla-deshacer`](#regla-deshacer)), `completar` (lote «completar al
100 %» en una obra, [`#regla-completar`](#regla-completar)), `export.xlsx`,
`registro/preflight` + `registro/ejecutar` (del mes, de un trabajador con
`trabajador_ide` o de un paquete con `trabajador_ides`, F-078; el botón
general del front registra siempre el paquete, nunca el mes entero),
`registro/enviado.xlsx` (F-088, solo para el front: el Excel de lo que el
modal manda a registrar, con el `pf` y las casillas en el cuerpo; solo lo
pinta, **no escribe ni llama al transfer** ni a Sigrid y solo lee de la base
los nombres del mes),
`incidencias` (catálogo del
desplegable) y, por trabajador, `trabajadores/{ide}/incidencias` (sustituir
las suyas, [`#regla-incidencia`](#regla-incidencia), F-030), `empresas` (las del selector,
con su nombre de Sigrid y si están de baja) y, por línea, `trabajadores/{ide}/
partidas` (catálogo, propuesta y botón preelegido del selector, que calcula
el transfer) y `trabajadores/{ide}/partida` (cambiar la partida elegida),
[`#regla-partida`](#regla-partida), F-050.

Tablas de PostgreSQL: `trabajador`, `obra` (copias sincronizadas de Sigrid,
PK = el `ide` de Sigrid: en `trabajador`, el `res.ide` de su **recurso**,
[`#regla-recurso`](#regla-recurso); en `obra`, el de su ficha, con dos marcas
independientes que pone el sync: `activa`, que su estado no esté excluido, y
`admite_postventa`, que esté en el universo de postventa,
[`#regla-p5`](#regla-p5), F-025; además, una fila por partida VAR, con `ide`
negativo y su obra y partida de registro, [`#regla-var`](#regla-var), y
ninguna obra con 6 o más dígitos seguidos en el código,
[`#regla-seis-digitos`](#regla-seis-digitos), F-039), `empresa` (catálogo `auxemp` de Sigrid, PK =
`numemp`, que es el `con.emp` de las fichas; F-032), `periodo` (año+mes único, `ABIERTO`/`CERRADO`),
`asignacion` (periodo × trabajador × obra × `es_postventa`, `porcentaje` en
0-100 y la partida ELEGIDA, `partida_ide` / `partida_cod` / `partida_res`,
nulas = sin elegida, [`#regla-partida`](#regla-partida)), `tipo_incidencia`
(catálogo `CI*` de `auxhor`, sincronizado) e `incidencia` (periodo ×
trabajador × obra × código × días, con la traza de su registro; no cuenta en
el 100 %, [`#regla-incidencia`](#regla-incidencia)) y `evento`
(auditoría con `snapshot_antes` / `snapshot_despues` en JSONB, que es lo
que permite deshacer multinivel).

### `dedicacion-front` — captura, nada más

FastAPI que sirve `templates/index.html` y hace de proxy hacia la API,
traduciendo `X-MS-CLIENT-PRINCIPAL-NAME` (Easy Auth) a `X-Usuario`. Toda la
interacción vive en `static/js/app.js`: lista de trabajadores, editor con
autocompletado de obra, autoguardado con debounce, atajos de teclado y chips
de filtro por estado. **No decide nada de negocio.**

**Operaciones en las celdas (F-081).** La celda de % de cada línea y las
casillas de cantidad de los vinculados (km y €) admiten operaciones
(`30+10`, `=100/3`, `(8+4)*2`: `+ - * /`, paréntesis, signo y coma o punto
decimal). Se evalúan al confirmar (salir de la celda, Tab o Enter) con un
evaluador propio de `app.js` (`evaluarExpresion`, descenso recursivo, sin
`eval` ni `Function`, tope de 100 caracteres y 20 paréntesis); la celda se
queda con el resultado redondeado a dos decimales y **a la API solo llega el
resultado**, el número de siempre: la operación no se guarda. En el % un
resultado fuera de (0, 100] se avisa y no se aplica; las cantidades las sigue
validando la API. Los días de las incidencias no admiten operaciones.

**Página quieta y cabecera fija (F-070).** La página no se desplaza: la
barra superior, el título con sus botones, el aviso de periodo cerrado y el
buscador con las fichas quedan siempre a la vista, y lo único que se
desplaza es la **zona de trabajadores** (`.panel-tabla`), que ocupa el alto
libre con una columna flexible de CSS (sin medir nada en JS) y lleva dentro
el scroll vertical y el horizontal. La cabecera de la tabla (títulos y
filtros) queda fija en lo alto de la zona y se desplaza en horizontal con sus
columnas; `app.js` publica su alto en `--alto-cabecera-tabla` para que la
fila del cursor o del editor quede siempre debajo de ella. Sin editor, sin
el foco en un campo y sin ventana abierta, AvPág y RePág mueven la zona una
página (su alto visible menos la cabecera) e Inicio y Fin la llevan al
principio y al final, sin mover el cursor. Con la ventana de 800 px de alto o
menos se oculta la línea de atajos y se aprietan los márgenes; si la zona no
llega a 240 px, la página vuelve a desplazarse entera. La ventana
«Registrar en Sigrid» va en tres zonas, como «Sincronizar Sigrid»: título y
detalle del paquete arriba, quietos; en medio, `.zona-registro` con las
obras, avisos, incidencias, rachas, «No coincide» y sobrantes, con las
cabeceras de sus tablas fijas; y el pie con «Cancelar» y «Registrar» abajo.
Al repintarla tras cambiar una partida conserva el desplazamiento. Al pulsar
«Registrar», justo antes de `registro/ejecutar` y sin esperarla, pide
`registro/enviado.xlsx` con lo que tiene la ventana y el navegador descarga
solo el Excel (`registro_sigrid_AAAAMM_empN_AAAAMMDD-HHMMSS.xlsx`) en su
carpeta de descargas, que la página no elige; si falla, un aviso, y el
registro sigue igual (F-088).

### `dedicacion-transfer` — la única pluma

Réplica del patrón validado en `partes-transfer`. Contrato de dos fases:

- `POST /api/registro/preflight` — pasos 1-8: resolver destinos, cargar los
  tipos de hora del recurso que trae cada línea (lo manda la API, el transfer
  no lo elige: [`#regla-recurso`](#regla-recurso)), aplicar las reglas,
  resolver la cuenta analítica de cada línea, elegir el parte del periodo,
  comprobar idempotencia y detectar conflictos
  ([`#regla-analitica`](#regla-analitica)); y decidir la racha de
  cada incidencia ([`#regla-incidencia`](#regla-incidencia)). No escribe
  nada.
- `POST /api/registro/ejecutar` — pasos 9-10: crear los partes que falten
  (`con` + `hmo` con alta protegida, releyendo el periodo), editar en su
  sitio las líneas al 0 % y las pisadas confirmadas e insertar el resto, por
  lotes; nunca borra una línea ([`#regla-cero`](#regla-cero)). Lo que
  inserta va agrupado por persona, junto a lo que esa persona ya tiene en
  el parte o al final, sin mover nada de lo que ya está; en el parte de
  delegación, cada obra nueva va entera al final
  ([`#regla-orden`](#regla-orden), F-079 y F-090).
- `POST /api/partidas/propuesta` — solo lectura: catálogo de la obra con el
  mayor de cada partida y la partida propuesta de cada línea, con la misma
  función que el preflight ([`#regla-partida`](#regla-partida), F-050).

`application/services/reglas_porcentajes.py` concentra las reglas P1-P5;
`application/pipelines/registro_pipeline.py` las orquesta;
`infrastructure/sigrid/sigrid_write_client.py` es lo único que habla con
`sigrid-api` en modo escritura.

## Semántica de dominio imprescindible

> **Esta sección es la ÚNICA fuente normativa de las reglas P1-P5.** El
> README del transfer, los docstrings y las specs **remiten** a las anclas
> `#regla-p1` … `#regla-p5`, `#regla-conflicto`, `#regla-capacidad`,
> `#regla-sin-partida`, `#regla-pruebas`, `#regla-empresa`,
> `#regla-recurso`, `#regla-deshacer`, `#regla-completar`,
> `#regla-analitica`, `#regla-var`, `#regla-seis-digitos`,
> `#regla-partida`, `#regla-cero` y `#regla-incidencia`; no vuelven a
> enunciar la regla con palabras propias. Lo vigila `services/dedicacion-transfer/tests/test_f002_fuente_unica.py`, que
> falla si alguien la reenuncia fuera de aquí.
>
> Todos los puntos están validados. Que la regla esté escrita no autoriza a
> escribir en producción: `OBRA_PRUEBAS_FORZAR` **se queda a `true`**.
>
> **Actualización 2026-10-01:** el humano dio esa autorización expresa y el
> transfer desplegado está en **modo real** (`OBRA_PRUEBAS_FORZAR=false`), con
> lo que sigue abierto a sabiendas: el motivo de abajo (F-017) y los varios
> códigos M* (F-011). Desde F-026 el recurso de cada línea lo manda la API
> ([`#regla-recurso`](#regla-recurso)).
>
> El motivo ya no es que falte verificar contra Sigrid —**T13 y T14 se
> ejecutaron el 2026-08-20** y el sistema escribe de verdad en el ERP—, sino
> el que consta en `progress/sigrid_F-002.md` § «Qué NO queda demostrado»:
> **la imputación a partidas en producción no está validada**. En modo pruebas
> toda línea se desvía a la obra `0404` conservando la partida de su obra de
> origen, así que solo la línea cuya obra original *era* la de pruebas resultó
> representativa. Salir del modo pruebas exige **autorización expresa del
> humano para una acción concreta**.

1. <a id="regla-p1"></a>**Solo recursos mensuales (P1).** Se registra únicamente el recurso que
   tenga un código de hora `M*` (`MENC`, `MCAP`, `MJEFO`…) en `reshor`. Es
   el mismo filtro que aplica la sincronización de empleados de la API, y
   por eso lo que se captura y lo que se registra coinciden. Un recurso sin
   `M*` se omite con motivo; no es un error.
2. <a id="regla-p2"></a>**La línea va al último día del mes (P2).** El parte de Sigrid es por
   obra y mes natural; la fecha (`fec`) de la línea es siempre el último día
   de ese mes, no el día en que se trabajó ni el de captura. Excepción: las
   líneas de incidencia, con la `fec` de su tramo
   ([`#regla-incidencia`](#regla-incidencia)).
3. <a id="regla-p3"></a>**El porcentaje viaja sobre 1 (P3).** En PostgreSQL se guarda 0-100
   (`asignacion.porcentaje`, `Numeric(6,2)`); al transfer se manda **dividido
   entre 100** (40 % → `0.4`). En Sigrid, `can` = ese valor sobre 1, `pre` =
   importe mensual del recurso en `reshor`, `tot = can × pre`. Confundir las
   dos escalas escribe importes 100 veces mayores o menores. Excepción: la
   línea de incidencia no lleva porcentaje, va con `can = 0` y `tot = 0`
   ([`#regla-incidencia`](#regla-incidencia)).
4. **El total de un trabajador debe ser 100 %.** `FALTA` (<100), `EXCESO`
   (>100) y `SIN_CARGA` (sin líneas) son estados visibles, no bloqueos: se
   puede guardar un cuadrante incompleto. La comparación usa una épsilon de
   0,005 (`dedicacion-api/domain/estados.py`) para no pelearse con los
   decimales.

   **Esa épsilon no está sola.** `dedicacion-transfer` usa la misma,
   convertida a la escala 0-1 de Sigrid (0,00005), para decidir si una
   jornada se pasa del 100 % en un parte:
   [`#regla-capacidad`](#regla-capacidad). Quien cambie una tiene que
   cambiar la otra, o el front dará por `OK` cuadrantes que el transfer
   marcará como sobrecarga.
5. <a id="regla-p5"></a>**Postventa es una obra, no una marca (P5).** Una asignación con
   `es_postventa` no se escribe en su obra: se escribe en la obra de
   postventa que declare `POSTVENTA_OBRA_COD` (el valor vive en el `.env`,
   no aquí), imputando a una **partida hoja activa** del presupuesto de esa
   obra: la que corresponde a la **obra original**. Por eso la clave única
   de `asignacion` incluye `es_postventa`: un trabajador puede tener la
   misma obra dos veces, una normal y otra de postventa.

   Tres precisiones que deciden qué se escribe:

   - **Partida hoja, nunca un capítulo.** El destino (`hmores.paride`) es
     siempre una hoja del árbol del presupuesto y activa (`tipdes = 0`). Es
     el mismo universo que ofrece el selector de
     [`#regla-partida`](#regla-partida): la de su obra y la elegida **no
     pueden apuntar a sitios distintos**.
   - **El casado corre en el sync, no al registrar** (F-074, D2). El
     universo de abajo devuelve, de cada obra que casa, su partida (`ide`,
     `cod`, `res`) y, de las que no, el motivo; la api la guarda en la obra
     (`obra.postventa_partida_*`, `postventa_motivo`) con la misma llamada
     del sync. La línea de postventa sin elegida la enseña como propuesta
     («obra de postventa») y la manda al registro como `propuesta_*`; el
     preflight **no casa**: valida esa partida (o la elegida) **por `ide`**
     contra la obra de postventa, sin leer su presupuesto, y si no vale la
     omite nombrándola (`partida_no_valida`). Sin partida de su obra (no
     casa, o aún sin sync tras desplegar) la línea se omite con su motivo:
     por eso el orden de despliegue es api → sync → transfer → front.
   - **Casado por código, sin escalones ajenos.** En `obrparpar` el código y
     la descripción son campos separados (`cod`, `res`); lo que la pantalla
     de Sigrid enseña junto es la concatenación de los dos. Se compara el
     código de la obra original contra `cod` normalizado (mayúsculas, sin
     espacios ni guiones), **entero**: `0656` y `656` son códigos
     **distintos** y no casan entre sí. Sin coincidencia exacta solo vale la
     partida cuyo código normalizado **empieza por el de la obra seguido
     solo de letras** (`0578` → `0578B`, `0654` → `0654-B`): la más corta y,
     a igualdad, la menor. Nada más: ni el prefijo seguido de otra cosa
     (`CP` → `CP.1`; una obra que en el presupuesto fuera un capítulo, con
     sus hijas), ni el código en la descripción, ni el nombre de la obra,
     que casaban obras con partidas ajenas. Siempre sobre hojas activas y de
     forma **determinista** (el orden en que Sigrid devuelva las filas no
     puede cambiar la partida elegida).
   - **Universo de postventa.** Las obras que admiten `Postv-` son las de la
     empresa de las obras a las que este casado encuentra partida en la
     obra de postventa de **esa misma** empresa. Lo calcula **solo** el
     transfer (`POST /api/postventa/universo`, con las mismas funciones que
     el preflight); la api lo pide en cada sync y lo guarda en
     `obra.admite_postventa`, independiente de `obra.activa` (el filtro de
     estado). Una obra excluida por estado (cerrada, terminada…) que esté en
     el universo **solo se ofrece como `Postv-`**; una abierta fuera de él,
     solo como obra normal. Es la foto del último sync: el preflight sigue
     mandando, y lo ya guardado se queda, marcado como no ofrecible.
   - **Sin casado no se escribe.** La línea se omite con su motivo, visible
     en el preflight. Lo mismo si la obra de postventa no existe en Sigrid.
   - **La obra de postventa es la de la empresa de la petición**: ver
     [`#regla-empresa`](#regla-empresa).

   *Confirmado por Pablo Gris (responsable del proyecto) el 2026-08-19 ·
   verificado contra Sigrid, ver `progress/sigrid_F-002.md`* (lectura del
   presupuesto completo de la obra de postventa: 225 hojas, 23 capítulos, y
   las **86** partidas de obra, todas hojas, **82 colgando de `CD` y cuatro
   sueltas en la raíz** — `656`, `664`, `680` y `693`, duplicados sin el cero
   inicial que Administración debería limpiar; ver F-014).
   *El casado sin escalones ajenos y el universo los decidió el responsable
   del proyecto el 2026-10-01 (F-025, D2 = B y D4: un único universo, el de
   la empresa de las obras) y el 2026-10-03 (D8 = A: la obra-capítulo queda
   fuera), `specs/F-025-obras-postventa-postv2/requirements.md`.*
6. <a id="regla-p4"></a><a id="regla-conflicto"></a>**Identidad de la línea e idempotencia (P4 · Regla A).**
   `synckey = "porcentajes:{asignacion_id}"` (no se cruza con los partes
   diarios, que usan otro prefijo): reejecutar no duplica. Excepción: las
   líneas de incidencia tienen su propia identidad y no son pisado, ni
   sobrecarga, ni sin partida ([`#regla-incidencia`](#regla-incidencia)).

   Dos líneas del parte son **la misma línea** si, y solo si, coinciden los
   **cuatro** campos: recurso, mes, código de hora y **partida**. En la obra
   normal y en la de postventa, con el mismo criterio. Consecuencias:

   - Una línea `M*` previa del recurso con **otra partida** es una línea
     legítima distinta: no es conflicto y **no se toca**. Un mismo
     trabajador puede tener varias líneas en el mismo parte repartidas
     entre partidas — cuánto puede sumar entre todas lo dice
     [`#regla-capacidad`](#regla-capacidad).
   - Cuando los cuatro campos sí coinciden es **conflicto**, aunque la línea
     previa esté en **otro día** del mes: hay que confirmar el pisado, que
     la **edita en su sitio** (nunca la borra,
     [`#regla-cero`](#regla-cero)) y de paso corrige la fecha. Una línea
     `M*` al 0 % del recurso no es conflicto: se edita sin confirmar.
   - Una línea que lleve una `synckey` de la ejecución en curso no choca:
     lo que escribimos nosotros no compite con nosotros mismos.
   - Hay un tercer caso que también se confirma antes de escribir y que no
     mira lo que ya hay en el parte, sino dónde se imputa lo que vamos a
     escribir: [`#regla-sin-partida`](#regla-sin-partida).
   - **Alcance: todos los partes del periodo** de la obra destino, no solo
     el que recibe las líneas (F-037). Una `synckey` nuestra en cualquiera
     de ellos, también cerrado, es «ya registrada». Si la línea que choca
     está en un parte **cerrado**, la nuestra se **omite** con motivo
     `parte_cerrado` (y prevalece sobre un choque En registro): en un
     cerrado no se escribe ni se edita. Si está en uno En registro, es el
     conflicto de siempre, con el código del parte donde vive. Ver
     [`#regla-analitica`](#regla-analitica).

   El criterio de choque y la clave del conflicto salen de **una sola
   función**, `application/services/reglas_porcentajes.campos_identidad`:
   ahí y en ningún otro sitio se decide qué es «la misma línea».

   *Confirmado por Pablo Gris (responsable del proyecto) el 2026-08-19 ·
   decisión D2, `specs/F-002-reglas-postventa-conflicto/requirements.md` §2.*
   Ninguna de las dos versiones que el repositorio enfrentaba era la buena:
   la vieja P4 se parte en dos reglas, esta (identidad) y la siguiente
   (capacidad).
7. <a id="regla-capacidad"></a>**La jornada de un trabajador en un parte no pasa de 1 (Regla B).**
   Por trabajador y parte, la suma de `can` de sus líneas `M*` no puede
   pasar de **1** (el 100 % de la persona). Cuentan **todas** las líneas
   cuyo código de hora empiece por `M`, sea cual sea el código concreto: el
   límite es la jornada, no el concepto.

   - **Qué entra en la suma:** las líneas `M*` que ya están en el parte y no
     se van a pisar ni son de la ejecución en curso, más las que se van a
     escribir. Se calcula **suponiendo que todos los pisados propuestos se
     confirman**, que es la única hipótesis segura: cualquier otra
     combinación escribe estrictamente menos.
   - **Tolerancia 0,00005.** Es la épsilon del punto 4 (0,005 sobre escala
     0-100) convertida a la escala 0-1 de Sigrid. **Las dos son la misma**:
     un cuadrante que la API da por `OK` no puede convertirse aquí en una
     sobrecarga. Cambiar una obliga a cambiar la otra.
   - **Al pasarse se avisa, no se decide.** El preflight devuelve un
     conflicto de **sobrecarga**, con las cifras que lo justifican; sin
     confirmación **no se escribe** ninguna de las líneas que lo provocan, y
     quedan listadas como omitidas con su motivo. Confirmar una sobrecarga
     escribe **y no borra nada**.
   - **Alcance: los partes del periodo de una obra.** Suma las líneas `M*`
     del trabajador en **todos** los partes de esa obra y mes, cerrados
     incluidos (F-037, [`#regla-analitica`](#regla-analitica)): un
     complementario no es una jornada nueva. El 100 % del trabajador entre
     **todas** sus obras es otra regla, la del punto 4, y vive en
     `dedicacion-api`. Esta solo ve la obra que tiene delante, y por eso
     tampoco detecta sobrecargas previas en las que no participa.
   - **Recursos vinculados:** sus líneas no suman a la jornada del
     trabajador; cada vinculado tiene su propia capacidad, por su hora
     ([`#regla-vinculado`](#regla-vinculado)).
   - **Sobrantes:** una línea del parte en una obra que la plataforma no
     tiene suma como cualquier otra hasta que se pone a 0
     ([`#regla-obra-cero`](#regla-obra-cero)).

   *Confirmado por Pablo Gris (responsable del proyecto) el 2026-08-19 ·
   decisión D2, `specs/F-002-reglas-postventa-conflicto/requirements.md` §2.*
8. <a id="regla-sin-partida"></a>**Una línea sin partida no se escribe en silencio (Regla C).**
   En la obra normal, si la línea llega al registro sin partida **definida**
   (ni elegida ni propuesta guardada: «buscando partida…», «sin calcular» o
   «no encuentra partida» en la celda; F-074, D7-D8), se escribiría con
   `hmores.paride = 0`: colgada de la obra, sin imputar a ninguna partida
   del presupuesto. El registro **no la busca**: eso **no se escribe sin
   confirmación explícita**.

   - **Al no casar se avisa, no se decide.** El preflight devuelve un
     conflicto de **sin partida**, uno por línea. Sin confirmación **no se
     escribe**, y la línea queda listada como **omitida** con su motivo.
     Confirmarla la escribe con `paride = 0` —el comportamiento anterior— y
     **no borra nada**.
   - **La decisión es por LÍNEA.** A diferencia de la sobrecarga, que es
     propiedad del conjunto de líneas del trabajador, que falte la partida
     lo es de una línea concreta. Confirmar una no puede arrastrar a otra
     que el humano no ha mirado.
   - **Los tres avisos se enseñan a la vez y en orden**: sin partida,
     pisado, sobrecarga. Una misma línea puede caer en varios, y cada uno se
     confirma por separado, porque cada uno es una decisión distinta. El
     orden no es estético: cada aviso **da por hecho** el anterior (la
     identidad del pisado usa el `paride` de la línea, y la suma de la
     sobrecarga incluye su `can`). Retenida por varios, la línea sale **una
     sola vez** en `omitidas`, con el motivo del primero.
   - **Alcance: la obra normal.** La **postventa** no llega hasta aquí: sin
     la partida de su obra no tiene destino posible en un presupuesto ajeno
     al de su obra, así que [`#regla-p5`](#regla-p5) la **omite** y no hay
     nada que confirmar. En la obra normal sí hay destino —la propia obra— y lo único
     que falta es la partida del presupuesto: por eso se puede escribir, y
     por eso se pregunta. La partida **no** es la cuenta analítica de la
     línea: esa sale del recurso
     ([`#regla-analitica`](#regla-analitica)).
   - **La elección alternativa sigue existiendo:** el modal ofrece el
     selector de [`#regla-partida`](#regla-partida) en cada línea (y en la
     omitida porque su partida no vale). Confirmar «sin partida» es lo que
     se hace cuando ninguna vale, no el único camino.
   - **Un delegado sin partida definida** pasa por este mismo aviso, también
     en postventa; confirmado, va sin partida a su parte de delegación
     ([`#regla-delegacion`](#regla-delegacion)).

   *Confirmado por Pablo Gris (responsable del proyecto) el 2026-08-20 ·
   preflight real del periodo 2026-07*, donde una jefa de obra iba a
   escribirse con 2.132,28 € (`can = 0,385`) colgados de la obra sin partida,
   con un aviso informativo que no retenía nada y que nadie tenía que
   atender.
9. <a id="regla-pruebas"></a>**Modo pruebas por defecto.** `OBRA_PRUEBAS_FORZAR=true` desvía TODA
   escritura a la obra `0404` con la marca `PRUEBA-PORC` en `tex`. La
   partida de postventa se sigue resolviendo contra la obra de postventa
   real, para que la prueba valide el casado. La obra de pruebas se busca en
   la empresa de la petición: ver [`#regla-empresa`](#regla-empresa).
10. **`ide` reservado a mano.** Las líneas se insertan con `MAX(ide)+1` bajo
    `UPDLOCK, HOLDLOCK`: el transfer va a **una sola instancia**. Dos
    procesos escribiendo a la vez se pisan los `ide`.
11. **Trampas de Sigrid heredadas de partes.** Lotes de 15 sentencias como
    máximo; solo base `ruesma`; `tex` es TEXT, hay que comparar con
    `CAST(tex AS NVARCHAR(200)) = ?`; el parte se localiza por `cod` **y**
    `tip`; tras crear la cabecera hay que releer su `ide` antes de insertar
    líneas.
12. <a id="regla-empresa"></a>**La obra se busca por código y empresa.** El código de una obra
    solo es único **dentro de su empresa** (`con.emp`): la misma obra puede
    tener ficha en Construcciones Ruesma y en Porsan, y quedarse con «la
    primera» que devuelve Sigrid es imputar a la empresa equivocada. Por eso:

    - **La empresa viaja en cada línea** del contrato API → transfer
      (`empresa`, entero > 0). La pone `dedicacion-api` y es **la empresa
      de las obras**, sea cual sea la elegida en el selector: los
      trabajadores son de varias empresas, pero las obras, **postventa
      incluida**, son siempre de una sola, la del ajuste
      `EMPRESA_IMPUTACION` (hoy la 1, Construcciones Ruesma). Ese ajuste es
      además la **empresa por defecto** del selector: la que sale elegida al
      entrar y la que se usa si una petición no trae empresa. El transfer
      **no tiene empresa por defecto**.
    - **El selector filtra trabajadores.** Con la empresa E elegida
      (parámetro `empresa` de cada ruta del periodo), un trabajador con
      empresa se ve solo en la suya; uno sin empresa (filas desactivadas
      antes de F-023), solo en la por defecto, tenga las líneas que tenga.
      Las obras ofrecidas son las de la empresa de las obras con cualquier
      E, nunca sus fichas en otras empresas; una obra sin empresa no se
      ofrece. Cada trabajador visible lleva **todas** sus líneas; las de una
      obra que no es de la empresa de las obras cuentan para su 100 % y
      salen marcadas, con cualquier E. Resumen, copia del mes y export
      cuentan solo los visibles en E. Una persona con recursos en dos
      empresas tiene una fila en cada una, cada recurso con su propio 100 %
      ([`#regla-recurso`](#regla-recurso)).
    - **Se registra en la empresa de las obras.** Al registrar, la API manda
      solo las líneas de los trabajadores visibles en E, todas con `empresa`
      = la empresa de las obras; las de una obra de otra empresa se mandan
      igual para que su omisión quede trazada en la asignación.
    - **Sin empresa, la línea no se escribe**: se omite con su motivo y el
      resto de la petición sigue. Si ninguna línea la trae, no se lee
      ninguna obra.
    - **Una petición es de una sola empresa**, porque es una obra. Líneas
      con dos empresas distintas se rechazan enteras (HTTP 422), sin leer
      nada en Sigrid.
    - **Toda obra se busca con código y empresa**: la de origen (cuando no
      llega por `ide`), la de pruebas ([`#regla-pruebas`](#regla-pruebas))
      y la de postventa ([`#regla-p5`](#regla-p5)). Sin ficha en esa
      empresa es «no encontrada»; con más de una, obra ambigua. **Nunca se
      elige la primera.** Sin obra de postventa en la empresa, se omiten
      solo las líneas de postventa; sin obra de pruebas, no se escribe
      nada.
    - **Obra de otra empresa, líneas omitidas.** La obra de origen se
      comprueba en modo normal **y** en modo pruebas: si su empresa no es la
      de sus líneas, todas se omiten con un motivo que nombra la obra y las
      dos empresas, y no se escribe nada. En ese corte, `obra_destino` y
      `obra_origen` publican la obra de origen **resuelta en Sigrid, con su
      empresa**; en el corte por línea sin empresa no hay obra resuelta y
      sale la de entrada.
    - **El parte hereda la empresa de su obra**: la cabecera (`con.emp`) de
      un parte nuevo es la de la obra destino.

    *Decidido por Pablo Gris (responsable del proyecto) el 2026-09-29 ·
    F-022, decisiones D1-D4 de
    `specs/F-022-transfer-obra-por-empresa/requirements.md`.* *Selector,
    visibilidad y empresa elegida: decidido por Pablo Gris el 2026-10-01 ·
    F-024, decisiones D1-D7 de
    `specs/F-024-selector-empresa/requirements.md`.* *Nombre de cada
    empresa del selector: el de Sigrid (`auxemp.res`), que trae el sync;
    «Empresa N» solo si no está en la tabla `empresa`. Una empresa de baja
    o desactivada con trabajadores activos sale marcada «(de baja)», nunca
    oculta: decidido por Pablo Gris el 2026-10-01 · F-032.* *Obras siempre
    de la empresa de las obras, selector que filtra solo trabajadores y
    línea con la empresa de las obras: decidido por Pablo Gris el
    2026-10-01 · F-034, decisiones D1-D5 de
    `specs/F-034-obras-siempre-ruesma/requirements.md`.*
13. <a id="regla-recurso"></a>**El trabajador es el recurso.** El maestro de
    trabajadores parte de los **recursos** de Sigrid, no de las fichas de
    empleado, y el recurso que se escribe en el parte es el del trabajador:

    - **Quién entra:** los recursos persona (`res.cla = 1`) con código de
      hora mensual `M*` ([`#regla-p1`](#regla-p1)), de todas las empresas.
      **Una fila por recurso**: la clave del trabajador en `dedicacion` es el
      `res.ide`, y `cod`, `nombre` y empresa (`con.emp`) son los del concepto
      del recurso.
    - **La ficha de empleado es opcional.** Se une por `res.conide`
      («Empleado asociado») y solo aporta el DNI y la baja laboral, que es
      informativa. Un recurso sin ficha entra igual.
    - **Varios recursos de una persona no se funden nunca.** Cada uno es un
      trabajador, en su empresa y con su propio 100 %. Si dos de la misma
      empresa comparten documento (el DNI de la ficha o, sin él, `res.cif`),
      el preview lo avisa en `empleados.posible_misma_persona`; por nombre,
      nunca (homónimos).
    - **Vigencia por mes.** La baja del recurso es `con.fecbaj` (`AAAAMMDD`,
      0 = sin baja). Un trabajador cuenta en el mes M si está activo y no
      tiene baja o la tiene el día 1 de M o después: **dado de baja en el
      mes, sigue accesible ese mes**. Una sola función,
      `dedicacion-api/domain/vigencia.vigente_en`. Cuadrante, resumen, copia
      del mes y export enseñan el `activo` de ese mes; uno no vigente solo
      aparece si tiene líneas en él.
    - **Ventana de bajas del sync.** El sync conserva los recursos con baja
      desde el primer día del más antiguo entre el mes anterior al del sync y
      cada periodo `ABIERTO`; los de baja anterior se excluyen y el preview
      los cuenta y publica la ventana (`empleados.ventana_baja`). Un periodo
      antiguo abierto después del último sync no tiene sus bajas hasta el
      siguiente: **tras abrir un periodo antiguo, sincronizar**.
    - **La API manda el recurso; el transfer no lo elige.** Cada línea del
      registro lleva `recurso_ide` = el `ide` del trabajador. El transfer lo
      usa tal cual: no consulta `res.conide`, no elige entre recursos y no
      exige que la empresa del recurso sea la de la línea (un trabajador de
      la 18 imputa a obras de la 1, [`#regla-empresa`](#regla-empresa)). Una
      línea sin `recurso_ide` se omite «sin recurso». Las de un trabajador
      no vigente en el mes **no se mandan ni se trazan**: preflight y
      ejecutar devuelven sus `registro_id` en `no_vigentes`.

    *Decidido por Pablo Gris (responsable del proyecto) el 2026-10-01 («no
    debe buscar por empleado sino por recurso») y el 2026-10-02 (D1-D7) ·
    F-026, `specs/F-026-recursos-sin-ficha-empleado/requirements.md`.*
14. <a id="regla-deshacer"></a>**Cada uno deshace solo lo suyo.** Deshacer
    devuelve la fila **entera** del trabajador al `snapshot_antes` de su
    último evento pendiente (no deshecho) del periodo; el autor del evento
    es el usuario que llega en `X-Usuario` (Easy Auth, vía el front).
    Un evento `IMPORTES` (F-069) devuelve solo las cantidades y
    comentarios de sus vinculados a su foto, sin tocar los %; copiar el
    mes deja uno tras el `COPIA`: deshacer dos veces deshace la copia
    entera ([`#regla-vinculado`](#regla-vinculado)).

    - **Solo se deshace si ese último evento es del usuario que lo pide.**
      Si es de otro, la API responde **409** —como «nada que deshacer»—
      con el motivo, que nombra al autor, y no toca nada. Nunca se deshace
      un evento que no sea el último: si después de mi cambio hay uno de
      otro, ya no puedo deshacer el mío (deshacerlo borraría en silencio el
      suyo); vuelvo a poder cuando él deshace el suyo.
    - **`puede_deshacer`** del cuadrante y de la fila que devuelven guardar,
      deshacer y copiar trabajador es esa misma regla para quien pregunta:
      el último pendiente de cada trabajador sale en SQL (`max(id)` de los no
      deshechos del periodo), no «tiene algo pendiente mío».
    - **Los usuarios se comparan sin mayúsculas ni espacios en los
      extremos.** Una sola función: `dedicacion-api/domain/deshacer.py`. El
      front no decide: el botón sigue a `puede_deshacer` y `Ctrl+Z` pregunta
      a la API, que enseña su motivo.

    *Decidido por Pablo Gris el 2026-10-04 (decisión A) · F-027, criterios
    `acceptance` en `harness/features.json`.*
15. <a id="regla-completar"></a>**Completar al 100 % en una obra, por
    lote.** `POST /api/v1/periodos/{a}/{m}/completar` recibe los
    trabajadores, la obra destino y su modo (normal o `Postv-`), y a cada
    uno le pone **lo que le falta**: 100 menos el total de **todas** sus
    líneas, a centésimas (la escala de la columna; el total queda en
    100,00).

    - **Dónde.** En la línea del trabajador con la misma clave (obra,
      `es_postventa`), sumándolo; si no la tiene, en una línea nueva. Sus
      demás líneas no cambian. `Postv-X` y X son líneas distintas
      ([`#regla-p5`](#regla-p5)): completar en una nunca suma a la otra.
    - **A quién no.** Al que ya está en `OK` o en `EXCESO` según la misma
      regla del 100 % del cuadrante (`calcular_estado` y su épsilon: no hay
      otro criterio de «al 100 %»), ni se le resta; al no vigente en el mes
      ([`#regla-recurso`](#regla-recurso)); al que no es visible en la
      empresa elegida ([`#regla-empresa`](#regla-empresa)). Cada uno sale
      con su resultado y el lote sigue con los demás.
    - **Todo o nada.** Periodo inexistente (404) o `CERRADO` (409), y obra
      que no existe, no es de la empresa de las obras o no se ofrece en ese
      modo (`Linea.ofrecible`) (422): no se toca a nadie. Es una sola
      transacción.
    - **Deshacer.** Cada trabajador cambiado deja **un** evento
      `COMPLETAR` con su `X-Usuario`, que se deshace trabajador a
      trabajador como cualquier otro ([`#regla-deshacer`](#regla-deshacer)).
    - **No registra en Sigrid** ni llama al transfer: registrar sigue
      siendo el botón de siempre. El front solo manda quiénes y el destino
      (sin porcentajes): la cifra la pone la API, `domain/estados.py`
      (`completar_hasta_100`).

    *Decidido por Pablo Gris el 2026-09-29 (completar con el cálculo en la
    API, por lote) y el 2026-10-05 (D1-D6, las seis A) · F-029,
    `specs/F-029-seleccion-multiple-completar-100/requirements.md`.*
16. <a id="regla-analitica"></a>**La línea lleva su cuenta analítica y va
    a un parte En registro.** Es la regla de `partes` (su F-021 y su F-031),
    **la misma** porque los dos servicios escriben en el mismo parte de
    Sigrid: `estado_parte.py` y `cuenta_analitica.py` del transfer son
    **copia literal** de los de `partes` (lista cerrada de `CLAUDE.md`,
    vigilada por `tests/test_f037_copias_partes.py`).

    - **El asiento lo hace Sigrid, no el transfer.** Administración pulsa
      «Contabiliza parte…»: Sigrid genera un asiento analítico (`ANA`,
      `con.tip = 32`) por parte, con debe a la cuenta de cada línea
      (`hmores.caaide`) y haber a la contrapartida del recurso
      (`res.caaconide`), y deja el parte en Imputado. El 6XX es de la
      nómina. El transfer **solo rellena `hmores.caaide`**: no escribe
      asientos (`asi`, `asa`, `apu`, `apa`), no cambia `con.est` ni toca el
      `con`/`hmo` de un parte existente.
    - **De dónde sale la cuenta.** La **subcuenta** (el texto tras el primer
      punto del código) de `reshor.caaide` del recurso para el tipo de hora
      que se escribe; si no da, la de su tipo por defecto (`res.horide`); si
      tampoco, la de la cuenta de la **partida** de la línea, solo si es de
      coste (empieza por `CI` o `CD`; nunca `CP` ni `INGR`), con una nota.
      La cuenta es la **única** `caa` del centro de la obra destino, de su
      empresa, con esa subcuenta (en pruebas, la de `0404`; en postventa, la
      de la obra de postventa). `hmores.cenide` sigue siendo ese centro.
    - **Sin cuenta se escribe igual.** Sin subcuenta, `caaide = 0` sin
      aviso; con la obra sin esa cuenta o con varias, `caaide = 0` y un
      aviso. **Nunca se elige la primera.** Los avisos no retienen la línea.
    - **El parte del periodo.** Se leen **todos** los partes de la obra y
      el mes con su estado. Cerrado es todo lo que no está En registro
      (Cerrado, Imputado u otro). Las líneas van al En registro de **mayor
      `ide`**, aunque haya cerrados de `ide` mayor; si no hay ninguno, a uno
      nuevo, **complementario** si el periodo tiene cerrados, con
      descripción `Parte <obra>` como los de Administración. Se reutiliza el
      que haya creado `partes`.
    - **Alta protegida.** El parte nuevo se crea en una transacción que solo
      inserta si su código `PT<AA>/NNNNN` (correlativo **por empresa**) está
      libre y el periodo no tiene ya uno En registro; el `hmo` se cuelga por
      código, tipo y empresa. Se relee el periodo: si hay uno En registro,
      sea el nuestro o el de `partes`, se usa; si no, **un** reintento con
      otro código y, si tampoco, la petición falla sin insertar líneas.
    - **Duplicados y conflictos** contra todos los partes del periodo:
      [`#regla-conflicto`](#regla-conflicto) y
      [`#regla-capacidad`](#regla-capacidad). En un parte cerrado **nunca**
      se inserta ni se edita.
    - **Lecturas.** Partidas y cuentas de centro, una vez por petición;
      partes y líneas, por periodo. Si una falla o viene `truncated`, la
      petición falla sin escribir nada.
    - **El delegado** no va al parte del periodo de su obra sino al de
      delegación del año, y ese parte no lo elige nadie más:
      [`#regla-delegacion`](#regla-delegacion).
    - **Deshacer y corregir.** En un parte En registro, como hasta ahora
      (`limpiar`; pisado confirmado o línea al 0 %: la línea editada lleva su
      cuenta, [`#regla-cero`](#regla-cero)). En uno
      cerrado **no se borra nada**: lo ajusta Administración (anula el `ANA`
      o hace el complementario), y lo heredará F-033. Una línea ya
      registrada no se reescribe ni se le rellena la cuenta.

    *Decidido por Pablo Gris el 2026-10-05 (rellenar `caaide`, la regla de
    `partes`, complementario) y el 2026-10-06 (D8-D18) · F-037,
    `specs/F-037-asiento-analitico-obra/requirements.md`.*
17. <a id="regla-var"></a>**Obras varias: sus partidas se ofrecen como obras
    propias.** La obra del ajuste `VAR_OBRA_COD` del transfer (el valor vive
    en el `.env`, no aquí) agrupa en su presupuesto obras pequeñas, una por
    partida. Se trabaja con esas partidas, no con la obra.

    - **Partida VAR.** Hoja activa del presupuesto de la obra VAR de la
      empresa de las obras cuyo **número inicial** (los dígitos con que
      empieza el código) es mayor o igual que `VAR_PARTIDA_DESDE` (29 hoy):
      `29`, `30`, `100`, `029`, `29.1` y `29A` entran; `28`, `05`,
      `CI.1.1`, un capítulo o una partida de baja, no. La obra VAR de otra
      empresa no cuenta.
    - **El universo, solo en el transfer.** `POST /api/var/universo` (una
      empresa → la obra VAR y sus partidas VAR por `ide`) y la validación
      del preflight usan **las mismas** funciones (`universo_var.py`): una
      partida está en el universo si y solo si el preflight acepta una
      línea imputada a ella. Sin obra VAR en la empresa, con la obra
      ambigua o sin `VAR_OBRA_COD`: universo vacío con su motivo.
    - **La entrada, en la api.** Cada sync y cada preview piden el universo
      **una vez**, con la empresa de las obras, y guardan cada partida como
      una fila propia de `obra`: `ide` = −(`ide` de la partida), código
      `<obra VAR>-<partida>` (`VAR-29`), la descripción de la partida,
      activa, sin postventa y con `registro_obra_ide`, `registro_obra_cod`
      y `registro_paride` (obra y partida de Sigrid donde se registra; a
      `NULL` en las obras normales). La partida que sale del universo deja
      su entrada inactiva; no se borra nada. Si el transfer no da el
      universo, sync y preview fallan enteros con 502, sin persistir nada.
    - **La obra VAR no se ofrece como obra normal**, sea cual sea su
      estado: nadie imputa a sus partidas `CI.*`. Las líneas ya guardadas
      en ella o en una entrada retirada se conservan, no ofrecibles, como en
      [`#regla-p5`](#regla-p5), y se registran como hoy.
    - **Registro.** Las líneas de una entrada viajan en la petición de su
      obra de registro, junto a las demás de esa obra, con `var_paride` y
      sin `paride` manual. El transfer las imputa a esa partida, fija
      (`partida_metodo = "var"`; el front la pinta sin desplegable), si y
      solo si está en el universo VAR de la empresa de la línea y la obra
      de la petición es la obra VAR; si no, o si la línea es de postventa,
      la omite con un motivo que nombra la partida o la obra **por su
      código** (F-054 R47: el del presupuesto VAR, si no el `partida_cod`
      que la api saca del código de la entrada, si no el `ide`), sin aviso
      de «sin partida». Lo demás, como cualquier línea: modo pruebas
      ([`#regla-pruebas`](#regla-pruebas)), cuenta del centro de la obra
      destino ([`#regla-analitica`](#regla-analitica)), parte del periodo,
      `synckey`, identidad con su partida
      ([`#regla-conflicto`](#regla-conflicto)) y capacidad
      ([`#regla-capacidad`](#regla-capacidad)).
    - **Para el cuadrante, Completar, las copias y el Excel** una entrada es
      una obra normal, sin modo postventa.

    *Decidido por Pablo Gris el 2026-10-06 (D1, D2, D3, D5 y D6 = A) ·
    F-039, `specs/F-039-obras-var-y-seis-digitos/requirements.md`.*
18. <a id="regla-seis-digitos"></a>**Fuera las obras con 6 o más dígitos
    seguidos en el código.** En el sync y en el preview, antes de pedir
    ningún universo, se descarta toda obra cuyo código **contenga** N o más
    dígitos seguidos, lleve o no letras o sufijo (`150414`, `0902051`,
    `090205A`, `150301-1` caen; `12345` y `VAR`, no), con N =
    `sync.obras.digitos_seguidos_excluidos` de `config.yaml` (6; 0 = sin
    filtro).

    - La descartada no va al universo de postventa ni se guarda; si ya
      estaba en la base, queda con `activa` y `admite_postventa` a `false`.
      Sus líneas ya guardadas se conservan, no ofrecibles, y se registran
      como hoy.
    - El preview publica cuántas caen y una muestra de sus códigos.
    - Sin excepciones: un código así que se adjudique tampoco saldrá.

    *Decidido por Pablo Gris el 2026-10-06 (D4: «si tienen 6 números
    seguidos también ignóralas»; D5 = A) · F-039,
    `specs/F-039-obras-var-y-seis-digitos/requirements.md`.*
19. <a id="regla-partida"></a>**La partida de cada línea: la elegida o la
    propuesta.** Cada línea del cuadrante (obra + modo) puede llevar una
    partida **elegida** en el cuadrante o en el modal de registro; si no la
    lleva, se registra con la **propuesta** que enseña su celda. Lo que se
    ve es lo que se registra: el registro **no propone ni casa** (F-074).

    - **La propuesta, solo en el transfer y solo en segundo plano** (una
      línea de obra normal sin elegida: la cola del mes y el selector, nunca
      el preflight), la del primer paso que dé una, en este orden: (1) **parte
      anterior**: el mes más reciente con líneas `M*` del recurso en un
      parte de trabajo de **esa obra**, del periodo del cuadrante (incluido)
      hacia atrás hasta `PROPUESTA_MESES_ATRAS` meses: gana la partida de
      la **última** línea con `can` > 0 (el mes más reciente; en él, la
      `fec` más reciente y, a igual `fec`, la última escrita); si ya no es
      hoja activa, este paso no propone (F-084, D11); (2) el
      **casamiento** por nombre y categoría (`resolver_normal`);
      (3) **último parte**: el mes más reciente del recurso en **otra**
      obra, trasladado a esta por código **y** descripción iguales. En (3)
      gana la partida (el par código-descripción) con más `can` sumado en
      ese mes; un empate, o un traslado a cero o a varias hojas, hace que
      ese paso no proponga, nunca «la primera». El orden de las filas no
      cambia nada.
    - **El orden (1) parte anterior → (2) casamiento → (3) último parte**
      es de F-055 (D10, 2026-10-14); en F-050 el último parte iba antes que
      el casamiento. El casamiento da algo casi siempre que haya categoría
      (basta un token de la categoría parecido al rol de alguna hoja), así
      que el último parte **solo actúa cuando el casamiento no da nada**.
    - **El casamiento** (F-084). El nombre del trabajador se compara solo
      con la descripción corta de la partida (`res`), nunca con su texto
      largo: primero palabra a palabra, exacto; si así no casa ninguna
      hoja, con la tolerancia fonética. La categoría casa con el rol como
      antes, leyendo `ING`, `ADMVO` y `AYTE` como ingeniero, administrativo
      y ayudante (también para el ámbito: CI o CI+CD). Si empatan hojas de
      descripción distinta, el casamiento no propone y decide el último
      parte; si todas se llaman igual (dos «CAPATAZ», `CI.01.08` y
      `CI.01.08_1`), la de código menor.
    - **Qué líneas cuentan:** las de partes de trabajo (`con.tip` del
      ajuste) con hora `M*`, `paride` ≠ 0 y partida del presupuesto de la
      obra de su parte (no cuentan las escritas en la obra de pruebas). Toda
      propuesta es **hoja activa** del presupuesto de la obra de origen,
      también en modo pruebas. El historial se lee en **una** lectura por
      petición; si falla o viene `truncated`, la petición falla sin proponer
      ni escribir.
    - **La misma función** propone en el selector y en la cola
      (`POST /api/partidas/propuesta(-lote)`); sin propuesta, devuelve por
      qué (`motivos`: sin hojas activas o ningún paso da partida). En
      postventa la propuesta es la partida de su obra, casada en el sync
      ([`#regla-p5`](#regla-p5)); una entrada VAR tiene su partida fija
      ([`#regla-var`](#regla-var)).
    - **La propuesta guardada** (F-055): la api guarda en la asignación
      (`propuesta_*`) la propuesta que le devuelve el transfer para una
      línea de obra normal **sin elegida**, sin evento: al abrir el selector
      (que la reescribe) y **en segundo plano**, que calcula las
      **pendientes** (obra normal, sin partida
      fija, sin elegida ni propuesta) al pedir el cuadrante de un periodo
      ABIERTO, tras un sync con éxito (todos los abiertos) y tras cada
      escritura del cuadrante (guardar la fila, F7, F8, Completar, Copiar
      mes, cambiar la partida y Deshacer; solo las de los trabajadores
      escritos, o de todo el periodo en Copiar mes). El segundo plano nunca
      pisa una elegida ni una propuesta ya guardada; una línea sin propuesta
      posible no se reintenta hasta el próximo sync o un reinicio, y queda
      en una memoria con el **motivo** del transfer. La propuesta **no
      caduca** (salvo la que el registro encuentra no válida, abajo).
    - **La celda Partida** (F-074) enseña lo primero que aplique, con lo
      que marca la api: la elegida; la fija (VAR); la propuesta en cursiva
      con su método; «buscando partida…» (en la cola,
      `propuesta_pendiente`); «no encuentra partida», un aviso con el
      motivo en el título (`propuesta_no_encontrada`, `propuesta_motivo`);
      «sin calcular» con el periodo ABIERTO; «—». Nunca «automática». Lo
      mismo en cada subfila. El filtro «Partida» y el buscador casan con
      ese texto; la opción sin elegida del selector dice «sin elegir · usar
      la propuesta» o «sin elegir · no encuentra partida». Guardar la fila la
      conserva en cada línea que ya existía; copiar el mes, F8 y completar
      no la copian; deshacer no la restaura; cambiar la elegida no la borra.
    - **Al registrar**, la partida **definida**: la elegida viaja como
      `paride` y, sin ella, la propuesta guardada (en postventa, la de su
      obra) como `propuesta_*`. El transfer valida las dos **por `ide`**
      (una lectura por petición: obra, hoja y alta), sin leer presupuesto,
      historial ni cuentas: la que vale se escribe tal cual; la que no vale
      se **omite nombrándola** (`partida_no_valida`), sin proponer otra, y
      el modal ofrece el selector; la api borra esa propuesta guardada (no
      la elegida) para que la cola la recalcule (F-074, D4). Sin partida
      definida, la línea va a [`#regla-sin-partida`](#regla-sin-partida).
    - **La elegida** se guarda en la asignación (api). Guardar la fila
      conserva la de cada línea que ya existía; la nueva entra sin elegida.
      Cambiarla deja un evento `PARTIDA`, que se deshace como cualquier otro
      ([`#regla-deshacer`](#regla-deshacer)); las copias del mes anterior la
      copian. Al registrar viaja como `paride`.
    - **La elegida que ya no vale no se escribe:** si no es hoja activa del
      presupuesto de la obra de origen, la línea se omite con un motivo que
      nombra la partida, sin aviso de «sin partida»; se elige otra.
    - **El mayor** (CD, CI, CP u OTRO) de una partida es el de la **raíz**
      del presupuesto de la que cuelga (`CD`, `CI`/`CI0`, `CP`), no el de su
      propia descripción; si la raíz no lo dice, el de la categoría de la
      hoja. Lo calcula el transfer; el selector solo filtra por él (botones
      Todas · CD · CI · CP) y sale con el de la elegida o, sin ella, el de
      la propuesta (o CI para las categorías de mando).
    - Los catálogos de partidas salen en **orden natural** del código
      (`CI.1.9` antes que `CI.1.10`).
    - **La subfila de un vinculado** usa este mismo selector y guarda su
      elegida y su propuesta aparte; su propuesta es la de
      [`#regla-vinculado`](#regla-vinculado), no la de esta regla. Al
      cambiar la partida del titular, sus subfilas pierden la propuesta y
      salen de la memoria de «sin propuesta» para recalcularse (F-074).
    - **Un delegado** propone y registra la partida de delegación de su
      obra: [`#regla-delegacion`](#regla-delegacion).

    *Decidido por Pablo Gris el 2026-10-09 (D1-D10 = A, el mismo selector
    en el modal y los botones CD · CI · CP) · F-050,
    `specs/F-050-subfilas-partida/requirements.md`. Propuesta guardada,
    validación por `ide` y cálculo en segundo plano: decididos por Pablo
    Gris el 2026-10-13 (D1-D8) y el 2026-10-14 (D9) · F-055. Orden cambiado por
    Pablo Gris el 2026-10-14 (D10: «si pero en reglas hay que cambiar el
    orden, a c b») · F-055, `specs/F-055-preflight-rapido/requirements.md`
    R38. El registro usa la definida y la regla solo corre en segundo
    plano: decidido por Pablo Gris el 2026-11-23 (D1-D8) · F-074,
    `specs/F-074-partida-sin-automatica/requirements.md`. La última línea
    del parte anterior y el casamiento: decididos por Pablo Gris el
    2026-12-03 (D1, D2) y el 2026-12-12 (D3-D14) · F-084,
    `specs/F-084-casado-partida-por-nombre/`.*
20. <a id="regla-cero"></a>**Las líneas del parte se editan, nunca se
    borran.** Al registrar, el transfer no emite ningún `DELETE`: lo que
    antes se borraba e insertaba se **edita en su sitio** (`UPDATE`), y la
    línea conserva su `ide`, su `pos`, su parte, obra, centro y periodo.

    - **Línea al 0 %**: hora `M*` y `can` 0 o nulo. Es **pisable** por una
      acción si es del mismo recurso, está en un parte **En registro** del
      periodo de la obra destino, su `synckey` no es de esta ejecución y, en
      postventa, tiene la partida de la acción; en la obra normal vale
      cualquier hora `M*` y cualquier partida. Son las que deja
      Administración al copiar el parte del mes anterior.
    - **Sin confirmar.** Cada acción sin choque edita **como mucho una**
      pisable libre de su recurso (la de su partida; si no, la de su hora;
      si no, la de menor `ide`; acciones por `registro_id`). El preflight lo
      dice en la acción (`linea_cero`) y en su aviso, con cuántas pisables
      del recurso se quedan a 0. Una pisable no es choque, no sale en ningún
      contexto y no suma a la capacidad. Sin pisable libre, se inserta.
    - **El pisado** ([`#regla-conflicto`](#regla-conflicto)) se sigue
      confirmando. Confirmado, cada registro edita un choque (el de menor
      `ide`, por `registro_id`, `edita_ide`) y los choques que sobran **se
      ponen a 0** (`can` y `tot`, nada más; `a_cero_ides`).
    - **Qué se escribe.** `can`, `pre`, `tot`, hora, partida, cuenta
      analítica y `fec`, con los valores y redondeos de una inserción. La
      `synckey` vacía (Administración) o nuestra de otra asignación pasa a
      ser la de esta; la de **otro sistema** (`partes:…`) no se cambia
      nunca. `tex`: la marca de pruebas en modo pruebas
      ([`#regla-pruebas`](#regla-pruebas)); en real, el que tenía.
    - **Guarda.** Justo antes de escribir se releen (una lectura) las líneas
      que se van a tocar: la que ya no cumple su condición no se toca y su
      acción (o el pisado entero) sale en `omitidas` pidiendo volver a
      registrar. Cada `UPDATE` solo cambia la fila si sigue siendo del
      recurso, `M*`, con el `can` y la `synckey` leídos, sin enlaces con
      otros documentos de Sigrid y en un parte En registro. Tras escribir se
      relee: la editada que no tiene lo escrito va a `omitidas`; nunca se
      inserta en su lugar.
    - **Localizar lo nuestro.** Una línea es ya registrada si existe la fila
      del `hmores.ide` que guarda la asignación (`sigrid_hmores_ide`, lo
      manda la api), de su recurso, `M*` (un `ide` reutilizado puede caer
      en una `H*`/`C*` de `partes`; decisión del humano del 2026-10-21) y
      sin `synckey` nuestra de otra asignación; si no, por su `synckey`. Las
      dos en la misma lectura.
    - **Traza.** Cada línea editada o puesta a 0 deja en el log su `ide`,
      parte, `registro_id`, todo lo que tenía y lo que queda; `ejecutar` lo
      publica en `editadas` y `a_cero` (`borradas` sigue, siempre 0).
      Deshacer será de F-033. `limpiar` (script de pruebas) sí borra lo
      marcado `PRUEBA-PORC` con nuestra `synckey`.
    - Nunca se toca una línea de otro recurso, de un parte cerrado (choca
      como `parte_cerrado`), con hora que no sea `M*` ni, en modo pruebas,
      fuera de la obra de pruebas. La línea de un **vinculado** se edita o
      se pone a 0 igual, pero con **su** hora en lugar de `M*`
      ([`#regla-vinculado`](#regla-vinculado)).

    *Decidido por Pablo Gris el 2026-10-20 (D1: «nunca borramos lineas,
    editamos el valor»; D5: «cualquier linea a 0% se puede pisar»; D11: se
    localiza por `hmores.ide`; D12: «que pase a editar»; D14 = A y D15 = A)
    · F-051, `specs/F-051-pisar-lineas-cero/requirements.md`.*
21. <a id="regla-incidencia"></a>**Una incidencia es una racha `CI*` …
    `CIZ` sin importe, como las escribe Administración.** Las incidencias
    (vacaciones, bajas, permisos…) se capturan en el cuadrante por obra y
    tramo de días del mes y **no cuentan en el 100 %** del punto 4. Su
    catálogo son los códigos `CI*` de `auxhor` salvo `CIZ` («Fin de
    Incidencia», que no se elige), con su letra en `res`: los mismos que usa
    `partes`. Solo en obra normal: ni postventa ni VAR.

    - **La racha.** Una racha es un inicio `CI*` y el `CIZ` que lo cierra:
      ordenadas por `fec` (el inicio antes que el `CIZ` del mismo día), cada
      `CIZ` cierra el inicio abierto más reciente del recurso; sin `CIZ`, la
      racha está **abierta**. Las incidencias del recurso y código en el
      mes, cada una **pegada** a la anterior (entre las dos solo hay sábados
      y domingos; los festivos cuentan como laborables), forman una
      **cadena**, también entre obras; la primera es su dueña y la única que
      escribe, en el parte del periodo de su obra
      ([`#regla-analitica`](#regla-analitica)); las demás «continúan». Sin
      racha anterior que la continúe, la cadena **abre**: el inicio el
      primer día. Con ella, la **continúa** sin inicio, sea de quien sea.
      Si no llega a fin de mes, se cierra el último día: el `CIZ` de la
      anterior se mueve a ese día o, si no hay, se escribe uno, en el parte
      del inicio si es del mes, En registro, de la empresa y, en pruebas, de
      la obra de pruebas (con su obra, centro, partida y cuenta), y si no
      en el de la dueña. Un `CIZ` ajeno ya en ese día o después no se
      acorta nunca («cubierta»). Si **llega a fin de mes** (tras su último
      día solo quedan sábados y domingos), no hay `CIZ`: queda abierta para
      el mes siguiente. Lo escrito lleva la `synckey`
      `porcentajes:inc:{id}:ini` / `:fin` de la dueña; un `CIZ` ajeno movido
      conserva la suya. `can = 0`, `tot = 0` y `pre` el de `reshor` del
      recurso para ese código. Códigos distintos son rachas distintas. Si
      continuar o unir exigiría quitar una línea ya escrita, no se quita ni
      se une, y avisa. Si la racha tiene su `CIZ` en el mes siguiente y la
      cadena ya no llega a fin de mes, no se escribe el `CIZ` y avisa.
    - **La previa y la guarda.** La racha que se continúa es, de lo leído
      sin las líneas propias de la cadena y con sus `CIZ` ajenos movidos en
      su día original, la del mismo código con inicio en o antes del primer
      día y: abierta con inicio en el mes; abierta desde antes del mes, si
      la cadena empieza pegada al último día del mes anterior; o con su
      `CIZ` en el mes, en el primer día, después o pegado a él. De varias, la
      de inicio más reciente. Un `CIZ` del mes anterior o que no se puede
      mover (parte que no está En registro, con enlaces o, en pruebas, fuera
      de la obra de pruebas) no hace previa: la cadena abre otra y avisa. Si
      en el tramo hay una línea ajena que no es de la previa (otro código u
      otro inicio), la cadena no escribe ni mueve nada: omitida con la línea,
      su día y su parte.
    - **Partida.** La elegida, o la propuesta guardada, de la línea de % del
      trabajador en esa obra, si la hay y es válida por `ide`
      ([`#regla-partida`](#regla-partida)); si no, 0, sin aviso ni
      confirmación. Si el recurso no tiene en `reshor` el código de la
      incidencia o `CIZ`, la cadena se omite con un motivo que nombra el
      código; igual sin empresa, sin recurso o con días imposibles.
    - **Cambiar los días.** Mover un `CIZ` o editar una línea propia (la de
      su `synckey` o la del `ide` de su traza) **edita la `fec`** en su
      sitio, nunca escribe ni borra otra: un `UPDATE` de solo la `fec`, con
      la guarda de [`#regla-cero`](#regla-cero) y su código (mismo `ide` y
      recurso, su `can`, la `synckey` y la `fec` leídas, sin enlaces y parte
      En registro: si alguien cambia la `fec` entre la lectura y el
      `UPDATE`, no se pisa, D16). Un `CIZ` ajeno se mueve con su `can` (0 o
      1); uno propio, con 0. `ejecutar` relee lo que mueve y, si una línea
      de la cadena ya no cumple, no mueve ninguna. No se toca, y sale
      omitida con su motivo, la propia que cambiaron a mano en Sigrid (otra
      `fec` que la registrada, otro código o `can` distinto de 0) y la de un
      parte que no está En registro («el parte X está cerrado: sigue del d
      al h»; nada va a otro parte). Al cambiar los días se decide
      de nuevo: lo propio se edita, el `CIZ` ajeno va a su día nuevo y, si
      la cadena ya no lo continúa, **se devuelve** a su día original (que
      la api guarda la primera vez que lo mueve). La guardada viaja con su
      `id` y, registrada, no cambia de obra ni de código (se quita y se
      añade otra) ni de mes. Repetir sin cambios no escribe ni mueve nada.
      El modal dice «se cambia del d al d».
    - **Quitar.** Quitar del cuadrante una incidencia no registrada la
      borra. Una registrada queda `quitada`, con su `id` y su traza (la
      tabla la pinta tachada, «quitada · sigue en Sigrid»); no cuenta en los
      solapes y viaja en `quitadas`. Al registrar,
      el `CIZ` ajeno que movió se devuelve, y cada línea propia que sigue en
      Sigrid sale en «No coincide con Sigrid» (código, día, parte e `ide`)
      para editarla a mano: nunca se borra. Sin ninguna línea en Sigrid, la
      api la borra. Deshacer la repone con su `id`. En el registro del
      recurso designado salen también ahí las `CI*`/`CIZ` del mes que no son
      de ninguna incidencia, quitada ni racha continuada («en Sigrid y no en
      la plataforma»), por racha y sin escribir.
    - **Cierre del mes anterior.** Al registrar el mes de un recurso
      **designado** (la primera petición donde sale), cada racha suya
      abierta desde antes del mes que ninguna incidencia del mes continúa
      se cierra con un `CIZ` el último día del mes anterior (`can = tot =
      0`): con inicio en ese mes, en el parte del inicio; con inicio
      anterior, en el parte de ese mes de la obra del inicio, En registro,
      de la empresa y, en pruebas, de la obra de pruebas (el de mayor `ide`;
      nunca se crea), con el centro, la partida y la cuenta del inicio, y
      solo si se confirma como un pisado (clave `cierre:{ide del inicio}`;
      sin ella, queda pendiente). `synckey`: la `:fin` de la nuestra o
      `porcentajes:inc:cierre:{ide del inicio}` si el inicio es ajeno. Sin
      parte que valga, nada se escribe y avisa.
    - **Fuera de las reglas A, B y C.** Una línea de incidencia no es pisado
      ([`#regla-conflicto`](#regla-conflicto)), ni sobrecarga (no suma en
      [`#regla-capacidad`](#regla-capacidad)), ni sin partida
      ([`#regla-sin-partida`](#regla-sin-partida)), ni pisa una línea al 0 %
      ([`#regla-cero`](#regla-cero)): no avisa y no se confirma, salvo el
      cierre del mes anterior con inicio más antiguo. Una petición sin
      incidencias decide sus líneas de % exactamente igual que antes.
    - **Como cualquier línea**: modo pruebas, obra de pruebas y marca
      ([`#regla-pruebas`](#regla-pruebas)), empresa
      ([`#regla-empresa`](#regla-empresa)), parte En registro y alta
      protegida.
    - **Una lectura.** Las `CI*`/`CIZ` se leen en **una** lectura por
      petición o por lote (trozos de 500 recursos), del día 1 de 12 meses
      antes (`INCIDENCIAS_MESES_ATRAS`) al último del mes siguiente, de los
      recursos de las incidencias y de los designados, más las de las trazas
      (también de las quitadas) por `ide`; en pruebas, solo de la obra de
      pruebas, también la lectura por `ide`. Por eso no se mezclan los dos
      modos sobre la misma base `dedicacion`: en pruebas, una quitada cuyas
      líneas están en una obra real sale sin ninguna en Sigrid y la api la
      borra (solo en PostgreSQL; Sigrid no se toca). Los partes del mes anterior se leen solo si hay que cerrar
      una racha más antigua. Sin nada que escribir, cerrar ni devolver, no
      se lee. Si falla o viene `truncated`, la petición falla sin escribir.
    - **Traza.** Preflight y `ejecutar` devuelven `incidencias` (una entrada
      por línea: id, rol `ini`/`fin`/`devolver`, acción, `fec`, código,
      partida, parte, `hmores.ide` y motivo), `rachas` (abre o continúa,
      cómo se cierra, dueña y avisos), `cierres_racha` y `no_coincide`,
      solo cuando la petición los trae; el modal los enseña sin calcular
      nada. La api guarda en cada incidencia su estado, parte, el motivo y,
      por línea, el `ide` y el día escritos, editados o ya registrados (la
      que solo continúa o queda abierta, registrada sin `ide`); el cierre
      escrito del mes anterior es el `fin` de su incidencia.

    *Decidido por Pablo Gris el 2026-10-20 (D1-D10, todas la recomendada:
    `auxhor`, tramo del mes, fuera del 100 %, `can = 0`, la partida de la
    línea de % o 0); el 2026-10-21, D11-D15 (anexo R30: la quitada queda
    `quitada`; obra y código no cambian en una registrada; la cambiada a
    mano en Sigrid y el día ya ocupado no se editan); el 2026-10-22, D16 (la
    guarda del `UPDATE` exige además la `fec` leída) · F-030,
    `specs/F-030-dias-bajas-incidencias/requirements.md`.*

    *Decidido por Pablo Gris el 2026-10-23 (D1-D4: continuar la racha de
    quien sea, pegadas solo por sábados y domingos, abrir en el parte del
    periodo de la obra de la dueña y dejarla abierta a fin de mes para
    cerrarla al registrar el siguiente) y el 2026-10-24 (D5-D17; R17: la
    quitada avisa contra Sigrid) · F-062,
    `specs/F-062-rachas-incidencias/requirements.md`.*
22. <a id="regla-vinculado"></a>**Los recursos vinculados van con el % de su
    trabajador.** Un recurso no persona (teléfono, gasoil, vehículo…) con el
    campo extendido de Sigrid «Recurso Asociado» hacia un trabajador de
    dedicación es su **vinculado**; la línea de % de ese trabajador en una
    obra es su **titular**. El % que se pone al trabajador en una obra se
    aplica tal cual a él y a todos sus vinculados.

    - **El vínculo** lo trae el sync de maestros (`sync.vinculados` de
      `config.yaml`: el código del campo, como parámetro, y la SQL) y lo
      decide **una** función pura de `dedicacion-api/domain/vinculados.py`:
      es del trabajador cuyo `ide` es el valor del campo. Campo vacío o
      hacia quien no es trabajador de dedicación: no se vincula y el
      preview lo cuenta, con sus códigos, para que Administración lo
      corrija; nunca se casa por nombre. Los tipos de `tipos_excluidos`
      no se vinculan (hoy ninguno: los `VP`, km, se reparten como los
      demás desde el hotfix del 2026-11-03). Se guarda en `recurso_vinculado`; el que
      deja de llegar o pierde su trabajador queda inactivo, no se borra.
      Cuenta en el mes con `vigente_en` sobre su propia baja
      ([`#regla-recurso`](#regla-recurso)).
    - **En el cuadrante**, columna «Tipo recurso» y, bajo cada línea de un
      trabajador con vinculados vigentes en el mes, una **subfila** por
      vinculado con su tipo, su código y su partida. El % de la subfila es
      el del titular y no se edita. La partida se cambia con el selector de
      [`#regla-partida`](#regla-partida) (con `vinculado_ide`) y se guarda
      como elegida en `asignacion_vinculado`; sin elegida, la propuesta del
      transfer, guardada como la de F-055. El front no calcula nada.
    - **Qué se escribe** (desde el periodo `sync.vinculados.desde`, hoy
      2026-10; la api manda `vinculados` en cada línea y el transfer no
      busca vínculos): por cada titular que se escribe o edita y cada
      vinculado, **una** línea en el mismo parte, con la `fec` y el `can`
      del titular en esa obra (normal, postventa o VAR, sin normalizar),
      la hora por defecto del vinculado (`res.horide`), `pre` su
      `reshor.pre` y `tot = round(can × pre, 2)`; cuenta por
      [`#regla-analitica`](#regla-analitica) con su recurso y su hora; modo
      pruebas y empresa, como cualquier línea. `synckey`
      `porcentajes:vin:{registro_id}:{recurso_ide}`: reejecutar no duplica.
      Sin su hora en `reshor` o con `pre` 0, se omite «sin importe
      mensual»; el titular no cambia.
    - **Partida.** La elegida de la subfila si es hoja activa del
      presupuesto (si no, se omite con motivo). Sin elegida: si el titular
      va a postventa, a una entrada VAR o a una partida que no es `CI*`,
      **la del titular**. Si va a una `CI*` de una obra normal, como la del
      trabajador (F-068), la del **primer** paso que dé una:
      1. **Historial** («parte anterior», `parte_anterior`): las líneas de
         ese recurso en esa obra con partida `CI*`, en la ventana del
         trabajador (`PROPUESTA_MESES_ATRAS` meses hacia atrás, con el
         periodo); la última línea, como el parte anterior, si su partida
         es hoja activa. Es la **misma** función que el «parte anterior» de
         [`#regla-partida`](#regla-partida).
      2. **Su cuenta** (`ci_tipo`): la **única** hoja activa de la obra cuya
         cuenta tiene la subcuenta de la cuenta del vinculado (la «CI de su
         tipo», `CICO13` ↔ `CI.4.13`).
      3. **Nombre**: con **varias** hojas con su cuenta, el casador del
         trabajador (categoría = descripción del tipo; nombre = descripción
         del recurso) puntúa cada una, la que no casa a 0; con **ninguna**,
         entre las hojas activas `CI*` de la obra, solo las que casan. Gana
         la única de puntuación máxima (`auto_nombre` o `auto_categoria`).
      4. **Capítulo CI.4 en empate** (`capitulo_ci4`): la **única** empatada
         cuyo código, normalizado y partido por puntos, empieza por `CI` y
         un número igual a 4 (`CI.4.13`, `CI.04.13`; no `CI0.04.05`).
      5. **Viajes** (tipo `VIAJE`, F-084): no pasan por 2-4. Tras el
         historial, la partida de viajes de la obra (hoja `CI*` con «VIAJE»
         o «VIAJES»; varias, la única del CI.4); si no tiene, la del
         trabajador; si él no tiene, la de vehículos (`CI*` que se llama
         «VEHICULOS»). Método `viaje`. «GASTOS DESPLAZADOS» no vale.
      Si ninguno decide, la subfila no tiene propuesta y su celda dice «no
      encuentra partida» con el motivo. Estos pasos corren **solo en
      segundo plano** (la cola y el selector), nunca al registrar (F-074).
      **Al registrar**, la definida: la elegida; si va con el titular, la
      suya (derivada, sin leer nada); si no, la propuesta guardada en la
      subfila con uno de esos métodos, validada por `ide` (si no vale, se
      omite nombrándola, `partida_no_valida`); la de método `titular` no
      cuenta. Sin ninguna, «sin partida» a confirmar por vinculado
      ([`#regla-sin-partida`](#regla-sin-partida)), nunca la primera.
    - **Sigue al trabajador.** Titular omitido o retenido por un aviso sin
      confirmar ⇒ sus vinculados se omiten («sigue al trabajador» y su
      motivo); titular ya registrado ⇒ cada vinculado se decide solo. En
      `ejecutar` el vinculado se escribe **después** de su titular y solo
      si el titular quedó escrito o ya registrado; si no, sale en
      `omitidas` con `vinculado_ide` (no es la asignación del titular).
    - **Lo que ya está en el parte, como el % normal pero con SU hora.** Su
      identidad es la de [`#regla-conflicto`](#regla-conflicto) con el
      recurso vinculado: un choque En registro es un **pisado a confirmar
      por vinculado** (su clave no es la del titular: confirmar uno no
      confirma el otro), que edita el de menor `ide` y pone a 0 los demás;
      su línea de esa hora al 0 % se edita sin confirmar; en un parte
      cerrado se omite ([`#regla-cero`](#regla-cero)). Su capacidad es la
      suma de sus líneas **de esa hora** en los partes de la obra y el mes
      (cerrados incluidos): pasar de 1 es **sobrecarga a confirmar** de ese
      vinculado ([`#regla-capacidad`](#regla-capacidad)). Sus líneas no
      suman a la jornada del trabajador ni son su pisado ni su línea al
      0 %: una `MESVE` empieza por `M` pero no es `M*` del trabajador. Cada
      `UPDATE` lleva la guarda de `#regla-cero` con **su** hora; nunca
      `DELETE`.
    - **Lecturas.** Sus horas, en la misma lectura que las de los
      trabajadores; sus líneas, en la misma de líneas del periodo; su
      historial en la obra (líneas de partes de esos recursos en la obra de
      origen, de cualquier hora, en la ventana), **una** lectura más con
      todos los vinculados de la petición y solo si alguno llega a ese
      paso; las cuentas del presupuesto de la obra, **una** lectura más y
      solo si alguno llega al de su cuenta. Suelto, por lote (como mucho una
      vez por obra) y en `partidas/propuesta(-lote)`, lo mismo. Sin
      vinculados, o con todos resueltos antes del historial, una línea se
      decide exactamente igual que antes, con las mismas lecturas. Un fallo
      o `truncated`: falla sin escribir.
    - **Traza.** Preflight y `ejecutar` devuelven `vinculados` (una entrada
      por vinculado de cada línea) solo si la petición los trae; sus avisos
      van en `conflictos` con `vinculado: {tipo, cod}`. La api guarda por
      asignación y vinculado estado, parte, motivo y `hmores.ide` en
      `asignacion_vinculado` y manda ese `hmores.ide` después. El modal los
      enseña bajo la línea de su trabajador con su selector.

    *Decidido por Pablo Gris el 2026-10-25 (D1: «cualquier tipo vinculado
    al principal»; D2: «hay un campo personalizado … donde se vincula los
    recursos secundarios con el recurso principal»; D4: «hay una partida en
    CI para estas cosas, cada recurso de este tipo con un tipo de ci» y el
    mismo % del titular; D8: subfila con el tipo y su partida editable;
    «si se pisa indicarlo igualmente, funciona como el porcentaje normal»;
    D1b, D3, D4b, D5, D6 y D9-D15 con la opción A, «ok a todo») · F-044,
    `specs/F-044-recursos-vinculados/requirements.md`. El orden de la
    partida lo enmendó Pablo Gris el 2026-10-28 («el criterio debe ser
    como el principal…»; «ok, preferir CI.4 en empate»; D1-D5 con la A) ·
    F-068, `specs/F-068-propuesta-vinculado-como-titular/requirements.md`.
    El historial por la última línea, el casado por nombre y los viajes:
    decididos por Pablo Gris el 2026-12-03 (D1, D2) y el 2026-12-12
    (D3-D14) · F-084, `specs/F-084-casado-partida-por-nombre/`; regla de
    viajes de la Dirección de Administración y Control de Costes, correo
    del 2026-12-03.*

    Al sincronizar, de sus líneas en Sigrid no se trae nada
    ([`#regla-traer-sigrid`](#regla-traer-sigrid)); al registrar, la suya
    en una obra que la plataforma no le da es una sobrante como la de su
    trabajador ([`#regla-obra-cero`](#regla-obra-cero)).

    **Cantidad y comentario (F-069, F-080).** Unos tipos de vinculado no
    toman el precio de su hora sino una **cantidad** que se teclea: los de
    `sync.vinculados.importes` de `config.yaml`, cada uno con su unidad
    (`eur` o `km`) y su reparto. Hoy `CAJA` (€, `pct`), `VIAJE` (€, `pct`)
    y `VP` (km, `pct`), y `precio_km` 0,20 €/km. Mal escrita, la api no
    arranca. Tipo, unidad y reparto los decide **una** función,
    `dedicacion-api/domain/importes.py` (`tipo_de`).

    - **Por %** (caja, km y viajes): una cantidad **del mes** por
      vinculado (tabla `importe_vinculado`, periodo × vinculado): una
      casilla por trabajador. El transfer la reparte con el % del titular
      en **cada** línea suya (obra normal, postventa y VAR): `can` = el del
      titular, `pre` = la cantidad (en km, `round(km × precio_km, 2)`) y
      `tot = round(can × pre, 2)`. Ejemplos: 100 km × 0,20 al 60 % ⇒ `pre`
      20, `tot` 12; 300 € de caja al 60 % y al 40 % ⇒ `tot` 180 y 120. Sin
      ajuste de céntimos: cada `tot` se redondea por su cuenta (100 € al
      33,33 % × 3 ⇒ 99,99), y un trabajador por debajo del 100 % reparte
      menos de lo tecleado.
    - **Por obra**: una cantidad por **cada línea** del titular, en su fila
      de `asignacion_vinculado` (`cantidad`, `copiado`, `comentario`),
      entera a esa obra: `can` 1, `pre` = `tot` = la cantidad, sea cual sea
      el %, y sus motivos de omisión nombran la obra («falta la caja del
      mes … en la obra X»). **Hoy ningún tipo lo usa**: era la caja hasta
      F-080; el mecanismo sigue en el código y en la config (D1 a). Cuenta
      en la capacidad del parte como cualquier línea.
    - La api guarda lo tecleado tal cual (km o €); **no multiplica**: el
      importe lo calcula el transfer (`precio_del_vinculado`,
      `reglas_vinculados.py`). La hora es la por defecto.
    - **Se omite**, con su motivo: sin hora; copiado del mes anterior y sin
      revisar; sin cantidad («falta el importe del mes»); a 0 («importe
      0»); en km sin `precio_km`.
    - **Copiar el mes** copia las cantidades que en el destino falten,
      marcadas `copiado` («copiado del mes anterior, sin revisar»): no se
      registran hasta que alguien las revisa. Nunca pisa lo que ya hay. Un
      comentario sin cantidad se copia sin la marca (no hay nada que
      revisar). **Los restos por obra** de un tipo por % (la `cantidad`, el
      `copiado` o el `comentario` que guarde su subfila, invisibles y sin
      efecto: manda la del mes) **no se copian** al mes nuevo (F-080 R11,
      `_sin_propuesta` con los tipos) **ni se pasan** a la cantidad del mes
      (D2: al pasar la caja a `pct` no había ninguna con importe).
    - **Qué cuenta como revisar (D18).** Teclear **otra** cantidad o pulsar
      «Revisado» (`revisado: true` en el `PUT`) quita la marca; mandar la
      misma cantidad o cambiar **solo el comentario**, no. El front manda en
      el `PUT …/importes` **solo las casillas que cambiaron**: actuar sobre
      una no revisa las demás.
    - **Comentario sin cantidad (D19).** Se guarda igual, también en los
      por %: la fila queda con `cantidad` nula y el comentario. Sin
      cantidad ni comentario, no hay fila. Sin cantidad no se registra.
    - **Comentario**: cada línea del titular (`asignacion.comentario`) y
      cada vinculado de cantidad tienen el suyo (≤ 200). Viaja como `tex`
      de su línea en Sigrid; en modo pruebas, `PRUEBA-PORC` + espacio +
      el comentario (`texto_linea.tex_de`). Sin comentario, el `tex` de
      siempre. El script de pruebas busca la marca como **prefijo**.
    - Se guardan con `PUT …/importes` (`null` sin comentario borra; lo que
      no llega no se toca; 422 si algo no vale, `revisado` incluido) y
      dejan un evento `IMPORTES`, deshacible
      ([`#regla-deshacer`](#regla-deshacer)). Guardar la fila conserva la
      caja y los comentarios de los vinculados.
    - Al sincronizar con Sigrid, el comentario de nuestras líneas ya
      registradas es el `tex` de Sigrid sin la marca
      ([`#regla-traer-sigrid`](#regla-traer-sigrid)).
    - **Registrar cambia el `tex` de una ya registrada (D20).** Si el
      comentario de una línea **nuestra** ya registrada (titular o
      vinculado) difiere de su `tex`, el preflight lo anuncia (`tex_nuevo`,
      motivo «… se actualiza el comentario») y el ejecutar, **al final**, la
      relee y hace `UPDATE hmores SET tex` con la guarda de F-051 (y
      `AND obride = ?` en modo pruebas); luego la relee para comprobarlo
      (`tex_actualizadas`). No se actualiza, con su motivo, si la línea no
      es nuestra, su parte no está En registro o, en modo pruebas, está en
      otra obra. Solo cambia el `tex`: ni la cantidad ni el %.

    *Enmienda del 2026-11-19 (Pablo Gris, D17-D21): «No cuenta» (D18: solo
    el comentario no revisa), «Guardarlo igual» (D19: comentario sin
    cantidad), D20 (registrar actualiza el `tex` de una ya registrada), D17
    (la marca la quita el transfer) y D21 (el comentario de una cantidad del
    mes va en un evento `IMPORTES`) · review 1, `progress/review_F-069.md`.*

    *Decidido el 2026-11-12: Juan Romero (Dir. Admón. y Control de Costes),
    «que el sistema multiplique por 0,20€» (D10); Pablo Gris, «la caja se
    asigna a la obra, cada obra con la suya» (D12), viaje «aunque es
    posible que de momento no se use», y «elijo opcion A en d11. a en las
    demas» (D11, D13-D16) · F-069, `specs/F-069-importe-caja-km/`.*

    *Decidido el 2026-11-25 (Pablo Gris): «la caja de obra se comporte como
    los km, una pro trabjador [sic] y se reparte siguiendo los % de reparto»
    (sustituye D12 de F-069); D1 (solo la config y la guarda de la copia; el
    reparto `obra` se queda sin tipo), D2 sin pasada de restos («d1 y d2
    ignoralo, no hay nada que tocar ahi»), D3 (lo registrado no se toca), D4
    (también a postventa y VAR), D5 (sin ajuste de céntimos), D6 retirada y
    D7 (F-077 se queda con los km en euros) · F-080,
    `specs/F-080-caja-por-trabajador/`.*

23. <a id="regla-traer-sigrid"></a>**Al sincronizar, lo que ya hay en los
    partes de Sigrid se compara con el cuadrante y solo entra lo que el
    usuario acepta.** Tras un «Sincronizar Sigrid» con éxito, el front pide
    `POST /api/v1/periodos/{a}/{m}/traer-sigrid` (sin `aceptar`, solo
    compara; nada se escribe).

    - **Lee el transfer, decide la api.** El transfer
      (`POST /api/porcentajes/existentes`) hace **una** lectura de las
      líneas mensuales (`M*`, `can` ≠ 0) de los partes de trabajo de obra
      del periodo y de la empresa de las obras, con su parte y su estado, y
      las traduce a su entrada del cuadrante: normal (la obra), postventa
      (la obra de origen que casa con la partida, con el casado de
      [`#regla-p5`](#regla-p5)) o VAR (`obra.ide` = −`var_paride`,
      [`#regla-var`](#regla-var)); las de la obra de pruebas solo se
      cuentan. Los catálogos de postventa y VAR, solo si alguna línea es
      de esa obra. La api (`domain/traer_sigrid.py`, puro) decide **por
      recurso**: un trabajador visible y vigente en el mes da entradas; un
      recurso de `recurso_vinculado` solo cuenta (`de_vinculados`, nunca es
      asignación ni subfila); el resto, `fuera_maestro`.
    - **Una entrada por trabajador y clave** (obra, modo): suma sus líneas;
      % = suma de `can` × 100 a centésimas. Con partidas distintas (normal)
      o fuera de (0, 100], `no_traducible`. Estado: `igual` (la épsilon de
      la regla 4; la partida no cuenta), `distinta`, `solo_sigrid`,
      `solo_cuadrante` o `no_traducible`.
    - **Aceptar es por entrada.** Cada aceptada `distinta` o `solo_sigrid`
      pisa **solo esa** línea, en su sitio (mismo `id`, sus subfilas de
      vinculado no cambian) o la crea; las demás vuelven con su motivo. La
      partida: normal, la de sus líneas como elegida; postventa,
      sin elegida; VAR, la fija. Sin propuesta guardada. Guarda la traza de
      ya registrada (`sigrid_hmores_ide` = el menor `ide` de sus líneas,
      parte, «traída de Sigrid»): al registrar sale **ya registrada**
      ([`#regla-cero`](#regla-cero)). Guardar luego la fila pierde la traza
      y el registro pide un pisado que edita (nunca duplica). Una
      transacción; un evento `SIGRID` por trabajador con su usuario, que se
      deshace como los demás ([`#regla-deshacer`](#regla-deshacer)). Tras
      aceptar se encolan las propuestas de los escritos.
    - **El comentario (F-069, D15).** En cada línea **nuestra** ya
      registrada (titular por su `sigrid_hmores_ide` o su `synckey`;
      vinculado por la suya), el comentario pasa a ser el `tex` de Sigrid,
      si difiere: manda Sigrid. **La marca de pruebas la quita el transfer**
      (`existentes` publica el `tex` ya sin `PRUEBA-PORC`, D17); la api no
      la conoce. Una aceptada trae el de su línea de menor `ide`. Las
      líneas a mano ajenas no se tocan; ni los % ni las cantidades. Va en
      el evento `SIGRID` del trabajador; el de una cantidad del mes
      (vinculado por %), en un `IMPORTES` (D21).
    - **Orden (D20).** Sincronizar **antes** de registrar pisa el
      comentario tecleado y aún no registrado con el `tex` de Sigrid;
      registrar **antes** lleva el tecleado a Sigrid (cambia el `tex` de
      la ya registrada, [`#regla-vinculado`](#regla-vinculado)).
    - En el front, **una sola tabla** con una fila por entrada (Trabajador,
      Obra, Estado, Cuadrante, Sigrid, Detalle) y casilla en las `distinta`
      y las `solo_sigrid`, **las dos desmarcadas** al abrir. Se ordena
      pulsando la cabecera (la segunda pulsación invierte; texto sin
      distinguir mayúsculas, los % numéricos con la raya al final; en
      empate, el orden de la respuesta) y se filtra en la cabecera (texto
      «contiene» en Trabajador, Obra y Detalle; desplegable en Estado);
      filtrar u ordenar no toca las casillas. La cabecera es la **estándar**
      del cuadrante (`.filterable`: títulos en burdeos con la flecha en la
      columna ordenada, filtros debajo y «Limpiar» en la última columna,
      que vacía los filtros de **esa** tabla sin tocar orden ni casillas;
      Escape vacía el filtro de texto y la ventana sigue abierta).
      «Desmarcar todas» (también las ocultas), «Marcar las visibles» y
      «Aceptar N marcadas (K ocultas por el filtro)», que repite la
      petición con `aceptar` = exactamente las marcadas, visibles u
      ocultas. Sin marcadas, solo avisa. Debajo, «No se traen (N)», otra
      tabla con la misma cabecera y sin casillas (Parte, Obra, Recurso
      `cod · nombre`, Líneas, Motivo): las líneas con igual parte, obra,
      recurso y motivo van en **una** fila con «×K» en Líneas (N = filas).
      El front no compara: agrupar y ordenar es presentación.
    - **Los motivos nombran códigos, no números internos** (el `ide`, solo
      si no hay código): la obra de la base que no se ofrece, por su `cod`
      (la api); la entrada VAR que no está en la base, `<obra>-<partida>`
      (si falta alguno de los dos, `VAR-<var_paride>`); en postventa, la
      partida (`partida_cod` de la línea) y las obras con las que casa (su
      `codigo`), y en VAR, la partida y la obra (el transfer, con lo que ya
      lee). Cada línea que no se trae lleva el código y el nombre de su
      trabajador (`recurso_cod`, `recurso_nombre`). Igual en el preflight
      del registro: los motivos VAR ([`#regla-var`](#regla-var)) y la
      partida de postventa que no es hoja nombran la partida (y la obra)
      por su código; para ello la api manda en la línea VAR el
      `partida_cod` de su entrada, que no decide nada. Sin lecturas nuevas.
    - **Las líneas del parte de delegación** (también las de los
      vinculados) se leen por el mes y la obra de la línea, no por los del
      parte
      ([`#regla-delegacion`](#regla-delegacion)).

    *Decidido por Pablo Gris el 2026-10-24 («al sincronizar, puedo querer
    trarme algunas laineas(obras) de sigrid y otras no. si acepto en la
    plataforma piso solo esas lineas del trabjador») y revisado el
    2026-10-29 (D18 = A: de los vinculados no se trae nada) y el 2026-11-02
    tras la prueba manual (D12 revisada, «2, ok»: aceptó de más porque las
    `solo_sigrid` salían marcadas; sustituye a «d12, con la casilla marcada
    por defecto, aunque se puede desmarcar») y el 2026-11-03, tras la
    misma prueba (D20, «hazlo todo dentro de la feature»: cabecera
    estándar, «No se traen» en tabla y motivos con códigos; D21,
    «trasladalo a codigos legibles, no numeros internos», también en el
    preflight del registro, y «filas de tabla» para la N) · F-054,
    `specs/F-054-sync-trae-porcentajes/requirements.md` (R28, R39-R47).*

24. <a id="regla-obra-cero"></a>**Al registrar, una obra en la que la
    plataforma no tiene nada es un 0 %.** El preflight del periodo, de un
    trabajador o de un paquete (`trabajador_ides`, F-078; no el de una
    obra sola) lee además, en la primera ronda
    del lote, las líneas mensuales del periodo de los trabajadores de las
    líneas (`M*`) y, si las traen, de sus vinculados (cualquier hora): una
    lectura más, dos con vinculados.

    - **Sobrante** es la línea de un recurso del lote que **ninguna** acción
      suya cubre, en cualquier estado (también omitida): normal, si ninguna
      va a esa obra; en la obra de postventa, si ninguna de postventa
      tiene esa partida, también omitida después de resolverla (sin
      recurso, porcentaje, sin código mensual: lleva su partida y cubre
      solo esa), ni se omitió antes de resolverla (postventa desactivada o
      partida sin resolver: no se sabe cuál es y las cubre todas); nunca
      una normal de su obra de origen; en la VAR, si ninguna entrada suya es esa partida. En pruebas solo cuentan las de la obra de pruebas, cubiertas
      si una acción las reconoce (ya registrada, choque, al 0) o tiene su
      partida. Los vinculados, igual con sus acciones (la `MESVE` de un
      vinculado nunca es sobrante de su trabajador; su acción omitida no
      lleva partida y en postventa las cubre todas). Solo de trabajadores
      con alguna línea de %.
    - **Se pregunta por línea** (`cero:{hmores_ide}`), desmarcada. La de un
      parte que no está En registro o con `synckey` de otro sistema es un
      aviso sin casilla; la nuestra huérfana y la `porcentajes:vin:`, sí.
    - **Confirmada, se pone a 0 en su sitio** (`can` y `tot`), **antes** de
      las escrituras por obra, con la relectura y la guarda de
      [`#regla-cero`](#regla-cero) (recurso, hora —`M*` o la del
      vinculado—, `can` y `synckey` del preflight, sin enlaces, En
      registro; en pruebas, solo en la obra de pruebas). La que no la
      cumple vuelve omitida con su motivo. Nunca `DELETE`; log antes y
      después. Es aparte del `a_cero` por obra de la regla 20.
    - **Capacidad** ([`#regla-capacidad`](#regla-capacidad)): en el
      preflight una sobrante suma como otra línea del parte; `ejecutar`
      relee tras ponerlas a 0: la puesta a 0 no suma y la omitida sí.
    - **Paquete** (F-078): el botón general del front ya no pide el mes
      entero, sino un paquete (`trabajador_ides`: con 2 o más
      seleccionados a la vista, esos; si no, todos los visibles con los
      filtros; nunca un oculto). Cada trabajador va **entero** (todas sus
      obras, `Postv-`, VAR, vinculados e incidencias), así que las
      sobrantes son solo las de sus recursos y las líneas de los de fuera
      del paquete, aunque compartan parte, ni se pisan, ni se ponen a 0, ni
      cuentan como sobrantes. La ruta del mes entero sigue en la api.
    - **Una línea del parte de delegación** es de la obra y el mes de la
      línea, no los del parte ([`#regla-delegacion`](#regla-delegacion)).

    *Decidido por Pablo Gris el 2026-10-24 («al registrar, si el
    trabajador no tiene nada en una obra es como un 0%. si en sigrid si
    tiene debe preguntar si lo pisa (y lo deja a 0) o no») y revisado el
    2026-10-29 (D16 = C: también los vinculados; D17 = A: la casilla sale
    desmarcada) y el 2026-10-30 (D19, «b»: la `Postv-` omitida tras
    resolver su partida cubre solo esa) · F-054, `specs/F-054-sync-trae-porcentajes/requirements.md`.*
25. <a id="regla-cierre"></a>**Cerrar y reabrir el periodo, solo ciertos
    usuarios.** `POST /api/v1/periodos/{a}/{m}/cerrar` y `…/reabrir` (el
    mismo permiso para las dos) solo los atiende la api si el usuario que
    llega en `X-Usuario` (Easy Auth, vía el front; sin cabecera, `local`)
    está en `USUARIOS_CIERRE_PERIODO`, variable de la api: cuentas
    separadas por comas o puntos y coma, sin entradas vacías.

    - **Cómo se compara**: con la clave de usuario de
      [`#regla-deshacer`](#regla-deshacer), sin mayúsculas ni espacios en
      los extremos; el interior no se toca (`ana` no es `ana.perez@…`). Una
      sola función: `dedicacion-api/domain/permisos.py`.
    - **Lista vacía = nadie**, `local` incluido: un olvido al desplegar
      nunca abre el cierre a todos. En local se pone `local` en el `.env`.
    - **Al resto, 403** con «Cerrar y reabrir el periodo está reservado a
      los usuarios autorizados; «usuario» no lo está.», sin cambiar el
      periodo ni hacer `commit`, y **antes** de mirar si existe (un no
      autorizado recibe 403 también para un mes que no existe; un
      autorizado, el 404 de siempre). El mensaje nunca enumera a los
      autorizados. Ninguna otra ruta pide este permiso.
    - **Quién y cuándo**: al cerrar, `periodo.cerrado_en` y `cerrado_por`;
      al reabrir, `reabierto_en` y `reabierto_por`, y el cierre a nulo (un
      cierre posterior no borra la reapertura). El usuario, tal cual llega.
      Más un log INFO (`[periodo] cerrado 11/2026 por …`). **No se enseña**
      en ninguna respuesta.
    - **El front no decide**: el cuadrante trae `puede_cerrar_periodo` del
      que pregunta, con esta misma regla; sin un `true` (también sin la
      clave, una api de antes), «Cerrar periodo» y «Reabrir» se ocultan. El
      aviso «Periodo cerrado: solo lectura.» se ve igual. `app.js` no guarda
      ninguna lista.
    - El permiso vale lo que vale el ingress interno de la api
      (sección «Topología», más abajo): no lo empeora ni lo arregla.

    *Decidido por Pablo Gris el 2026-11-28 (D1-D8 en la (a): «ok»), a
    petición de negocio del 2026-11-22 («abrir y cerrar solo ciertos
    usuarios») · F-046, `specs/F-046-permiso-cerrar-periodo/requirements.md`.*

26. <a id="regla-orden"></a>**En Sigrid, lo que el transfer inserta en un
    parte queda agrupado por persona.** Sigrid enseña las líneas de un parte
    por `hmores.pos`. El transfer elige la `pos` de **lo que inserta**, nunca
    la de lo que ya está: ninguna sentencia `UPDATE` lleva `pos`, de una
    línea nuestra o ajena (Administración, `partes`), y lo ya escrito antes
    de F-079 se queda como está.

    - **Bloques por persona** (el recurso del trabajador): sus líneas de %
      por `registro_id`, detrás de cada una sus vinculados (por
      `recurso_ide`) y al final sus incidencias (`CI*`/`CIZ`, por fecha,
      el inicio antes que el fin) y sus cierres de racha. Entre dos líneas
      nuevas de una persona no cae ninguna nueva de otra.
    - **Junto a su ancla si cabe**: el ancla de una persona en un parte es
      su línea de mayor `pos` (`M*` o con `synckey` nuestra, o un vinculado
      nuestro de sus registros; las diarias `H*` y `CI*` de Administración
      no cuentan). Si hay sitio entero hasta la línea siguiente, el bloque
      va en ese hueco, repartido a partes iguales y dejando sitio detrás de
      cada titular para sus vinculados; con un solo elemento y poco sitio,
      en el punto medio, como hace Sigrid. Un vinculado va detrás de su
      titular: su línea (editada, ya registrada o recién insertada) o
      nuestros vinculados de ese registro.
    - **Si no, entero al final**: sin ancla, con el ancla la última del
      parte o sin sitio, el bloque no se parte y va tras la mayor `pos`, de
      `PASO_POS` (64) en `PASO_POS`. Los bloques del final van por el
      nombre de la persona (mayúsculas, sin tildes); los sin nombre,
      detrás, por `recurso_ide`. Con una persona sola, las `pos` de antes.
    - **El parte de delegación, por obra.** Ese parte
      ([`#regla-delegacion`](#regla-delegacion)) junta todas las obras y los
      meses del año, y Administración lo quiere por obra → delegado →
      auxiliares. Ahí un titular no va junto a su ancla: cada obra nueva va
      **entera al final**, con los delegados por nombre y cada uno seguido de
      sus vinculados. El orden entre obras es el de registro (la api las
      manda por código). Un vinculado que llega después sigue yendo detrás
      de su titular si cabe. Una obra registrada más tarde queda al final
      aunque su código sea menor.
    - **Cada parte, aparte**: la obra, la postventa o el parte de M−1 de un
      cierre, cada uno con sus anclas y su final. Una lectura agrupada de
      las posiciones de los partes donde se inserta por fase (titulares,
      incidencias y cierres; vinculados) y ninguna si la fase no inserta;
      `truncated` es error y esa fase no escribe.
    - **Lo que no cambia**: la `synckey` y la identidad de cada línea
      ([`#regla-conflicto`](#regla-conflicto): la `pos` no cuenta), la
      edición en su sitio ([`#regla-cero`](#regla-cero)), ningún `DELETE`
      y el contrato api ↔ transfer. Registrar otra vez sin cambios no
      inserta ni mueve nada. Que Administración reordene a mano un parte
      no rompe nada.
    - El código vive en `dedicacion-transfer/application/services/
      posiciones.py` (`colocar`, puro) y lo usan `registro_pipeline.py`
      (paso 10) y `registro_vinculados.py`.

    *Decidido por Pablo Gris el 2026-12-02 (D1-D8 en la (a): «ok a todo»),
    a petición de negocio del 2026-11-22 (punto 10: «para que se registre
    agrupado por persona, y no por item como ahora») · F-079,
    `specs/F-079-orden-por-persona-en-sigrid/requirements.md`. El parte de
    delegación, por obra: decidido por Pablo Gris el 2026-12-11 («ok»), a
    petición de Administración del mismo día · F-090,
    `specs/F-090-orden-parte-delegacion/requirements.md`.*
27. <a id="regla-delegacion"></a>**El reparto de un delegado va al parte de
    delegación del año, cada línea a su obra y a su partida de
    delegación.** Lo pide Administración: un solo parte por año en la obra
    de gastos generales recoge el coste de los delegados repartido por obra.

    - **Delegado**: el recurso cuyo tipo (`auxrestip.cod` de
      `res.restipide`) está en `DELEGADO_TIPOS` (hoy `99`, «DELEGADO»). El
      tipo viene en la misma lectura de horas; sin petición nueva. Con
      `DELEGADO_TIPOS` vacío, o para cualquier otro recurso, todo es como
      antes de esta regla.
    - **El parte de delegación del año A**: el parte de trabajo de obra (sin
      recurso) de la obra `DELEGACION_OBRA_COD` (`GG`) de la empresa, con
      `hmo.ano` = A y `DELEGACION_PARTE_MARCA` («COSTE DELEGACI», sin la
      letra acentuada) en su descripción **o** la `hmo.synckey` del alta del
      transfer de ese año (`porcentajes:delegacion:A`; la de otro año no
      cuenta), **en cualquier mes**. El que crea el transfer se sigue
      reconociendo aunque Administración lo renombre; uno creado a mano
      (como `PT26/00109`, sin `synckey`) depende solo de su descripción. Uno En
      registro es el destino; cerrado, sus líneas se omiten
      (`parte_cerrado`) sin complementario; dos o más, se omiten por
      ambiguo, también si uno se reconoce por la marca y otro por la
      `synckey`. **Nunca el primero.** Se lee una vez por petición o lote, y
      ninguna sin delegados.
    - **Si el año no tiene ninguno, el transfer lo crea** (lo anuncia el
      preflight): cabecera como la de Administración (la obra y su centro,
      `hmo.ano` A, `hmo.mes` 12, `con.fec` 31/12/A, En registro,
      `DELEGACION_PARTE_DESCRIPCION`), código `PT<AA>/NNNNN` de la empresa
      y `hmo.synckey` `porcentajes:delegacion:A`. Es un alta **propia**,
      condicional y con bloqueo (no inserta si el código está ocupado o la
      obra ya tiene un parte de ese año con la marca o con esa `synckey`, en
      cualquier mes y estado); se relee, se usa el que haya y, si no hay
      ninguno, **un** reintento con otro código; si tampoco, la petición
      falla sin insertar líneas. El alta de
      [`#regla-analitica`](#regla-analitica) (copia de `partes`) no cambia.
    - **Cada línea, a su obra.** `hmoide` del parte de delegación, pero
      `obride`/`cenide` de su obra de registro (la de origen, la VAR o la
      de postventa), `ano`/`mes` del mes de la línea y `fec` su último día
      ([`#regla-p2`](#regla-p2)); hora, `can`, `pre`, cuenta del recurso en
      el centro de esa obra ([`#regla-analitica`](#regla-analitica)),
      `synckey` y `tex` como siempre; la `pos`, por obra y al final (F-090,
      [`#regla-orden`](#regla-orden)). Sus vinculados, al mismo parte con
      la partida del titular ([`#regla-vinculado`](#regla-vinculado)). Sus
      incidencias, como hoy.
    - **La partida de delegación de la obra X**: su hoja activa con código
      en `DELEGACION_PARTIDAS` (`CP.7`, `CP.07`) **o** con cuenta de
      subcuenta `DELEGACION_SUBCUENTA` (`CP0007`); ha de ser **una**. Es la
      propuesta del delegado (método `delegacion`, rotulado «partida de
      delegación») antes que los pasos de
      [`#regla-partida`](#regla-partida); sin ella o con varias, no hay
      propuesta y el motivo lo dice. Al registrar, la definida tiene que ser
      la de delegación de su obra de registro (en VAR y postventa, la de
      esa obra, no `var_paride` ni la de su obra original): si no, se omite
      nombrándola. Sin definida, el aviso de
      [`#regla-sin-partida`](#regla-sin-partida); confirmado, va sin
      partida.
    - **Lo que ya hay.** La idempotencia es global
      ([`#regla-conflicto`](#regla-conflicto)): lo ya registrado no se
      mueve. Pisado, línea al 0 % y capacidad cuentan las líneas de los
      partes del periodo de la obra **más** las del parte de delegación con
      esa `obride` y ese mes; una línea a mano del parte de delegación con
      la misma identidad es un pisado a confirmar que la edita en su sitio
      ([`#regla-cero`](#regla-cero)). Nunca un `DELETE` ni un cambio de
      una cabecera existente.
    - **Que no contamine lo demás.** Las líneas que no son de delegado no
      eligen nunca un parte de delegación; si era el único En registro de
      su obra y mes (GG en diciembre), se omiten con un motivo que pide el
      mensual a Administración, sin alta. Traer de Sigrid (las mensuales y
      los vinculados ya registrados con su comentario) y las sobrantes leen
      las líneas del parte de delegación por el mes y la obra **de la
      línea** ([`#regla-traer-sigrid`](#regla-traer-sigrid),
      [`#regla-obra-cero`](#regla-obra-cero)).
    - **Modo pruebas** ([`#regla-pruebas`](#regla-pruebas)): el parte de
      delegación es el de la obra de pruebas (se crea igual, con la marca de
      pruebas en la descripción); el de GG no se lee ni se escribe.
    - El código vive en `dedicacion-transfer/application/services/
      delegacion.py` (puro) y lo usan `registro_pipeline.py`,
      `registro_vinculados.py`, `lecturas_lote.py`, `poner_a_cero.py` y
      `sigrid_write_client.py`.

    *Pedido por Dir. Admón. el 2026-10-08 y concretado por Administración el
    2026-12-01; decidido por Pablo Gris el 2026-12-04 (D1 b: «el empleado
    tiene categoria delegado»; D2 a; D3 b: el transfer crea el parte; D5 b:
    sin partida, a confirmar; el resto, a) · F-053,
    `specs/F-053-delegados-gastos-generales/requirements.md`.*

## Acceso a datos y sistemas externos

| Sistema | Quién | Modo | Notas |
|---|---|---|---|
| `sigrid-api` (Function App) | api | **solo lectura** (`POST /api/sql/read`) | maestros de empleados y obras y catálogo de empresas (`auxemp`, F-032); consultas parametrizadas en `config/config.yaml` |
| `sigrid-api` | transfer | **escritura** | único punto de escritura del sistema; base `ruesma` siempre (`ruesma_rep` es réplica de solo lectura). Inserta y edita líneas `M*` en su sitio, nunca las borra ([`#regla-cero`](#regla-cero)). Lee además partes del periodo con su estado, cuentas analíticas del centro y cuentas de partida ([`#regla-analitica`](#regla-analitica)) y el historial de partidas de los recursos ([`#regla-partida`](#regla-partida)) y de los vinculados en la obra ([`#regla-vinculado`](#regla-vinculado)). Lee las líneas mensuales del periodo para traerlas al cuadrante ([`#regla-traer-sigrid`](#regla-traer-sigrid)) y para las sobrantes del registro, que **pone a 0** en su sitio sin borrar ([`#regla-obra-cero`](#regla-obra-cero)). Lee las posiciones (`pos`) de los partes donde inserta para agruparlo por persona, sin cambiar la de ninguna línea ([`#regla-orden`](#regla-orden)). Lee el tipo del recurso, la cuenta de las partidas que valida y los partes del año de la obra de delegación, y **crea** una cabecera de parte (`con` + `hmo`) al año si falta, con su alta propia ([`#regla-delegacion`](#regla-delegacion)); un `truncated` es error |
| PostgreSQL `dedicacion` | api | lectura y escritura | en local, `localhost`. Desplegado, **base propia dentro del servidor compartido `psql-albaranes-rs9k2`** (decisión del humano, 2026-08-20), esquema `public`, rol de aplicación propio y `PG_SSLMODE=require` |
| `dedicacion-transfer` | api | HTTP interno | `TRANSFER_BASE_URL`, timeout 180 s |

Reglas duras:

- Nadie más que el transfer escribe en Sigrid. La API no tiene credencial de
  escritura y no debe tenerla.
- **Topes de `sigrid-api`** (valores efectivos de la instancia `dev`
  comprobados el 2026-08-18, en `azure-apps/sigrid_api.md` §4.1): el tope de
  filas por petición es **500.000** (el 1.000 de la tabla de defectos es el
  del código, no el de la instancia), y `max_rows` por defecto es **200** si
  el cliente no lo pide. `SIGRID_MAX_ROWS=5000` está holgadamente dentro.
  Lo que manda de verdad es el **corte del balanceador a los 230 s**: una
  respuesta grande se lo come antes de llegar al tope de filas, así que
  paginar (`OFFSET / FETCH` con `ORDER BY ide`) sigue siendo obligatorio para
  cualquier extracción seria, y el campo `truncated` de la respuesta **no se
  ignora nunca**: significa respuesta incompleta, sin error. El cliente de la API ya lo
  trata así: si `truncated` viene a `true`, lanza `SigridError` en vez de
  seguir con datos a medias. No pagina —hoy no le hace falta con `max_rows`
  a 5.000 y unos 156 empleados—, así que si el volumen crece, lo que hay que
  añadir es paginación, no subir el tope.
  El **transfer** es la excepción, por decisión del humano del 2026-10-07
  (F-047): pide **200.000** (`SIGRID_MAX_ROWS`) porque lee el presupuesto
  entero de una obra (`obrparpar`) para resolver la partida, y con el 2.000
  fijo de antes las obras más grandes no se podían registrar (la 0696 tiene
  3.024 partidas; `BD`, 26.812). También lanza ante `truncated`.
- Documentación del sistema origen: `azure-apps/sigrid_api.md` (la pasarela)
  y `azure-apps/sigrid_tablas.md` (diccionario de tablas). No se duplican
  aquí, se enlazan.
- **Lotes del transfer** (F-055): `POST /api/registro/preflight-lote` y
  `POST /api/partidas/propuesta-lote` leen **agrupado** (una lectura por
  tipo, `IN` en trozos de 500 parámetros) y en **paralelo** hasta
  `SIGRID_LECTURAS_PARALELAS` lecturas a la vez contra `sigrid-api` (4 por
  defecto, 1-8; 1 = en serie). Lo leído vale solo para esa petición (sin
  caché entre peticiones); lo que no se precargó se lee de `sigrid-api`.
  El resultado de cada obra en un lote es el de su petición suelta. La api
  pide el preflight del periodo en **una** llamada al lote; `ejecutar`
  sigue por obra y en serie.
- Los tests unitarios no tocan ni Sigrid ni PostgreSQL
  (`services/dedicacion-transfer/tests/test_pipeline_offline.py` es el
  ejemplo a seguir).

## Infra y despliegue

**El despliegue está escrito y todavía sin ejecutar** (F-008, 2026-08-20).
Los scripts viven en `infra/`, los ejecuta **una persona** —no hay CI/CD— y
su manual es [`infra/README_dedicacion.md`](../infra/README_dedicacion.md).
Los tres servicios siguen corriendo en local: transfer (8006) → api (8090) →
front (8080), en ese orden. Los tres traen ya `Dockerfile` y `.dockerignore`.

**Qué expone y qué consume el proyecto:
[`docs/INTEGRACION.md`](INTEGRACION.md)**, que es la fuente de verdad y de la
que se copia `azure-apps/dedicacion.md`.

### Topología

Tres Container Apps en `rg-dedicacion-dev` (`spaincentral`), **solo el front
expuesto**:

| Container App | Puerto | Ingress | Réplicas |
|---|---|---|---|
| `ca-dedicacion-front` | 8080 | **externo** + Easy Auth (Entra) | min 1 / max 1 |
| `ca-dedicacion-api` | 8090 | interno | min 1 / **max 1** |
| `ca-dedicacion-transfer` | 8006 | interno | min 1 / **max 1** |

Los dos `max 1` no son ajuste de coste: el transfer inserta con `MAX(ide)+1`
bajo `UPDLOCK, HOLDLOCK` (§9) y dos réplicas se pisarían los `ide`; la
sincronización de maestros de la api no está diseñada para concurrencia.

**El ingress interno de la api es su control de acceso**, no una preferencia:
la api no tiene autenticación propia (`deps.py::obtener_usuario` lee la
cabecera `X-Usuario` y se la cree). El razonamiento completo, y por qué nadie
debe «arreglarlo» abriendo el ingress, está en `docs/INTEGRACION.md` §5.

### Se reutiliza, no se crea

`acralbaranesdev` (imágenes, por identidad gestionada; su usuario admin está
deshabilitado), `psql-albaranes-rs9k2` (base propia; somos el **quinto
inquilino** y no tocamos nada a nivel de servidor) y `sigrid-api`. **No se
crea Storage Account ni colas**: aquí no hay canal asíncrono.

### La base de datos ya no la crea el servicio

`dedicacion-api` arranca con `AUTO_CREATE_DATABASE=false` y **ni siquiera
abre la conexión de administración**: la base y el rol los crea una persona,
una vez, con `infra/crear_base_dedicacion.ps1`. Así la contraseña del
administrador de un servidor compartido por cinco proyectos no viaja a ningún
contenedor. Si la base falta, el arranque falla nombrándola y nombrando el
script que la crea.

### Timeouts encadenados

Cada salto espera **más** que el siguiente, y todos por debajo del corte del
balanceador de Azure:

| Salto | Variable | Local | Desplegado |
|---|---|---|---|
| navegador → front | (balanceador de Azure) | — | **230 s, no configurable** |
| front → api | `API_TIMEOUT_S` | 120 | **200** |
| api → transfer | `TRANSFER_TIMEOUT_S` | 180 | **180** |
| transfer → `sigrid-api` | `SIGRID_API_TIMEOUT_S` | 60 | 60 |

En local están al revés (el front se rinde antes que la api): el usuario
vería un error de un registro que sí se estaba haciendo. Se corrige al
desplegar, subiendo el front a 200 s.

Un registro grande puede pasar de esos 200 s (octubre de 2026, 56 obras:
~3,5 min): el proxy del front contesta 502 «Backend dedicacion-api
inaccesible» mientras la api y el transfer siguen y terminan. Por eso
(hotfix del 2026-11-11) la pantalla no trata un 502, un 504 ni un fallo de
red de `registro/ejecutar` como un registro fallido: cierra el modal, avisa
de que sigue en el servidor, bloquea el registro y a los 60 s
(`ESPERA_RECARGA_TRAS_CORTE` en `app.js`) recarga el cuadrante del mes para
que se vea qué quedó escrito. Cualquier otro error se enseña como siempre.
Registrar en segundo plano, con progreso, queda fuera de ese arreglo.

Desde F-078 el botón general registra un **paquete** (los seleccionados
o los visibles): menos trabajadores, menos obras y menos tiempo que el mes
entero, aunque uno sin filtros ni selección sigue siendo el mes y puede
cortarse igual (lo recoge el arreglo de arriba).

Desde F-055 el preflight del periodo es **una** llamada al lote del
transfer (`TRANSFER_TIMEOUT_S` le cubre entero) y las propuestas del mes se
calculan en un hilo de la api, por trozos de 10 obras, cada trozo con el
mismo límite de 180 s: ni el cuadrante ni las escrituras los esperan.

### Imágenes y secretos

Tag fechado `rAAAAMMDD-HHmm`, **nunca `latest`** y nunca reescribiendo un tag
publicado. Qué tag hay publicado por servicio consta en `infra/imagenes.json`,
versionado: es lo que responde «qué código está corriendo» sin abrir Azure.
Los secretos van en un Key Vault propio y se consumen por `keyvaultref` con
la identidad gestionada; ninguno viaja como valor ni entra en la imagen.

### El transfer: alta en modo pruebas; producción en real desde 2026-10-01

**Desde el 2026-10-01 el transfer desplegado está en modo real** por decisión
expresa del humano (ver `docs/INTEGRACION.md` §8, con el comando para volver).
El alta de un transfer nuevo sigue arrancando así:
`OBRA_PRUEBAS_FORZAR=true`: toda escritura va a la obra `0404` marcada
`PRUEBA-PORC` ([`#regla-pruebas`](#regla-pruebas)). **El despliegue termina
así, a propósito.** Salir de ahí exige dos señales explícitas en el script y
una decisión expresa del humano para una acción concreta.
