---
name: implement-slice
description: Implement the approved scope of an AloBaNghe slice (S-00..S-10) after its plan has been approved. Scope-locked to the slice's requirement_ids; raises newly discovered needs as questions rather than implementing them. Use when asked to build, code, or implement an already-approved slice.
---

# Implement a slice

Governance step **7** of `.claude/rules/engineering.md`. This skill writes code. It does
not verify, and it does not accept.

## Purpose

Build exactly the approved scope — no more, no less — so that what is verified is what was
planned.

## Prerequisites — all four, checked and stated before any edit

1. **An approved plan exists** for this slice (run `plan-slice` first if not).
2. **Every `depends_on` slice is `accepted`** in `docs/slices.json`.
3. **No referenced P0 question is `open`.** Currently open: `Q-03`, `Q-04`, `Q-05`, `Q-08`.
4. **`python3 tools/validate_repo.py` exits 0** and `python3 -m unittest discover -s tests -v`
   passes, so any later failure is attributable to this slice.

If any prerequisite fails, report **BLOCKED** with the specific cause and stop. Do not
proceed on a partial green.

## Workflow

1. Re-read the approved plan and the slice's `requirement_ids`. Write the scope list down.
2. Load the rules for the area being touched: `.claude/rules/architecture.md` for placement
   and dependencies, `.claude/rules/kotlin-compose.md` for Kotlin and Compose,
   `.claude/rules/accessibility.md` for any UI, `.claude/rules/privacy-security.md` for
   anything touching audio, transcripts, profiles, permissions, network or evidence.
3. Implement, smallest coherent change first. Place code in the package the architecture
   rule assigns; create a planned seam only when its owning slice is the one being built.
4. Add or extend unit tests alongside the code. Policy logic stays pure and host-testable.
5. Re-run `host_tests` and `spec_structure` as you go, so a break is caught at its source.
6. Stop at the scope boundary. Something needed but unplanned becomes a new `Q-09`+ entry
   proposed to the owner — **never** a quiet addition.

## Hard prohibitions

- **No scope expansion.** Nothing outside the approved `requirement_ids`.
- **No ledger mutation to pass.** Never edit an `acceptance` oracle, a `status`, a
  threshold, or `docs/archive/v1.0/`.
- **No technology-stack change.** No version bump, no new dependency, no new module
  without a recorded decision (`DEC-14`+). Versions belong in `gradle/libs.versions.toml`.
- **No permission, service, audio capture, ASR or speaker code** unless the approved slice
  is specifically about it. `app/src/main/AndroidManifest.xml` keeps zero `uses-permission` and zero
  `service` until a decision says otherwise — and `tools/validate_repo.py` must be updated
  in the same approved change, never separately.
- **No "fix" to `tools/validate_repo.py`** to make an assertion stop firing.
- **No commit, no push.** Stage and show the diff; wait.
- **No unattended orchestration** (PoC v1.1 §9).
- **Max 3 repair attempts**, then report blocked. Fix code, not tests.

## Verification

Before handing off: `python3 -m unittest discover -s tests -v` and
`python3 tools/validate_repo.py` both pass; `git diff --stat` shows only files named in the
approved plan; no file under `docs/archive/` changed; the manifest invariant still holds.
Then hand off to `verify-slice` — do not self-verify in this skill.

## Acceptance criteria

- Every change traces to an approved `requirement_id`.
- No acceptance oracle, status, threshold or archived file was touched.
- Unit tests exist for new policy logic and pass.
- The diff is shown and nothing is committed.
- Out-of-scope discoveries are listed as proposed questions, not as code.

## Expected evidence

The `git diff --stat`, the passing output of `host_tests` and `spec_structure`, a mapping
of each changed file to the requirement it serves, and the list of anything deliberately
left out of scope.
