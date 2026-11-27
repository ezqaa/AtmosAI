from datetime import date
import time

from services.ai.gemini.client import (
    ask_environmental_assistant,
    generate_age_adapted_advice,
)
from services.ai.schemas.response_schema import AdviceRequest
from services.ml.features.open_meteo_client import get_country_environmental_data
from services.ml.inference.predictor import predict_environmental_risk

TEXTS: dict[str, dict[str, str]] = {
    "en": {
        "ask_country": "Country (e.g., Guatemala, Mexico, Japan): ",
        "invalid_country": "Please enter a country name.",
        "ask_birth_year": "Birth year ({min_year}-{current_year}): ",
        "invalid_digits": "Please enter a valid 4-digit birth year.",
        "invalid_range": "Birth year must be between {min_year} and {current_year}.",
        "invalid_year": "Invalid birth year: {exc}. Please try again.",
        "fetching": "\nFetching live weather and assessing environmental risks...",
        "err_value": "Error: {exc}",
        "err_weather": "Unable to retrieve weather data right now: {exc}",
        "location": "Location       : {val}",
        "conditions": (
            "Conditions     : Rain {rain} mm/h | Wind {wind} km/h | "
            "Temp {temp} C | Humidity {hum}% | "
            "Soil {soil}% | Seismic {seis}"
        ),
        "hazards": "Common Hazards : {val}",
        "ml": "ML Assessment  : {event} | Risk: {risk} | Alert: {color} (conf: {conf})",
        "guidance": "\nGuidance [{source}] ({group}, age {age}):",
        "ask_more": "\nDo you have any questions about this information or any hazard?",
        "commands_hint": "(Type a question, 'another' to check another country, or 'exit' to quit)",
        "you": "\nYou: ",
        "ai": "AI [{source}]:\n{msg}",
        "new_session": "\n--- New Session ---",
        "goodbye": "Goodbye!",
    },
    "es": {
        "ask_country": "País (ej. Guatemala, México, Japón): ",
        "invalid_country": "Por favor ingresa el nombre de un país.",
        "ask_birth_year": "Año de nacimiento ({min_year}-{current_year}): ",
        "invalid_digits": "Por favor ingresa un año válido de 4 dígitos.",
        "invalid_range": "El año de nacimiento debe estar entre {min_year} y {current_year}.",
        "invalid_year": "Año de nacimiento inválido: {exc}. Intenta de nuevo.",
        "fetching": "\nObteniendo clima en vivo y evaluando riesgos ambientales...",
        "err_value": "Error: {exc}",
        "err_weather": "No se pudieron obtener los datos meteorológicos en este momento: {exc}",
        "location": "Ubicación      : {val}",
        "conditions": (
            "Condiciones    : Lluvia {rain} mm/h | Viento {wind} km/h | "
            "Temp {temp} C | Humedad {hum}% | "
            "Suelo {soil}% | Sísmico {seis}"
        ),
        "hazards": "Riesgos comunes: {val}",
        "ml": "Evaluación ML  : {event} | Riesgo: {risk} | Alerta: {color} (conf: {conf})",
        "guidance": "\nRecomendación [{source}] ({group}, edad {age}):",
        "ask_more": "\n¿Tienes alguna pregunta sobre esta información o sobre algún riesgo?",
        "commands_hint": "(Escribe tu pregunta, 'otro' para consultar otro país, o 'salir' para terminar)",
        "you": "\nTú: ",
        "ai": "IA [{source}]:\n{msg}",
        "new_session": "\n--- Nueva Sesión ---",
        "goodbye": "¡Hasta luego!",
    },
}


def _ask_language() -> str:
    while True:
        raw = input("Language / Idioma [en/es] (Enter = en): ").strip().lower()
        if not raw or raw in ("en", "eng", "english", "ingles", "inglés"):
            return "en"
        if raw in ("es", "spa", "spanish", "espanol", "español"):
            return "es"
        print("Please enter 'en' or 'es' / Por favor ingresa 'en' o 'es'.")


def _ask_birth_year(lang: str) -> int:
    t = TEXTS[lang]
    current_year = date.today().year
    min_year = current_year - 120

    while True:
        raw = input(t["ask_birth_year"].format(min_year=min_year, current_year=current_year)).strip()
        if not raw.isdigit():
            print(t["invalid_digits"])
            continue

        birth_year = int(raw)
        if birth_year < min_year or birth_year > current_year:
            print(t["invalid_range"].format(min_year=min_year, current_year=current_year))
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
            print(t["invalid_year"].format(exc=exc))


def _ask_country(lang: str) -> str:
    t = TEXTS[lang]
    while True:
        country = input(t["ask_country"]).strip()
        if country:
            return country
        print(t["invalid_country"])


def run_session(lang: str) -> bool:
    t = TEXTS[lang]
    country = _ask_country(lang)
    birth_year = _ask_birth_year(lang)

    print(t["fetching"])
    t_start = time.perf_counter()
    try:
        country_data = get_country_environmental_data(country)
    except ValueError as exc:
        print(t["err_value"].format(exc=exc))
        return True
    except Exception as exc:
        print(t["err_weather"].format(exc=exc))
        return True

    risk = predict_environmental_risk(country_data.environmental_input)
    advice_request = risk.to_advice_request(
        birth_year=birth_year,
        country=country_data.country,
        regional_context=country_data.regional_context,
    )

    t_gemini_start = time.perf_counter()
    advice = generate_age_adapted_advice(advice_request, lang=lang)
    t_gemini_end = time.perf_counter()

    t_end = time.perf_counter()
    print(
        f"[Timing] inicio={t_end - t_start:.2f}s | ai={t_gemini_end - t_gemini_start:.2f}s"
    )

    env = country_data.environmental_input
    print("\n" + "=" * 55)
    print(t["location"].format(val=country_data.resolved_name))
    print(
        t["conditions"].format(
            rain=env.rainfall_mm,
            wind=env.wind_speed_kmh,
            temp=env.temperature_c,
            hum=env.humidity_pct,
            soil=env.soil_moisture_pct,
            seis=env.seismic_magnitude,
        )
    )
    print(t["hazards"].format(val=", ".join(country_data.common_hazards)))
    print(
        t["ml"].format(
            event=risk.event_type,
            risk=risk.risk_level,
            color=risk.alert_color,
            conf=risk.confidence,
        )
    )
    print(
        t["guidance"].format(
            source=advice.source,
            group=advice.age_group,
            age=advice_request.age,
        )
    )
    print(advice.message)
    print("=" * 55)

    print(t["ask_more"])
    print(t["commands_hint"])

    while True:
        question = input(t["you"]).strip()
        if not question:
            continue

        cmd = question.lower()
        if cmd in ("exit", "quit", "q", "no", "salir", "terminar"):
            return False
        if cmd in ("another", "new", "other", "change", "otro", "nuevo", "cambiar"):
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
            lang=lang,
        )
        q_end = time.perf_counter()

        print(f"\n[Timing] question={q_end - q_start:.2f}s")
        print(t["ai"].format(source=reply.source, msg=reply.message))


def main() -> None:
    print("=== AtmosAI Environmental Safety Assistant ===")
    lang = _ask_language()
    t = TEXTS[lang]
    while run_session(lang):
        print(t["new_session"])
    print(t["goodbye"])


if __name__ == "__main__":
    main()