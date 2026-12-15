# Release evidence and operating limits

All inputs and outputs are synthetic. Timings describe the named hosts, commits and fixtures.
The release checks below are historical results. This profile verifies their transcription offline
without running the upstream packages, timing the workloads or checking the live services.

The eight CPython 3.13 packages recorded 2,834 tests passed and 1,206 mutations killed.
With the static hub the totals are 3,047 tests passed and 1,284 mutations killed.
The 151 additional invoice CLI checks are separate.
These totals exclude the profile checks. Multiple checks can exercise the same business rule.

## veyrit/veyrit.github.io

[v1.0.2](https://github.com/veyrit/veyrit.github.io/releases/tag/v1.0.2) · 213 tests passed · 78 mutations killed

- Release commit `56c5a4725d821b335de50d476bb9543e913018a5`
- Release tree `14826f128649cc6c4c8c82c19b70dec008984295`
- Prior release `v1.0.1` at `3dc3229fa33181958bb4be6e1bb5d57fd666d1da`
- GitHub release ID `483572697`
- `site_sha256` `7865a1b68d046704e35d8a95938c497d6b22cd58ba60a0d42cc3081ac9130520`
- `portfolio_registry_sha256` `55c066ad8756ca50e7d8a1de9ed227d9c7a7cb9eab4d740b99169c5d56ba7156`

The [static hub](https://veyrit.github.io/) contains 75 files, including 8 walkthrough videos,
26 synthetic sample artifacts and 12 evidence cards. The pages use no JavaScript or trackers.
The separate interactive dashboard has its own route. Local HTTP range checks cover the tested server
and files. The release measurements do not establish CDN behavior or loading speed for visitors.

The site digest covers sorted paths relative to `site/`. Each contributes its UTF-8 path, a zero byte
and the raw SHA-256 of the file. Wheel, diagram and source registry digests cover the original file bytes.

## reconciliation-engine

[v1.0.0](https://github.com/veyrit/reconciliation-engine/releases/tag/v1.0.0) · 163 tests passed · 4 mutations killed

- Release commit `bfc701ef08d025b62b3740d7251ba56211e2a1b9`
- Release tree `d501289665512430ac8cf9ff01606a79ce410a63`
- Wheel `veyrit_reconciliation_engine-1.0.0-py3-none-any.whl`
- Wheel SHA-256 `c990bdacfba5d190e41272d2c6f76484a2701be40acf8b17901f1dd0568532f4`
- Architecture SVG SHA-256 `8c071d50f06458383d438fda0fd88c9a26c93b8f8ca459a62273ec5672d1edb2`

**Operating limits.** The engine matches two in-memory CSV ledgers by key and tolerance in USD integer cents. Row and column order leave matches unchanged. XLSX ZIP container bytes can vary. Write-only export supports up to 1,048,575 source rows per workbook.

**Measurement.** The full schema v4 CLI ran from startup through export on 100,000 synthetic rows per side. Huawei Step 67 re-read and hashed both inputs before each trial without flushing OS caches. The three-trial median with the write-only writer was 57.883 s (3,455.3 input rows/s, 378.3 MiB peak CLI RSS), compared with a baseline of 65.203 s and 1,197.4 MiB. A single Lenovo Debian 13 run at commit `ac632062ef5378dd0dae3bf6e663c08dcdc10822` took 44.086 s (4,536.6 input rows/s, 376.2 MiB peak CLI RSS).

## invoice-extraction-pipeline

[v1.0.0](https://github.com/veyrit/invoice-extraction-pipeline/releases/tag/v1.0.0) · 78 tests passed · 86 mutations killed

- Release commit `7f85fc23d11805d3d9b0da12846c8b7d0960fb78`
- Release tree `652f0f56839fcbd7afa4c3545db0276db4ef93f9`
- Wheel `veyrit_invoice_extraction_pipeline-1.0.0-py3-none-any.whl`
- Wheel SHA-256 `1c92b13a0d87ec4cc8eba169f08781246fbb692b40e7e7861f5eba4bad27dac9`
- Architecture SVG SHA-256 `8628fbd9d59987645412a55bdea75aabc2a91b0bc00dea984c79ac7fd5a190fa`

**Operating limits.** The pipeline accepts the documented USD text format and two single-page text-PDF layouts. It checks line totals, tax and the grand total. Unsupported layouts, scans, encrypted PDFs and arithmetic discrepancies go to human review. The pass and review counts describe the fixture mix and give no estimate of OCR or model accuracy. The invoice pipeline includes a vendored offline wheel for pypdf==6.21.4. The release passed 151 extra CLI checks.

**Measurement.** The 1,200-document synthetic batch ran in one fresh CLI process under normal OS file caches. The 800 arithmetic passes and 400 human-review routes reflect the synthetic fixture composition. Huawei processed 729.060 docs/s (74,548 KiB peak RSS) and Lenovo Debian 13 processed 1,019.551 docs/s (72,764 KiB peak RSS).

## ops-pipeline-dashboard

[v1.0.0](https://github.com/veyrit/ops-pipeline-dashboard/releases/tag/v1.0.0) · 117 tests passed · 75 mutations killed

- Release commit `b2e6b71fe227804e0c4e4376e19ee87fb8f43993`
- Release tree `3c5345ce6bcc6206c55e017c74927b8a731e547c`
- Wheel `ops_pipeline_dashboard-1.0.0-py3-none-any.whl`
- Wheel SHA-256 `365c9311d7dab114be996ee2b4d60273d8205342191f89d57bbea758529d6fe3`
- Architecture SVG SHA-256 `fcf1588359a402436f7d4eda4224c7c2fcc374517f28037db7983bd157b98cf8`

**Operating limits.** SQLite processes orders, prices, inventory and returns in one transaction. Replaying the same batch preserves totals. The interactive dashboard is separate from the static study. Filters narrow the evidence rows while the chart and headline figures retain full-dataset totals. The [snapshot](https://veyrit.github.io/ops-pipeline-dashboard/) uses 2026-12-03 data.

**Measurement.** Each of 3 trials started with a fresh warehouse and a synthetic batch of 111,000 records (100,000 orders). Huawei medians at commit `43326e7e6484a63c508e399a78b5737198200166` were 1,132.596 ms for the first batch, 598.160 ms for identical replay, 326.722 ms for the read-only report and 317.902 ms for static export. Lenovo Debian 13 medians at commit `b2e6b71fe227804e0c4e4376e19ee87fb8f43993` were 852.410 ms, 446.557 ms, 234.999 ms and 240.685 ms respectively.

## zero-trust-mcp

[v1.0.0](https://github.com/veyrit/zero-trust-mcp/releases/tag/v1.0.0) · 306 tests passed · 226 mutations killed

- Release commit `b665e66a6ab45865fe00ea2b65d6536d759bdb3b`
- Release tree `517f59bc0fabb54be9a2ff519c4de89a4365c8ba`
- Wheel `zero_trust_mcp-1.0.0-py3-none-any.whl`
- Wheel SHA-256 `159137ab9c2762e4d17fc4d421d00659e7feecb62ba39284e610a25e8e0c4359`
- Architecture SVG SHA-256 `fdfc6020de20109c48bd1e7bf66d5553b2decffaf8d9b298ee18ecdc058e53c3`

**Operating limits.** The stdio server exposes only `list_orders` and `region_totals` on a local SQLite rollback-journal snapshot. It bounds rows and query time, audits calls and limits each process to 60 calls per 10 seconds. The AI host controls user authorization. Detecting rewritten history requires a trusted external checkpoint.

**Measurement.** At commit `84fce25ca552a6819f903c706b06a3d26376b3c0`, the 1,000-row region_totals summary over stdio MCP had a Huawei 3-trial p50 of 44.237 ms. Lenovo Debian 13 reported 18.141 ms at commit `b665e66a6ab45865fe00ea2b65d6536d759bdb3b`.

## data-cleaner-scrambler

[v1.0.0](https://github.com/veyrit/data-cleaner-scrambler/releases/tag/v1.0.0) · 399 tests passed · 135 mutations killed

- Release commit `411509dac91550d10a2846fe5b1f6d7b47888428`
- Release tree `349d6fcdf1ec53d2de24eafcbb794761817b396e`
- Wheel `data_cleaner_scrambler-1.0.0-py3-none-any.whl`
- Wheel SHA-256 `3f2d85490905dd1026d2aa8424333268a96f80b9b9e86a12f55aeb4ff63b7d26`
- Architecture SVG SHA-256 `fef2fc1e578528997584ef5cba3928edd98dcb333958abff6abb5f5da6c2f9c8`

**Operating limits.** Pseudonymization covers configured fields. Other columns pass through. Values remain linkable within a shared domain and namespace. A shared entity offset preserves date intervals within that entity. Intervals across entities can shift. Clean mode retains raw rejected rows in quarantine. Scramble mode retains only HMACs of rejected content.

**Measurement.** The 5,000-row stress oracle has SHA-256 `f779e60ed59fa02a7b771c106f9b51ea66d9a7dec0ff89aacac088076826bef9`. A separate 50,000-row, 3-trial Huawei benchmark at commit `411509dac91550d10a2846fe5b1f6d7b47888428` measured 2,662.65 ms for clean_csv, 13,901.071 ms for clean_xlsx_write_xlsx, 5,633.925 ms for scramble_csv and 130.033 ms for verify_receipt.

## webhook-sync-bridge

[v1.0.1](https://github.com/veyrit/webhook-sync-bridge/releases/tag/v1.0.1) · 403 tests passed · 169 mutations killed

- Release commit `4c2f12f1cddc71a768885e87d70615df519d8bad`
- Release tree `9a38fe1f05dbeca9b768847490d5b8af28448f78`
- Prior release `v1.0.0` at `5e2c9b6a311921b0b5c13d9344c08ea3ef2e538b`
- Wheel `webhook_sync_bridge-1.0.1-py3-none-any.whl`
- Wheel SHA-256 `4116e5d6a407ae6aff459a5febf25913dd8416860b980f2ddb43485bd9383662`
- Architecture SVG SHA-256 `80541d7f005f01de7b90bbf88c7ddb66d63fffadcdfedb78d43288cbf9f07f4c`

**Operating limits.** Polling and delivery require loopback HTTP at the literal IPv4 address `127.0.0.1` only, with an explicit port (1–65535) and a permitted absolute path. Cross-feed ordering requires a shared ordering namespace and comparable monotonic sequences. For single-effect delivery, the receiver must check and persist `Idempotency-Key` atomically with the effect. A worker crash after a POST can trigger a duplicate attempt. An unfinished or dead-lettered predecessor blocks later events for that entity until recovery or replay settles it. Detecting privileged SQLite database rewrites requires external retention of both hash-chain heads. Retain the delivery policy to check historical lease and retry schedules. The runtime requires SQLite `>=3.37.0`.

**Measurement.** The 5,017-operation stress oracle has SHA-256 `abaad9289d6cb7eaba7512f8161441836cd4d8c1d6e7f8b683c15f703d9c8d9c`. The 5,000-event timings come from a historical v1.0.0 Step 4 benchmark on Huawei (3 trials at commit `2d46225560076188ed315657a5df109adddf9b09`). The webhook_bridge/*.py runtime logic stayed unchanged in v1.0.1, while the 1.0.1 package metadata changed the wheel hash. signed_webhook_ingestion took 4,881.767 ms (1,024.219 events/s, 33,412 KiB), signed_poll_sync took 569.271 ms (8,783.157 events/s, 43,984 KiB), fenced_target_delivery took 62,069.493 ms (80.555 events/s, 67,448 KiB) and dual_chain_verification took 427.677 ms (11,691.055 events/s, 35,732 KiB).

## executive-reporting-engine

[v1.0.0](https://github.com/veyrit/executive-reporting-engine/releases/tag/v1.0.0) · 446 tests passed · 213 mutations killed

- Release commit `a2952d0c2e8059f5c3622276bb4b1660064e5ae0`
- Release tree `72cdec41d4f901c1ed554a1e97814ce0a4145eae`
- Wheel `executive_reporting_engine-1.0.0-py3-none-any.whl`
- Wheel SHA-256 `d4b8dadd40f1ea49d776c4ba8f2f9bf8d206679b035c682d19f29032ca037c02`
- Architecture SVG SHA-256 `f1946ae6ddab40659aec4b5954c6510f3b865e74a8cdf191b121008ae1c68d0b`

**Operating limits.** Calculations use integer cents bounded to ±900,719,925,474,099 cents. XLSX worksheet XML stores decimal text in numeric cells. Spreadsheet viewers may use binary floating-point arithmetic and approximate decimal fractions. A two-place display does not establish exact decimal representation. The PDF shows non-ASCII characters as visible `\uXXXX` escapes through U+FFFF and `\UXXXXXXXX` escapes above U+FFFF.

**Measurement.** The 50,000-row stress oracle has SHA-256 `160e6dd56e0ca207db10774c48c1d42089369579382986683ee46563c25ecf50`. The historical Step 4 benchmark on Huawei used 50,000 rows in 3 trials at commit `7c976093c28383a7f756c5de7c5563826688f63c` (pre-two-pass verifier hardening). It measured 940 ms for reconcile_json (53,194 rows/s, 70,640 KiB), 962 ms for build_xlsx (51,969 rows/s, 70,320 KiB) and 1,003 ms for build_full_pack (49,831 rows/s, 70,504 KiB). In that historical Step 4 run, verifying the 4-file report pack generated from 50,000 ledger rows took 182 ms (27,752 KiB peak RSS).

## data-qa-harness

[v1.0.1](https://github.com/veyrit/data-qa-harness/releases/tag/v1.0.1) · 922 tests passed · 298 mutations killed

- Release commit `4a26ec50b72dacf31a799c2ee529694751ac28e0`
- Release tree `3ceb800f8da3b7544d7bedbbe0d200cb6bec87c7`
- Wheel `data_qa_harness-1.0.1-py3-none-any.whl`
- Wheel SHA-256 `5857efd8e50029b0fd60f37374a02659be71e745c04e2ff0b8ccd0603cc4e149`
- Architecture SVG SHA-256 `628f580c484993f4f7f45e6d135c6af91e523eba2d47718bf98b4fc428c2f257`

**Operating limits.** Each numeric column profile includes 10 lower order-statistic quantiles (p10 through p90 by tens, plus p95). For `n` sorted, valid, non-null numeric values, percentile `q` uses zero-based index `(q * (n - 1)) // 100`. Empty inputs have null quantiles. Only p10 through p90 define the fixed drift-bucket cutpoints. Equal cutpoints collapse. Values equal to a cutpoint stay in the lower bucket. Drift flags differences from a configured baseline. Bundle verification checks integrity. A consistent FAIL bundle can pass verification while the dataset still fails its quality gate.

**Measurement.** The 50,000-row, 4-table stress oracle has SHA-256 `432fca81cfc8463f670060b8a260cff08cc2619a7fcbd1dd036a71dbb8776e90`. The historical Huawei benchmark used 50,000 rows in 3 trials at v1.0.0 commit `409eecf0a6030910da85d9a31f38f3318fa46bbc`. It measured 2,122 ms for check_tables (23,559 rows/s, 68,912 KiB), 3,419 ms for snapshot_baseline (14,623 rows/s, 69,172 KiB) and 3,782 ms for check_regression (13,220 rows/s, 79,244 KiB). Verifying the 3-file regression bundle generated from 50,000 input rows took 1,027 ms (57,840 KiB peak RSS).

## Report and QA verification

Both verifiers assume a trusted parent directory and stable inputs. Two passes check inventory,
metadata and bytes for changes. They cannot provide an atomic snapshot of several files.

[Return to the released systems](../README.md#released-systems)
