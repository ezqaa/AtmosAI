import hashlib
import json
import os
from pathlib import Path
from dotenv import load_dotenv
from google import genai
from google.genai.errors import APIError

from services.ai.prompts.age_adapted_prompt import build_emergency_prompt, get_age_group
from services.ai.schemas.response_schema import AdviceRequest, AdviceResponse

CACHE_FILE = Path(__file__).resolve().parent / "response_cache.json"

DEFAULT_MODELS = [
    "gemini-4-hydrogen",
    "gemini-3.8-flash",
    "gemini-3.5-flash-lite",
    "gemma-4-31b-it",
]

EVENT_EXPLANATIONS = {
    "normal_conditions": "Weather and ground sensors are currently stable with no immediate hazard.",
    "heavy_rain": "Heavy rain happens when moist air cools rapidly and releases large amounts of water in a short time.",
    "flood_risk": "Flood risk occurs when intense rainfall saturates the ground and overwhelms rivers or drainage systems.",
    "heatwave": "A heatwave is a prolonged period of unusually high temperatures that can cause dehydration and heat stress.",
    "strong_wind": "Strong winds form from sharp atmospheric pressure differences and can knock down branches or power lines.",
    "seismic_alert": "Seismic activity happens when underground tectonic plates shift and release stored energy.",
}


def _load_api_keys() -> list[str]:
    root_dir = Path(__file__).resolve().parents[3]
    load_dotenv(root_dir / ".env")

    raw_keys = os.getenv("GEMINI_API_KEYS") or os.getenv("GEMINI_API_KEY") or ""
    return [k.strip() for k in raw_keys.split(",") if k.strip()]


def _get_cache_key(age_group: str, request: AdviceRequest) -> str:
    raw = (
        f"{age_group}|"
        f"{request.country.strip().lower()}|"
        f"{request.event_type.strip().lower()}|"
        f"{request.risk_level.strip().lower()}|"
        f"{request.context_summary.strip().lower()}"
    )
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def _read_cache() -> dict[str, str]:
    if not CACHE_FILE.exists():
        return {}
    try:
        return json.loads(CACHE_FILE.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {}


def _write_cache(cache: dict[str, str]) -> None:
    try:
        CACHE_FILE.write_text(
            json.dumps(cache, indent=2, ensure_ascii=False), encoding="utf-8"
        )
    except OSError:
        pass


def _build_local_fallback(age_group: str, request: AdviceRequest) -> str:
    clean_event = request.event_type.replace("_", " ").strip()
    risk = request.risk_level.strip().lower()
    country = request.country.strip() or "your area"

    what_is_it = EVENT_EXPLANATIONS.get(
        request.event_type.strip().lower(),
        f"{clean_event.capitalize()} is a monitored environmental condition.",
    )
    why_here = (
        request.regional_context.strip()
        or f"It is actively monitored in {country} based on local weather and terrain conditions."
    )

    if risk == "low" and request.event_type.strip().lower() == "normal_conditions":
        action = (
            "Conditions look calm right now; keep normal daily routines and stay aware of local weather updates."
        )
    elif age_group == "child":
        action = (
            "Stay indoors with a trusted adult, keep away from windows or water, "
            "and follow their instructions."
        )
    elif age_group == "teen":
        action = (
            "Avoid risky outdoor spots, keep your phone charged, "
            "and follow official local safety updates."
        )
    else:
        action = (
            "Avoid high-risk routes or flooded zones, keep an emergency kit ready, "
            "and follow official civil-protection alerts."
        )

    return (
        f"{what_is_it} {why_here} "
        f"In {country}, the current risk level is {risk}. "
        f"Suggested action: {action}"
    )


def generate_age_adapted_advice(
    request: AdviceRequest,
    model: str | None = None,
    fallback_models: list[str] | None = None,
) -> AdviceResponse:
    age_group = get_age_group(request.age)
    cache_key = _get_cache_key(age_group, request)
    cache = _read_cache()

    if cache_key in cache:
        return AdviceResponse(
            age_group=age_group,
            message=cache[cache_key],
            source="cache",
        )

    models_to_try: list[str] = []
    if model:
        models_to_try.append(model)
    for candidate in (fallback_models or DEFAULT_MODELS):
        if candidate not in models_to_try:
            models_to_try.append(candidate)

    api_keys = _load_api_keys()
    prompt = build_emergency_prompt(
        age=request.age,
        country=request.country,
        event_type=request.event_type,
        risk_level=request.risk_level,
        context_summary=request.context_summary,
        regional_context=request.regional_context,
    )

    # 2. Try each API key across candidate models until one succeeds
    for api_key in api_keys:
        try:
            client = genai.Client(api_key=api_key)
        except Exception:
            continue

        for current_model in models_to_try:
            try:
                response = client.models.generate_content(
                    model=current_model,
                    contents=prompt,
                )
                text = (response.text or "").strip()
                if text:
                    cache[cache_key] = text
                    _write_cache(cache)
                    return AdviceResponse(
                        age_group=age_group,
                        message=text,
                        source="gemini",
                    )
            except APIError:
                # 429 quota, 404 unavailable model, or API error -> try next model/key
                continue
            except Exception:
                continue

    # 3. Safe offline fallback if all models/keys fail
    fallback_message = _build_local_fallback(age_group, request)
    return AdviceResponse(
        age_group=age_group,
        message=fallback_message,
        source="fallback",
    )

def ask_environmental_assistant(
    question: str,
    country: str | None = None,
    age_group: str = "teen",
    model: str | None = None,
    fallback_models: list[str] | None = None,
) -> AdviceResponse:
    clean_question = question.strip()
    if not clean_question:
        return AdviceResponse(
            age_group=age_group,
            message="Please type a question about weather, natural hazards, or environmental safety.",
            source="fallback",
        )

    models_to_try: list[str] = []
    if model:
        models_to_try.append(model)
    for candidate in (fallback_models or DEFAULT_MODELS):
        if candidate not in models_to_try:
            models_to_try.append(candidate)

    location_line = f"User country context: {country}.\n" if country else ""
    prompt = (
        "You are a helpful, clear, and educational environmental and civil-protection assistant.\n"
        f"Audience level: {age_group}.\n"
        f"{location_line}"
        "Answer the user's question accurately, clearly, and concisely, explaining concepts "
        "in plain terms and including practical safety context when relevant.\n\n"
        f"User question: {clean_question}"
    )

    api_keys = _load_api_keys()
    for api_key in api_keys:
        try:
            client = genai.Client(api_key=api_key)
        except Exception:
            continue

        for current_model in models_to_try:
            try:
                response = client.models.generate_content(
                    model=current_model,
                    contents=prompt,
                )
                text = (response.text or "").strip()
                if text:
                    return AdviceResponse(
                        age_group=age_group,
                        message=text,
                        source="gemini",
                    )
            except APIError:
                continue
            except Exception:
                continue

    fallback_msg = (
        f"Right now the AI service is temporarily unavailable or at quota limit, "
        f"so I cannot answer '{clean_question}' dynamically. "
        "For immediate safety, follow official local civil-protection guidelines and check live weather alerts."
    )
    return AdviceResponse(
        age_group=age_group,
        message=fallback_msg,
        source="fallback",
    )