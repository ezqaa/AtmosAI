from urllib.request import urlopen
import json

from fastapi import APIRouter, Query

router = APIRouter(prefix="/weather", tags=["weather"])


@router.get("")
def current_weather(
    latitude: float = Query(ge=-90, le=90),
    longitude: float = Query(ge=-180, le=180),
):
    url = (
        "https://api.open-meteo.com/v1/forecast"
        f"?latitude={latitude}&longitude={longitude}"
        "&current=temperature_2m,relative_humidity_2m,precipitation,weather_code,wind_speed_10m"
    )
    with urlopen(url, timeout=10) as response:
        payload = json.load(response)

    current = payload["current"]
    return {
        "latitude": latitude,
        "longitude": longitude,
        "temperature_c": current["temperature_2m"],
        "humidity_pct": current["relative_humidity_2m"],
        "precipitation_mm": current["precipitation"],
        "weather_code": current["weather_code"],
        "wind_speed_kmh": current["wind_speed_10m"],
        "observed_at": current["time"],
    }