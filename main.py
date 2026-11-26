from datetime import date
import time

from services.ai.gemini.client import (
    ask_environmental_assistant,
    generate_age_adapted_advice,
)
from services.ai.schemas.response_schema import AdviceRequest
from services.ml.features.open_meteo_client import get_country_environmental_data
from services.ml.inference.predictor import predict_environmental_risk


def _ask_birth_year() -> int:
    current_year = date.today().year
    min_year = current_year - 120

    while True:
        raw = input(f"Birth year ({min_year}-{current_year}): ").strip()
        if not raw.isdigit():
            print("Please enter a valid 4-digit birth year.")
            continue

        birth_year = int(raw)
        if birth_year < min_year or birth_year > current_year:
            print(f"Birth year must be between {min_year} and {current_year}.")
            continue

        try:
            AdviceRequest(
                birth_year=birth_year,
                country="General",
                event_type="normal_conditions",
                risk_level="low",
                context_summary="validation",
            )
            return birth_year
        except ValueError as exc:
            print(f"Invalid birth year: {exc}. Please try again.")


def _ask_country() -> str:
    while True:
        country = input("Country (e.g., Guatemala, Mexico, Japan): ").strip()
        if country:
            return country
        print("Please enter a country name.")


def run_session() -> bool:
    country = _ask_country()
    birth_year = _ask_birth_year()

    print("\nFetching live weather and assessing environmental risks...")
    t_start = time.perf_counter()
    try:
        country_data = get_country_environmental_data(country)
    except ValueError as exc:
        print(f"Error: {exc}")
        return True
    except Exception as exc:
        print(f"Unable to retrieve weather data right now: {exc}")
        return True

    risk = predict_environmental_risk(country_data.environmental_input)
    advice_request = risk.to_advice_request(
        birth_year=birth_year,
        country=country_data.country,
        regional_context=country_data.regional_context,
    )

    t_gemini_start = time.perf_counter()
    advice = generate_age_adapted_advice(advice_request)
    t_gemini_end = time.perf_counter()

    t_end = time.perf_counter()
    print(
        f"[Timing] inicio={t_end - t_start:.2f}s | gemini={t_gemini_end - t_gemini_start:.2f}s"
    )

    env = country_data.environmental_input
    print("\n" + "=" * 55)
    print(f"Location       : {country_data.resolved_name}")
    print(
        f"Conditions     : Rain {env.rainfall_mm} mm/h | Wind {env.wind_speed_kmh} km/h | "
        f"Temp {env.temperature_c} C | Humidity {env.humidity_pct}% | "
        f"Soil {env.soil_moisture_pct}% | Seismic {env.seismic_magnitude}"
    )
    print(f"Common Hazards : {', '.join(country_data.common_hazards)}")
    print(
        f"ML Assessment  : {risk.event_type} | Risk: {risk.risk_level} | "
        f"Alert: {risk.alert_color} (conf: {risk.confidence})"
    )
    print(f"\nGuidance [{advice.source}] ({advice.age_group}, age {advice_request.age}):")
    print(advice.message)
    print("=" * 55)

    print("\nDo you have any questions about this information or any hazard?")
    print("(Type a question, 'another' to check another country, or 'exit' to quit)")

    while True:
        question = input("\nYou: ").strip()
        if not question:
            continue

        cmd = question.lower()
        if cmd in ("exit", "quit", "q", "no"):
            return False
        if cmd in ("another", "new", "other", "change"):
            return True

        contextual_question = (
            f"[Current context -> Country: {country_data.resolved_name}, "
            f"Detected event: {risk.event_type}, Risk level: {risk.risk_level}] "
            f"{question}"
        )

        q_start = time.perf_counter()
        reply = ask_environmental_assistant(
            question=contextual_question,
            country=country_data.country,
            age_group=advice.age_group,
        )
        q_end = time.perf_counter()

        print(f"\n[Timing] pregunta={q_end - q_start:.2f}s")
        print(f"AI [{reply.source}]:\n{reply.message}")


def main() -> None:
    print("=== AtmosAI Environmental Safety Assistant ===")
    while run_session():
        print("\n--- New Session ---")
    print("Goodbye!")


if __name__ == "__main__":
    main()