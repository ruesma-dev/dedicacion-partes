<!-- progress/manual_F-086.md -->
# F-086 · Verificaciones MANUAL (humano; SOLO LECTURA, nunca `ejecutar`)

Design §8. Las dos se lanzan en PowerShell desde `services/dedicacion-transfer`
de la **copia principal** (su `.env`, que nadie lee ni cambia; su `.venv`). El
script recibe la **raíz del código** que se prueba (`sys.path.insert(0,
raíz)`): la copia principal en `dev` o el worktree de la rama. Solo hace
`SELECT` por `sigrid-api` (`lineas_mensuales_del_periodo` y
`lineas_por_synckey_del_periodo`); no depende del modo pruebas, así que no
hace falta tocar `OBRA_PRUEBAS_FORZAR`. Imprime qué código ha cargado
(`codigo F-053` o `codigo dos ramas`): si no es el esperado, la raíz está mal.

```
cd services/dedicacion-transfer
$dev  = "C:\Users\pgris\PycharmProjects\porcentajes\services\dedicacion-transfer"
$rama = "C:\Users\pgris\PycharmProjects\porcentajes-f086\services\dedicacion-transfer"
$m = @'
import hashlib, sys, time
raiz, fase = sys.argv[1], sys.argv[2]
sys.path.insert(0, raiz)
import prueba_escritura_porcentajes as s
from config.settings import get_settings
from infrastructure.sigrid import sigrid_write_client as mod
st = get_settings()
c = s._cliente(st)
marca = (st.delegacion_parte_marca or "").strip()
codigo = "dos ramas" if hasattr(mod, "_RAMAS_DELEG") else "F-053"
def huella(xs):
    return hashlib.sha256(repr(xs).encode("utf-8")).hexdigest()[:16]
if fase == "huellas":
    c._marca_deleg = marca
    print("raiz", raiz, "codigo", codigo, "marca", repr(marca))
    for ano, mes in ((2026, 1), (2026, 6), (2026, 10), (2026, 11),
                     (2026, 12), (2025, 12)):
        todas = c.lineas_mensuales_del_periodo(1, ano, mes, solo_m=False)
        res = sorted({l.recurso_ide for l in todas})
        for nombre, r in (("todos", None), ("recursos", res)):
            for solo_m in (True, False):
                ls = c.lineas_mensuales_del_periodo(1, ano, mes, resides=r,
                                                    solo_m=solo_m)
                print(ano, mes, nombre, "solo_m" if solo_m else "todas",
                      len(ls), huella(ls))
        v = c.lineas_por_synckey_del_periodo(1, ano, mes, "porcentajes:vin:")
        print(ano, mes, "vinculados", len(v), huella(v))
else:
    c._marca_deleg = marca if fase == "con" else None
    t0 = time.perf_counter()
    n = len(c.lineas_mensuales_del_periodo(1, 2026, 11))
    t1 = time.perf_counter()
    v = len(c.lineas_por_synckey_del_periodo(1, 2026, 11, "porcentajes:vin:"))
    t2 = time.perf_counter()
    print(codigo, fase, "marca", n, "mensuales", round(t1 - t0, 2), "s",
          v, "vinculados", round(t2 - t1, 2), "s")
'@
```

El script va solo en ASCII a propósito: PowerShell 5.1 lo pasa por la tubería
con su `$OutputEncoding`.

## M1 · R15 · Mismas filas que `dev` (huellas)

```
$m | .venv/Scripts/python.exe - $dev huellas > m1_dev.txt
$m | .venv/Scripts/python.exe - $rama huellas > m1_rama.txt
Compare-Object (Get-Content m1_dev.txt | Select-Object -Skip 1) (Get-Content m1_rama.txt | Select-Object -Skip 1)
```

Las dos ejecuciones van **con la marca** (el SQL de F-053 en `dev`, el de dos
ramas en la rama). Por cada mes (1, 6, 10, 11 y 12 de 2026 y 12 de 2025): las
mensuales sin recursos y con los recursos del mes, `solo_m` sí y no, y los
vinculados: número de filas y SHA-256 (16 primeros) de `repr` de la lista de
`LineaMensualSigrid` / `LineaVinculadoSigrid` en orden. La primera línea dice
la raíz y el código cargado.

