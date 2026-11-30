# Cómo agregar partidos a mano

Guía para añadir a la app los partidos que **no llegan solos**.

## Por qué hace falta

`actualizar.py` baja los partidos de football-data.org, cuyo plan gratuito solo
incluye **LaLiga y Champions**. La **Copa del Rey** y la **Supercopa de España**
no vienen en ese plan, así que se añaden a mano en `extra.json`.

> **Regla de oro:** en `extra.json` solo van partidos de Copa del Rey y
> Supercopa. Si añades uno de LaLiga o Champions, aparecerá **dos veces** en la app.

## Cómo se añade un partido

1. Abre <https://github.com/Dave-dev018/barca-partidos/edit/main/extra.json>
2. Edita el contenido (formato más abajo).
3. Pulsa el botón **Commit changes...** y confirma.

Guardar dispara el workflow solo. En **15-20 segundos** `fixtures.json` queda
regenerado. La app lo recoge la próxima vez que la abras; el widget, en las
siguientes ~6 horas.

## Atajo: que Claude prepare el bloque

Este repositorio es público, así que cualquier Claude (sirve una cuenta
gratuita, con búsqueda web activada) puede leer estos archivos. Pega este
mensaje tal cual y te devuelve el `extra.json` ya actualizado:

```
Mantengo una app propia que muestra los partidos del FC Barcelona. Los de
LaLiga y Champions llegan solos por API; los de Copa del Rey y Supercopa de
España los añado a mano en un archivo JSON.

Haz esto:

1. Lee estos dos archivos de mi repositorio público, para saber el formato
   exacto y lo que ya tengo cargado:
   https://raw.githubusercontent.com/Dave-dev018/barca-partidos/main/COMO-AGREGAR-PARTIDOS.md
   https://raw.githubusercontent.com/Dave-dev018/barca-partidos/main/extra.json

2. Busca en la web los próximos partidos del FC Barcelona de Copa del Rey y
   de Supercopa de España: rival, fecha y hora. Comprueba si ya se hizo el
   sorteo de la ronda siguiente.

3. Devuélveme el contenido COMPLETO y actualizado de extra.json, en un solo
   bloque de código, listo para pegar tal cual.

Reglas:
- Solo Copa del Rey y Supercopa. Nunca LaLiga ni Champions (se duplicarían).
- Las horas van en UTC: hora de España en invierno + 1, hora de Colombia + 5.
- Si no se sabe el rival o la hora, ponlo igual con la fecha prevista y
  "tbc": true.
- Quita los partidos ya jugados y, si el Barça quedó eliminado, no añadas
  rondas siguientes.
- Debajo del bloque, dime en dos líneas qué cambió respecto a lo que había y
  de qué fuente sacaste cada fecha.
- Si no ha cambiado nada, dímelo y no me des bloque.
```

**Contrasta la fecha antes de pegar.** Por eso el mensaje pide la fuente de
cada dato: con mirarlo de reojo en el enlace de ESPN de más abajo, basta.

**Cuándo toca usarlo:** no cada semana. Cuando salga el sorteo de una ronda,
después de cada partido de copa que juegue el Barça, y cuando se sepa si juega
la final de la Supercopa. Unas 6-8 veces por temporada.

## El formato

El archivo es una lista `[ ... ]` de partidos separados por comas. Cada partido
va entre llaves `{ }`.

| Campo | Qué es | ¿Obligatorio? |
|---|---|---|
| `utc` | Fecha y hora **en UTC**: `AAAA-MM-DDTHH:MM:SSZ` | **Sí** |
| `rival` | Nombre del rival, tal cual quieres verlo en pantalla | **Sí** |
| `id` | Un nombre único que te inventas | No |
| `tbc` | `true` si la hora **no** está confirmada | No (por defecto `false`) |
| `home` | `true` si el Barça juega en casa | No (por defecto `true`) |
| `comp` | `"Copa del Rey"` o `"Supercopa"` | No |
| `status` | `"SCHEDULED"` sin hora, `"TIMED"` con hora, `"FINISHED"` si ya se jugó | No (por defecto `"TIMED"`) |
| `score` | Resultado, tipo `"3-1"`. Solo si ya se jugó | No |

### La hora va SIEMPRE en UTC

```
Hora de Colombia + 5 horas = hora UTC
Hora de España (invierno) + 1 hora = hora UTC
```

Un partido a las **21:00 en España** → `T20:00:00Z` → la app te lo muestra a
las **3:00 p. m.** hora de Colombia.

Si al sumar las horas pasas de medianoche, **cambia también el día**.

### Si no sabes la hora

