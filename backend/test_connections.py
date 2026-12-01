"""CLI runner for all four external API connection smoke tests.

Loads .env from the project root (resolved relative to this script's
location), imports and runs all four connection tests independently, prints
a results table, and exits with code 0 only if all tests pass.
"""

from __future__ import annotations

import asyncio
import os
from pathlib import Path

from dotenv import load_dotenv

from services.connections import run_all_tests

# Load .env from the project root, resolved relative to this script's location.
_PROJECT_ROOT = Path(__file__).resolve().parent.parent
_DOTENV_PATH = _PROJECT_ROOT / ".env"
load_dotenv(_DOTENV_PATH, override=True)


def main() -> None:
    """Run all four smoke tests and print results."""
    results = asyncio.run(run_all_tests())

    print("=== External API Connection Smoke Tests ===")
    print()

    all_passed = True
    for result in results:
        status_symbol = "PASS" if result["status"] == "PASS" else "FAIL"
        print(f"[{result['service']}] {status_symbol}  {result['detail']}")
        if result["status"] != "PASS":
            all_passed = False

    print()
    if all_passed:
        print("All 4 tests passed.")
    else:
        passed_count = sum(1 for r in results if r["status"] == "PASS")
        print(f"{passed_count} of 4 tests passed.")

    raise SystemExit(0 if all_passed else 1)


if __name__ == "__main__":
    main()
