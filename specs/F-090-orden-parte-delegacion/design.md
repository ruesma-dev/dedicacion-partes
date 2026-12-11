<!-- specs/F-090-orden-parte-delegacion/design.md -->
# F-090 · Diseño

## 0. Nivel de rigor

**`critico`**. Disparador 2 de «Niveles de rigor» (`CHECKPOINTS.md`): escribe
en producción en un recurso compartido. Cambia la `pos` de lo que el transfer
inserta en `hmores` (Sigrid, base `ruesma`), en un parte que mantiene
Administración, y el transfer desplegado está en modo real.

## 1. Servicio, límite y contrato

- **Solo `dedicacion-transfer`**, que es quien elige la `pos`. La api ya manda
  las obras por código y en serie, y eso basta para el orden pedido.
- Sin claves, rutas, variables ni lecturas nuevas. Se despliega solo el
  transfer, **antes de registrar diciembre**.

## 2. Causa y cambio

`_posiciones_fase_t` (`registro_pipeline.py`) busca el ancla de la persona con
`ancla_persona`. En un parte de una obra y un mes acierta. En el de delegación,
que junta todas las obras y los meses del año, falla de dos maneras:

- cuenta los vinculados de los `registro_id` de **esta** petición, y no los de
  la obra anterior. El bloque entra entre el titular anterior y sus
  vinculados;
- no mira el mes. La primera obra del mes entra detrás del último `MDEL` del
  mes anterior.

**El cambio**: en el parte de delegación, la fase de titulares no busca ancla.
`colocar` ya pone al final, entero y por nombre, el bloque que no la tiene
(F-079 R3 y R5).

```python
# _posiciones_fase_t, antes del bucle por parte
delegacion = {p.ide for p in pf.partes if p.delegacion}
...
ancla=(None if hmoide in delegacion
       else ancla_persona(lineas, recurso_ide=recurso,
                          registros=registros.get(recurso, set()))),
```

- `pf.partes` trae el parte de delegación del año si la petición tiene alguna
  línea de delegado que vale, también si luego sale «ya registrada».
  `_crear_parte_delegacion` rellena su `ide` en el mismo objeto antes de
  llegar aquí (R4).
- Si el parte aún no existe y nada lo crea, su `ide` es `None` y no casa con
  ningún `hmoide`. No hace falta una guarda.
- Si se escribe de otra forma, hay que ajustar la comprobación «codigo F-090»
  del script de `progress/manual_F-090.md`, que busca `p.delegacion}`.

**La fase de vinculados no cambia.** `ancla_titular` busca por el `ide` o la
`synckey` de **su** titular, no por la persona, y en este parte ya es correcta.

## 3. Cómo queda cada caso

Simulado el 2026-12-11 sobre el código de hoy y con el cambio, con un Sigrid en
memoria (sin red). Tres obras; delegado A en las tres y B en la segunda; el
parte ya tenía dos bloques de A sin `synckey`, hasta la `pos` 384. `T1` es el
titular del registro 1 y `v1` cada uno de sus vinculados.

| | Orden por `pos`, desde el último titular previo (256) |
|---|---|
| Hoy | T1 272 · T2 276 · T4 277 · v4 278 · v4 279 · v2 280 · v2 284 · v1 288 · v1 304 · previas 320 y 384 · T3 448 · v3 512 |
| F-090 | previas 320 y 384 · T1 448 · v1 512 · v1 576 · T3 640 · v3 672 · T2 704 · v2 768 · v2 832 · T4 896 · v4 960 · v4 1024 |

«Hoy» reproduce el dibujo de noviembre: los titulares seguidos, los auxiliares
en orden inverso y todo dentro del mes anterior. (T3 va delante de T2 porque B
se llama, en la simulación, antes que A.)

