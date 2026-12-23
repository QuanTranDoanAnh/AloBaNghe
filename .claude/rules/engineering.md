# Engineering governance

Derived from `AGENTS.md` (authoritative), `CODEX_START.md`, and
`docs/AloBaNghe_05_Technology_PoC_Specification_v1.1.md` §1 and §9. Where this file and
`AGENTS.md` appear to differ, `AGENTS.md` wins.

Development here is **specification-driven and evidence-driven**. A claim without a real
executed command behind it is not a result.

## The slice loop

Work one bounded slice at a time. For every slice, in order:

1. **Understand the intent** — `docs/intent.md`, the slice's `outcome`, and the owner
   statements it cites (`SRC-01 S01..S04`).
2. **Identify relevant requirements** — the slice's `requirement_ids` only. Read each one
   and its `acceptance[]` in `docs/requirements.json`.
3. **Review dependencies and open decisions** — every `depends_on` slice must be
   `accepted`; every `question_ids` entry must be checked. **A referenced `open` P0
   question halts the slice.** Note which `decision_ids` are `proposed` rather than
   `confirmed`.
4. **Define acceptance criteria** — restate the `AC-xxx` oracles verbatim. Never
   paraphrase them into something easier to satisfy.
5. **Prepare an implementation plan** — scope, files, risks, the checks that will run.
6. **Obtain approval** — present the plan and wait, *for the matters the owner still holds*
   (see **Design authority** below). Do not start on an assumed yes. **Design detail is
   delegated: decide it, record it, report it — do not ask.**
7. **Implement the approved scope** — nothing beyond the approved `requirement_ids`. A
   newly discovered need becomes a question (`Q-09`+), not a quiet addition.
8. **Execute automated verification** — the slice's `checks` keys, real commands, real
   output.
9. **Review and document evidence** — classify honestly; store raw output privately;
   share only redacted aggregates.
10. **Request acceptance** — the owner accepts. You never do.

## Design authority — delegated 2026-12-20

The owner has delegated **UI/UX and design-detail decisions** to the agent, to be made with
senior application-design judgment for assistive apps. They are the product owner, not a UI
reviewer; adjudicating typography, spacing and interaction choices one at a time costs them
more than it protects them, and the specs already pin the values that matter
(`docs/AloBaNghe_03_*` §3: tokens, contrast, touch targets).

**Decide these yourself** — record the decision and its rationale in `docs/decisions.json`
with a `change_log.md` row, then report it. Do **not** open a `Q-xx` or a dialog for them:

- Layout composition, spacing, grouping, visual hierarchy, component selection
- Typography choices *within* the spec's token ranges; `lineHeight`; weight and emphasis
- Interaction patterns, affordances, focus order, navigation structure, empty and error states
- Microcopy phrasing in Vietnamese (meaning and tone stay faithful to the spec)
- Compose `semantics`, `contentDescription`, `stateDescription`, `liveRegion` implementation
- Theme construction, token-to-colour mapping, dark and high-contrast variants

**Still the owner's, because `AGENTS.md` places them there and the delegation did not name them:**

- Marking any slice `accepted`
- Changing a requirement, an `AC-xxx` acceptance oracle, or any threshold
- The privacy and safety hard stops in `.claude/rules/privacy-security.md` — offline-first, no
  background recording in Phase A, no `AccessibilityService` call capture, permission minimalism
- Anything that alters product scope, phasing, or the release gates

**For product policy with legal, privacy or measurement consequence** (e.g. `Q-04` thresholds,
`Q-05` retention), do not block: propose a complete, reasoned default, record it as `proposed`,
and flag it for the owner — a decision they can correct beats a question that stalls the work.

**The fail-safe invariant is not a design variable.** `OTHER`/`UNKNOWN` always render large is
`REQ-004/005/007/018` and `DEC-14`; no design judgment may trade it away.

## Status words are not interchangeable

`PASS` · `FAIL` · `BLOCKED` · `NOT_TESTED` · `NOT_EXECUTED` · `Unknown`

- A missing tool, absent device, or unmet prerequisite is **BLOCKED**, not FAIL, and not
  a product defect.
