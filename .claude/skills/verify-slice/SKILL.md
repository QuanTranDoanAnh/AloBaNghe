---
name: verify-slice
description: Run an AloBaNghe slice's configured checks, classify each result honestly as PASS/FAIL/BLOCKED, map results to acceptance criteria, and assemble the evidence bundle for owner acceptance. Use when asked to verify, check, test, or gather evidence for a slice.
---

# Verify a slice

Governance steps **8–9** of `.claude/rules/engineering.md`. This skill reports. It never
accepts.

## Purpose

Execute the slice's real checks, record what actually happened, and present it in a form
the owner can accept or reject — without ever overstating the result.

## Prerequisites

- A slice ID, and implementation complete for the approved scope.
- Read `.claude/rules/testing.md` and `.claude/rules/engineering.md`.
- Run from the repository root — `tests/` resolves `from tools import ...` via the working
  directory.

## Workflow

1. **Read the slice's `checks`** from `docs/slices.json` and resolve each key against
   `.startup/config.json → verification_commands`.
2. **Run each check in order**, capturing real stdout, stderr and exit code. Never
   summarise a command you did not run.

   | Key | Command |
   |---|---|
   | `host_tests` | `python3 -m unittest discover -s tests -v` |
   | `spec_structure` | `python3 tools/validate_repo.py` |
   | `android_build` | `python3 tools/android_check.py` |
   | `device_probe` | see the `device-probe` skill — owner authorization required |

3. **Classify each result**, using the exit code and the actual message:
   - exit 0 with real inputs → **PASS**
   - assertion or test failure → **FAIL**
   - exit 2, missing tool, absent wrapper, no device, unmet prerequisite → **BLOCKED**
     (not FAIL, and not a product defect)
   - never run → **NOT_EXECUTED**; applicable but untried → **NOT_TESTED**
   - synthetic input → `SYNTHETIC_FIXTURE`, which is **never** a device PASS
4. **Map results to acceptance criteria.** For each `AC-xxx` in the slice's requirements,
   state whether this evidence addresses it, partially addresses it, or does not touch it.
   Include the PoC test-case IDs (`P00-01..05` for S-00) and `UX-G` gates where relevant.
5. **Apply the not-a-pass test** (`AGENTS.md`). Downgrade the overall verdict if a tool was
   missing, inputs were synthetic, a P0 question is unresolved, a model is unlicensed,
   latency coverage is insufficient, or hardware/real-user evidence is absent.
6. **Write the evidence bundle.** Raw output, logs, device profile, screenshots and APK
   SHA256 go to `evidence/private/` (gitignored and `Read`-denied). Produce a **redacted**
   summary for the response and for any committed report.
7. **Update `.startup/state.json`** with the verified checks, the real blockers, and the
   next action. Leave `owner_acceptance` as `not_inferred`.
8. **Request acceptance.** State plainly what is verified, what is blocked, and what was
   not executed. Keep **verified / owner-accepted / released** distinct.

## Repair budget

If a check fails, at most **3 bounded repair attempts**, then stop and report blocked.
**Fix code, not tests.** Never weaken an assertion or edit an acceptance oracle to pass.

## Verification of this skill's own output

- Every classification cites the actual exit code and message.
- No `PASS` is claimed for a command that was not run in this session.
- No slice `status` and no `Q-08` status was changed.
- Nothing from `evidence/private/` was pasted into the response.

## Acceptance criteria

- Each configured check has a real result with real output.
- Each result is classified with the correct word, and the words are not interchanged.
- Acceptance-criteria coverage is mapped explicitly, including gaps.
- The report ends with an acceptance **request**, never a declaration.
- Raw private evidence stayed private; only redacted aggregates were shared.

## Expected evidence

For `S-00`: `evidence/private/device_profile.json`, sanitized tool versions, Gradle build
output, APK SHA256, a screenshot containing only synthetic content, and the baseline PSS
from `adb shell dumpsys meminfo vn.alobanghe.poc`. Plus the redacted summary table of
check → command → exit code → classification → `AC`/`P00` coverage.

**ADB exit code 0 is not device compatibility, and it is not user acceptance.**
