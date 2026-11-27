from __future__ import annotations

import os
from pathlib import Path
import sys

KEY_VARS = (
    "GEMINI_API_KEYS",
    "GEMINI_API_KEY",
    "GOOGLE_API_KEY",
    "XAI_API_KEY",
    "OPENAI_API_KEY",
    "GROQ_API_KEY",
)

def _load_dotenv_if_present(env_path: Path) -> bool:
    if not env_path.exists():
        return False

    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value
    return True


def _mask_key(val: str) -> str:
    cleaned = val.strip()
    if len(cleaned) <= 8:
        return "***"
    return f"{cleaned[:4]}...{cleaned[-4:]}"


def main() -> int:
    root = Path(__file__).resolve().parent.parent
    env_file = root / ".env"
    loaded_env = _load_dotenv_if_present(env_file)

    print("=== AtmosAI - Gemini API Keys Check ===")
    print(f"Python: {sys.version.split()[0]} ({sys.executable})")
    print(f".env loaded: {'yes' if loaded_env else 'no'}")

    total_keys = 0
    seen_keys: set[str] = set()
    duplicates = 0

    for var_name in KEY_VARS:
        raw = os.getenv(var_name, "").strip()
        if not raw:
            print(f"  {var_name}: not set")
            continue

        items = [x.strip() for x in raw.split(",") if x.strip()]
        masked_list = []
        for item in items:
            if item in seen_keys:
                duplicates += 1
            seen_keys.add(item)
            total_keys += 1
            masked_list.append(_mask_key(item))

        print(f"  {var_name}: {len(items)} key(s) [{', '.join(masked_list)}]")

    if total_keys == 0:
        print("\n[WARN] No Gemini API keys found. AI module will fall back safely.")
        return 1

    print(f"\n[OK] {total_keys} key(s) detected ({len(seen_keys)} unique).")
    if duplicates > 0:
        print(f"[INFO] {duplicates} duplicate key entry/entries found across variables/list.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())