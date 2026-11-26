from dataclasses import dataclass
import json
from typing import Any
from urllib.parse import urlencode
from urllib.request import urlopen

from services.ml.features.weather_features import EnvironmentalInput

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"

# Perfil educativo de amenazas frecuentes por país (tu amigo puede agregar más)
COUNTRY_HAZARD_PROFILES: dict[str, dict[str, Any]] = {
    "guatemala": {
        "common_hazards": ["heavy_rain", "flood_risk", "seismic_alert"],
        "regional_context": (
            "Guatemala sits on the Pacific Ring of Fire and experiences intense tropical "
            "rainy seasons, making volcanic/seismic activity, heavy rainfall, and landslides "
            "or flooding common regional hazards."
        ),
        "baseline_seismic": 2.8,
    },
    "mexico": {
        "common_hazards": ["seismic_alert", "heavy_rain", "heatwave"],
        "regional_context": (
            "Mexico faces frequent tectonic activity along the Pacific coast as well as "
            "seasonal hurricanes, heavy rains, and summer heatwaves."
        ),
        "baseline_seismic": 2.6,
    },
    "japan": {
        "common_hazards": ["seismic_alert", "strong_wind", "heavy_rain"],
        "regional_context": (
            "Japan is located at the convergence of four tectonic plates and frequently "
            "experiences earthquakes, typhoons, and intense seasonal rainfall."
        ),
        "baseline_seismic": 3.0,
    },
    "united states": {
        "common_hazards": ["strong_wind", "heatwave", "flood_risk"],
        "regional_context": (
            "The United States experiences diverse regional hazards including severe storms, "
            "high winds, extreme heatwaves, and seasonal flooding."
        ),
        "baseline_seismic": 1.5,
    },
}

DEFAULT_PROFILE = {
    "common_hazards": ["heavy_rain", "heatwave", "strong_wind"],
    "regional_context": (
        "Local weather patterns can shift rapidly due to atmospheric pressure changes, "
        "seasonal moisture, and regional terrain."
    ),
    "baseline_seismic": 1.0,
}


@dataclass
class CountryEnvironmentalData:
    country: str
    resolved_name: str
    latitude: float
    longitude: float
    environmental_input: EnvironmentalInput
    common_hazards: list[str]
    regional_context: str


def resolve_country_coordinates(country_name: str) -> tuple[str, float, float]:
    params = urlencode({"name": country_name, "count": 1, "language": "en", "format": "json"})
    with urlopen(f"{GEOCODING_URL}?{params}", timeout=10) as response:
        data = json.loads(response.read().decode("utf-8"))

    results = data.get("results") or []
    if not results:
        raise ValueError(f"Could not find coordinates for country: '{country_name}'")

    top = results[0]
    resolved = f"{top.get('name', country_name)}, {top.get('country', country_name)}"
    return resolved, float(top["latitude"]), float(top["longitude"])


def fetch_open_meteo_current(latitude: float, longitude: float) -> dict[str, Any]:
    params = urlencode(
        {
            "latitude": latitude,
            "longitude": longitude,
            "current": "temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m",
        }
    )
    with urlopen(f"{FORECAST_URL}?{params}", timeout=10) as response:
        return json.loads(response.read().decode("utf-8"))


def get_country_environmental_data(
    country: str,
    soil_moisture_override: float | None = None,
    seismic_override: float | None = None,
) -> CountryEnvironmentalData:
    resolved_name, lat, lon = resolve_country_coordinates(country)
    weather_payload = fetch_open_meteo_current(lat, lon)
    current = weather_payload.get("current", {})

    profile = COUNTRY_HAZARD_PROFILES.get(country.strip().lower(), DEFAULT_PROFILE)

    rain = float(current.get("precipitation", 0.0) or 0.0)
    wind = float(current.get("wind_speed_10m", 0.0) or 0.0)
    temp = float(current.get("temperature_2m", 22.0) or 22.0)
    humidity = float(current.get("relative_humidity_2m", 55.0) or 55.0)

    # Estimación simple de humedad del suelo si no la da el sensor/API
    estimated_soil = (
        float(soil_moisture_override)
        if soil_moisture_override is not None
        else min(100.0, round(humidity * 0.65 + rain * 0.8, 1))
    )
    seismic = (
        float(seismic_override)
        if seismic_override is not None
        else float(profile["baseline_seismic"])
    )

    env_input = EnvironmentalInput(
        rainfall_mm=rain,
        wind_speed_kmh=wind,
        temperature_c=temp,
        humidity_pct=humidity,
        soil_moisture_pct=estimated_soil,
        seismic_magnitude=seismic,
    )

    return CountryEnvironmentalData(
        country=country.strip(),
        resolved_name=resolved_name,
        latitude=lat,
        longitude=lon,
        environmental_input=env_input,
        common_hazards=list(profile["common_hazards"]),
        regional_context=str(profile["regional_context"]),
    )