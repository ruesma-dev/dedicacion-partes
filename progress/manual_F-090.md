<!-- progress/manual_F-090.md -->
# F-090 · Verificaciones MANUAL

**PENDIENTE. Nadie ha lanzado nada de esto.** Los pasos M1-M4 **escriben en
Sigrid**, solo en la obra de pruebas `0404` y con la marca `PRUEBA-PORC`:
exigen el **OK expreso del humano para esta acción concreta**.

El script aborta si el transfer local no está en modo pruebas
(`OBRA_PRUEBAS_FORZAR=true` en su `.env`, que pone el humano; ningún agente lo
toca). Se lanza en PowerShell desde `services/dedicacion-transfer` de la
**copia principal** (su `.env` y su `.venv`), con el código de la rama:

```
cd C:\Users\pgris\PycharmProjects\porcentajes\services\dedicacion-transfer
$rama = "C:\Users\pgris\PycharmProjects\porcentajes-f088\services\dedicacion-transfer"
$m = @'
import inspect, sys
from dataclasses import replace
raiz, fase = sys.argv[1], sys.argv[2]
sys.path.insert(0, raiz)
import prueba_escritura_porcentajes as s
from application.pipelines.registro_pipeline import RegistroPipeline
from application.services.delegacion import ajustes_de, es_de_delegacion
from config.settings import get_settings
from domain.models.registro_models import VinculadoEntrada
ANO, A, B = 2100, 537323, 2080292
VIN = {A: ("TF0014", "CO0001"), B: ("TF0235", "CO0084")}
st = get_settings()
if not st.obra_pruebas_forzar or st.obra_pruebas_cod != "0404":
    raise SystemExit("ABORTADO: el transfer local no esta en modo pruebas")
cli = s._cliente(st)
pipe = RegistroPipeline(cliente=cli, settings=st)
nuevo = "p.delegacion}" in inspect.getsource(pipe._posiciones_fase_t)
print("codigo", "F-090" if nuevo else "SIN F-090", "fase", fase)
def recursos(cods):
    q = ",".join("?" for _ in cods)
    filas = cli._read(
        "SELECT r.ide AS ide, c.cod AS cod, t.cod AS tipo FROM res r "
        "JOIN con c ON c.ide = r.ide LEFT JOIN auxrestip t "
        f"ON t.ide = r.restipide WHERE c.emp = 1 AND c.cod IN ({q})",
        list(cods))
    out = {f["cod"].strip(): VinculadoEntrada(
        recurso_ide=int(f["ide"]), cod=f["cod"].strip(),
        tipo=(f["tipo"] or "").strip()) for f in filas}
    falta = set(cods) - set(out)
    if falta:
        raise SystemExit(f"ABORTADO: sin recurso {sorted(falta)}")
    return [out[c] for c in cods]
def registrar(mes, obra, quienes, primero, extra=()):
    p = s._peticion_recursos(pipe, obra, list(quienes), 0.2, primero,
                             ANO, mes)
    p["lineas"] = [replace(l, vinculados=recursos(
        VIN[l.recurso_ide] + (tuple(extra) if l.recurso_ide == A else ())))
        for l in p["lineas"]]
    r = pipe.ejecutar(**p, usuario="prueba F-090")
    vin = sum(v.accion == "escribir" for v in r.vinculados)
    print(f"{mes}/{ANO} obra {obra}: escritas={len(r.escritas)} "
          f"ya={len(r.ya_registradas)} vinculados={vin} "
          f"omitidas={r.omitidas} "
          f"pendientes={[c.clave for c in r.pendientes_confirmacion]}")
def tanda(mes, primero):
    registrar(mes, "0694", (A,), primero)
    registrar(mes, "0702", (A, B), primero + 10)
    registrar(mes, "0725", (A,), primero + 20)
if fase == "mes1":
    tanda(1, 993310)
elif fase == "mes2":
    tanda(2, 993410)
elif fase == "vinculado":
    registrar(2, "0694", (A,), 993410, ("VE0038",))
elif fase == "obra":
    registrar(2, "0704", (A,), 993440)
elif fase != "estado":
    raise SystemExit("fase: estado | mes1 | mes2 | vinculado | obra")
obra = cli.obra_por_codigo("0404", 1)
partes = cli.partes_de_delegacion([(int(obra.ide), ANO)])
for p in partes[(int(obra.ide), ANO)]:
    if not es_de_delegacion(p, ajustes_de(st).marca, ANO):
        continue
    print("parte", p.cod, "ide", p.ide, "est", p.est)
    for f in cli._read(
            "SELECT h.pos AS pos, h.ide AS ide, h.mes AS mes, "
            "h.reside AS reside, a.cod AS hora, h.synckey AS sk "
            "FROM hmores h LEFT JOIN auxhor a ON a.ide = h.horide "
            "WHERE h.hmoide = ? ORDER BY h.pos, h.ide", [int(p.ide)]):
        print(f["pos"], f["ide"], f["mes"], f["reside"],
              (f["hora"] or "").strip(), f["sk"])
'@
```

