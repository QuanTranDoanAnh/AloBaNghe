# Accessibility

Source: `docs/AloBaNghe_03_Accessibility_and_UI_UX_Design_Specification_v1.0.md`
(§3 tokens, §5 semantics, §6 gates) and `docs/AloBaNghe_05_Technology_PoC_Specification_v1.1.md` §5–6.

**Accessibility is a release blocker** (`REQ-003`, `REQ-017`; product principle 1). A UI
change that regresses any gate below is not shippable regardless of other merit.

## The fail-safe invariant — the single most repeated rule

**`OTHER` and `UNKNOWN` always render large, and are never hidden, greyed, or shrunk.**

`OWNER` may render smaller **only** when the segment is final *and* carries calibrated,
sufficient-confidence evidence. Partials are always large. No profile → `UNKNOWN` → large.

In code: `PresentationPolicy.isSecondary(segment)` is
`role == OWNER && isFinal && reliableOwnerEvidence`. Any change to that expression changes
`REQ-004`, `REQ-005`, `REQ-007` and `REQ-018` and needs owner approval.

Stated in `REQ-004/005/007/018` + `AC-004/005/007/018`, principle 4, `UC-03`, `UX-G02`,
the PoC-02 UI policy table, and `AGENTS.md`. It is covered by
`PresentationPolicyTest.otherAndUnknownNeverShrinkEvenWithInconsistentEvidence`.

## Typography tokens (spec 03 §3.1)

| Token | Default | Range | Applies to |
|---|---|---|---|
| `text.other` | **32sp** | 24–64sp | `OTHER` and `UNKNOWN` — primary |
| `text.owner` | **22sp** | 20–48sp | `OWNER_CONFIRMED` — secondary |
| `text.primaryAction` | 24sp | system scaling | Start / Stop |
| `text.secondaryAction` | 20sp | system scaling | Settings, A+ / A− |
| `text.status` | 18sp | system scaling | state, source, speaker label |
| `text.help` | 18sp | system scaling | hints, errors |

Enforcement: `owner = min(preferenceOwner, other − 4sp)`, floor **20sp**; at `other = 24sp`,
`owner = 20sp`. Other is strictly greater than owner whenever both are displayed.

Roboto / Noto Sans with Vietnamese glyph coverage. Medium/Semibold for other, Regular for
owner. No decorative, script, or narrow-condensed faces. No all-caps body text. **No
ellipsis on transcript text** — wrap naturally.

## Contrast (spec 03 §3.2)

- **≥7:1** for transcript text and labels.
- **≥4.5:1** for all critical text.
- Focus and control boundaries must be visually distinguishable.
- Compute ratios from the **actually rendered** colours, not from a hex list on paper.
- **Never color-only.** Status needs text plus icon ("Đang nghe", "Đã dừng nghe") — never
  just green/red. No sound-only or toast-only status.

## Touch and layout (spec 03 §3.3)

- Primary action **≥80dp** height (grow for wrapped text); secondary **≥56dp**.
- Minimum spacing 8dp; edge margins 16dp.
- Full-width large buttons; no icon-only buttons except OS controls.
- A+ / A− must carry screen-reader labels "Chữ lớn hơn" / "Chữ nhỏ hơn".
- Vertical scroll; the main action stays reachable one-handed at the bottom.
- No timed disappearing actions. No swipe-only operations.
- At extreme scale or landscape: stack and scroll, **adapt the layout — never shrink the
  content** to make it fit. Start/Stop must remain reachable.

## Screen-reader semantics (spec 03 §5)

- Compose `semantics`: role, label, `stateDescription`. Merge where it helps. Traversal
  order follows the visual hierarchy. Avoid duplicate icon content descriptions.
- TalkBack must reach the transcript, the font controls, and Stop.
- Announce status changes **once**. **Never auto-read every transcript partial via TTS** —
  it is a privacy leak, it feeds back into the microphone, and it is disruptive.
- Test `LiveRegion` behaviour to avoid constant announcements.
- All controls keyboard- and switch-accessible. Focus restored after modal and rotation; no
  focus trap.
- Respect dark, high contrast, and system font scaling. No animation is essential to
  comprehension. Button labels stay visible at 200% scaling.

## Test matrix

Widths **320 / 360 / 411 / 600dp** × **portrait and landscape** × system font
**100 / 130 / 200%** × in-app **24sp min and 64sp max**. RTL is not required. Verify
Vietnamese glyph shaping. Test on the physical Y04 at its actual dp, not only an emulator.

## Acceptance gates (spec 03 §6)

| Gate | Success | Evidence |
|---|---|---|
| `UX-G01` | One-tap start from Home after setup; Stop reachable in viewport | consented screen recording / test logs |
| `UX-G02` | `OTHER`/`UNKNOWN` ≥ owner in priority, strictly larger when distinguishable; ambiguous always large | fixture + screenshot test |
| `UX-G03` | Full width × orientation × font-scale matrix | no clipping or obscured action; screenshot matrix |
| `UX-G04` | Contrast targets and touch bounds | calculated ratios + screenshot / accessibility audit |
| `UX-G05` | TalkBack and switch/manual navigation | all critical actions reachable, states announced, no duplicate reading loop |
| `UX-G06` | History scroll/resume, rotation, reconnect | no forced jump, no duplicate final |
| `UX-G07` | Error / revoke / model missing / unsupported | truthful state and a clear next action |
| `UX-G08` | Real target users understand the transcript and self-operate | observed task completion, comprehension, interviews |

Usability research: formative 5–8 participants with varied hearing, vision and digital
familiarity, then acceptance with ≥20 proposed. Consent required; **no medical claims**; no
diagnosis or medical identifiers collected. A family helper assists with initial setup
only, never during independent tasks. Ask "What did the other person mean?" — not
satisfaction. **Do not assume standard font sizes work without testing.**

## Honesty

- **No simulated caption may be labelled as actual.** The fixture must keep its
  "MẪU GIAO DIỆN — Không thu âm" banner.
- Never show a "listening" state when audio input is unavailable or the microphone is
  silenced.
- No automatic TTS, and no LLM rewriting of real speech.
- A screenshot alone never establishes effectiveness.

## Fixture status after S-05a

**Addressed in S-05a** (implementation only — not owner-accepted, and no UX gate has passed):
`semantics` with `heading()`, `contentDescription` and `stateDescription` is in place; each
caption is one merged node reading "speaker: words", so identity is carried in **text**, not
only colour, alignment and size; A+ / A− carry the spec's required labels "Chữ lớn hơn" /
"Chữ nhỏ hơn" and announce the resulting size as state; copy is in `strings.xml`; the palette
is a token set in `ui/theme/` with light **and** dark/high-contrast schemes, and
`tools/contrast_check.py` asserts every pair (16/16 pass, worst 6.47:1 against a 4.5:1 target).

**Still open — do not describe any of these as done:**

- **No `UX-G01..G08` gate has been evaluated.** Token-level contrast passing is *not* `UX-G04`;
  it checks hex values, not rendered pixels.
- **No TalkBack run, no switch-access run** — `UX-G05` is `NOT_TESTED`. The semantics code is
  written but unexercised by a screen reader.
- **No screenshot matrix.** Widths 320/360/411/600dp × orientation × 100/130/200% is unrun.
- **No real-user evidence** (`UX-G08`, `AC-003`, `AC-017`) — that is S-05b and needs consented
  participants.
- No `androidTest` source set, so none of the above is asserted by an automated test.
- `values-vi/` deliberately absent: Vietnamese is the default resource set in Phase A.