**Esperado:** primera línea `codigo F-053` en `dev` y `codigo dos ramas` en la
rama; `Compare-Object` **sin salida** (30 líneas idénticas). Cualquier
diferencia: **parar** y avisar al líder antes de integrar. Borrar
`m1_dev.txt` y `m1_rama.txt` al terminar (no se versionan).

## M2 · R16 · Tiempo (11/2026, empresa 1)

```
foreach ($i in 1..3) {
  $m | .venv/Scripts/python.exe - $dev sin
  $m | .venv/Scripts/python.exe - $rama con
}
```

Seis procesos alternados: `dev` sin marca (el SQL de antes de F-053) y la rama
con marca (dos ramas). Cada uno imprime las filas y los segundos de la lectura
mensual y de la de vinculados.

**Esperado:** la **mediana** de las tres mensuales de la rama ≤ 1,5 × la
mediana de las tres de `dev` (design §8; la mediana, por el ruido del viaje a
`sigrid-api`). Los vinculados se anotan, no tienen umbral. Si no cumple:
**parar** y avisar al líder.

## Resultado

Ejecutadas por el implementer el 2026-12-05, SOLO LECTURA, con este mismo
script (desde la copia principal en `dev`, `df92fd7`, y el worktree de la
rama), antes de entregar. El humano las repite si quiere: no sustituyen su
verificación.

- **M1: CUMPLE.** `codigo F-053` en `dev` y `codigo dos ramas` en la rama,
  marca `'COSTE DELEGACI'` en las dos; las 30 líneas, **idénticas** (filas y
  huella). Filas por mes, mensuales `solo_m`/todas: 1/2026 405/2.616;
  6/2026 442/2.833; 10/2026 457/3.041 (587 vinculados); 11/2026 20/1.738
  (23 vinculados); 12/2026 0/6; 12/2025 389/2.474. Con recursos, las mismas
  filas (en los meses de más de 500 recursos, por trozos: otra huella que sin
  recursos, igual en las dos raíces).
- **M2: CUMPLE.** Segundos de la mensual / de vinculados («`F-053` sin marca»
  es el código de `dev` con la marca apagada: el SQL de antes de F-053):

  | Vuelta | `dev` sin marca | Rama con marca |
  |---|---|---|
  | 1 | 0,90 / 0,75 | 1,01 / 1,39 |
  | 2 | 0,97 / 1,38 | 0,95 / 1,17 |
  | 3 | 0,77 / 0,85 | 1,01 / 1,24 |

  Mediana de la mensual: rama 1,01 s frente a `dev` 0,90 s, **1,12 veces**
  (umbral 1,5; F-053 daba 3,9-4,5 s). Vinculados, anotado: mediana 1,24 s
  frente a 0,85 s (1,46 veces; F-053 rondaba 1,2-1,7 s).
- **M2 repetida por el reviewer de evidencias** (2026-12-05, SOLO LECTURA, mismo script): mediana de la mensual
  1,35 s frente a 1,16 s de `dev`, **1,16 veces: CUMPLE**, con las mismas filas (`progress/review_evidencias_F-086.md`).
- **M1 repetida por el reviewer principal**, idéntica (`progress/review_F-086.md`).

## Hechas por el líder a petición del humano (2026-12-06, «haz las pruebas tú»; SOLO LECTURA)

Script de arriba tal cual, desde `services/dedicacion-transfer` de la copia principal (`dev` `df92fd7`+) y el worktree de la rama.

- **M1: CUMPLE.** `codigo F-053` en `dev` y `codigo dos ramas` en la rama, marca `'COSTE DELEGACI'`; las 30 líneas **idénticas** (mismas
  filas y huellas que las anotadas: 10/2026 457/3.041 + 587 vinculados, 11/2026 20/1.738 + 23).
- **M2: CUMPLE.** Mensual `dev` sin marca 0,81 / 0,83 / 0,83 s; rama con marca 0,84 / 1,82 / 1,05 s. Medianas 1,05 / 0,83 = **1,27 veces**
  (umbral 1,5). Vinculados: `dev` 0,89 / 0,96 / 1,17 s; rama 1,31 / 1,53 / 1,56 s (anotado, sin umbral). Mismas filas (20 y 23).
