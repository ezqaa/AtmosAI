from fastapi import APIRouter, Query

from app.modules.alerts.router import alerts
from app.modules.precipitation.router import daily_precipitation, precipitation_total
from app.modules.weather.router import current_weather

router = APIRouter(prefix="/summary", tags=["summary"])


def place_summary(latitude: float, longitude: float, city: str | None = None) -> dict:
    weather = current_weather(latitude=latitude, longitude=longitude)
    rain = precipitation_total(latitude=latitude, longitude=longitude, hours=24)
    found = alerts(latitude=latitude, longitude=longitude)["alerts"]
    week = daily_precipitation(latitude=latitude, longitude=longitude)["days"]

    if not found:
        nivel = "bajo"
        texto = "Sin riesgos detectados con los datos actuales."
    elif found[0]["level"] == "warning":
        nivel = "alto"
        texto = found[0]["message"]
    else:
        nivel = "medio"
        texto = found[0]["message"]

    insight = (
        f"Temperatura {weather['temperature_c']} °C y "
        f"{rain['precipitation_mm']} mm de lluvia en 24 horas."
    )

    return {
        "ciudad": city,
        "lat": latitude,
        "lng": longitude,
        "temp": weather["temperature_c"],
        "humedad": weather["humidity_pct"],
        "lluvia": rain["precipitation_mm"],
        "alerta": {"nivel": nivel, "texto": texto},
        "insight": insight,
        "lluvia_semanal": [{"dia": day["dia"], "mm": day["mm"]} for day in week],
    }


@router.get("")
def summary(
    latitude: float = Query(ge=-90, le=90),
    longitude: float = Query(ge=-180, le=180),
    city: str | None = None,
):
    return place_summary(latitude, longitude, city)
