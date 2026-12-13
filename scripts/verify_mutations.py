"""Run each single edit in a fresh export. Only unittest assertion failures count."""

import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]

# Each edit has exactly one application site. Stale edits fail the run.
EDITS = {
    "build_profile.py": (
        ("sha[:12]", "sha[:11]"),
        ("record['ci_url']", "record['repo_url']"),
        ("record['case_study_url']", "record['release_url']"),
        (" (+{record['extra_cli_checks']} CLI)", ""),
        (" [vendored wheel]", ""),
        ("record['sqlite_requires'].removesuffix('.0')", "record['sqlite_requires']"),
        ("releases recorded {totals([*systems, hub])}", "releases recorded {totals(systems)}"),
        ("{record['release_tree']}", "{record['release_commit']}"),
        ("{record['architecture_svg_sha256']}", "{record['wheel_sha256']}"),
        ("{hub['portfolio_registry_sha256']}", "{hub['site_sha256']}"),
        ("(q * (n - 1)) // 100`.\n- **Evidence", "(q * n) // 100`.\n- **Evidence"),
        ("**Measurement.** {benchmark}", "**Measurement.**"),
    ),
    "verify_profile.py": (
        ("not path.is_symlink()", "True"),
        ("name.encode() + b\"\\0\" + ", ""),
        ("key not in result", "True"),
        ("type(value) is int", "isinstance(value, int)"),
        ('"[a-f0-9]{40}"', '"[a-z0-9]{40}"'),
        ('"[a-f0-9]{64}"', '"[a-f0-9]{63,64}"'),
        ('record["order"] == i', 'record["order"] <= 8'),
        ('record["tier"] == (1 if i <= 4 else 2)', 'record["tier"] in (1, 2)'),
        ('record["runtime_dependencies"] == DEPENDENCIES.get(i, [])', 'True'),
        ('systems[1]["extra_cli_checks"] == 151', 'True'),
        ('hub["site_sha256"] ==', 'hub["site_sha256"] or'),
        ('bridge["release_commit"] ==', 'bridge["release_commit"] or'),
        ('count == packages', 'count > 0'),
        ('count + hub[field] == all_repos', 'count < all_repos'),
        ("sha256(raw).hexdigest() == REGISTRY_SHA256", "True"),
        ("not PHONE.search(folded)", "True"),
        ("token not in folded, f\"private", "True, f\"private"),
        ("token not in folded, f\"retired", "True, f\"retired"),
        ("url.startswith((SITE, GITHUB))", "url.startswith('https://')"),
        ("len(lines) <= 120", "len(lines) <= 121"),
        ("not TAG.search(text)", "True"),
        ("fence is None", "True"),
        ('line.count("|") == width', 'True'),
        ("fragment in headings.get(target, set())", "True"),
        ("LINK.findall(row) == expected", "True"),
        ("cells[-1] == counts", "True"),
        ('f"`{value}`" in section', 'True'),
        ("documents[name].encode() == content", "True"),
    ),
}


def report_suite():
    suite = unittest.defaultTestLoader.discover(str(ROOT / "tests"))
    result = unittest.TestResult()
    suite.run(result)
    if result.errors or result.skipped or result.expectedFailures or result.unexpectedSuccesses:
        for test, trace in result.errors:
            print(test, trace, file=sys.stderr)
        raise SystemExit("invalid suite result (error, skip or expected failure)")
    print(json.dumps({"ran": result.testsRun, "failures": [trace for _, trace in result.failures]}))


def run_suite(root, *, mutant=False):
    command = [sys.executable, "-I", "-B", "scripts/verify_mutations.py", "--suite"]
    output = subprocess.check_output(command, cwd=root, timeout=90)
    result = json.loads(output)
    if not mutant and result["failures"]:
        raise RuntimeError("\n".join(result["failures"]))
    if result["ran"] < 50:
        raise RuntimeError("incomplete suite")
    return result["ran"], len(result["failures"])


def exercise(baseline):
    killed = 0
    for script, edits in EDITS.items():
        original = (ROOT / "scripts" / script).read_text()
        for old, new in edits:
            label = f"{script} replacing {old!r}"
            if original.count(old) != 1 or old == new:
                raise RuntimeError(f"invalid mutation in {label}")
            with TemporaryDirectory() as tmp:
                copy = shutil.copytree(ROOT, Path(tmp) / "candidate", ignore=shutil.ignore_patterns(".git"))
                (copy / "scripts" / script).write_text(original.replace(old, new))
                count, failures = run_suite(copy, mutant=True)
                if count != baseline or not failures:
                    raise RuntimeError(f"test count changed or mutant survived in {label}")
                killed += 1
    if killed < 24:
        raise RuntimeError("incomplete mutation set")
    return killed


def main():
    before, _ = run_suite(ROOT)
    killed = exercise(before)
    after, _ = run_suite(ROOT)
    if before != after:
        raise RuntimeError("suite size changed")
    print(json.dumps({"mutations_killed": killed, "survived": 0, "errors": 0}, sort_keys=True))


if __name__ == "__main__":
    if sys.argv[1:] == ["--suite"]:
        report_suite()
    else:
        main()
