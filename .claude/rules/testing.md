# Testing and evidence

Sources: `AGENTS.md`, `CODEX_START.md` verification loop,
`docs/AloBaNghe_04_Technical_Architecture_and_Technology_PoC_Specification_v1.0.md` §9, `docs/AloBaNghe_05_Technology_PoC_Specification_v1.1.md` §4.4 and §8.

## Check keys → commands

Defined in `.startup/config.json → verification_commands`; referenced by each slice's
`checks`. **Always run from the repository root** — `tests/` does `from tools import ...`
and resolves it through the working directory.

| Key | Command | Notes |
|---|---|---|
| `host_tests` | `python3 -m unittest discover -s tests -v` | Stdlib only, no pip, no network. Currently 11/11. |
| `spec_structure` | `python3 tools/validate_repo.py` | Ledger/ID integrity only — **not** product acceptance. |
| `android_build` | `python3 tools/android_check.py` | Wraps `:app:assembleDebug :app:testDebugUnitTest :app:lintDebug`. Enforces Gradle >=8.14.9,<9. Exits 2 BLOCKED without a conforming wrapper and an SDK. |
| `device_probe` | `python3 tools/device_probe.py --out evidence/private/device_profile.json` | Read-only ADB, authorized physical device only. |

`tools/evaluate.py asr|speaker --manifest … --observations … --out …` scores results
offline. It performs **no inference** — it is a scorer, kept deliberately independent of
any classifier implementation.

## What is not a pass

A report is **not** a pass if any of these hold (`AGENTS.md`):

- a required tool was missing → **BLOCKED**, not FAIL, and not a product defect
- inputs were synthetic → `SYNTHETIC_FIXTURE`, never a device `PASS`
- a P0 question is unresolved
- the model is not licence-cleared
- latency coverage is insufficient
- hardware or real-user evidence is absent

`PASS` / `FAIL` / `BLOCKED` / `NOT_TESTED` / `NOT_EXECUTED` / `Unknown` are distinct words.
`NOT_TESTED` never becomes `PASS`. **No dummy green Android check.** Logs and metrics JSON
are derived data, not signed certification.

## Test discipline

- **Fix code, not tests.** Never weaken an assertion, relax a threshold, delete a failing
  case, or edit an `AC-xxx` oracle to make something green. Revise the candidate, not the
  oracle.
- Ground truth and thresholds stay **independent of the implementation**. Reference
  transcripts are the actual words spoken, manually labelled from the waveform — not the
  prompt text, and never produced by the system under test.
- Max **3 bounded repair attempts**, then report the blocked state with real output.
- Planned command names are not proof. `connectedAndroidTest` task names in spec 04 are
  explicitly "proposed future checks, NOT executed or guaranteed names".

## Current test inventory

- **Host Python (runs today):** `tests/test_device_probe.py` (3 tests — no-device /
  unauthorized / multiple rejection, `--serial` selection, and an assertion that the serial
  never reaches the output), `tests/test_evaluate.py` (8 tests — Vietnamese NFC and
  diacritic normalization, micro WER/CER, silence false-text rate, latency p50/p95 and
  coverage, duplicate and missing-row rejection, invalid-timing rejection, calibration vs
  held-out split enforcement, speaker false-shrink and zero-denominator handling).
- **Kotlin unit (not yet executed):** `PresentationPolicyTest` — 3 tests over the fail-safe
  presentation policy, including an exhaustive sweep `for (preferred in -20..100)`.
- **Absent:** no `androidTest` source set, no Compose UI test, no Espresso, no Robolectric,
  no `testInstrumentationRunner`. Adding any is a build-config change needing a decision.

## Metric contracts (PoC v1.1 §4.4)

- **p95 is nearest-rank ceiling.** Report p50 and p95 as distinct values.
- A missing latency is `null` **and** is reflected in coverage — never silently omitted.
- A failed recognition must be scored as an **empty hypothesis** so it counts as a
  deletion. Legitimate silence is a different case from a blank failure.
- Partial latency applies to streaming only; it is `N/A` for endpointed engines. There is
  no true-streaming claim for offline transducers or Whisper.
- `final_ms` should mean **final displayed**, not merely an SDK callback. If measuring the
  callback, label it distinctly and do not present it as a UI KPI.
- Report `0/400` as a denominator, not as zero risk.
- Timers are monotonic, in milliseconds. Record the clock origin. **Never mix host and
  device clocks.**
- Median of three repeats on identical configs, with all variation reported.

## Evidence schema (PoC v1.1 §8)

Every run records: `run_id`, UTC timestamp, redacted `device_profile` hash, repo commit or
source hash, Android/OS build, app build ID, `modelId`/revision/hashes, runtime and ABI,
settings config, dataset manifest hash, test split, tester pseudonym, consent scope,
temperature and power state, method, output.

- **ASR manifest:** `case_id, split, speaker_id, region, condition, kind, reference,
  duration_ms`. **Observations (one row per expected case):** `case_id, status(OK|FAIL),
  hypothesis, latency_mode(STREAMING|ENDPOINTED), first_partial_ms, final_ms, infer_ms`.
  All expected cases present; duplicates and extras rejected; no dropped failures.
- **Speaker manifest:** `segment_id, truth(OWNER|OTHER|UNKNOWN)`. **Observations:**
  `segment_id, predicted, display(LARGE|SMALL|HIDDEN|MISSING)`. Any hidden `OTHER` counts
  as false shrink; `MISSING` is counted separately as a gap.
- **Call compatibility:** `benchmark/templates/call_compatibility.csv`, default
  `NOT_TESTED`.
- Never mix calibration and held-out splits in a final score. Never place the same speaker
  in both.

## Where evidence goes

Raw output, device profiles, build logs, screenshots and participant records →
`evidence/private/` or `.startup/runs/` — both gitignored and `Read`-denied. Only redacted
aggregates are shared or committed. Store the APK SHA256, sanitized tool versions, Gradle
output and baseline PSS as part of the `S-00` evidence bundle.
