"""Render the two public documents from the frozen release record."""

import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = "data/profile_registry.json"
CLAIMS = "docs/CLAIMS.md"

BOUNDARIES = {
    "reconciliation-engine": (
        "The engine matches two in-memory CSV ledgers by key and tolerance in USD integer cents. "
        "Row and column order leave matches unchanged. XLSX ZIP container bytes can vary. "
        "Write-only export supports up to 1,048,575 source rows per workbook."
    ),
    "invoice-extraction-pipeline": (
        "The pipeline accepts the documented USD text format and two single-page text-PDF layouts. "
        "It checks line totals, tax and the grand total. Unsupported layouts, scans, encrypted PDFs "
        "and arithmetic discrepancies go to human review. The pass and review counts describe "
        "the fixture mix and give no estimate of OCR or model accuracy."
    ),
    "ops-pipeline-dashboard": (
        "SQLite processes orders, prices, inventory and returns in one transaction. "
        "Replaying the same batch preserves totals. The interactive dashboard is separate "
        "from the static study. Filters narrow the evidence rows while the chart and headline "
        "figures retain full-dataset totals."
    ),
    "zero-trust-mcp": (
        "The stdio server exposes only `list_orders` and `region_totals` on a local SQLite "
        "rollback-journal snapshot. It bounds rows and query time, audits calls and limits "
        "each process to 60 calls per 10 seconds. The AI host controls user authorization. "
        "Detecting rewritten history requires a trusted external checkpoint."
    ),
    "data-cleaner-scrambler": (
        "Pseudonymization covers configured fields. Other columns pass through. Values remain "
        "linkable within a shared domain and namespace. A shared entity offset preserves date "
        "intervals within that entity. Intervals across entities can shift. Clean mode retains "
        "raw rejected rows in quarantine. Scramble mode retains only HMACs of rejected content."
    ),
    "webhook-sync-bridge": (
        "Polling and delivery use loopback HTTP only. Push and poll sources must share an ordering "
        "namespace and comparable monotonic sequences. After a worker crashes following a POST, "
        "single-effect delivery requires the receiver to persist the `Idempotency-Key` atomically "
        "with the effect. A dead-lettered predecessor blocks later events for that entity until "
        "recovery or replay. Detecting database rewrites requires external retention of both "
        "hash-chain heads and the delivery policy."
    ),
    "executive-reporting-engine": (
        "Financial calculations use integer cents bounded to ±900,719,925,474,099 cents. "
        "Standard IEEE 754 binary64 numeric cells in `.xlsx` approximate most decimal fractions "
        "and display two decimal places. The PDF uses visible escapes for non-ASCII text."
    ),
    "data-qa-harness": (
        "Each profile includes 10 lower order-statistic quantiles (p10 through p90 by tens, "
        "plus p95). The zero-based index is `(q * (n - 1)) // 100`. Drift flags differences "
        "from a configured baseline. Bundle verification checks integrity. A consistent FAIL "
        "bundle can pass verification while the dataset still fails its quality gate."
    ),
}


def commit_link(record):
    sha = record["release_commit"]
    return f"[{sha[:12]}]({record['repo_url']}/commit/{sha})"


def runtime(record):
    if record["runtime_dependencies"]:
        note = " [vendored wheel]" if "dependency_notes" in record else ""
        return f"`{record['runtime_dependencies'][0]}`{note}"
    if "sqlite_requires" in record:
        return f"Stdlib only · SQLite {record['sqlite_requires'].removesuffix('.0')}"
    return "Stdlib only"


def system_row(record):
    checks = f"{record['tests_passed']} / {record['mutations_killed']}"
    if "extra_cli_checks" in record:
        checks += f" (+{record['extra_cli_checks']} CLI)"
    cells = (
        f"[{record['slug']}]({record['repo_url']})",
        f"[Case study]({record['case_study_url']})",
        f"[{record['version']}]({record['release_url']}) · [CI]({record['ci_url']})",
        commit_link(record),
        runtime(record),
        checks,
    )
    return "| " + " | ".join(cells) + " |"


def totals(records):
    passed = sum(r["tests_passed"] for r in records)
    killed = sum(r["mutations_killed"] for r in records)
    return f"{passed:,} tests passed and {killed:,} mutations killed"


