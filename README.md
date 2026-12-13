# veyrit · Python automation for finance and operations

I build deterministic CPython 3.13 automation and data infrastructure for financial reconciliation,
pre-production data QA and board-ready Excel/PDF reporting.
I also build retry-safe webhook/API synchronization and read-only AI data connectors.

Explore the case studies at **[https://veyrit.github.io/](https://veyrit.github.io/)**.
The hub hosts 8 walkthrough videos, upstream SVG architecture diagrams, 26 downloadable synthetic
sample outputs, 12 evidence cards and offline reproduction commands.
The static hub uses no JavaScript or trackers.

[veyrit.github.io](https://github.com/veyrit/veyrit.github.io) · [v1.0.1](https://github.com/veyrit/veyrit.github.io/releases/tag/v1.0.1) · commit [3dc3229fa331](https://github.com/veyrit/veyrit.github.io/commit/3dc3229fa33181958bb4be6e1bb5d57fd666d1da)
`site_sha256` `ba54e7cf0e0d3547573c12aa693b97cfc2fc34be3b960be55e54bf14b5743ff5`

## Three operational problems

1. **Which ledger entries disagree, and is the data ready for production?** Match transactions by key
   with amount tolerances (`reconciliation-engine`). Normalize schemas and encodings and apply deterministic
   PII pseudonymization (`data-cleaner-scrambler`). Check multi-table contracts and statistical drift
   before release (`data-qa-harness`).
2. **Which numbers belong in the board pack, and which invoices need review?** Build PDF/XLSX packs
   from exact integer-cent ledger totals (`executive-reporting-engine`). Load multiple feeds into SQLite
   without double-counting replays and export a static dashboard (`ops-pipeline-dashboard`,
   [live interactive snapshot, 2026-12-03 data vintage](https://veyrit.github.io/ops-pipeline-dashboard/)).
   Check PDF invoice arithmetic and route discrepancies to a human review queue (`invoice-extraction-pipeline`).
3. **How can retries and AI queries stay within bounds?** Ingest signed webhooks and poll APIs with
   SQLite lease fencing, dead-letter replay and dual hash-chain verification (`webhook-sync-bridge` `v1.0.1`).
   A stdio MCP server limits SQLite access to fixed, parameterized read-only tools with row and timeout
   caps and audited queries (`zero-trust-mcp`).

## Released systems

CPython `>=3.13,<3.14` · MIT · 2,834 tests passed and 1,206 mutations killed.
The invoice pipeline also passed 151 CLI checks.

| System | Evidence | Release · CI | Commit | Runtime | Tests / mutations |
| --- | --- | --- | --- | --- | ---: |
| [reconciliation-engine](https://github.com/veyrit/reconciliation-engine) | [Case study](https://veyrit.github.io/case-studies/reconciliation-engine/) | [v1.0.0](https://github.com/veyrit/reconciliation-engine/releases/tag/v1.0.0) · [CI](https://github.com/veyrit/reconciliation-engine/actions/workflows/tests.yml) | [bfc701ef08d0](https://github.com/veyrit/reconciliation-engine/commit/bfc701ef08d025b62b3740d7251ba56211e2a1b9) | `openpyxl==3.1.5` | 163 / 4 |
| [invoice-extraction-pipeline](https://github.com/veyrit/invoice-extraction-pipeline) | [Case study](https://veyrit.github.io/case-studies/invoice-extraction-pipeline/) | [v1.0.0](https://github.com/veyrit/invoice-extraction-pipeline/releases/tag/v1.0.0) · [CI](https://github.com/veyrit/invoice-extraction-pipeline/actions/workflows/tests.yml) | [7f85fc23d118](https://github.com/veyrit/invoice-extraction-pipeline/commit/7f85fc23d11805d3d9b0da12846c8b7d0960fb78) | `pypdf==6.21.4` [vendored wheel] | 78 / 86 (+151 CLI) |
| [ops-pipeline-dashboard](https://github.com/veyrit/ops-pipeline-dashboard) | [Case study](https://veyrit.github.io/case-studies/ops-pipeline-dashboard/) | [v1.0.0](https://github.com/veyrit/ops-pipeline-dashboard/releases/tag/v1.0.0) · [CI](https://github.com/veyrit/ops-pipeline-dashboard/actions/workflows/tests.yml) | [b2e6b71fe227](https://github.com/veyrit/ops-pipeline-dashboard/commit/b2e6b71fe227804e0c4e4376e19ee87fb8f43993) | Stdlib only | 117 / 75 |
| [zero-trust-mcp](https://github.com/veyrit/zero-trust-mcp) | [Case study](https://veyrit.github.io/case-studies/zero-trust-mcp/) | [v1.0.0](https://github.com/veyrit/zero-trust-mcp/releases/tag/v1.0.0) · [CI](https://github.com/veyrit/zero-trust-mcp/actions/workflows/tests.yml) | [b665e66a6ab4](https://github.com/veyrit/zero-trust-mcp/commit/b665e66a6ab45865fe00ea2b65d6536d759bdb3b) | Stdlib only | 306 / 226 |
| [data-cleaner-scrambler](https://github.com/veyrit/data-cleaner-scrambler) | [Case study](https://veyrit.github.io/case-studies/data-cleaner-scrambler/) | [v1.0.0](https://github.com/veyrit/data-cleaner-scrambler/releases/tag/v1.0.0) · [CI](https://github.com/veyrit/data-cleaner-scrambler/actions/workflows/tests.yml) | [411509dac915](https://github.com/veyrit/data-cleaner-scrambler/commit/411509dac91550d10a2846fe5b1f6d7b47888428) | Stdlib only | 399 / 135 |
| [webhook-sync-bridge](https://github.com/veyrit/webhook-sync-bridge) | [Case study](https://veyrit.github.io/case-studies/webhook-sync-bridge/) | [v1.0.1](https://github.com/veyrit/webhook-sync-bridge/releases/tag/v1.0.1) · [CI](https://github.com/veyrit/webhook-sync-bridge/actions/workflows/tests.yml) | [4c2f12f1cddc](https://github.com/veyrit/webhook-sync-bridge/commit/4c2f12f1cddc71a768885e87d70615df519d8bad) | Stdlib only · SQLite >=3.37 | 403 / 169 |
| [executive-reporting-engine](https://github.com/veyrit/executive-reporting-engine) | [Case study](https://veyrit.github.io/case-studies/executive-reporting-engine/) | [v1.0.0](https://github.com/veyrit/executive-reporting-engine/releases/tag/v1.0.0) · [CI](https://github.com/veyrit/executive-reporting-engine/actions/workflows/tests.yml) | [a2952d0c2e80](https://github.com/veyrit/executive-reporting-engine/commit/a2952d0c2e8059f5c3622276bb4b1660064e5ae0) | Stdlib only | 446 / 213 |
| [data-qa-harness](https://github.com/veyrit/data-qa-harness) | [Case study](https://veyrit.github.io/case-studies/data-qa-harness/) | [v1.0.0](https://github.com/veyrit/data-qa-harness/releases/tag/v1.0.0) · [CI](https://github.com/veyrit/data-qa-harness/actions/workflows/tests.yml) | [409eecf0a603](https://github.com/veyrit/data-qa-harness/commit/409eecf0a6030910da85d9a31f38f3318fa46bbc) | Stdlib only | 922 / 298 |

Including the case-study hub, the nine releases recorded 3,044 tests passed and 1,281 mutations killed.

## Scope and operating limits

- **100% synthetic data.** All public inputs, walkthroughs, sample artifacts and benchmarks use generated data.
  They contain no client or personal records.
- **Dependencies.** Six packages use only the CPython 3.13 standard library. For XLSX output,
  `reconciliation-engine` pins `openpyxl==3.1.5` with `et_xmlfile==2.0.0`. The `invoice-extraction-pipeline`
  vendors a `pypdf==6.21.4` wheel for offline use. Deterministic local replay costs $0 in API spend.
- **Matching.** Row and column reordering preserves matching outcomes. XLSX ZIP container bytes can vary across runs.
- **Dashboard.** The published interactive snapshot uses a fixed 2026-12-03 synthetic data vintage.
- **AI access.** `zero-trust-mcp` exposes only `list_orders` and `region_totals` over stdio.
- **Delivery.** `webhook-sync-bridge` `v1.0.1` uses loopback HTTP. Sources must share an ordering namespace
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
