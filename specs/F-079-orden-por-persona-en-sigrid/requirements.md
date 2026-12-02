<!-- specs/F-079-orden-por-persona-en-sigrid/requirements.md -->
# F-079 · En Sigrid, las líneas del parte se ven agrupadas por persona

Rigor **`critico`** (design §0, D4). **Solo `dedicacion-transfer`**: la api y
el front no cambian, y el contrato api ↔ transfer tampoco (design §1).
Petición de negocio del 2026-11-22 (punto 10): «al registrar en Sigrid, el
orden de visualización en Sigrid ver si es por entrada, para que se registre
agrupado por persona, y no por item como ahora».

**D1-D8 DECIDIDAS** el 2026-12-02 por el humano: la (a) en todas («ok a
todo», design §9). Los R marcados «(Dn)» salen de esa decisión.

## 0. Lo que hay (exploración, `progress/explore_F-079.md`)

- **Sigrid enseña el parte por `hmores.pos`.** Añade al final con
  `MAX(pos)+64` e intercala con el punto medio.
- **Hoy el transfer escribe «por item».** Inserta al final, a 64 de
  distancia: todos los titulares, luego las incidencias y, en otra fase,
  todos los vinculados.
- **Administración ya agrupa a mano.** En octubre movió en la pantalla 312
  de 898 líneas nuestras (10 de 37 partes): cada titular seguido de sus
  vinculados, y las personas por orden alfabético.
- **Se puede hacer para lo que el transfer inserta**, sin tocar ninguna línea
  existente.
- **No se puede para lo ya escrito ni para las líneas ajenas** sin cambiar
  su `pos`: D1 y D2.

## 1. Glosario

- **Persona**: el recurso del trabajador (`recurso_ide` de la línea de %).
  Sus vinculados son de su persona por su `registro_id`.
- **Bloque**: las líneas nuevas de una persona en un parte, en una fase.
- **Ancla de una persona** en un parte: la de mayor `pos` entre sus líneas
  ya presentes en ese parte (design §2.2). Cuentan:
  - las de su recurso con hora `M*` o `synckey porcentajes:…`;
  - nuestros vinculados de sus `registro_id`.
- **Hueco**: las `pos` libres entre el ancla y la línea siguiente del parte.

## 2. Orden de lo que se inserta

- R1. CUANDO `ejecutar` inserta en un parte líneas de varias personas, el
  sistema debe darles `pos` en bloques por persona, sin ninguna línea nueva
  de otra persona entre dos líneas nuevas de la misma. (capa: unit)
- R2. (D6) Dentro del bloque, el sistema debe poner este orden:
  1. cada línea de % del titular, por `registro_id`;
  2. justo detrás de cada una, sus vinculados nuevos, por `recurso_ide` como
     hoy;
  3. al final, las incidencias (`CI*`/`CIZ`) y los cierres de racha de esa
     persona que caen en ese parte.
  (capa: unit)
- R3. (D5) CUANDO varios bloques van al final del parte, el sistema debe
  ordenarlos por el nombre de la persona: mayúsculas, sin tildes, como lo
  manda la api. Los bloques sin nombre van detrás, por `recurso_ide`.
  (capa: unit)
- R4. (D8) CUANDO la persona ya tiene ancla en el parte y su bloque cabe en
  el hueco, el sistema debe colocar el bloque en ese hueco, repartido a
  partes iguales (design §2.3). (capa: unit)
- R5. SI la persona no tiene ancla en el parte, o su bloque no cabe en el
  hueco, ENTONCES el sistema debe colocar el bloque entero al final, como
  hoy. El bloque nunca se parte. (capa: unit)
  - Al final quiere decir: la primera `pos` es `MAX(pos)+PASO_POS` y cada
    línea siguiente suma `PASO_POS` más.
- R6. CUANDO el bloque de la fase de titulares lleva titulares con
  vinculados por escribir, el sistema debe dejar sitio detrás de cada titular
  para esos vinculados al calcular el reparto del hueco. Es la «reserva» de
  design §2.3. (capa: unit)
- R7. CUANDO se inserta un vinculado y la línea de su titular está en el
  parte, el sistema debe ponerlo detrás del ancla del titular: la mayor
  `pos` entre la línea del titular y nuestros vinculados de ese
  `registro_id`. Si no cabe, va al final, con R5. (capa: unit)
  - Cuenta cualquier línea de titular: ya registrada, editada en su sitio o
    insertada en esta misma ejecución.
