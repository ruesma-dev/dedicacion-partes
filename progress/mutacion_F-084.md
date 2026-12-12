<!-- progress/mutacion_F-084.md -->
# F-084 · Campaña de mutación

Generado por `python -m harness.mutacion --feature F-084 --workers 4` el 2026-12-12 14:20.

## Alcance

Origen del diff: **rama** (`531f87829eb8b3e729204c06f6f8ff42e9acda51` .. `feature/F-084-casado-partida-por-nombre`).

| Fichero | Líneas en alcance | Mutantes generados |
|---|---|---|
| `services/dedicacion-api/application/envio_registro.py` | 1 | 0 — sin mutantes |
| `services/dedicacion-api/application/registro_sigrid.py` | 2 | 0 — sin mutantes |
| `services/dedicacion-transfer/application/pipelines/registro_vinculados.py` | 9 | 1 |
| `services/dedicacion-transfer/application/services/partida_matcher.py` | 117 | 24 |
| `services/dedicacion-transfer/application/services/propuesta_partida.py` | 32 | 20 |
| `services/dedicacion-transfer/application/services/reglas_vinculados.py` | 75 | 14 |
| `services/dedicacion-transfer/infrastructure/sigrid/sigrid_write_client.py` | 8 | 6 |
| **Total** | **244** | **65** |

## Totales

| Métrica | Valor |
|---|---|
| Mutantes generados | 65 |
| Mutantes evaluados | 38 |
| Muertos | 35 |
| Supervivientes | 3 (todos medidos: sin mapa no se poda) |
| Timeouts | 0 |
| Indeterminados | 0 |
| Timeouts repasados en serie | 0: ningún mutante agotó el reloj |
| Sin veredicto (base rota) | 0 |
| Tiempo total | 814.8 s |
| SHA de HEAD medido | `d8a6ea43dd495668854403c3512e4a6bb7fd8e82` |
| Línea base (s) — `C:/Users/pgris/AppData/Local/Temp/mutacion_F-084_2_gbj8hl/wk_0/services/dedicacion-transfer` | 92.0 |
| Línea base (s) — `C:/Users/pgris/AppData/Local/Temp/mutacion_F-084_2_gbj8hl/wk_1/services/dedicacion-transfer` | 90.2 |
| Línea base (s) — `C:/Users/pgris/AppData/Local/Temp/mutacion_F-084_2_gbj8hl/wk_2/services/dedicacion-transfer` | 93.3 |
| Línea base (s) — `C:/Users/pgris/AppData/Local/Temp/mutacion_F-084_2_gbj8hl/wk_3/services/dedicacion-transfer` | 91.9 |
| Media por mutante evaluado (s) | 21.4 |
| Timeout efectivo por mutante (s) | 187 — derivado de la línea base × 2.0 |
| Suelo configurado (s) | 120 |
| Workers | 4 |
| Un mutante por línea | sí — 65 generados → 38 candidatos, uno por línea |
| Muestreo | no: campaña completa (38 candidatos ≤ tope 100 del nivel `critico`) |
| Selección de tests | desactivada (por defecto): todo con la suite entera, como la 1.9.0 |
| SHA del mapa | n/d |
| Medición del mapa (s) | n/d |
| Tests en la suite | n/d |
| Tamaño medio del subconjunto | n/d |
| Revalidados con la suite entera | n/d |
| Subconjuntos descartados | n/d |
| Podados (sin ejecutar) | n/d |
| Tiempo ahorrado por la poda (s) — derivado: podados × línea base | n/d |
| Media por mutante juzgado con la suite entera (s) | 62.4 (38 mutantes) |

## Cómo se juzgó

- Cada mutante con la **suite entera**, como en la 1.9.0: la selección de tests está apagada por defecto (en la suite del propio arnés costó más de lo que ahorró). Se enciende con `--con-seleccion` en la orden o con `mutacion.seleccion_de_tests: true` en `harness/rigor.local.json`; la orden manda sobre la clave.


## Supervivientes

Cada superviviente es una línea que ningún test comprueba de verdad, o una mutación equivalente. Distinguirlo es trabajo del implementer: ningún análisis puede quedarse sin completar al cerrar la feature.

### 1. `services/dedicacion-transfer/application/services/partida_matcher.py:205` [booleano]

- Original: `empatadas = [m for clave, (_, m) in zip(claves, puntuadas, strict=True)`
- Mutado:   `empatadas = [m for clave, (_, m) in zip(claves, puntuadas, strict=False)`
- Juicio: MEDIDO

#### Análisis

