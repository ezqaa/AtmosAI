from pathlib import Path
import joblib
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split

from services.ml.features.weather_features import FEATURE_COLUMNS
from services.ml.training.train_risk_model import build_educational_dataset

MODEL_PATH = Path(__file__).resolve().parents[1] / "registry" / "risk_model.joblib"


def evaluate_saved_model() -> float:
    artifact = joblib.load(MODEL_PATH)
    model = artifact["model"]

    df = build_educational_dataset()
    X = df[FEATURE_COLUMNS]
    y = df["event_type"]

    _, X_test, _, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    predictions = model.predict(X_test)
    acc = float(accuracy_score(y_test, predictions))

    print(f"Accuracy: {acc:.4f}")
    print(classification_report(y_test, predictions))
    return acc


if __name__ == "__main__":
    evaluate_saved_model()