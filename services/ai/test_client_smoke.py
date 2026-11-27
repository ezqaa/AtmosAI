from unittest.mock import MagicMock, patch
from services.ai.gemini.client import ask_environmental_assistant, _CLIENT_CACHE


def test_model_fallback_and_empty_response() -> None:
    _CLIENT_CACHE.clear()

    # Simulamos un cliente donde el primer modelo falla y el segundo responde bien
    mock_client = MagicMock()

    def fake_generate(model: str, contents: str):
        resp = MagicMock()
        if model == "gemini-3.5-flash-lite":
            raise RuntimeError("Simulated temporary error")
        if model == "gemini-3.8-flash":
            resp.text = ""  # Respuesta vacía: debe saltar al siguiente
            return resp
        resp.text = "Respuesta de respaldo desde el tercer modelo."
        return resp

    mock_client.models.generate_content.side_effect = fake_generate

    with (
        patch("services.ai.gemini.client._load_api_keys", return_value=["fake-key-1"]),
        patch("services.ai.gemini.client._get_genai_client", return_value=mock_client),
        patch("services.ai.gemini.client._read_cache", return_value={}),
        patch("services.ai.gemini.client._write_cache"),
    ):
        result = ask_environmental_assistant(
            question="Pregunta única de prueba para rotación 123",
            country="Guatemala",
            age_group="teen",
            lang="es",
        )
        assert result.source == "gemini"
        assert "tercer modelo" in result.message

    print("[OK] Model fallback and empty-text handling passed.")

def run_all() -> None:
    test_model_fallback_and_empty_response()
    print("\nAll AI smoke tests finished!")


if __name__ == "__main__":
    run_all()