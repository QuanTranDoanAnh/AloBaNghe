---
name: plan-slice
description: Plan an AloBaNghe implementation slice (S-00..S-10) before any code is written. Gathers intent, requirements, dependencies and open questions from the canonical ledgers, restates the acceptance oracles verbatim, and produces an implementation plan for owner approval. Use when asked to plan, scope, or start a slice, or when asked "what's next" on a slice.
---

# Plan a slice

Governance steps **1–6** of `.claude/rules/engineering.md`. This skill **writes no
production code and changes no ledger**.

## Purpose

Turn a slice ID into an owner-reviewable plan whose acceptance criteria come from
`docs/requirements.json` rather than from the planner's judgement.

## Prerequisites

- A slice ID (`S-00`..`S-10`). If none was given, ask — do not guess.
- `python3 tools/validate_repo.py` exits 0. If it does not, the ledgers are inconsistent;
  report that first and stop.
- Read `AGENTS.md` and `.claude/rules/engineering.md`.

## Workflow

1. **Load the slice.** From `docs/slices.json`, extract `status`, `phase`, `outcome`,
   `requirement_ids`, `depends_on`, `question_ids`, `context_paths`, `checks`,
   `acceptance_method`, `readiness_note`. Read `docs/slices/<ID>.md`.
2. **Read every `context_paths` entry.** They are listed per slice precisely so nothing is
   planned from memory. Also read the PoC v1.1 section for the matching gate
   (`G0`→PoC-00/§3, `G1`→PoC-01/§4, `G2`→PoC-02/§5, `G4`→PoC-04/§6, `G3`→PoC-03/§7).
3. **State the intent** in two or three sentences, tracing to `docs/intent.md` and the
   owner statements the slice cites (`SRC-01 S01..S04`).
4. **Enumerate requirements.** For each `requirement_ids` entry, print `id`, `status`,
   `priority`, `release`, and the `statement`. Flag every `proposed` requirement — a
   proposed requirement is not an approved behaviour.
5. **Check dependencies.** Every `depends_on` slice must be `accepted`. List any that are
   not, with their actual status.
6. **Check questions — this is a gate.** For every `question_ids` entry, print `id`,
   `status`, `priority`. **If any referenced P0 question is `open`, HALT**: report which
   question blocks the slice, quote it, and ask the owner. Do not continue to step 7.
   **There are currently no open P0 questions.** `Q-03` resolved by `DEC-14`, `Q-04` by
   `DEC-16`, `Q-05` by `DEC-17`, `Q-08` by `EV-16`. `Q-07` (background display) is open **P1**
   and does not halt a slice; `Q-06` is `deferred`.

   **The gate is the slice's own `question_ids`, not the global open list.** `Q-08` is the
   *output* of PoC-00, not a prerequisite for running it — the ledger says so explicitly:
   "Evidence is output of PoC-00, not a prerequisite to run the probe." `S-00` references
   only `Q-02` (`resolved`) and so correctly **proceeds**. Never add `Q-08` to `S-00`'s
   gate, and never widen the gate to every open P0 in the repository.
7. **Check decisions.** List the `decision_ids` reachable from those requirements and mark
   each `confirmed` / `proposed` / `superseded`.
8. **Restate acceptance criteria verbatim.** Copy each `AC-xxx` `given` / `when` / `then`
   from `docs/requirements.json` **unmodified**, plus the slice's `acceptance_method` and
   the gate's Go criterion. Add the relevant PoC test-case IDs (`P00-01..05`,
   `P01-01..10`, `P02-01..08`, `P04-01..08`) and, for UI work, the `UX-G01..08` gates.
9. **Write the implementation plan.** Files to touch, package placement per
   `.claude/rules/architecture.md`, the `checks` that will run, evidence to be produced,
   and an explicit out-of-scope list.
10. **Request approval and stop.**

## Verification

- Every ID cited resolves in the ledgers — re-read, do not recall.
- No `AC-xxx` text is paraphrased.
- The open-P0 gate was evaluated and its result stated, even when it passes.
- Nothing outside `requirement_ids` appears in the plan's scope.

## Acceptance criteria

- The plan names the slice, its real `status`, and its real blockers.
- Acceptance criteria are quoted from `docs/requirements.json`.
- Dependency and question gates are explicitly evaluated, not assumed.
- The plan ends in an approval request, not in work.
- No file under `app/`, `docs/`, `tools/` or `tests/` was modified.

## Expected evidence

A plan document in the response containing: intent, requirement table with statuses,
dependency and question gate results, decision statuses, verbatim acceptance criteria,
implementation steps, check commands, out-of-scope list, approval request. Nothing is
written to disk unless the owner asks for the plan to be saved.
