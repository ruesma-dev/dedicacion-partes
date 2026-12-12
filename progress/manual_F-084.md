<!-- progress/manual_F-084.md -->
# F-084 · Verificaciones MANUAL

**HECHAS M1 y M2 el 2026-12-12 por el líder (solo lectura): CUMPLEN.** Resultado al final.

M1 y M2 **solo leen Sigrid** (`POST /api/sql/read`): ni `preflight`, ni
`ejecutar`, ni escrituras. Los puede lanzar el humano o el líder. (La M3 de la
primera versión, borrar propuestas guardadas en la base `dedicacion`, salió
con D10 = (a), el humano el 2026-12-12.)

## M1 y M2 · La 0729 y el recuento de octubre y noviembre (solo lectura)

Se lanza en PowerShell desde `services/dedicacion-transfer` de la **copia
principal** (su `.env` y su `.venv`, sin tocarlos). El primer argumento es la
carpeta del transfer cuyo código se prueba: M1 con la copia principal (`dev`,
sin F-084) y M2 con la rama.

```
cd C:\Users\pgris\PycharmProjects\porcentajes\services\dedicacion-transfer
$m = @'
import sys
sys.path.insert(0, sys.argv[1])
import prueba_escritura_porcentajes as s
from application.services.partida_resolver import construir_catalogo, resolver_normal
from application.services.propuesta_partida import proponer_partida, ventana
from config.settings import get_settings
st = get_settings()
cli = s._cliente(st)
filas = cli._read(
    "SELECT h.reside AS reside, m.obride AS obride, m.ano AS ano, m.mes AS mes, "
    "p.cod AS par_cod, rc.res AS nombre, CAST(t.res AS NVARCHAR(80)) AS categoria "
    "FROM hmores h JOIN hmo m ON m.ide = h.hmoide JOIN con c ON c.ide = m.ide "
    "JOIN con co ON co.ide = m.obride LEFT JOIN obrparpar p ON p.ide = h.paride "
    "JOIN con rc ON rc.ide = h.reside JOIN res r ON r.ide = h.reside "
    "LEFT JOIN auxrestip t ON t.ide = r.restipide "
    "WHERE c.tip = ? AND h.synckey LIKE 'porcentajes:%' "
    "AND h.synckey NOT LIKE 'porcentajes:vin:%' AND m.ano = 2026 "
    "AND m.mes IN (10, 11) AND RTRIM(co.cod) NOT IN ('GG', 'POSTV2', 'VAR')",
    [st.tip_parte_trabajo])
lineas = {}
for f in filas:
    k = (int(f["reside"]), int(f["obride"]), int(f["ano"]), int(f["mes"]))
    lineas.setdefault(k, (f, set()))[1].add((f["par_cod"] or "").strip())
hist = cli.historial_partidas(sorted({k[0] for k in lineas}), 202410, 202611)
nodos = {}
total = llegan = coinciden = en_cd = total_coinciden = paso1 = 0
for (rec, obra, ano, mes), (f, escritas) in sorted(lineas.items()):
    if obra not in nodos:
        nodos[obra] = construir_catalogo(cli.capitulos_de_obra(obra))
    previo = [h for h in hist if ventana(ano, mes, 24)[0]
              <= h.ano * 100 + h.mes < ano * 100 + mes]
    p = proponer_partida(nodos[obra], previo, rec, obra, f["categoria"], f["nombre"])
    total += 1
    total_coinciden += bool(p and (p.cod or "").strip() in escritas)
    if p is not None and p.metodo == "parte_anterior":
        paso1 += 1
        continue
    llegan += 1
    coinciden += bool(p and (p.cod or "").strip() in escritas)
    en_cd += bool(p and not (p.cod or "").strip().upper().startswith("CI"))
print(f"coinciden con lo escrito {total_coinciden} de {total} · por parte anterior {paso1}")
print(f"lineas {total} · llegan al casamiento {llegan} · coinciden con lo escrito {coinciden} · propuestas fuera de CI {en_cd}")
for rec in (1619681, 2481800):
    for key in [x for x in lineas if x[0] == rec and x[3] == 11]:
        f = lineas[key][0]
        print(rec, "casamiento:", resolver_normal(nodos[key[1]], f["categoria"], f["nombre"]))
'@
$m | Out-File -Encoding utf8 $env:TEMP\m_f084.py
.venv\Scripts\python $env:TEMP\m_f084.py C:\Users\pgris\PycharmProjects\porcentajes\services\dedicacion-transfer
.venv\Scripts\python $env:TEMP\m_f084.py C:\Users\pgris\PycharmProjects\porcentajes-f088\services\dedicacion-transfer
```

Tarda unos minutos (40 presupuestos y el historial de dos años).

| Paso | Código | Esperado |
|---|---|---|
| M1 | copia principal (`dev`) | `coinciden con lo escrito 453 de 466 · por parte anterior 423` y `lineas 466 · llegan al casamiento 43 · coinciden con lo escrito 31 · propuestas fuera de CI 2`; para `1619681` y `2481800`, una línea por obra de noviembre, casi todas de `CD` (en la 0729, `18.65` y `02.01.31`). Comprobado por el spec-author el 2026-12-12 con `dev` (`f1040c7`), las dos líneas |
| M2 | rama F-084 (D1-D14 decididas) | `coinciden con lo escrito 457 de 466 · por parte anterior 423` y `lineas 466 · llegan al casamiento 43 · coinciden con lo escrito 35 · propuestas fuera de CI 0`; para los dos recursos, ningún casamiento fuera de `CI*` (con `ING` su ámbito es solo `CI`) y en la 0729 `CI.01.16` |

D11 no mueve estas cifras con ninguna opción de D12-D14 (`progress/explore_F-084.md`
§6): el paso 1 propone lo mismo en las 466 líneas.

**Resultado real** (líder, 2026-12-12; M1 con `dev` `531f878`, M2 con la rama en
`662faa6`): **cumplen las dos, con las cifras esperadas**.

- **M1**: `coinciden con lo escrito 453 de 466 · por parte anterior 423`; `lineas
  466 · llegan al casamiento 43 · coinciden con lo escrito 31 · propuestas fuera de
  CI 2`. Los dos recursos: 24 líneas (recurso y obra), 19 con partida de `CD`; en la 0729,
  `18.65` y `02.01.31`.
- **M2**: `coinciden con lo escrito 457 de 466 · por parte anterior 423`; `lineas
  466 · llegan al casamiento 43 · coinciden con lo escrito 35 · propuestas fuera de
  CI 0`. Los dos recursos: 24 de 24 en `CI*`; en la 0729, `CI.01.16` a los dos.

Medida aparte para O1 de la review (solo lectura, 40 obras de 2026): de 45.076
partidas, 76 no tienen `res` y solo 4 de ellas tienen `tex`, todas de `CD`.
