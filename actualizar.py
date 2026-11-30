"""Descarga los partidos del FC Barcelona y escribe fixtures.json.

Lo ejecuta GitHub Actions cada 6 horas. También puedes correrlo en tu PC:
    set FOOTBALL_DATA_TOKEN=tu_token      (Windows, cmd)
    python actualizar.py
"""
import datetime as dt
import json
import os
import sys
import urllib.error
import urllib.request

EQUIPO_ID = 81  # FC Barcelona en football-data.org
API = "https://api.football-data.org/v4"
ARCHIVO = "fixtures.json"
EXTRA = "extra.json"

NOMBRES_COMPETICION = {
    "PD": "LaLiga",
    "CL": "Champions",
    "CDR": "Copa del Rey",
    "SC": "Supercopa",
}

ERRORES = {
    400: "La API rechazó la petición. Normalmente es el token mal copiado.",
    403: "El plan gratis no da acceso a ese recurso.",
    429: "Se pasó el límite de 10 llamadas por minuto. Reintenta en un minuto.",
}


def pedir(ruta, token):
    req = urllib.request.Request(API + ruta, headers={"X-Auth-Token": token})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        sys.exit(f"ERROR {e.code}: {ERRORES.get(e.code, e.reason)}")
    except urllib.error.URLError as e:
        sys.exit(f"ERROR de red: {e.reason}")


def descargar(token):
    """Sin filtros la API devuelve la temporada actual completa del equipo.

    Comprobado contra la API real el 30 nov 2026: 46 partidos
    (19 FINISHED, 6 TIMED, 21 SCHEDULED).
    """
    return pedir(f"/teams/{EQUIPO_ID}/matches", token)


def convertir(m):
    local = m["homeTeam"]["id"] == EQUIPO_ID
    rival = m["awayTeam"] if local else m["homeTeam"]
    comp = m.get("competition") or {}
    marcador = None
    ft = (m.get("score") or {}).get("fullTime") or {}
    if m.get("status") == "FINISHED" and ft.get("home") is not None:
        marcador = f'{ft["home"]}-{ft["away"]}'
    return {
        "id": str(m["id"]),
        "utc": m["utcDate"],
        # SCHEDULED = la liga aún no fija la hora; TIMED = hora confirmada
        "tbc": m.get("status") == "SCHEDULED",
        "home": local,
        "rival": rival.get("shortName") or rival.get("name") or "Por definir",
        "comp": NOMBRES_COMPETICION.get(comp.get("code"), comp.get("name", "")),
        "status": m.get("status", ""),
        "score": marcador,
    }


def leer_extra():
    """Partidos que agregas a mano (por ejemplo Copa del Rey, que el plan gratis no trae)."""
    if not os.path.exists(EXTRA):
        return []
    try:
        with open(EXTRA, encoding="utf-8") as f:
            lista = json.load(f)
    except json.JSONDecodeError as e:
        sys.exit(f"ERROR: {EXTRA} no es JSON válido ({e}). Revisa comas y comillas.")
    salida = []
    for i, p in enumerate(lista):
        try:
            salida.append({
                "id": p.get("id") or f"extra-{i}",
                "utc": p["utc"],
                "tbc": bool(p.get("tbc", False)),
                "home": bool(p.get("home", True)),
                "rival": p["rival"],
                "comp": p.get("comp", ""),
                "status": p.get("status", "TIMED"),
                "score": p.get("score"),
            })
        except KeyError as campo:
            sys.exit(f"ERROR: al partido numero {i + 1} de {EXTRA} le falta el campo {campo}.")
    return salida


def main():
    token = os.environ.get("FOOTBALL_DATA_TOKEN")
    if not token:
        sys.exit("Falta la variable FOOTBALL_DATA_TOKEN")
    datos = descargar(token)
    partidos = [convertir(m) for m in datos.get("matches", [])]
    partidos += leer_extra()
    partidos.sort(key=lambda p: p["utc"])

    if not partidos:
        sys.exit("ERROR: la API no devolvió ningún partido. No sobrescribo fixtures.json.")

    anterior = None
    if os.path.exists(ARCHIVO):
        with open(ARCHIVO, encoding="utf-8") as f:
            anterior = json.load(f)
    if anterior and anterior.get("matches") == partidos:
        print(f"Sin cambios ({len(partidos)} partidos).")
        print("LISTO")
        return

    salida = {
        "updated": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "matches": partidos,
    }
    with open(ARCHIVO, "w", encoding="utf-8") as f:
        json.dump(salida, f, ensure_ascii=False, indent=1)
    print(f"Guardados {len(partidos)} partidos.")
    print("LISTO")


if __name__ == "__main__":
    main()