| Caso | Qué pasa | Requisito |
|---|---|---|
| Obra nueva con otras del mes ya puestas | Al final, aunque su código sea menor | R5 |
| Segundo delegado, u otra línea, en una obra ya registrada | Al final: esa obra queda en dos sitios | R6 |
| Vinculado nuevo (la caja que llega después) | Detrás de su titular. Entre una obra y la siguiente quedan 64; entre dos delegados de la misma obra, lo que sobre de repartir 64. En noviembre los huecos son de 2: cabe uno y, si llegan más, van al final | R7 |
| Titular borrado a mano en Sigrid que se vuelve a registrar | Al final; sus vinculados se quedan donde estaban | R6 |
| Delegados registrados en dos veces (uno a uno con «⇪ Sigrid») | Las obras del segundo, detrás de todas las del primero. Para el orden por obra hay que registrarlos **en la misma tanda** | R5 |
| Otra persona edita el parte a la vez | Cada fase relee las posiciones. Lo que se añada al final entre las dos queda detrás de los vinculados (R9). Si coincide al milisegundo, dos líneas con la misma `pos`, como hoy: no se rompe nada | R9 |
| Otro usuario registra a la vez en la plataforma | `ejecutar` corre entero, una petición cada vez y en una sola réplica: las obras de los dos se alternan, pero ninguna se parte | R3 |
| La fase de vinculados falla | El titular queda en su sitio con 64 detrás; al repetir, caben | R10 |

**Incidencias y cierres.** La incidencia de un delegado va hoy al parte mensual
de su obra (F-053 R24) y ahí no cambia nada (R11). Al parte de delegación solo
llega un `CIZ` (o un cierre de M−1) cuya línea de inicio esté en él, y esas
solo las escribe Administración a mano (en 2026 hay un par, de julio, ya
cerrado). Va en el bloque de su persona, al final (R12). **Límite aceptado**:
si la petición no lleva ninguna línea de delegado de ese año (obra solo con
incidencias, o el cierre de diciembre al registrar enero), el transfer no sabe
que ese parte es el de delegación y usa F-079, como hoy.

## 4. Ficheros a crear (tests sin red ni BBDD)

- `services/dedicacion-transfer/tests/test_f090_orden_delegacion.py`: R1-R16.
  Doble: `ClienteF053` (`test_f053_pipeline.py`) más una memoria de
  posiciones como la de `ClientePos` (`test_f079_pipeline.py`): cada `INSERT`
  queda en ella y la fase siguiente lo ve. Necesita tres obras con su `CP.7`,
  con los `ide` inventados y **propios del fichero nuevo** (`monkeypatch`
  sobre `OBRAS` y `PARTIDAS`, sin tocar `test_f053_pipeline.py`).
- `services/dedicacion-transfer/tests/test_f090_docs.py`: R17, como
  `test_f079_docs.py`.

## 5. Ficheros a modificar

| Ruta | Qué cambia |
|---|---|
| `services/dedicacion-transfer/application/pipelines/registro_pipeline.py` | `_posiciones_fase_t`: §2 y su docstring. Firma igual. Capa application |
| `docs/ARCHITECTURE.md` | `#regla-orden`: punto nuevo «**El parte de delegación, por obra**» (§6) y la firma de la decisión; en `#regla-delegacion`, «Cada línea, a su obra», la `pos` remite a él |
| `docs/INTEGRACION.md` | §1, fila `sigrid-api`: «Desde F-090 …». §7, fila «Que Administración reordene a mano»: lo nuevo, detrás de su última línea, **salvo en el parte de delegación, donde cada obra nueva va al final** |
| `azure-apps/dedicacion.md` (otro repositorio) | Los mismos dos textos y la nota de cabecera «pendiente de desplegar» |
| `progress/manual_F-090.md` | Ya creado con esta spec: los comandos de T8. Se le añade el resultado |

**NO se tocan**: `posiciones.py` (`colocar`, `ancla_persona`,
`ancla_titular`); `registro_vinculados.py`; `delegacion.py`; `rachas.py`;
`sigrid_write_client.py`; `config/settings.py`;
`prueba_escritura_porcentajes.py`; la api, el front y las copias de `partes`;
ningún test anterior (si uno pide cambio, PARA y se pregunta).

Sin SQL nuevo, ni en Sigrid ni en PostgreSQL.

## 6. Texto de la regla (`#regla-orden`)

