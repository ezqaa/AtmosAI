from dataclasses import dataclass
from datetime import date


@dataclass
class AdviceRequest:
    birth_year: int
    country: str
    event_type: str
    risk_level: str
    context_summary: str
    regional_context: str = ""

    def __post_init__(self) -> None:
        current_year = date.today().year
        if self.birth_year < 1900 or self.birth_year > current_year:
            raise ValueError(
                f"birth_year must be between 1900 and {current_year}, got {self.birth_year}"
            )

    @property
    def age(self) -> int:
        return date.today().year - self.birth_year


@dataclass
class AdviceResponse:
    age_group: str
    message: str
    source: str = "gemini"