El script va solo en ASCII a propósito (PowerShell 5.1 y su
`$OutputEncoding`) y no imprime nombres ni precios. La primera línea debe decir
`codigo F-090`; si dice `SIN F-090`, la raíz está mal: **parar**.

El spec-author lo ha ejecutado entero contra un Sigrid en memoria (sin red):
las cinco fases dan lo esperado de abajo. Contra Sigrid, nunca.

Usa el año 2100, como la M3 de F-053: no gasta numeración de 2026 ni bloquea
diciembre en la 0404. El parte de delegación de 2100 de la 0404 ya existe
(`PT00/00001`); si ya no estuviera, el transfer crea otro en la 0404.

## Antes · Estado (SOLO LECTURA)

```
$m | .venv/Scripts/python.exe - $rama estado
```

Esperado: el parte y, si no se limpiaron, las cuatro líneas de 11/2100 de
F-053. Ninguna de los meses 1 y 2: si las hay, **parar**.

## M1 · Primer mes (ESCRIBE en la 0404)

```
$m | .venv/Scripts/python.exe - $rama mes1
```

Esperado: todo lo nuevo detrás de lo que había, de `pos` menor a mayor:

| Obra | Orden |
|---|---|
| 0694 | `porcentajes:993310` y sus 2 vinculados |
| 0702 | `porcentajes:993321` y sus 2 vinculados; `porcentajes:993320` y los suyos |
| 0725 | `porcentajes:993330` y sus 2 vinculados |

En la 0702 va antes el 993321 porque el script llama a cada uno «recurso N» y
el orden es por nombre. `omitidas` y `pendientes`, vacías.

## M2 · Segundo mes, y repetirlo (ESCRIBE en la 0404)

```
$m | .venv/Scripts/python.exe - $rama mes2
$m | .venv/Scripts/python.exe - $rama mes2
```

Esperado: la primera vez, el mismo dibujo con 993410, 993421, 993420 y 993430,
**entero detrás del mes 1**; las líneas del mes 1 conservan su `ide` y su
`pos`. La segunda vez, `escritas=0` y `vinculados=0` en las tres obras, y la
misma lista exacta. Sin F-090, la 0694 del mes 2 caería dentro del mes 1.

## M3 · Vinculado que llega después (ESCRIBE en la 0404)

```
$m | .venv/Scripts/python.exe - $rama vinculado
```

Esperado: una sola línea nueva, `porcentajes:vin:993410:…`, detrás de los dos
vinculados que el 993410 ya tenía y delante de la 0702. Las demás, igual.

## M4 · Obra nueva con un código menor (ESCRIBE en la 0404)

```
$m | .venv/Scripts/python.exe - $rama obra
```

Esperado: `porcentajes:993440` (obra 0704) y sus 2 vinculados, **al final**,
detrás de la 0725. Las demás, igual.

## Después

- Si algo no coincide: **parar** y avisar al líder; no se integra.
- Opcional, del humano: abrir el parte en Sigrid y ver ese mismo orden.
- Limpieza: solo con el OK expreso del humano. `limpiar --confirmar` borra
  **todas** las líneas `PRUEBA-PORC` de todos los meses, también las de otras
  features. El primero es el ensayo, que no borra:

```
.venv/Scripts/python.exe prueba_escritura_porcentajes.py limpiar
.venv/Scripts/python.exe prueba_escritura_porcentajes.py limpiar --confirmar
```

## Tras desplegar · Diciembre de 2026 (humano, solo mirar)

Registrar diciembre con **los dos delegados en la misma tanda** y abrir en
Sigrid el parte de delegación de 2026: cada obra seguida (delegado y
auxiliares), por código, y todo diciembre detrás de noviembre.

## Resultados

_Pendiente._
