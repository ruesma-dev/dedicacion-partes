<!-- specs/F-090-orden-parte-delegacion/requirements.md -->
# F-090 · En el parte de delegación, cada obra va seguida y al final

Rigor **`critico`** (design §0). **Solo `dedicacion-transfer`**. Enmienda
`#regla-orden` (F-079) para un solo parte: el de delegación del año (F-053).
Pedido por Administración el 2026-12-11: obra → recurso principal → recursos
auxiliares. Datos y causa en `progress/explore_F-090.md`.

**Decidido por el humano el 2026-12-11 («ok»)**: cada obra nueva va entera al
final, con los delegados mezclados porque manda la obra; los demás partes, con
las `pos` de hoy; ninguna línea existente cambia de `pos` (F-079 D1).
Noviembre no se arregla solo. D1 decidida: (a), va en F-091 (design §8).

## 0. Glosario

- **Parte de delegación**: el del año de la petición, el que F-053 elige o
  crea para las líneas de los delegados. En modo pruebas, el de la 0404.
- **Petición**: una llamada a `ejecutar`. La api hace una por obra de registro
  y en serie, por código de obra. Trae las líneas de esa obra, también las de
  su postventa.
- **Bloque**, **ancla** y **hueco**: los de F-079 (requirements §1).
- **Al final**: la primera `pos` es `MAX(pos) + PASO_POS` y cada línea
  siguiente suma `PASO_POS`.

## 1. Lo que cambia: el parte de delegación

- R1. CUANDO `ejecutar` inserta una línea de titular en el parte de
  delegación, el sistema debe colocar el bloque de ese delegado al final,
  aunque el delegado ya tenga líneas en el parte (de otra obra o de otro mes,
  con `synckey` o sin ella). (capa: unit)
- R2. CUANDO una petición inserta en ese parte líneas de dos delegados, el
  sistema debe poner un bloque detrás de otro, por el nombre (F-079 R3); tras
  la fase de vinculados, cada titular debe quedar seguido de los suyos. (capa:
  unit)
- R3. CUANDO se registran varias obras, petición a petición, en un parte de
  delegación con líneas de meses anteriores (con `synckey` y sin ella), el
  sistema debe dejar cada obra seguida, en el orden de las peticiones y detrás
  de todo lo que ya había. Ninguna línea existente cambia de `pos`. (capa:
  unit)
  - El caso lleva un delegado en tres obras y otro en la segunda, todos con
    vinculados. Con el código de hoy reproduce el tramo de noviembre.
- R4. CUANDO el parte de delegación se crea en esa misma petición, el sistema
  debe aplicarle R1 y R2 desde la primera línea (`pos` = `PASO_POS`). (capa:
  unit)

## 2. Volver a registrar el mismo mes

- R5. CUANDO se registra una obra nueva y el parte ya tiene otras de ese mes,
  el sistema debe ponerla al final, aunque su código sea menor. (capa: unit)
- R6. CUANDO se inserta un titular nuevo en una obra que ya está registrada
  (otro delegado u otra línea), el sistema debe ponerlo al final con sus
  vinculados, y no junto a su obra. (capa: unit)
- R7. CUANDO se inserta un vinculado de un titular que ya está en el parte
  (registrado o editado en su sitio), el sistema debe ponerlo detrás de ese
  titular y de los vinculados que ya tenga, si cabe en el hueco; SI no cabe,
  ENTONCES va al final (F-079 R7, sin cambios). (capa: unit)
  - Es el caso de la caja de obra que se vuelca después.
- R8. CUANDO se registra otra vez sin cambios, el sistema no debe insertar
  nada, ni leer posiciones, ni mover ninguna línea. (capa: unit)

## 3. Entre las dos fases de una petición

- R9. SI entre la fase de titulares y la de vinculados otra persona añade una
  línea al final del parte, ENTONCES el sistema debe poner los vinculados
  entre su titular y esa línea. (capa: unit)
- R10. SI la fase de vinculados falla y se repite el registro cuando ya hay
  otra obra detrás, ENTONCES el sistema debe poner los vinculados que faltan
  detrás de su titular y delante de esa otra obra. (capa: unit)

## 4. Incidencias y cierres de racha de un delegado

- R11. CUANDO la incidencia de un delegado va al parte mensual de su obra
  (F-053 R24, lo normal), el sistema debe colocarla como hoy, con F-079.
  (capa: unit)
- R12. CUANDO un `CIZ` o un cierre de racha va al parte de delegación de la
  petición, porque su inicio está ahí, el sistema debe ponerlo al final, en el
  bloque de su persona: detrás de los titulares nuevos y de sus vinculados.
  (capa: unit)

## 5. Lo que no cambia

- R13. El sistema debe dar las mismas `pos` que antes en todo parte que no sea
  el de delegación, también cuando la misma petición escribe en los dos. Ningún
  test anterior cambia. (capa: unit)
- R14. MIENTRAS F-053 esté apagada (`DELEGADO_TIPOS` vacío), el sistema debe
  colocar las líneas de los delegados con F-079. (capa: unit)
- R15. DONDE el modo pruebas esté activo, el sistema debe aplicar R1-R12 al
  parte de delegación de la obra de pruebas, y F-079 a su parte mensual.
  (capa: unit)
- R16. El sistema no debe emitir ningún `UPDATE` con `pos` ni ningún `DELETE`,
  y debe mantener las `synckey`, el contrato api ↔ transfer y una sola lectura
  de posiciones por fase que inserta. (capa: unit)

## 6. Documentación y verificación

- R17. `docs/ARCHITECTURE.md#regla-orden` debe enunciar la excepción del parte
  de delegación con su fecha y su spec; `#regla-delegacion` debe remitir a
  ella; `docs/INTEGRACION.md` debe decirla en §1 (fila `sigrid-api`) y en §7
  (que Administración reordene a mano). (capa: unit)
- R18. `azure-apps/dedicacion.md` debe recoger esos mismos dos textos, en un
  commit aparte y sin push. (capa: MANUAL, tasks T7)
- R19. En modo pruebas, dos meses seguidos de tres obras deben quedar en el
  parte de delegación de la 0404 como dicen R2, R3, R5, R7 y R8. (capa:
  MANUAL, tasks T8; escribe en Sigrid, exige el OK expreso del humano)

## 7. Fuera de alcance

- Mover lo ya escrito: noviembre lo termina de ordenar Retenciones a mano.
- Intercalar una obra nueva por su código entre las ya puestas (design §9).
- El mismo defecto en los partes que no son de delegación: D1 (design §8).
- La api y el front.