def readme(hub, systems):
    snapshot = systems[2]
    bridge = systems[5]["version"]
    vintage = snapshot["live_snapshot_vintage"]
    rows = "\n".join(system_row(s) for s in systems)
    return f"""# veyrit · Python automation for finance and operations

I build deterministic CPython 3.13 automation and data infrastructure for financial reconciliation,
pre-production data QA and board-ready Excel/PDF reporting.
I also build retry-safe webhook/API synchronization and read-only AI data connectors.

Explore the case studies at **[{hub['live_url']}]({hub['live_url']})**.
The hub hosts {hub['walkthrough_videos']} walkthrough videos, upstream SVG architecture diagrams, {hub['sample_artifacts']} downloadable synthetic
sample outputs, {hub['evidence_pngs']} evidence cards and offline reproduction commands.
The static hub uses no JavaScript or trackers.

[veyrit.github.io]({hub['repo_url']}) · [{hub['version']}]({hub['release_url']}) · commit {commit_link(hub)}
`site_sha256` `{hub['site_sha256']}`

## Three operational problems

1. **Which ledger entries disagree, and is the data ready for production?** Match transactions by key
   with amount tolerances (`reconciliation-engine`). Normalize schemas and encodings and apply deterministic
   PII pseudonymization (`data-cleaner-scrambler`). Check multi-table contracts and statistical drift
   before release (`data-qa-harness`).
2. **Which numbers belong in the board pack, and which invoices need review?** Build PDF/XLSX packs
   from exact integer-cent ledger totals (`executive-reporting-engine`). Load multiple feeds into SQLite
   without double-counting replays and export a static dashboard (`ops-pipeline-dashboard`,
   [live interactive snapshot, {vintage} data vintage]({snapshot['live_snapshot_url']})).
   Check PDF invoice arithmetic and route discrepancies to a human review queue (`invoice-extraction-pipeline`).
3. **How can retries and AI queries stay within bounds?** Ingest signed webhooks and poll APIs with
   SQLite lease fencing, dead-letter replay and dual hash-chain verification (`webhook-sync-bridge` `{bridge}`).
   A stdio MCP server limits SQLite access to fixed, parameterized read-only tools with row and timeout
   caps and audited queries (`zero-trust-mcp`).

## Released systems

CPython `{systems[0]['python_requires']}` · MIT · {totals(systems)}.
The invoice pipeline also passed {systems[1]['extra_cli_checks']} CLI checks.

| System | Evidence | Release · CI | Commit | Runtime | Tests / mutations |
| --- | --- | --- | --- | --- | ---: |
{rows}

Including the case-study hub, the nine releases recorded {totals([*systems, hub])}.

## Scope and operating limits

- **100% synthetic data.** All public inputs, walkthroughs, sample artifacts and benchmarks use generated data.
  They contain no client or personal records.
- **Dependencies.** Six packages use only the CPython 3.13 standard library. For XLSX output,
  `reconciliation-engine` pins `openpyxl==3.1.5` with `et_xmlfile==2.0.0`. The `invoice-extraction-pipeline`
  vendors a `pypdf==6.21.4` wheel for offline use. Deterministic local replay costs $0 in API spend.
- **Matching.** Row and column reordering preserves matching outcomes. XLSX ZIP container bytes can vary across runs.
- **Dashboard.** The published interactive snapshot uses a fixed {vintage} synthetic data vintage.
- **AI access.** `zero-trust-mcp` exposes only `list_orders` and `region_totals` over stdio.
- **Delivery.** `webhook-sync-bridge` `{bridge}` uses loopback HTTP. Sources must share an ordering namespace
  with comparable monotonic sequences. Single-effect delivery requires the downstream target to enforce
  `Idempotency-Key` atomically with the effect.
- **Reporting.** `executive-reporting-engine` computes totals in integer cents without floating-point arithmetic.
  It writes standard IEEE 754 binary64 numeric cells in `.xlsx`.
- **Data QA.** `data-qa-harness` profiles 10 lower order-statistic quantiles indexed by `(q * (n - 1)) // 100`.
- **Evidence.** See [docs/CLAIMS.md](docs/CLAIMS.md) for full 40-character commits, SHA-256 digests
  and the synthetic fixtures and measurement conditions on Huawei and Lenovo.

## Verify this profile offline

```sh
export GIT_PAGER=cat PIP_NO_INDEX=1 PYTHONDONTWRITEBYTECODE=1
python3.13 -I -B scripts/verify_candidate.py
```

[MIT License](LICENSE) · Copyright (c) 2026 veyrit
"""


