<!-- specs/F-084-casado-partida-por-nombre/requirements.md -->
# F-084 · Casado de partida por nombre: exacto, solo `res`, abreviaturas, empates y viajes

Rigor **`critico`** (design §0): decide la partida que se escribe en Sigrid.
Toca **`dedicacion-transfer`** (regla pura) y, solo si se acepta la regla de
viajes (D8), **dos tablas de rótulos** de la api y del front (design §1).
Origen: dos correos de Administración del 2026-12-03 (la 0729 y los gastos de
viaje). Medida y lecturas: `progress/explore_F-084.md`.

**Decidido por el humano el 2026-12-03**: D1, «primero comparar sin la
tolerancia fonética y luego, si no encuentra más, pasar a fonética»; D2, «mete
también que compare solo contra descripción corta». Lo marcado `[Dn]` sigue la
opción recomendada de design §8 y cambia si el humano elige otra.

Glosario. **Casamiento**: el paso (c) de `#regla-partida`
(`resolver_normal` → `match_partida`). **Casar por nombre**: que la hoja salga
`auto_nombre`. **`res`**: la descripción corta de la partida; **`tex`**: su
texto largo. **Clave**: la tupla con la que el casador ordena las hojas
(puntuación, rol exacto, puntuación de rol, aciertos de nombre). **Viaje**:
un vinculado de tipo `VIAJE` (`auxrestip.cod`).

## 1. El nombre (transfer, `partida_matcher.py`)

- **R1.** `[D1]` El casador debe comparar primero el nombre del trabajador
  **exacto**: una palabra suya de 4 letras o más, normalizada (sin acentos ni
  signos, en minúsculas), cuenta si es **igual** a una palabra de `res`. Sin
  plegado fonético, sin distancia de edición y sin prefijos. (capa: unit)
- **R2.** `[D1, D3]` CUANDO en la pasada exacta ninguna hoja case por nombre,
  el sistema debe repetir el casamiento con la tolerancia fonética de hoy
  (plegado, distancia ≤ 1, prefijo de 4 letras). Si en la exacta casa alguna,
  la fonética no se hace. (capa: unit)
- **R3.** `[D2]` En las dos pasadas, el nombre se debe comparar **solo** con
  `res`, nunca con `tex`, también cuando `res` está vacío (entonces el nombre
  no casa). (capa: unit)
- **R4.** El casado de la **categoría** con el rol de la partida no debe
  cambiar, salvo R5: el rol es `res` hasta el primer paréntesis (o `tex` si
  `res` está vacío), con plegado, distancia ≤ 1 y prefijo de 4 letras, umbral
  0,50, como hoy. `[D6]` Una sola palabra de la categoría casada por prefijo
  sigue bastando. (capa: unit)

## 2. Abreviaturas de categoría

- **R5.** `[D4]` El casador debe leer `ING` como `INGENIERO`, `ADMVO` como
  `ADMINISTRATIVO` y `AYTE` como `AYUDANTE`, con o sin punto, en la categoría
  del trabajador y en el rol de la partida. La lista es cerrada y vive en
  `partida_matcher.py`. (capa: unit)
- **R6.** `[D4]` El ámbito (`ambito_categoria`) debe usar esas mismas
  palabras: «ING. INSTALACIONES» y «ADMVO OBRA» buscan solo en `CI`, y el
  selector sale con el botón CI cuando no hay propuesta. (capa: unit)

## 3. Empates

- **R7.** `[D5]` SI dos o más hojas empatan en la mejor clave y sus `res`,
  normalizadas, no son todas iguales, ENTONCES el casamiento no debe proponer
  y la propuesta pasa al paso siguiente (último parte). Nunca «la primera del
  presupuesto». (capa: unit)
- **R8.** `[D5]` CUANDO todas las empatadas tienen la misma `res` normalizada
  (`CAPATAZ` y `CAPATAZ` en `CI.01.08` y `CI.01.08_1`), el sistema debe
  proponer la de código menor en orden natural (`clave_orden_codigo`), sea
  cual sea su orden en el presupuesto. (capa: unit)
- **R9.** El caso de la 0729 debe quedar cubierto por un test con un
  presupuesto inventado que lo reproduce: categoría «ING. INSTALACIONES»,
  nombre de pila de 4 letras que casa fonéticamente con «irán» en el `tex` de
  partidas de fontanería de `CD`, partidas «INST. …» que casaban la categoría
  por prefijo, y `CI.01.16` y `CI.01.17` «INGENIERO INSTALACIONES». Hoy
  propone una de `CD`; con F-084 ninguna de `CD`, sino `CI.01.16` (R8).
  (capa: unit)
- **R10.** El orden de la propuesta (parte anterior → casamiento → último
  parte, F-055 R38) no debe cambiar; con un empate de R7, el último parte
  decide si hay uno. (capa: unit)

## 4. Vinculados (`reglas_vinculados.py`)

