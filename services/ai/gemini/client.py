from __future__ import annotations

import itertools
import json
import os
from pathlib import Path
import time
import urllib.request

from google import genai
from google.genai.errors import APIError

from services.ai.schemas.response_schema import AdviceRequest, AdviceResponse

DEFAULT_MODELS: list[str] = [
    "gemini-3.5-flash-lite",
    "gemini-3.8-flash",
    "gemma-4-31b-it",
]

DEFAULT_GROQ_MODEL = "qwen/qwen3.8-27b"
TOTAL_DEADLINE_SECONDS = 6.0

_CACHE_FILE = Path(__file__).resolve().parent / "response_cache.json"
_CLIENT_CACHE: dict[str, genai.Client] = {}
_KEY_COUNTER = itertools.count()


def _normalize_lang(lang: str | None) -> str:
    if not lang:
        return "en"
    cleaned = lang.strip().lower()
    if cleaned in ("es", "spa", "spanish", "espanol", "español"):
        return "es"
    return "en"


def _get_genai_client(api_key: str) -> genai.Client:
    client = _CLIENT_CACHE.get(api_key)
    if client is None:
        client = genai.Client(api_key=api_key)
        _CLIENT_CACHE[api_key] = client
    return client


def _load_api_keys() -> list[str]:
    keys: list[str] = []

    raw_multi = os.getenv("GEMINI_API_KEYS", "")
    if raw_multi:
        for item in raw_multi.split(","):
            cleaned = item.strip()
            if cleaned and cleaned not in keys:
                keys.append(cleaned)

    for env_name in ("GEMINI_API_KEY", "GOOGLE_API_KEY"):
        val = os.getenv(env_name, "").strip()
        if val and val not in keys:
            keys.append(val)

    return keys


def _load_groq_api_key() -> str:
    return os.getenv("GROQ_API_KEY", "").strip()


def _read_cache() -> dict[str, str]:
    if not _CACHE_FILE.exists():
        return {}
    try:
        data = json.loads(_CACHE_FILE.read_text(encoding="utf-8"))
        if isinstance(data, dict):
            return {str(k): str(v) for k, v in data.items()}
    except Exception:
        pass
    return {}


