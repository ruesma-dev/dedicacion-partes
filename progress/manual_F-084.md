<!-- progress/manual_F-084.md -->
# F-084 · Verificaciones MANUAL

**PENDIENTE. Nadie ha lanzado nada de esto con el código de F-084.**

- **M1 y M2 solo leen Sigrid** (`POST /api/sql/read`): ni `preflight`, ni
  `ejecutar`, ni escrituras. Los puede lanzar el humano o el líder.
- **M3 escribe en la base `dedicacion` de producción** (PostgreSQL de la api):
  solo si D10 = (b), después de desplegar el transfer, y con el **OK expreso
  del humano para esta acción concreta**. No escribe en Sigrid.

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
total = llegan = coinciden = en_cd = 0
for (rec, obra, ano, mes), (f, escritas) in sorted(lineas.items()):
    if obra not in nodos:
        nodos[obra] = construir_catalogo(cli.capitulos_de_obra(obra))
    previo = [h for h in hist if ventana(ano, mes, 24)[0]
              <= h.ano * 100 + h.mes < ano * 100 + mes]
    p = proponer_partida(nodos[obra], previo, rec, obra, f["categoria"], f["nombre"])
    total += 1
    if p is not None and p.metodo == "parte_anterior":
        continue
    llegan += 1
    coinciden += bool(p and (p.cod or "").strip() in escritas)
    en_cd += bool(p and not (p.cod or "").strip().upper().startswith("CI"))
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
| M1 | copia principal (`dev`) | `lineas 466 · llegan al casamiento 43 · coinciden con lo escrito 31 · propuestas fuera de CI 2`; para `1619681` y `2481800`, una línea por obra de noviembre, casi todas de `CD` (en la 0729, `18.65` y `02.01.31`). Comprobado por el spec-author el 2026-12-12 con `dev` (`f1040c7`) |
| M2 | rama F-084 (D1-D10 como recomienda design §8) | `lineas 466 · llegan al casamiento 43 · coinciden con lo escrito 35 · propuestas fuera de CI 0`; para los dos recursos, ningún casamiento fuera de `CI*` (con `ING` su ámbito es solo `CI`) y en la 0729 `CI.01.16` |

Si el humano elige otra opción en D4 o D5, lo esperado de M2 es la fila de esa
variante en `progress/explore_F-084.md` §3.

**Resultado real**: (pendiente)

## M3 · Recalcular las propuestas guardadas (solo si D10 = b)

Después de desplegar el transfer de F-084 y antes de registrar diciembre.
Contra la base `dedicacion` de producción, con el cliente de PostgreSQL que use
el humano. **Primero el recuento** (solo lectura):

```sql
SELECT p.anio, p.mes, a.propuesta_metodo, COUNT(*)
FROM asignacion a JOIN periodo p ON p.id = a.periodo_id
WHERE p.estado = 'ABIERTO' AND a.partida_ide IS NULL
  AND NOT a.es_postventa AND a.propuesta_metodo LIKE 'auto\_%'
GROUP BY p.anio, p.mes, a.propuesta_metodo ORDER BY 1, 2, 3;
```

Con el OK expreso del humano para esta acción, en una transacción:

```sql
BEGIN;
UPDATE asignacion a
   SET propuesta_ide = NULL, propuesta_cod = NULL, propuesta_res = NULL,
       propuesta_metodo = NULL, propuesta_origen = NULL
  FROM periodo p
 WHERE p.id = a.periodo_id AND p.estado = 'ABIERTO' AND a.partida_ide IS NULL
   AND NOT a.es_postventa AND a.propuesta_metodo LIKE 'auto\_%';
-- las filas afectadas deben ser la suma del recuento; si no, ROLLBACK;
COMMIT;
```

Esperado: al abrir el cuadrante de cada periodo abierto, esas líneas salen
«buscando partida…» y la cola las recalcula con la regla nueva; el recuento de
después da 0 filas con las propuestas viejas (las nuevas `auto_*` vuelven a
aparecer, ya calculadas con F-084). Las subfilas de vinculado
(`asignacion_vinculado`) no se tocan: con D7 (a) su casado no cambia.

**Resultado real**: (pendiente)