Pon `"tbc": true` y una hora cualquiera del día (por ejemplo `T20:00:00Z`). La
app mostrará *"hora por confirmar"* y **no programará ninguna alarma**, así que
no sonará un aviso a una hora inventada.

## Ejemplos listos para copiar

**Partido con fecha y hora confirmadas:**

```json
[
  {
    "id": "cdr-octavos",
    "utc": "2027-01-06T20:00:00Z",
    "tbc": false,
    "home": true,
    "rival": "Getafe",
    "comp": "Copa del Rey",
    "status": "TIMED"
  }
]
```

**Partido con fecha, pero sin hora y sin rival todavía:**

```json
[
  {
    "id": "cdr-cuartos",
    "utc": "2027-01-13T20:00:00Z",
    "tbc": true,
    "home": false,
    "rival": "Rival por sortear",
    "comp": "Copa del Rey",
    "status": "SCHEDULED"
  }
]
```

**Partido ya jugado, con resultado:**

```json
[
  {
    "id": "sde-semifinal",
    "utc": "2027-02-02T19:00:00Z",
    "tbc": false,
    "home": true,
    "rival": "Atlético",
    "comp": "Supercopa",
    "status": "FINISHED",
    "score": "3-1"
  }
]
```

**Lo mínimo que acepta el script** (los demás campos toman su valor por defecto):

```json
[
  { "utc": "2027-03-10T20:00:00Z", "rival": "Osasuna" }
]
```

**Dos partidos a la vez** — fíjate en la coma entre `}` y `{`, y en que
**después del último `}` no va coma**:

```json
[
  {
    "id": "cdr-dieciseisavos",
    "utc": "2026-12-16T20:00:00Z",
    "tbc": true,
    "home": false,
    "rival": "Rival por sortear",
    "comp": "Copa del Rey",
    "status": "SCHEDULED"
  },
  {
    "id": "sde-semifinal",
    "utc": "2027-02-02T19:00:00Z",
    "tbc": false,
    "home": true,
    "rival": "Atlético",
    "comp": "Supercopa",
    "status": "TIMED"
  }
]
```

## Mantenimiento: qué hacer y cuándo

| Cuándo | Qué hacer |
|---|---|
| Sale el sorteo | Cambia `rival`. Si ya hay hora, pon `"tbc": false` y `"status": "TIMED"` |
| El Barça pasa de ronda | Añade el partido de la ronda siguiente |
| El Barça queda eliminado | Borra ese partido de la lista |
| El partido ya se jugó | Bórralo, o ponle `"status": "FINISHED"` y su `score` |

Si no haces nada tampoco se rompe: un partido desaparece de "Próximos partidos"
unas 2 horas después de su hora.

## Calendario de la temporada 2026-27

Fechas oficiales de la RFEF, para saber cuándo tocará actualizar:

| Ronda | Fecha |
|---|---|
| Copa del Rey · dieciseisavos (entra el Barça) | 16 diciembre 2026 |
| Copa del Rey · octavos | 6 enero 2027 |
| Copa del Rey · cuartos | 13 enero 2027 |
| Supercopa · semifinal Barça–Atlético | 2 febrero 2027, Estambul |
| Supercopa · final | 6 febrero 2027, Estambul |
| Copa del Rey · semifinales (ida y vuelta) | 10 febrero y 3 marzo 2027 |
| Copa del Rey · final | 24 abril 2027, La Cartuja |

## Dónde mirar los partidos

- **Todas las competiciones en una página:**
  <https://espndeportes.espn.com/futbol/equipo/calendario/_/id/83/esp.barcelona>
- **LaLiga:** <https://www.laliga.com/clubes/fc-barcelona/proximos-partidos>
- **Fechas oficiales de cada ronda (RFEF):** <https://rfef.es>

## Si te equivocas

El script revisa el archivo antes de nada y, si algo está mal, **no sobrescribe
`fixtures.json`**: la app se queda con los datos de antes. Nunca te quedas sin
calendario por un error de edición.

Los fallos se ven en la pestaña **Actions** del repo, marcados en rojo, con el
mensaje en español:

```
ERROR: extra.json no es JSON válido (Expecting value: line 1 column 50).
Revisa comas y comillas.
```
```
ERROR: al partido numero 1 de extra.json le falta el campo 'utc'.
```

### Los cuatro errores típicos de JSON

1. **Coma de más** después del último `}` de la lista.
2. **Falta una coma** entre un partido y el siguiente.
3. **Comillas curvas** (`"` `"`) en vez de rectas. Pasa al copiar desde Word.
   Deben ser siempre `"`.
4. **`True` en vez de `true`**. Van en minúsculas.

### Para empezar de cero

Deja el archivo con esto y vuelve a intentarlo:

```json
[]
```
