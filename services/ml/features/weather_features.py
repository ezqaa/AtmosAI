from dataclasses import dataclass
import pandas as pd

FEATURE_COLUMNS = [
    "rainfall_mm",
    "wind_speed_kmh",
    "temperature_c",
    "humidity_pct",
    "soil_moisture_pct",
    "seismic_magnitude",
]


@dataclass
class EnvironmentalInput:
    rainfall_mm: float
    wind_speed_kmh: float
    temperature_c: float
    humidity_pct: float
    soil_moisture_pct: float
    seismic_magnitude: float = 0.0

    def to_dataframe(self) -> pd.DataFrame:
        row = {
            "rainfall_mm": float(self.rainfall_mm),
            "wind_speed_kmh": float(self.wind_speed_kmh),
            "temperature_c": float(self.temperature_c),
            "humidity_pct": float(self.humidity_pct),
            "soil_moisture_pct": float(self.soil_moisture_pct),
            "seismic_magnitude": float(self.seismic_magnitude),
        }
        return pd.DataFrame([row], columns=FEATURE_COLUMNS)