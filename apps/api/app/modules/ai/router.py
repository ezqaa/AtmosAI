import json
from urllib.parse import urlencode
from urllib.request import urlopen

from fastapi import APIRouter
from pydantic import BaseModel, Field

from app.modules.summary.router import place_summary

router = APIRouter(prefix="/api", tags=["ai"])


class ChatRequest(BaseModel):
    message: str = Field(min_length=1)
    city: str | None = None
    lang: str = "es"


def place_from_coordinates(text: str) -> dict | None:
    parts = [part.strip() for part in text.split(",")]
    if len(parts) != 2:
        return None
    try:
        latitude = float(parts[0])
        longitude = float(parts[1])
    except ValueError:
        return None
    if not -90 <= latitude <= 90 or not -180 <= longitude <= 180:
        return None
    return {
        "name": f"{latitude}, {longitude}",
        "country": None,
        "latitude": latitude,
        "longitude": longitude,
    }


def find_place(name: str) -> dict | None:
    coordinates = place_from_coordinates(name)
    if coordinates is not None:
        return coordinates

    query = urlencode({"name": name, "count": 1, "language": "es"})
    url = f"https://geocoding-api.open-meteo.com/v1/search?{query}"
    with urlopen(url, timeout=10) as response:
        payload = json.load(response)
    results = payload.get("results") or []
    if not results:
        return None
    hit = results[0]
    return {
        "name": hit["name"],
        "country": hit.get("country"),
        "latitude": hit["latitude"],
        "longitude": hit["longitude"],
    }


@router.post("/chat")
def chat(body: ChatRequest):
    if not body.city:
        return {
            "reply": "Elige una ciudad en el mapa para responder con el clima real de ese lugar."
        }

    place = find_place(body.city)
    if place is None:
        return {
            "reply": (
                "No reconocí ese lugar. Haz clic en un marcador del mapa "
                "o en el punto que quieras consultar."
            )
        }

    data = place_summary(place["latitude"], place["longitude"], place["name"])
    label = place["name"]
    if place["country"]:
        label = f"{label}, {place['country']}"

    return {
        "reply": (
            f"{label}: {data['temp']} °C, humedad {data['humedad']} %, "
            f"lluvia en 24 h {data['lluvia']} mm. {data['alerta']['texto']} "
            f"Preguntaste: {body.message}"
        )
    }
