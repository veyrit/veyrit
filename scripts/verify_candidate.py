"""One deterministic offline gate for both the working copy and index export."""

import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if __name__ == "__main__":
    sys.path.insert(0, str(ROOT / "scripts"))
import verify_mutations
import verify_profile


def main():
    if sys.implementation.name != "cpython" or sys.version_info[:2] != (3, 13):
        raise SystemExit("CPython 3.13 required")
    summary = verify_profile.verify(ROOT)
    tests, _ = verify_mutations.run_suite(ROOT)
    killed = verify_mutations.exercise(tests)
    final = verify_profile.verify(ROOT)
    repeated, _ = verify_mutations.run_suite(ROOT)
    if final != summary or repeated != tests:
        raise RuntimeError("candidate changed during verification")
    summary.update(tests_passed=tests, mutations_killed=killed)
    print(json.dumps(summary, sort_keys=True))
    print("CANDIDATE GATES PASS")


if __name__ == "__main__":
    main()