- **R11.** `[D7]` El casado por nombre de un vinculado debe seguir como en
  F-068 (categoría = descripción del tipo, nombre = descripción del recurso,
  hoja a hoja), con R3 (solo `res`) y R5. Ningún test de F-068 cambia por
  esto. (capa: unit)

## 5. Viajes `[D8, D9]` (transfer, `reglas_vinculados.py`)

- **R12.** CUANDO un viaje no tiene elegida, su titular va a una partida `CI*`
  de una obra normal y su historial en la obra no propone (F-068 R2), el
  sistema debe proponerle la **partida de viajes**: la única hoja activa `CI*`
  cuya `res` tiene la palabra `VIAJE` o `VIAJES`. Método `viaje`, origen
  «partida de viajes». (capa: unit)
- **R13.** SI hay varias partidas de viajes, ENTONCES el sistema debe tomar la
  única del capítulo CI.4 (`desempate_ci4`); si no la hay, el viaje queda sin
  propuesta con el motivo `varias_viajes`. (capa: unit)
- **R14.** SI la obra no tiene partida de viajes, ENTONCES el sistema debe
  proponer la **partida del titular**, método `viaje`, origen «la del
  trabajador». (capa: unit)
- **R15.** SI tampoco el titular tiene partida, ENTONCES el sistema debe
  proponer la **partida de vehículos**: la única hoja activa `CI*` cuya `res`,
  normalizada, es `VEHICULO` o `VEHICULOS` (varias: la única del CI.4); método
  `viaje`, origen «vehículos». Si no, sin propuesta con el motivo
  `sin_viaje`. (capa: unit)
- **R16.** Un viaje nunca debe pasar por su cuenta (`ci_tipo`), el nombre ni el
  capítulo CI.4 de F-068: la cuenta genérica `CIIN10` no lleva a «GASTOS
  ESTABLECIMIENTO», y «GASTOS DESPLAZADOS» no es partida de viajes. Postventa,
  VAR y titular en partida no `CI*`: con el titular, como hoy (F-044 R17).
  (capa: unit)
- **R17.** Al registrar, la propuesta guardada de método `viaje` debe contar
  como propia (`METODOS_PROPUESTA_PROPIA`): se valida por `ide` y se escribe
  tal cual, o se omite nombrándola si no vale. (capa: unit)
- **R18.** La api debe guardar las propuestas de método `viaje`
  (`METODOS_PROPUESTA_VINCULADO`) y rotularlo «regla de viajes» en
  `TEXTOS_ORIGEN`; el front, igual en `rotuloOrigen`. Los motivos nuevos, en
  palabras en `por_que_sin_ci`, caben en los 300 de `sigrid_motivo`. (capa:
  unit)

## 6. Lo que no cambia

- **R19.** `text_match.py` y `partida_catalog.py` deben quedar byte a byte
  como en `dev` (`f1040c7`), y siguen siendo copias de `partes`. (capa: unit)
- **R20.** Postventa (`#regla-p5`), VAR, delegados (F-053), parte anterior,
  último parte, la validación por `ide` y el contrato api ↔ transfer (salvo el
  valor nuevo `viaje`) no deben cambiar. Ningún test anterior cambia, salvo el
  que fija la lista de métodos de la subfila (`test_f068_r17_metodos_de_
  propuesta_de_subfila`, R18); si otro lo pide, PARA y se pregunta. (capa:
  unit)

## 7. Documentación y verificación

- **R21.** `docs/ARCHITECTURE.md` debe decir el casamiento nuevo en
  `#regla-partida` y la regla de viajes en `#regla-vinculado`, con fecha y
  spec; la cabecera de `partida_matcher.py` debe decir que ya no es copia
  literal de `partes` desde F-084. (capa: unit)
- **R22.** Con el código de la rama y lecturas de Sigrid, la propuesta de la
  0729 de noviembre a los dos «ING. INSTALACIONES» no debe ser de `CD`, y el
  recuento de octubre y noviembre debe dar lo de `progress/explore_F-084.md`
  §3. (capa: MANUAL, solo lectura, `progress/manual_F-084.md` M1-M2)
- **R23.** `[D10]` Al desplegar, las propuestas guardadas con método `auto_*`
  de los periodos abiertos y sin elegida se deben recalcular con la regla
  nueva. (capa: MANUAL, M3; escribe en la base `dedicacion` de producción y
  exige el OK expreso del humano para esa acción)

## 8. Fuera de alcance

- Arreglar la copia de `partes` (`partes-persistencia`): tiene el mismo fallo;
  el líder avisa al humano al cerrar (tasks T10).
- Vincular los recursos `VIAJE` en Sigrid: hoy los 19 tienen el campo
  «Recurso Asociado» vacío (explore §4). Es tarea de Administración.
- Cambiar el casado de categoría más allá de R5, `ultimo_parte` o la
  identificación por cuenta de los demás vinculados.
