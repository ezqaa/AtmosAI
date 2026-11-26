from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split

from services.ml.features.weather_features import FEATURE_COLUMNS

REGISTRY_DIR = Path(__file__).resolve().parents[1] / "registry"
MODEL_PATH = REGISTRY_DIR / "risk_model.joblib"


def build_educational_dataset(samples_per_class: int = 800, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    records = []

    scenarios = {
        "normal_conditions": {
            "rainfall_mm": (0.0, 5.0),
            "wind_speed_kmh": (5.0, 22.0),
            "temperature_c": (18.0, 28.0),
            "humidity_pct": (40.0, 70.0),
            "soil_moisture_pct": (20.0, 50.0),
            "seismic_magnitude": (0.0, 1.8),
        },
        "heavy_rain": {
            "rainfall_mm": (25.0, 65.0),
            "wind_speed_kmh": (20.0, 48.0),
            "temperature_c": (15.0, 24.0),
            "humidity_pct": (78.0, 98.0),
            "soil_moisture_pct": (55.0, 78.0),
            "seismic_magnitude": (0.0, 1.5),
        },
        "flood_risk": {
            "rainfall_mm": (60.0, 140.0),
            "wind_speed_kmh": (25.0, 65.0),
            "temperature_c": (14.0, 23.0),
            "humidity_pct": (85.0, 100.0),
            "soil_moisture_pct": (80.0, 100.0),
            "seismic_magnitude": (0.0, 1.5),
        },
        "heatwave": {
            "rainfall_mm": (0.0, 1.0),
            "wind_speed_kmh": (3.0, 18.0),
            "temperature_c": (34.0, 44.0),
            "humidity_pct": (15.0, 42.0),
            "soil_moisture_pct": (5.0, 25.0),
            "seismic_magnitude": (0.0, 1.5),
        },
        "strong_wind": {
            "rainfall_mm": (0.0, 20.0),
            "wind_speed_kmh": (55.0, 115.0),
            "temperature_c": (14.0, 29.0),
            "humidity_pct": (35.0, 75.0),
            "soil_moisture_pct": (20.0, 60.0),
            "seismic_magnitude": (0.0, 1.5),
        },
        "seismic_alert": {
            "rainfall_mm": (0.0, 15.0),
            "wind_speed_kmh": (5.0, 25.0),
            "temperature_c": (16.0, 30.0),
            "humidity_pct": (35.0, 75.0),
            "soil_moisture_pct": (20.0, 60.0),
            "seismic_magnitude": (4.2, 7.8),
        },
    }

    for label, ranges in scenarios.items():
        for _ in range(samples_per_class):
            row = {
                col: round(float(rng.uniform(low, high)), 2)
                for col, (low, high) in ranges.items()
            }
            row["event_type"] = label
            records.append(row)

    return pd.DataFrame(records)


def train_and_save_model() -> Path:
    df = build_educational_dataset()
    X = df[FEATURE_COLUMNS]
    y = df["event_type"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    model = RandomForestClassifier(
        n_estimators=150,
        max_depth=12,
        random_state=42,
    )
    model.fit(X_train, y_train)

    REGISTRY_DIR.mkdir(parents=True, exist_ok=True)
    artifact = {
        "model": model,
        "feature_columns": FEATURE_COLUMNS,
        "classes": list(model.classes_),
    }
    joblib.dump(artifact, MODEL_PATH)
    return MODEL_PATH


if __name__ == "__main__":
    saved_path = train_and_save_model()
    print(f"Model trained and saved successfully at: {saved_path}")