# F-089 · Informe del implementer (`estandar`)

`sdd: false`: mandan los `acceptance`. Plan aprobado por el humano
(«arregla los 2 defectos»). Rama
`feature/F-089-excel-registro-origen-y-parte` (worktree `porcentajes-f088`).

## Hecho
- **«Origen de la partida»** (las acciones y los vinculados de «Se envía a
  registrar») dice lo que rotula el modal: el texto de `partida_metodo` y, si
  la hay, `: partida_origen`. Sin método, vacía; un método desconocido, tal
  cual. Antes leía solo `partida_origen`, casi siempre nula.
- **La Parte de una acción de trabajador**, en las dos hojas, es solo la suya:
  el delegado, el parte de delegación de su año; los demás, el mensual de su
  año y mes de su obra de destino (la normal o la de postventa). Si ninguno
  casa o no se sabe cuál, vacía. Antes, todos los de la obra.

## Ficheros
- `services/dedicacion-api/application/envio_registro.py`: `TEXTOS_ORIGEN`,
  `_origen`, `_parte_accion` (sustituye a `_partes_obra`, retirada).
- `services/dedicacion-api/tests/test_f089_excel_origen_y_parte.py`: nuevo, 22
  tests.
- `services/dedicacion-api/tests/test_f088_envio_registro.py`: tres tests que
  fijaban el comportamiento anterior (el origen sin su método y los dos de la
  Parte, R16 y R18) pasan al nuevo; los dos últimos cambian de nombre.
- `docs/ARCHITECTURE.md`, README de la api y R16 de la spec de F-088 (una
  frase que dice que F-089 la cambia). `docs/INTEGRACION.md` no describe estas
  columnas: sin cambio.
- Commits: `9f69ace` T1, `d768261` T2, `bf31aba` T3.

## Tests por `acceptance`
- Textos de la api = `app.js` → `test_f089_r2_los_textos_son_los_de_app_js`:
  lee el fichero, compara la tabla clave a clave y falla si una entrada no se
  sabe leer o si cambia cómo se juntan método y origen.
- Origen en acción y vinculado, sin método y método desconocido →
  `test_f089_r2_origen_de_accion_y_vinculado_como_el_modal` (10 casos).
- Obra con un delegado y otro que no → `test_f089_r3_un_delegado_y_otro_…`;
  obra y postventa → `test_f089_r3_lineas_de_obra_y_de_postventa_…`; año y mes,
  ninguno casa, modo pruebas, postventa dudosa, obra de destino ausente y
  vinculado → el resto de `test_f089_r3_*`. Cada caso se comprueba en las dos
  hojas.
- Dobles: los de F-088, con la forma que publica el transfer (los vigila
  `test_f088_r20_los_dobles_tienen_la_forma_que_publica_el_transfer`).

## Decisiones de diseño
1. **Postventa.** Comprobado en el transfer: `obra_cod` de cada parte es el
   código de la obra en la que se escribe (`_parte_nuevo_o_del_periodo`), y
   `partes` solo trae obras de destino (normal y postventa) más los de
   delegación. Por eso la de postventa es la que no es `obra_destino`.
2. **Respaldo al parte de `obra_destino`**, solo cuando las dos obras son la
   misma: en pruebas (`forzada_pruebas`), siempre; en real, solo si la línea no
   se omite, porque el transfer da parte a toda la que escribe (o ya está
   registrada) y, sin otro parte, la obra es esa. Omitida en real y sin parte
   de postventa: vacía.
3. Una línea de postventa omitida antes de resolver su destino viaja con
   `destino: "obra"` (D19 de F-054): manda `es_postventa`, como en
   `reglas_obra_cero` del transfer, y no toma el parte de la obra normal. La
   columna «Destino» no se toca: sigue diciendo «Obra» en ese caso.