- `NOT_TESTED` never becomes `PASS` (see slice `S-10`).
- Synthetic input produces `SYNTHETIC_FIXTURE`, never a device `PASS`.
- A report is **not** a pass if: a tool was missing, inputs were synthetic, a P0 question
  is unresolved, a model is unlicensed, latency coverage is insufficient, or hardware /
  real-user evidence is absent.
- **Verified ≠ owner-accepted ≠ released.** Keep the three distinct in every report.

## Repair budget

Max **3 bounded repair attempts**. Then stop and report the blocked state with the actual
output. **Fix code, not tests.** Never weaken an assertion, relax a threshold, delete a
failing case, or adjust an acceptance oracle to make something green.

## Ledger protocol

Canonical: `docs/requirements.json`, `docs/decisions.json`, `docs/questions.json`,
`docs/slices.json`, `docs/evidence.json`, `docs/sources/index.json`.

- Never mutate a requirement's `acceptance` or `status` to pass a check.
- `docs/archive/v1.0/` is **immutable** and is asserted against the live ledger.
- No silent requirement removal — record the change in `docs/change_log.md` (`CHG-05`+)
  with owner/source and decision.
- Supersession is explicit: set `supersedes` and `affected_requirements` on the new
  decision, set the old one to `superseded`.
- New architectural decision → `DEC-20` in `docs/decisions.json`. `ADR-xx` is prose in
  spec 04 only and creates nothing.
- Next free IDs: `REQ-021`, `AC-021`, `DEC-20`, `Q-09`, `EV-18`, `S-11`, `CHG-18`,
  `SRC-04`, `REF-25`.

## Invariants asserted by `tools/validate_repo.py`

Breaking any of these fails `spec_structure`. Do not "fix" the validator to pass.

1. Every historical `REQ` id still exists, with unchanged `acceptance` and `status`.
2. `REQ-006` stays `confirmed` with `release: B` — the call intent is never dropped.
3. `S-04`, `S-08`, `S-10` are never transitive dependencies of `S-09` — Phase B must not
   gate the Phase A release.
4. `REQ-006` is never in `S-09.requirement_ids`.
5. `DEC-08` and `DEC-13` stay `confirmed`; `DEC-09` stays `superseded` with
   `DEC-13.supersedes == "DEC-09"` (the device decision moved to `DEC-13`, it was not dropped).
6. `Q-01`, `Q-02` and `Q-08` stay `resolved` (`Q-08` resolved by owner on `EV-16`, 2026-12-20;
   the guard now blocks a silent reopen).
7. `app/src/main/AndroidManifest.xml` has **zero** `uses-permission` and **zero** `service`.
   Still true after `DEC-19` — the ASR-A0 probe did *not* relax this; every **release** build
   carries no device capability.
8. `ASR-X1` stays `EXCLUDED_PENDING_RIGHTS` in `benchmark/model_candidates.json`.
9. Exactly five `docs/AloBaNghe_*.md` specifications, with balanced code fences.
10. Every `REQ-\d{3}` cited in a specification resolves in the ledger.
11. Every slice `checks` key is defined in `.startup/config.json → verification_commands`;
    every `context_paths` entry exists; no dependency cycles.
12. `app/src/debug/AndroidManifest.xml`, **if present**, declares **exactly**
    `android.permission.RECORD_AUDIO` and nothing else, and **zero** `service` (`DEC-19`).
    This is an allow-list, not a relaxation: any additional permission fails the check.
    Absent is fine; present-but-wider is not.

## Gate ladder

`G0 / PoC-00` precedes all hardware spikes. `G1 / PoC-01`, `G2 / PoC-02` and
`G4 / PoC-04` may then run independently once consent and the relevant questions are
resolved. `GA` is the Phase A review. `G3 / PoC-03` is Phase B and is **separate** — it
never blocks Phase A. `S-06` is the first real vertical slice and requires the direct
gates to be accepted first.

A fallback device does not count as the Y04 for `G0`.

## Operating limits

- No `git push`, no remote, no deploy, no upload of private data, no installing software
  on anyone else's device without instruction.
- No auto-commit: stage, show the diff, wait.
- **No automatic background task or unattended agent orchestration** (PoC v1.1 §9). No
  subagent fan-out, no workflows, no scheduled or looping runs in this repository.
- Report actual output and checks, not predictions.