def release_details(record):
    lines = [
        f"[{record['version']}]({record['release_url']}) · "
        f"{record['tests_passed']} tests passed · {record['mutations_killed']} mutations killed",
        "",
        f"- Release commit `{record['release_commit']}`",
        f"- Release tree `{record['release_tree']}`",
    ]
    if "prior_release_tag" in record:
        lines.append(f"- Prior release `{record['prior_release_tag']}` at `{record['prior_release_commit']}`")
    return "\n".join(lines)


def system_claims(record):
    slug = record["slug"]
    limits = BOUNDARIES[slug]
    if "extra_cli_checks" in record:
        limits += f" {record['dependency_notes']} The release passed {record['extra_cli_checks']} extra CLI checks."
    if "live_snapshot_url" in record:
        limits += f" The [snapshot]({record['live_snapshot_url']}) uses {record['live_snapshot_vintage']} data."
    if "sqlite_requires" in record:
        limits += f" The runtime requires SQLite `{record['sqlite_requires']}`."
    benchmark = re.sub(r"\b(?:[a-f0-9]{40}|[a-f0-9]{64})\b", r"`\g<0>`", record["benchmark_summary"])
    return f"""## {slug}

{release_details(record)}
- Wheel `{record['wheel_filename']}`
- Wheel SHA-256 `{record['wheel_sha256']}`
- Architecture SVG SHA-256 `{record['architecture_svg_sha256']}`

**Operating limits.** {limits}

**Measurement.** {benchmark}
"""


def claims(hub, systems):
    sections = "\n".join(system_claims(s) for s in systems)
    return f"""# Release evidence and operating limits

All inputs and outputs are synthetic. Timings describe the named hosts, commits and fixtures.
The release checks below are historical results. This profile verifies their transcription offline
without running the upstream packages, timing the workloads or checking the live services.

The eight CPython 3.13 packages recorded {totals(systems)}.
With the static hub the totals are {totals([*systems, hub])}.
The {systems[1]['extra_cli_checks']} additional invoice CLI checks are separate.

## {hub['repo']}

{release_details(hub)}
- GitHub release ID `{hub['github_release_id']}`
- `site_sha256` `{hub['site_sha256']}`
- `portfolio_registry_sha256` `{hub['portfolio_registry_sha256']}`

The [static hub]({hub['live_url']}) contains {hub['static_files']} files, including {hub['walkthrough_videos']} walkthrough videos,
{hub['sample_artifacts']} synthetic sample artifacts and {hub['evidence_pngs']} evidence cards. The pages use no JavaScript or trackers.
The separate interactive dashboard has its own route. Local HTTP range checks cover the tested server
and files. The release measurements do not establish CDN behavior or loading speed for visitors.

The site digest covers sorted paths relative to `site/`. Each contributes its UTF-8 path, a zero byte
and the raw SHA-256 of the file. Wheel, diagram and source registry digests cover the original file bytes.

{sections}
## Report and QA verification

Both verifiers assume a trusted parent directory and stable inputs. Two passes check inventory,
metadata and bytes for changes. They cannot provide an atomic snapshot of several files.

[Return to the released systems](../README.md#released-systems)
"""


def render(registry):
    hub, systems = registry["case_study_hub"], registry["systems"]
    return {"README.md": readme(hub, systems).encode(), CLAIMS: claims(hub, systems).encode()}


def build(root):
    documents = render(json.loads((root / REGISTRY).read_bytes()))
    for name, content in documents.items():
        path = root / name
        if path.is_symlink() or path.parent.is_symlink():
            raise ValueError(f"refusing to write through a symlink at {name}")
        path.write_bytes(content)


if __name__ == "__main__":
    build(ROOT)