4. El rótulo sale también donde el modal no lo pinta porque pinta otra cosa:
   «partida fija» en las VAR (allí es un estilo) y el de una omitida o ya
   registrada que trae método. Es lo que pide el criterio («en cada acción y
   vinculado»).

## Fase RED
Comando: `.venv/Scripts/python.exe -m pytest -q --tb=line
tests/test_f089_excel_origen_y_parte.py`, desde `services/dedicacion-api`.

T1, con el código de antes y `TEXTOS_ORIGEN = {}` añadido solo para que el
fichero importe (sin eso: `ImportError: cannot import name 'TEXTOS_ORIGEN'`):
```
E   AssertionError: assert {'parte_anter...tegoría', ...} == {}
E   AssertionError: assert ['', ''] == ['casada por ...or categoría']
E   AssertionError: assert ['', ''] == ['CI del tipo', 'CI del tipo']
E   AssertionError: assert ['', ''] == ['elegida', 'elegida']
E   AssertionError: assert ['parte P · 0... · obra 0101'] == ['parte anter... · obra 0101']
E   AssertionError: assert ['CI.1.20', 'CI.1.20'] == ['la del trab...dor: CI.1.20']
E   AssertionError: assert ['parte P', 'parte P'] == ['', '']
10 failed, 1 passed, 1 warning in 2.93s
```
T2, con T1 ya hecha y `_partes_obra` sin tocar (`-k r3`): fallan los 11.
```
E   AssertionError: assert ['PT26/0001 ·... · PT26/0003'] == ['PT26/0001',..., 'PT26/0001']
E   AssertionError: assert ['PT26/0001 ·... · PT26/0003'] == ['PT26/0001',..., 'PT26/0002']
E   AssertionError: assert ['SEP · PT26/...26/0003', ...] == ['PT26/0001',...26/0003', ...]
E   AssertionError: assert ['PT26/0001'] == ['']
E   AssertionError: assert ['PP · PD', '...D', 'PP · PD'] == ['PP', 'PP', 'PP', 'PD']
E   AssertionError: assert ['PT26/0001 ·...', 'PT/7', ''] == ['PT26/0003', 'PT/7', '']
```
Con el código: `94 passed, 1 warning in 8.27s` (F-089 y F-088).

## Salida de `init.sh`
Sobre `bf31aba` (después solo entra este informe): `ENTORNO LISTO`, sin [KO].
- raíz con cobertura: `2344 passed, 47 skipped in 1305.20s`; api: `2054 passed
  in 166.67s`; front y transfer en verde por caché (no han cambiado).
- `PUERTA COBERTURA: 100.0% (22/22)`, umbral 80 %, nivel estandar.
- `PUERTA TAMAÑO` impl 105/220; `PUERTA CARRIL: N/A (estandar)`.
- Avisos que no bloquean: hay features `blocked`; 464 de ruff (deuda previa).

## Pendiente
- Nada del implementer: review APROBADA y campaña de mutación hecha.
- Fuera de alcance: front, transfer y lo que se registra en Sigrid, sin tocar.
  Sin prueba MANUAL prevista. `azure-apps`: nada, no cambia lo que se expone.
- No probado con un preflight real: los casos son los de los dobles.

## Evidencias
| Evidencia | Valor |
|---|---|
| Tests ejecutados | raíz 2344 passed / 47 skipped; api 2054 passed; 0 fallos; front y transfer por caché |
| Cobertura de líneas cambiadas | 100,0 % (22/22), umbral 80 % |
| Tiempo de la suite | 1305 s la raíz con cobertura; 167 s la api |
| Mutantes | 25 generados, 15 evaluados (uno por línea, sin muestreo): 15 muertos, 0 supervivientes, 0 timeouts, en 1333 s sobre `ae88024`. Los otros 10, de esas mismas líneas, no se han medido. Sin tests nuevos. `progress/mutacion_F-089.md` |
| Capa e2e | N/A: ningún servicio declara el bloque e2e |
