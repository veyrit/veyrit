# Stage 10a · Profile v1.0.1 candidate

## Completed

Prepared the candidate on `main` from `v1.0.0` at `ed18ab6b91ac45fcd3bb0bf4b4e0be24ca558125`.
The profile now tracks the static hub at `v1.0.2` and Data QA Harness at `v1.0.1`.
The claims register separates the Huawei and Lenovo measurements, keeps the historical
QA benchmark at `v1.0.0` and clarifies delivery, spreadsheet, PDF and drift limits.

## Verified

The eight packages recorded 2,834 tests and 1,206 mutation checks, including the four
scripted reconciliation checks. The invoice pipeline passed 151 additional CLI checks.
The static hub recorded 213 tests and 78 mutations. Together the nine releases recorded
3,047 tests and 1,284 mutations. Profile checks are separate.

The generated README has 87 lines. The offline gate verified 59 Markdown destinations.
All 130 profile tests passed before and after mutation testing. The suite killed
59 of 59 mutations with the designated assertion failures and no errors.

Profile SHA-256 `aba9bfcee064b499b0e0820b21efbba43388a4e1d547c2d98801b227d2b0f482`

## Exact Next Atomic Step

Review the staged candidate independently with `agy` in read-only mode. Leave the
index and working tree intact pending a decision. The original v1.0.0 preparation
record follows for historical reference.

# Stage 10 · Slice 1

## Completed

Prepared the public profile from eight frozen package releases and the static hub at
`v1.0.1`. The generator produces the profile and claims register. The offline verifier,
test suite, staged hook and read-only workflows cover the public candidate.

## Verified

The source registry digest matched the hub record. All nine release commits and trees
matched the local Git objects. The eight packages recorded 2,834 tests passed and 1,206
mutations killed. Including the hub gives 3,044 tests and 1,281 mutations.

The profile has 75 README lines and 59 Markdown link destinations across the documents.
All 110 profile tests passed before and after mutation testing. All 40 mutations produced
assertion failures with zero errors. The hook rejected all nine prohibited path patterns
on disposable indexes.

Profile SHA-256 `77f132d139b805b636c1de649739088118d54a4e79b67b53525643f10b88966a`

## Known Edge Cases

The interactive dashboard uses fixed synthetic data. Some benchmark commits predate the
releases. The offline gate checks frozen evidence and link destinations without querying
live services or repeating upstream workloads. The test suite needs writable temporary storage.

## Exact Next Atomic Step

Review the staged index independently with `agy` in read-only mode on unborn `main`.
Leave the index and working tree intact pending the audit decision.
