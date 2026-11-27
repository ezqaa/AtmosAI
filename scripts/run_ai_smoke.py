from __future__ import annotations

from pathlib import Path
import subprocess
import sys


def main() -> int:
    root = Path(__file__).resolve().parent.parent
    module_name = "services.ai.test_client_smoke"

    print("=== AtmosAI - AI Smoke Test Runner ===")
    print(f"Running module: {module_name} from {root}\n")

    result = subprocess.run(
        [sys.executable, "-m", module_name],
        cwd=root,
        check=False,
    )

    if result.returncode == 0:
        print("\n[OK] AI smoke suite passed.")
        return 0

    print(f"\n[FAIL] AI smoke suite exited with code {result.returncode}.")
    return result.returncode


if __name__ == "__main__":
    raise SystemExit(main())