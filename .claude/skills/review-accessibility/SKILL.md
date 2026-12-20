---
name: review-accessibility
description: Audit AloBaNghe UI code and screenshots against the Accessibility and UI/UX Design Specification — typography tokens, the fail-safe sizing invariant, contrast ratios, touch targets, TalkBack semantics, and the UX-G01..G08 gates. Use when reviewing any UI change, before any UI acceptance, or when asked about accessibility, font sizes, contrast or TalkBack.
---

# Review accessibility

Accessibility is a **release blocker** (`REQ-003`, `REQ-017`, product principle 1). A UI
change that regresses any gate below is not shippable.

## Purpose

Produce a findings table that cites, for each issue, the specification line it violates —
so the owner can judge severity rather than take an opinion on trust.

## Prerequisites

- Read `.claude/rules/accessibility.md` and
  `docs/AloBaNghe_03_Accessibility_and_UI_UX_Design_Specification_v1.0.md` §3, §5, §6.
- Identify what is being reviewed: Compose source, screenshots, or both. **A screenshot
  alone never establishes effectiveness** — say so if that is all there is.

## Workflow

1. **Fail-safe invariant first.** Confirm `OTHER` and `UNKNOWN` can never render small or
   hidden. Check `PresentationPolicy.isSecondary` is still
   `role == OWNER && isFinal && reliableOwnerEvidence`, and that
   `PresentationPolicyTest.otherAndUnknownNeverShrinkEvenWithInconsistentEvidence` still
   covers it. Any change here touches `REQ-004/005/007/018` and needs owner approval.
2. **Typography.** Every text size in `.sp`, never `px` or hard `dp`. Other default 32sp
   within 24–64; owner default 22sp within 20–48; `owner ≤ other − 4` with a 20sp floor,
   enforced in code not by the caller. `lineHeight` set, ~1.35–1.5×. No ellipsis on
   transcript text. No all-caps body, no condensed or decorative face.
3. **Contrast.** Compute the actual ratio for each foreground/background pair from the real
   hex values — show the arithmetic. Transcript and labels **≥7:1**; all critical text
   **≥4.5:1**; focus and control boundaries distinguishable. Flag any colour that has never
   been verified as rendered.
4. **Colour-only states.** Status must carry text plus icon, never green/red alone, never
   sound-only or toast-only.
5. **Touch and layout.** Primary ≥80dp height, secondary ≥56dp, spacing ≥8dp, edge margins
   16dp. No icon-only buttons outside OS controls. A+/A− carry screen-reader labels. No
   timed disappearing action, no swipe-only operation. At extreme scale the layout stacks
   and scrolls — content is never shrunk to fit — and Start/Stop stays reachable.
6. **Semantics.** Check for `Modifier.semantics` role/label/`stateDescription`, `heading()`,
   traversal order matching visual hierarchy, no duplicate content descriptions, TalkBack
   reach to transcript / font controls / Stop, status announced once, restrained
   `liveRegion`, **no automatic TTS of partials**, focus restored after rotation and modals,
   no focus trap.
7. **Matrix coverage.** Widths 320 / 360 / 411 / 600dp × portrait and landscape × system
   font 100 / 130 / 200% × in-app 24sp and 64sp. Note which cells have real evidence and
   which do not. Physical Y04 dp, not only an emulator.
8. **Honesty.** No simulated caption labelled as actual; the fixture keeps its
   "MẪU GIAO DIỆN — Không thu âm" banner; no "listening" state when the microphone is
   unavailable or silenced; no LLM rewriting of real speech.
9. **Map to gates** `UX-G01..UX-G08` and, for PoC-04, `P04-01..P04-08`.

## Verification

- Every finding quotes the spec section or line it derives from.
- Contrast claims show the computed ratio, not an impression.
- Matrix cells without evidence are reported as `NOT_TESTED`, never assumed to pass.
- Known fixture debt is distinguished from a regression introduced by the change under
  review.

## Acceptance criteria

- The fail-safe invariant is explicitly confirmed or reported broken.
- Findings carry severity and a spec citation.
- Gate coverage (`UX-G01..G08`) is stated, including untested gates.
- No fix is applied silently — findings are reported; remediation goes through
  `plan-slice`.
- Real-user comprehension evidence (`UX-G08`) is never inferred from code or screenshots.

## Expected evidence

A findings table of `severity | finding | file:line | spec reference | gate`, the computed
contrast ratios, the matrix coverage grid with evidence status per cell, and an explicit
list of gates that cannot be assessed from the artefacts provided.

## Known debt in the current fixture (S-05 scope — report, do not silently fix)

Zero `semantics` / `contentDescription` / `heading` / `stateDescription` / `liveRegion`
anywhere; "A−" uses U+2212 inside the label with no separate accessible label; speaker
identity conveyed by colour, alignment and size with `PresentationPolicy.labelKey()` as the
only non-visual cue; unverified literal hex colours; no dark or high-contrast theme; no
`values-vi` and all Vietnamese copy hard-coded in Kotlin.