> Por qué ningún test lo caza: `claves` se construye una línea antes con una
> comprensión sin filtro sobre `puntuadas`, que es una lista: las dos miden
> siempre lo mismo, y `strict` solo cambia algo si miden distinto.
> Demostración (desde `services/dedicacion-transfer`): `.venv/Scripts/python.exe -c "p=[((1,),0),((2,),1)]; c=[k for k,_ in p]; print(list(zip(c,p,strict=True))==list(zip(c,p,strict=False)))"`
> → `True`; vale para toda lista, porque la longitud es la misma.
> Decisión: mutante **equivalente**, aceptado por el humano el 2026-12-12 («ok a amabas cosas»).

### 2. `services/dedicacion-transfer/application/services/propuesta_partida.py:110` [entero]

- Original: `return l.ano * 100 + l.mes, l.fec, l.hide`
- Mutado:   `return l.ano * 101 + l.mes, l.fec, l.hide`
- Juicio: MEDIDO

#### Análisis

> Por qué ningún test lo caza: la clave solo se compara (`max` e igualdad), y
> con `mes` entre 1 y 12 (`hmo.mes`) tanto `ano*100+mes` como `ano*101+mes`
> ordenan igual que `(ano, mes)` y no repiten valor.
> Demostración, exhaustiva para los años 0-2100 y los meses 0-12:
> `python -c "import itertools as i; P=list(i.product(range(2101),range(13))); print(sorted(P,key=lambda p:p[0]*101+p[1])==sorted(P,key=lambda p:p[0]*100+p[1])==P, len({a*101+m for a,m in P})==len(P))"`
> → `True True`.
> Decisión: mutante **equivalente**, aceptado por el humano el 2026-12-12 («ok a amabas cosas»).

### 3. `services/dedicacion-transfer/application/services/reglas_vinculados.py:314` [veracidad]

- Original: `if n is None:`
- Mutado:   `if not n:`
- Juicio: MEDIDO

#### Análisis

> Por qué ningún test lo caza: `n` es `None` o un `PartidaNodo`, una dataclass
> sin `__bool__` ni `__len__`: siempre es verdadera, también con `ide=0` y todo
> vacío. `not n` y `n is None` dicen lo mismo.
> Demostración (desde `services/dedicacion-transfer`): `.venv/Scripts/python.exe -c "from application.services.partida_catalog import PartidaNodo as P; print(bool(P(ide=0,padide=None,cod=None,res=None,tex=None)), hasattr(P,'__bool__'), hasattr(P,'__len__'))"`
> → `True False False`.
> Decisión: mutante **equivalente**, aceptado por el humano el 2026-12-12 («ok a amabas cosas»).

## No muertos: código de salida

| Fichero:línea | Operador | Veredicto | Código |
|---|---|---|---|
| `services/dedicacion-transfer/application/services/partida_matcher.py:205` | booleano | superviviente | 0 |
| `services/dedicacion-transfer/application/services/propuesta_partida.py:110` | entero | superviviente | 0 |
| `services/dedicacion-transfer/application/services/reglas_vinculados.py:314` | veracidad | superviviente | 0 |

## Ficheros sin mutantes

Cada uno tiene líneas en alcance y el generador no ha sacado de ellas ni un mutante: la campaña no las ha juzgado. Declara por qué no hay nada que mutar (solo declaraciones, cadenas, imports) o qué test de la fase RED cubre el cambio. El reviewer hace la prueba de control (`generar_mutantes` sin exclusión de alcance) y ninguna declaración puede quedarse en `PENDIENTE` al cerrar la feature.

### `services/dedicacion-api/application/envio_registro.py` — 1 líneas en alcance, 0 mutantes

#### Declaración

> Es una entrada de un diccionario de textos (`TEXTOS_ORIGEN["viaje"]`): una
> cadena, sin operador que mutar. La cubre
> `test_f084_api.py::…en_el_excel_con_su_origen` y `…su_rotulo` (rojos en la RED de T7).

### `services/dedicacion-api/application/registro_sigrid.py` — 2 líneas en alcance, 0 mutantes

#### Declaración

> Un comentario y la cadena `"viaje"` en la tupla
> `METODOS_PROPUESTA_VINCULADO`: sin operador que mutar. La cubren
> `test_f084_api.py::…la_propuesta_de_viaje_se_guarda` (rojo en la RED de T7) y
> `test_f068_r17_metodos_de_propuesta_de_subfila`.


## Ronda a mano (orden y literales que la herramienta no genera)

En una copia de `d8a6ea4` (`git archive`, fuera del repositorio), con
`pytest services/dedicacion-transfer/tests` entero por mutante y la base en
verde antes y después (`2546 passed, 4 skipped`: la copia no tiene `partes` al
lado). PM = `partida_matcher.py`, PP = `propuesta_partida.py`, RV =
`reglas_vinculados.py`, RG = `registro_vinculados.py`.

