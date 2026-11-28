import json
from datetime import date, datetime, timezone
from urllib.request import urlopen

from fastapi import APIRouter, Query

router = APIRouter(prefix="/precipitation", tags=["precipitation"])


@router.get("")
def precipitation_total(
    latitude: float = Query(ge=-90, le=90),
    longitude: float = Query(ge=-180, le=180),
    hours: int = Query(default=24, ge=1, le=24),
):
    url = (
        "https://api.open-meteo.com/v1/forecast"
        f"?latitude={latitude}&longitude={longitude}"
        "&hourly=precipitation&past_days=1&forecast_days=1&timezone=UTC"
    )
    with urlopen(url, timeout=10) as response:
        payload = json.load(response)

    times = payload["hourly"]["time"]
    amounts = payload["hourly"]["precipitation"]
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:00")
    past = [(t, a) for t, a in zip(times, amounts) if t <= now]
    window = past[-hours:]
    total = sum(amount or 0 for _, amount in window)

    return {
        "latitude": latitude,
        "longitude": longitude,
        "hours": len(window),
        "precipitation_mm": round(total, 2),
        "from": window[0][0] if window else None,
        "to": window[-1][0] if window else None,
    }


_WEEKDAYS = ["Lun", "Mar", "Mié", "Jue", "Vie", "Sáb", "Dom"]


@router.get("/daily")
def daily_precipitation(
    latitude: float = Query(ge=-90, le=90),
    longitude: float = Query(ge=-180, le=180),
):
    url = (
        "https://api.open-meteo.com/v1/forecast"
        f"?latitude={latitude}&longitude={longitude}"
        "&daily=precipitation_sum&past_days=6&forecast_days=1&timezone=auto"
    )
    with urlopen(url, timeout=10) as response:
        payload = json.load(response)

    days = []
    for raw_date, amount in zip(
        payload["daily"]["time"],
        payload["daily"]["precipitation_sum"],
    ):
        parsed = date.fromisoformat(raw_date)
        days.append(
            {
                "dia": _WEEKDAYS[parsed.weekday()],
                "fecha": raw_date,
                "mm": round(amount or 0, 2),
            }
        )

    return {
        "latitude": latitude,
        "longitude": longitude,
        "days": days,
    }