from __future__ import annotations

import os
from pathlib import Path
import sys


def _mask_key(val: str) -> str:
    cleaned = val.strip()
    if len(cleaned) <= 8:
        return "***"
    return f"{cleaned[:4]}...{cleaned[-4:]}"


def main() -> int:
    root = Path(__file__).resolve().parent.parent
    env_file = root / ".env"

    print("=== AtmosAI Dev Environment Check ===")
    print(f"Python: {sys.version.split()[0]} ({sys.executable})")
    print(f"Project root: {root}")
    print(f".env exists: {'yes' if env_file.exists() else 'no'}")

    found_any = False
    for var_name in ("GEMINI_API_KEYS", "GEMINI_API_KEY", "GOOGLE_API_KEY"):
        raw = os.getenv(var_name, "").strip()
        if not raw:
            print(f"  {var_name}: not set")
            continue
        found_any = True
        if var_name == "GEMINI_API_KEYS":
            items = [x.strip() for x in raw.split(",") if x.strip()]
            masked = ", ".join(_mask_key(x) for x in items)
            print(f"  {var_name}: {len(items)} key(s) [{masked}]")
        else:
            print(f"  {var_name}: set [{_mask_key(raw)}]")

    if not found_any:
        print("\n[WARN] No Gemini API key found in environment; AI calls will use fallback.")
    else:
        print("\n[OK] Environment check completed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())