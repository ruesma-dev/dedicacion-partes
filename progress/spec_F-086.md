<!-- progress/spec_F-086.md -->
# F-086 · Resumen de la spec (spec-author, 2026-12-05)

Spec: `specs/F-086-lectura-mes-delegacion/` (requirements 117/150, design
243/250, tasks T1-T11). Rigor **`critico`**, confirmado con el disparador 2:
de esta lectura salen las sobrantes que el transfer pone a 0 en Sigrid
(`reglas_obra_cero` → `poner_a_cero`), no es una lectura para un informe.
Solo cambia el transfer (`sigrid_write_client.py`). No cruza la frontera.
F-086 queda en `spec_ready`.

## La causa, medida (SOLO LECTURA, empresa 1; design §2)

- **No hay índice de `hmo(ano, mes)`**, ni de periodo en `hmores`: las dos son
  montones (7.013 y 339.325 filas); `hmores` sí tiene índice en `hmoide`. La
  hipótesis del backlog no se sostiene.
- El SQL de antes filtra `hmo` por el periodo y baja por `hmoide`. El `OR`
  de `_PERIODO_DELEG` mezcla el periodo del parte (`m`) con el de la línea
  (`h`), así que el motor recorre `hmores`.
- **Arreglo medido: dos ramas con `UNION ALL`.** La del parte, por `m.ano`/
  `m.mes`, `m.obride` y `NOT _ES_DELEG`. La de delegación, por `h.ano`/`h.mes`,
  `h.obride` y `_ES_DELEG`. Mensuales de 11/2026: `dev` 0,59-1,21 s, F-053
  3,75-4,42 s y dos ramas 0,73-1,20 s. Los 12 meses de 2026 en dos vueltas dan
  0,92-1,46 s, frente a 0,90-1,90 s de `dev`. `OPTION (RECOMPILE)` no mejora
  nada (3,68-4,37 s).
- **Mismas filas:** 24 combinaciones iguales, con las mismas
  `LineaMensualSigrid` en el mismo orden. Son los meses 1, 6, 10, 11 y 12 de
  2026 y el 12 de 2025, con y sin recursos y con `solo_m` sí y no, y llegan a
  3.041 filas, 92 de ellas del parte de delegación. Los vinculados de 10 y
  11/2026 también salen iguales.
- **La propuesta del backlog** (dos lecturas con los `ide` de
  `partes_de_delegacion`) se descarta por dos motivos. Un viaje más a
  `sigrid-api` cuesta 0,5-1,1 s y ya no entra en 1,5 veces. Y no da el mismo
  conjunto: esa lectura solo mira `GG` y el año, mientras que `_ES_DELEG`
  reconoce el parte en cualquier obra y año (design §10).

## Lo que choca con el encargo: D1

El criterio «los tests de R23 de F-053 siguen sin cambiar» **no se puede
cumplir con ningún arreglo del SQL**. Cinco de esos tests fijan el texto de
`_PERIODO_DELEG`, el `CASE` de la obra y la lista exacta de parámetros
(design §6.4). La única vía sin parámetros nuevos era una pista como
`RECOMPILE`, y medida no mejora. Recomiendo (a): cambiar solo esas
aserciones. El nombre de cada test, sus datos y sus aserciones de
comportamiento se quedan como están, y las mismas filas las prueba un oráculo
en SQLite en memoria con el SQL de F-053 congelado (R13, D3). El prototipo
del oráculo dio las mismas filas el 2026-12-05. Con (b), que es no tocarlos,
F-086 no se puede hacer.

## Decisiones abiertas (design §9), con recomendación

| D | Pregunta | Recomendado |
|---|---|---|
| D1 | Los cinco tests de R23 que fijan el SQL | (a) cambian solo sus aserciones de texto y parámetros |
| D2 | Alcance | (a) las dos lecturas con marca, mensuales y vinculados (la de vinculados baja de 1,49 a 1,22 s de media en 10/2026) |
| D3 | Prueba automática de «las mismas filas» | (a) oráculo SQLite con el SQL de F-053 congelado, más la huella de M1 |

## MANUAL (humano, SOLO LECTURA; design §8)

Las dos se lanzan desde la copia principal (su `.env`), con la raíz del
código como argumento:

- **M1:** las huellas SHA-256 con `dev` y con la rama tienen que ser
  idénticas.
- **M2:** seis procesos alternados. La mediana de la rama tiene que ser como
  mucho 1,5 veces la de `dev` sin marca.

Ninguna escritura y ningún `ejecutar`.

Los scripts de medición están en el scratchpad de la sesión, en `f086/`
(`indices.py`, `variantes.py`, `variantes2.py`, `equivalencia.py`,
`estabilidad.py` y `sqlite_proto.py`), fuera del repo.
