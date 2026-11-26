def get_age_group(age: int) -> str:
    if age < 13:
        return "child"
    if age < 18:
        return "teen"
    return "adult"


def build_emergency_prompt(
    age: int,
    country: str,
    event_type: str,
    risk_level: str,
    context_summary: str,
    regional_context: str = "",
) -> str:
    age_group = get_age_group(age)

    tone_rules = {
        "child": (
            "Use simple, reassuring words suitable for a child under 13. "
            "Explain clearly what is happening without causing panic, and tell them to stay with a trusted adult."
        ),
        "teen": (
            "Use clear, direct, respectful language suitable for a teenager (13-17). "
            "Include brief scientific context and practical safety actions."
        ),
        "adult": (
            "Use concise, practical, actionable civil-protection guidance suitable for an adult."
        ),
    }

    return (
        f"You are an educational environmental and civil-protection assistant.\n"
        f"Target audience: {age_group} (age {age}) located in {country}.\n"
        f"Detected event: {event_type} | Current risk level: {risk_level}.\n"
        f"Live environmental summary: {context_summary}\n"
        f"Country hazard context: {regional_context}\n\n"
        f"Instructions:\n"
        f"1. {tone_rules[age_group]}\n"
        f"2. Briefly explain WHAT this event is and WHY it commonly occurs in {country}.\n"
        f"3. State the CURRENT risk level ({risk_level}) in simple terms.\n"
        f"4. Give 2-3 short, practical safety tips if conditions worsen.\n"
        f"5. Keep the entire response in English, under 110 words."
    )