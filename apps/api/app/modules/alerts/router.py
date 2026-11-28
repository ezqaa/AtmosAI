import json
from datetime import datetime, timedelta, timezone
from urllib.parse import urlencode
from urllib.request import urlopen

from fastapi import APIRouter, Query

from app.modules.precipitation.router import precipitation_total
from app.modules.weather.router import current_weather

router = APIRouter(prefix="/alerts", tags=["alerts"])

_STORM_CODES = {95, 96, 99}


def recent_earthquakes(latitude: float, longitude: float) -> list[dict]:
    start = (datetime.now(timezone.utc) - timedelta(days=7)).strftime("%Y-%m-%d")
    query = urlencode(
        {
            "format": "geojson",
            "latitude": latitude,
            "longitude": longitude,
            "maxradiuskm": 300,
            "starttime": start,
            "minmagnitude": 4,
            "orderby": "magnitude",
            "limit": 5,
        }
    )
    url = f"https://earthquake.usgs.gov/fdsnws/event/1/query?{query}"
    try:
        with urlopen(url, timeout=10) as response:
            payload = json.load(response)
    except Exception:
        return []

    found = []
    for feature in payload.get("features") or []:
        props = feature.get("properties") or {}
        magnitude = props.get("mag") or 0
        place = props.get("place") or "una zona cercana"
        if magnitude >= 5.5:
            level = "warning"
        elif magnitude >= 4:
            level = "watch"
        else:
            continue
        found.append(
            {
                "level": level,
                "kind": "earthquake",
                "message": (
                    f"Sismo de magnitud {magnitude} en los últimos 7 días, "
                    f"a menos de 300 km: {place}. Aléjate de ventanas y revisa una ruta segura."
                ),
                "magnitude": magnitude,
            }
        )
    return found


@router.get("")
def alerts(
    latitude: float = Query(ge=-90, le=90),
    longitude: float = Query(ge=-180, le=180),
):
    weather = current_weather(latitude=latitude, longitude=longitude)
    rain = precipitation_total(latitude=latitude, longitude=longitude, hours=24)

    found = recent_earthquakes(latitude, longitude)
    if rain["precipitation_mm"] >= 50:
        found.append({
            "level": "warning",
            "kind": "flood_risk",
            "message": "Lluvia acumulada muy alta en 24 horas. Riesgo de inundación. Evita zonas bajas y ríos.",
        })
    elif rain["precipitation_mm"] >= 20:
        found.append({
            "level": "watch",
            "kind": "heavy_rain",
            "message": "Lluvia fuerte en las últimas 24 horas. Ten precaución al salir.",
        })

    if weather["temperature_c"] >= 35:
        found.append({
            "level": "warning",
            "kind": "extreme_heat",
            "message": "Temperatura actual en nivel de calor extremo. Busca sombra e hidrátate.",
        })

    if weather["weather_code"] in _STORM_CODES:
        found.append({
            "level": "warning",
            "kind": "severe_storm",
            "message": "Hay tormenta eléctrica en la zona. Evita lugares abiertos y objetos metálicos.",
        })

    if weather["wind_speed_kmh"] >= 60:
        found.append({
            "level": "warning",
            "kind": "strong_wind",
            "message": "Viento muy fuerte. Asegura objetos sueltos y evita salir si no es necesario.",
        })

    return {
        "latitude": latitude,
        "longitude": longitude,
        "temperature_c": weather["temperature_c"],
        "precipitation_24h_mm": rain["precipitation_mm"],
        "alerts": found,
    }