> **El parte de delegación, por obra.** Ese parte
> ([`#regla-delegacion`](#regla-delegacion)) junta todas las obras y los
> meses del año, y Administración lo quiere por obra → delegado → auxiliares.
> Ahí un titular no va junto a su ancla: cada obra nueva va **entera al
> final**, con los delegados por nombre y cada uno seguido de sus vinculados.
> El orden entre obras es el de registro (la api las manda por código). Un
> vinculado que llega después sigue yendo detrás de su titular si cabe. Una
> obra registrada más tarde queda al final aunque su código sea menor.

Firma: «Decidido por Pablo Gris el 2026-12-11 («ok»), a petición de
Administración del mismo día · F-090», con la ruta de esta spec. La de F-079 se
queda.

## 7. Frontera

**¿Cruza la frontera del proyecto? Sí.**

- **Qué cambia**: el valor de `hmores.pos` de los titulares (y, detrás, de sus
  vinculados) que el transfer inserta en el parte de delegación de Sigrid,
  compartido con Administración. Ni endpoint, ni tabla, ni campo, ni variable.
- **Documento**: `azure-apps/dedicacion.md`, §1 (fila `sigrid-api`) y §7 (fila
  «Que Administración reordene…»). Tras `git pull --rebase`, en un commit
  aparte; el push lo hace el humano.
- `partes` no escribe en ese parte ni lee nuestra `pos`: no hay aviso que dar.

## 8. Decisiones

**El mismo defecto, en producción y en otros partes.** La primera causa de §2 se
da en cualquier parte que reciba varias peticiones con la **misma persona**. En
postventa está comprobado con la simulación; en los cierres, leyendo el código.

- **Postventa** (`POSTV2`): un parte al mes para la postventa de todas las
  obras. Un trabajador con postventa en dos obras y con vinculados sale hoy
  T1 · T2 · v2 · v2 · v1 · v1.
- **Cierre de racha** en el parte de otra obra o de M−1, si el inicio lo puso
  Administración: el `CIZ` puede quedar entre el titular y sus vinculados.
- **Modo pruebas**: todas las obras caen en el mensual de la 0404. Solo afecta
  a las pruebas.
- En la obra `VAR` no pasa: todas sus entradas viajan en una sola petición.

Medido por el líder el 2026-12-11 (`progress/explore_F-090.md`): en la postventa
de noviembre, 23 de 57 titulares (10 personas) tienen los auxiliares separados
por esta causa. El correo de Administración da por bueno el resto de partes: no
lo ha visto ahí. Con ese dato el líder recomendó (b).

| Decisión | Opciones | Recomendado | Decidido |
|---|---|---|---|
| D1 El mismo defecto en el parte de postventa (y en los cierres) | (a) Fuera de F-090: alta de una feature pequeña con el arreglo de (b), que cambia `pos` en partes normales. (b) Aquí: `ancla_persona` cuenta también los vinculados de los titulares de esa persona que ya están en el parte (su `registro_id` sale de la `synckey`). Son unas 5 líneas y 3-4 tests más, pero deja de cumplirse el tercer `acceptance` («en los demás partes, las mismas `pos`») y obliga a revisar todos los partes antes de diciembre. (c) No hacer nada | (a) | **(a)**, el humano el 2026-12-11 («a»): alta de F-091 |

## 9. Riesgos y alternativas descartadas

- **Descartado: usar solo (b) de D1 también en el parte de delegación.**
  Arregla la primera causa y no la segunda (las líneas de Administración no
  llevan `synckey`), y agrupa por delegado, no por obra.
- **Descartado: anclar a la última línea de la misma obra y mes.** Dejaría
  junto a su obra lo que R6 manda al final. Pide leer `obride`, `ano` y `mes`
  de cada línea, reglas nuevas de hueco, y no se puede probar en la 0404 (ahí
  toda `obride` es la misma). Es un caso raro: no compensa.
- **Descartado: intercalar la obra por su código.** Además de lo anterior,
  pide el código de cada `obride` del parte.
- **Descartado: un `if` por el código de obra `GG`.** En pruebas el parte es
  de la 0404, y `GG` tiene además sus partes mensuales, que no cambian.
- **Riesgo: la `pos` crece** 64 por línea al final. En noviembre iba por
  48.000 tras once meses; es el mismo paso con el que añade Sigrid.
- **Riesgo: desplegar después de registrar diciembre.** Saldría como
  noviembre, y lo escrito no se mueve.