| # | Fichero | Original → mutado | Resultado |
|---|---|---|---|
| E1 | PM | `_rol_exacto(categoria, _rol_texto(p)), rol_score,` → `rol_score, _rol_exacto(categoria, _rol_texto(p)),` | **sobrevive** (equivalente, abajo) |
| E2 | PM | en la clave, `nombre_hits)` → `0)` | 1 fallo |
| E3 | PM | `round(x, 6)` → `round(x, 2)` | 1 fallo |
| E4 | PM | en `min`, `m.partida.ide)` → `0)` | 1 fallo |
| E5 | PM | `(clave_orden_codigo(m.partida.cod),` → `(m.partida.cod or "",` | 5 fallos |
| E6 | PM | `len({tm.normalize(m.partida.res) for` → `len({m.partida.res for` | 4 fallos |
| E7 | PM | `palabras = set(tm._tokens(res))` → `palabras = set(_enteras(tm._tokens(res)))` | **sobrevivía**; muere con `test_f084_r5_las_de_la_partida_no_cuentan_para_el_nombre` (1 fallo) |
| E8 | PM | `_folded(_enteras(tm._tokens(_rol_texto(p))))` → `_folded(tm._tokens(_rol_texto(p)))` | 7 fallos |
| E9 | PM | `toks = set(_tokens_categoria(categoria))` → `toks = set(_content_tokens(categoria))` | 6 fallos |
| E10 | PM | `hits(nombre, p.res)` → `hits(nombre, p.res or p.tex)` | 1 fallo |
| E11 | PP | `l.mes, l.fec, l.hide` → `l.mes, l.hide, l.fec` | 2 fallos |
| E12 | PP | `l.mes, l.fec, l.hide` → `l.mes, l.fec, 0` | 12 fallos |
| E13 | PP | `l.mes, l.fec, l.hide` → `l.mes, 0, l.hide` | 2 fallos |
| E14 | PP | `return l.ano * 100 + l.mes,` → `return 0,` | 12 fallos |
| E15 | RV | `{"viaje", "viajes"}` → `{"viaje"}` | 12 fallos |
| E16 | RV | `{"vehiculo", "vehiculos"}` → `{"vehiculos"}` | 2 fallos |
| E17 | RV | en `cis`, `_es_ci(n.cod)]` → `True]` | 16 fallos |
| E18 | RV | en `cis`, `if n.es_hoja and n.activa and _es_ci(n.cod)]` → `if _es_ci(n.cod)]` | 27 fallos |
| E19 | RV | `nodos[0] if len(nodos) == 1 else desempate_ci4(nodos)` → `nodos[0] if nodos else None` | 7 fallos |
| E20 | RG | `titular: PartidaTitular = titular):` → `titular: PartidaTitular = None):` | 5 fallos |
| E21 | RG | `v: dict = v,\n titular: PartidaTitular = titular):` → `v: dict = v,\n ):` | **sobrevive** (equivalente, abajo) |

#### Análisis de E1

> Con rol exacto, todas las palabras de la categoría están en el rol y
> `_score_rol` da 1,0, el máximo. Así, entre una con rol exacto y otra sin él,
> gana la exacta en los dos órdenes; y entre dos iguales en eso, el orden no
> cuenta. Ese orden de la clave ya era el de antes de F-084.
> Demostración (desde `services/dedicacion-transfer`, `PYTHONPATH=.`):
> ```python
> import itertools
> from application.services import partida_matcher as m
> from application.services.partida_catalog import PartidaNodo as P
> V = ["ENCARGADO", "OFICIAL", "OFIC.", "1a", "ING.", "INGENIERO", "ADMVO", "AYTE", "de", "JEFE"]
> T = [" ".join(c) for n in (1, 2) for c in itertools.product(V, repeat=n)]
> N = [P(ide=1, padide=None, cod="CI.1", res=r, tex=None) for r in T]
> print(all(m._score_rol(c, m._rol_folded(p)) == 1.0
>           for c in T for p in N if m._rol_exacto(c, m._rol_texto(p))))
> ```
> → `True` (con tres palabras, 21.780 pares de rol exacto y ninguno distinto de 1,0).
> Decisión: **equivalente**, aceptado por el humano el 2026-12-12 («ok a amabas cosas»).

#### Análisis de E21

> Sin el defecto, `ci` lee `titular` del bucle al llamarse, y
> `partida_del_vinculado` la llama una vez y no la guarda: se ejecuta en la
> misma vuelta, con el mismo titular. Se deja por seguridad, como `rid` y `v`.
> Demostración (igual):
> ```python
> import weakref
> from application.services.reglas_vinculados import PartidaTitular as T, partida_del_vinculado as f
> n = []
> def ci():
>     n.append(1)
>     return None, "x"
> w = weakref.ref(ci)
> f(T(destino="obra", paride=1, cod="CI.1", res="X"), None, True, ci, lambda: None)
> del ci
> print(len(n), w() is None)
> ```
> → `1 True`: una llamada, dentro de la función, y nadie se queda con `ci`.
> Decisión: **equivalente**, aceptado por el humano el 2026-12-12 («ok a amabas cosas»).