def _write_cache(cache: dict[str, str]) -> None:
    try:
        _CACHE_FILE.write_text(
            json.dumps(cache, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
    except Exception:
        pass


def _build_models_to_try(
    model: str | None,
    fallback_models: list[str] | None,
) -> list[str]:
    models_to_try: list[str] = []
    if model:
        models_to_try.append(model)
    for candidate in (fallback_models or DEFAULT_MODELS):
        if candidate not in models_to_try:
            models_to_try.append(candidate)
    return models_to_try


def _rotated_keys(api_keys: list[str]) -> list[str]:
    if len(api_keys) <= 1:
        return api_keys
    offset = next(_KEY_COUNTER) % len(api_keys)
    return api_keys[offset:] + api_keys[:offset]


def _call_gemini_chain(
    prompt: str,
    models_to_try: list[str],
    api_keys: list[str],
    deadline: float | None = None,
) -> str | None:
    ordered_keys = _rotated_keys(api_keys)
    primary_model = models_to_try[0] if models_to_try else DEFAULT_MODELS[0]

    # 1. Prueba el modelo más rápido rotando entre tus keys
    for api_key in ordered_keys:
        if deadline is not None and (deadline - time.monotonic()) <= 1.2:
            return None
        try:
            client = _get_genai_client(api_key)
            response = client.models.generate_content(
                model=primary_model,
                contents=prompt,
            )
            text = (response.text or "").strip()
            if text:
                return text
        except APIError:
            continue
        except Exception:
            continue

    # 2. Si aún queda tiempo, prueba modelos secundarios con la primera key
    if ordered_keys and len(models_to_try) > 1:
        try:
            client = _get_genai_client(ordered_keys[0])
            for current_model in models_to_try[1:]:
                if deadline is not None and (deadline - time.monotonic()) <= 1.2:
                    return None
                try:
                    response = client.models.generate_content(
                        model=current_model,
                        contents=prompt,
                    )
                    text = (response.text or "").strip()
                    if text:
                        return text
                except APIError:
                    continue
                except Exception:
                    continue
        except Exception:
            pass

    return None


def _call_groq_fallback(
    prompt: str,
    lang: str,
    model: str = DEFAULT_GROQ_MODEL,
    timeout: float = 2.2,
) -> str | None:
    api_key = _load_groq_api_key()
    if not api_key or timeout <= 0.4:
        return None

    system_msg = (
        "Respond strictly in clear, natural Spanish."
        if lang == "es"
        else "Respond strictly in clear, natural English."
    )

    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": system_msg},
            {"role": "user", "content": prompt},
        ],
        "temperature": 0.3,
        "max_tokens": 280,
    }

    req = urllib.request.Request(
        url="https://api.groq.com/openai/v1/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "User-Agent": "AtmosAI/1.0",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = json.loads(resp.read().decode("utf-8"))
        choices = body.get("choices") or []
        if not choices:
            return None
        message = choices[0].get("message") or {}
        content = message.get("content", "")
        if isinstance(content, list):
            parts = [
                str(part.get("text", "")).strip()
                for part in content
                if isinstance(part, dict) and part.get("type") == "text"
            ]
            cleaned = "\n".join(p for p in parts if p).strip()
        else:
            cleaned = str(content).strip()
        return cleaned or None
    except Exception:
        return None
    
def _derive_age_group(birth_year: int | None) -> tuple[int | None, str]:
    if not birth_year:
        return None, "teen"
    age = max(0, 2026 - int(birth_year))
    if age < 13:
        return age, "child"
    if age < 18:
        return age, "teen"
    if age < 60:
        return age, "adult"
    return age, "older_adult"


def _build_advice_prompt(request: AdviceRequest, lang: str) -> str:
    language_instruction = (
        "Respond strictly in clear, natural Spanish."
        if lang == "es"
        else "Respond strictly in clear, natural English."
    )
    age, age_group = _derive_age_group(getattr(request, "birth_year", None))
    age_text = f"{age_group} (age {age})" if age is not None else age_group
    regional_line = (
        f"Regional context: {request.regional_context}.\n"
        if getattr(request, "regional_context", None)
        else ""
    )
    return (
        "You are an environmental safety and civil-protection advisor.\n"
        f"{language_instruction}\n"
        f"Audience age group: {age_text}.\n"
        f"Country: {request.country}.\n"
        f"{regional_line}"
        f"Detected event: {request.event_type} | Risk level: {request.risk_level}.\n"
        f"Context summary: {request.context_summary}\n\n"
        "Provide clear, practical, age-appropriate safety guidance in plain language. "
        "Keep it structured, concise, and easy to read."
    )

def generate_age_adapted_advice(
    request: AdviceRequest,
    lang: str = "en",
    model: str | None = None,
    fallback_models: list[str] | None = None,
) -> AdviceResponse:
    norm_lang = _normalize_lang(lang)
    _, age_group = _derive_age_group(getattr(request, "birth_year", None))
    cache_key = (
        f"advice:{norm_lang}:{age_group}:{request.country.lower()}:"
        f"{request.event_type}:{request.risk_level}:{request.context_summary}"
    )
    cache = _read_cache()
    if cache_key in cache:
        return AdviceResponse(
            age_group=age_group,
            message=cache[cache_key],
            source="cache",
        )

    deadline = time.monotonic() + TOTAL_DEADLINE_SECONDS
    models_to_try = _build_models_to_try(model, fallback_models)
    prompt = _build_advice_prompt(request, norm_lang)
    api_keys = _load_api_keys()

    gemini_text = _call_gemini_chain(
        prompt=prompt,
        models_to_try=models_to_try,
        api_keys=api_keys,
        deadline=deadline,
    )
    if gemini_text:
        cache[cache_key] = gemini_text
        _write_cache(cache)
        return AdviceResponse(
            age_group=age_group,
            message=gemini_text,
            source="gemini",
        )

    remaining = max(0.0, deadline - time.monotonic())
    groq_text = _call_groq_fallback(
        prompt=prompt,
        lang=norm_lang,
        timeout=min(2.2, remaining),
    )
    if groq_text:
        cache[cache_key] = groq_text
        _write_cache(cache)
        return AdviceResponse(
            age_group=age_group,
            message=groq_text,
            source="groq",
        )
    if norm_lang == "es":
        fallback_msg = (
            f"Evaluación actual para {request.country}: {request.event_type} "
            f"con nivel de riesgo {request.risk_level}. Sigue las indicaciones locales "
            "de protección civil y mantente atento a las alertas meteorológicas oficiales."
        )
    else:
        fallback_msg = (
            f"Current assessment for {request.country}: {request.event_type} "
            f"with {request.risk_level} risk level. Follow local civil-protection "
            "instructions and monitor official weather alerts."
        )

    return AdviceResponse(
        age_group=request.age_group,
        message=fallback_msg,
        source="fallback",
    )


def ask_environmental_assistant(
    question: str,
    country: str | None = None,
    age_group: str = "teen",
    lang: str = "en",
    model: str | None = None,
    fallback_models: list[str] | None = None,
) -> AdviceResponse:
    norm_lang = _normalize_lang(lang)
    clean_question = question.strip()
    if not clean_question:
        empty_msg = (
            "Por favor escribe una pregunta sobre el clima, riesgos naturales o seguridad ambiental."
            if norm_lang == "es"
            else "Please type a question about weather, natural hazards, or environmental safety."
        )
        return AdviceResponse(
            age_group=age_group,
            message=empty_msg,
            source="fallback",
        )

    cache_key = f"qa:{norm_lang}:{age_group}:{country or 'none'}:{clean_question.lower()}"
    cache = _read_cache()
    if cache_key in cache:
        return AdviceResponse(
            age_group=age_group,
            message=cache[cache_key],
            source="cache",
        )

    deadline = time.monotonic() + TOTAL_DEADLINE_SECONDS
    models_to_try = _build_models_to_try(model, fallback_models)
    language_instruction = (
        "Respond strictly in Spanish."
        if norm_lang == "es"
        else "Respond strictly in English."
    )
    location_line = f"User country context: {country}.\n" if country else ""
    prompt = (
        "You are a concise, clear environmental and civil-protection assistant.\n"
        f"{language_instruction}\n"
        f"Audience level: {age_group}.\n"
        f"{location_line}"
        "Keep answers brief, direct, and easy to scan (short paragraphs or up to 3-4 short bullets). "
        "Avoid fluff, long intros, or extra follow-up questions unless asked.\n\n"
        f"User question: {clean_question}"
    )

    api_keys = _load_api_keys()
    gemini_text = _call_gemini_chain(
        prompt=prompt,
        models_to_try=models_to_try,
        api_keys=api_keys,
        deadline=deadline,
    )
    if gemini_text:
        cache[cache_key] = gemini_text
        _write_cache(cache)
        return AdviceResponse(
            age_group=age_group,
            message=gemini_text,
            source="gemini",
        )

    remaining = max(0.0, deadline - time.monotonic())
    groq_text = _call_groq_fallback(
        prompt=prompt,
        lang=norm_lang,
        timeout=min(2.2, remaining),
    )
    if groq_text:
        cache[cache_key] = groq_text
        _write_cache(cache)
        return AdviceResponse(
            age_group=age_group,
            message=groq_text,
            source="groq",
        )

    if norm_lang == "es":
        fallback_msg = (
            "En este momento el servicio de IA no está disponible o alcanzó su límite, "
            f"por lo que no puedo responder '{clean_question}' dinámicamente. "
            "Por seguridad, sigue las recomendaciones oficiales de protección civil y revisa las alertas locales."
        )
    else:
        fallback_msg = (
            "Right now the AI service is temporarily unavailable or at quota limit, "
            f"so I cannot answer '{clean_question}' dynamically. "
            "For immediate safety, follow official local civil-protection guidelines and check live weather alerts."
        )

    return AdviceResponse(
        age_group=age_group,
        message=fallback_msg,
        source="fallback",
    )