- R8. El sistema debe dar a cada línea nueva una `pos` entera mayor que 0 y
  distinta de la de cualquier otra línea del parte, leída o nueva.
  (capa: unit)
- R9. MIENTRAS una ejecución escribe en varios partes, el sistema debe
  colocar cada parte por separado, con sus propias anclas y su propio final.
  Por ejemplo, la obra y la postventa, o el parte de M−1 de un cierre.
  (capa: unit)

## 3. Lo que no se toca

- R10. (D1, D2) El sistema no debe cambiar la `pos` de ninguna línea que ya
  exista en el parte, nuestra o ajena: ninguna sentencia `UPDATE` del
  registro lleva `pos`. (capa: unit)
- R11. CUANDO una línea se edita en su sitio, el sistema debe conservar su
  `ide` y su `pos`, como hoy (`#regla-cero`). Eso vale para las líneas al
  0 %, los pisados confirmados, la `fec` de una incidencia, el `tex` y las
  sobrantes a 0. Lo que se inserta para esa persona se coloca con R4-R7.
  (capa: unit)
- R12. (D3) El sistema debe escribir la misma `synckey` que hoy en cada
  línea. La `pos` no forma parte de la identidad ni del conflicto
  (`CAMPOS_CLAVE` igual). (capa: unit)
  - Registrar otra vez sin cambios no debe insertar ni mover nada.
- R13. El sistema no debe emitir ningún `DELETE`, como hoy. (capa: unit)

## 4. Lecturas

- R14. CUANDO una fase va a insertar, el sistema debe leer las posiciones de
  los partes destino en **una** lectura agrupada (`hmoide IN`, en trozos de
  `LOTE_PARAMETROS`), y no con un `max_pos` por parte. Cada fila trae `ide`,
  `pos`, `reside`, la hora y la `synckey`. (capa: unit)
  - Las fases son dos: titulares, incidencias y cierres; y vinculados.
- R15. SI una fase no inserta nada, ENTONCES el sistema no debe leer
  posiciones (como F-051 R8). (capa: unit)
- R16. SI la lectura de posiciones vuelve `truncated` o falla, ENTONCES el
  sistema no debe escribir nada de esa fase y el error sube, como cualquier
  lectura. (capa: unit)

## 5. Contrato, documentación y despliegue

- R17. El sistema debe mantener las peticiones y respuestas de
  `/api/registro/preflight`, `-lote` y `ejecutar` sin campos nuevos ni
  quitados. No hay variable de entorno nueva: `PASO_POS` sigue. (capa: unit)
- R18. `docs/ARCHITECTURE.md` debe enunciar la regla en un ancla nueva,
  `#regla-orden` (la 26), y `test_f002_fuente_unica.py` debe incluirla en
  `ANCLAS`. `docs/INTEGRACION.md` debe decir en §1 y §7 qué `pos` escribe
  el transfer. (capa: unit)
- R19. Al desplegar, `azure-apps/dedicacion.md` se refresca desde
  `docs/INTEGRACION.md` en un commit aparte en `azure-apps`. Sin push. (capa:
  MANUAL, tasks T12)

## 6. Verificación con el humano (MANUAL, modo pruebas)

- R20. En modo pruebas, el registro debe dejar en el parte de la obra `0404`
  cada titular seguido de sus vinculados y las personas por orden alfabético.
  En Sigrid, el humano debe ver ese mismo orden en pantalla. (capa: MANUAL,
  tasks T8 y T10)
  - Modo pruebas: `OBRA_PRUEBAS_FORZAR=true`, mes 2032-05, sin parte previo.
- R21. En ese parte, al registrar después un vinculado nuevo de una persona
  ya registrada, la línea debe quedar detrás de su titular, entre las de
  esa persona. Ninguna otra línea del parte cambia de `ide` ni de `pos`.
  (capa: MANUAL, tasks T9)

## 7. Fuera de alcance

- Reordenar lo ya escrito: el mes de octubre y lo copiado por Administración
  (D1).
- Mover líneas de Administración o de `partes` (D2).
- Colocar un bloque nuevo entre los bloques existentes por orden alfabético.
  R3 ordena solo lo que esta ejecución añade al final (design §10).
- La api, el front y `partes`.
