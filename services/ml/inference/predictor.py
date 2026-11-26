from dataclasses import dataclass
from pathlib import Path
import joblib

from services.ai.schemas.response_schema import AdviceRequest
from services.ml.features.weather_features import EnvironmentalInput

MODEL_PATH = Path(__file__).resolve().parents[1] / "registry" / "risk_model.joblib"

EVENT_BASE_RISK = {
    "normal_conditions": "low",
    "heatwave": "moderate",
    "strong_wind": "moderate",
    "heavy_rain": "moderate",
    "flood_risk": "high",
    "seismic_alert": "high",
}

RISK_TO_COLOR = {
    "low": "green",
    "moderate": "yellow",
    "high": "orange",
    "critical": "red",
}


@dataclass
class RiskAssessment:
    event_type: str
    risk_level: str
    alert_color: str
    confidence: float
    educational_summary: str

    def to_advice_request(
        self, birth_year: int, country: str = "General", regional_context: str = ""
    ) -> AdviceRequest:
        return AdviceRequest(
            birth_year=birth_year,
            country=country,
            event_type=self.event_type,
            risk_level=self.risk_level,
            context_summary=self.educational_summary,
            regional_context=regional_context,
        )

def _escalate_risk(base_risk: str, env: EnvironmentalInput) -> str:
    if env.seismic_magnitude >= 6.5 or env.rainfall_mm >= 110.0 or env.wind_speed_kmh >= 95.0:
        return "critical"
    if base_risk == "moderate" and (env.soil_moisture_pct >= 75.0 or env.temperature_c >= 41.0):
        return "high"
    return base_risk


def predict_environmental_risk(env: EnvironmentalInput) -> RiskAssessment:
    artifact = joblib.load(MODEL_PATH)
    model = artifact["model"]

    features_df = env.to_dataframe()
    predicted_event = str(model.predict(features_df)[0])
    probabilities = model.predict_proba(features_df)[0]
    confidence = round(float(max(probabilities)), 4)

    base_risk = EVENT_BASE_RISK.get(predicted_event, "moderate")
    risk_level = _escalate_risk(base_risk, env)
    alert_color = RISK_TO_COLOR[risk_level]

    educational_summary = (
        f"Simulated civil-protection bulletin: {predicted_event.replace('_', ' ')} "
        f"({risk_level} risk, {alert_color} alert, confidence {confidence:.0%}). "
        f"Conditions: rain {env.rainfall_mm} mm/h, wind {env.wind_speed_kmh} km/h, "
        f"temp {env.temperature_c} C, humidity {env.humidity_pct}%, "
        f"soil moisture {env.soil_moisture_pct}%, seismic {env.seismic_magnitude}."
    )

    return RiskAssessment(
        event_type=predicted_event,
        risk_level=risk_level,
        alert_color=alert_color,
        confidence=confidence,
        educational_summary=educational_summary,
    )