from fastapi import APIRouter, Query

from app.modules.precipitation.router import precipitation_total
from app.modules.weather.router import current_weather

router = APIRouter(prefix="/alerts", tags=["alerts"])


@router.get("")
def alerts(
    latitude: float = Query(ge=-90, le=90),
    longitude: float = Query(ge=-180, le=180),
):
    weather = current_weather(latitude=latitude, longitude=longitude)
    rain = precipitation_total(latitude=latitude, longitude=longitude, hours=24)

    found = []
    if rain["precipitation_mm"] >= 50:
        found.append({
            "level": "warning",
            "kind": "flood_risk",
            "message": "Lluvia acumulada muy alta en 24 horas. Riesgo de inundación.",
        })
    elif rain["precipitation_mm"] >= 20:
        found.append({
            "level": "watch",
            "kind": "heavy_rain",
            "message": "Lluvia fuerte en las últimas 24 horas.",
        })

    if weather["temperature_c"] >= 35:
        found.append({
            "level": "warning",
            "kind": "extreme_heat",
            "message": "Temperatura actual en nivel de calor extremo.",
        })

    return {
        "latitude": latitude,
        "longitude": longitude,
        "temperature_c": weather["temperature_c"],
        "precipitation_24h_mm": rain["precipitation_mm"],
        "alerts": found,
    }