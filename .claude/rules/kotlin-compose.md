# Kotlin and Jetpack Compose

Native Kotlin + Compose, single module (`DEC-12` confirmed, superseding `DEC-11`; `ADR-01`). Match the style of
`app/src/main/java/vn/alobanghe/poc/` — it is small and deliberate.

## Text sizing

- **Always `.sp` for text.** Never `px`, never a hard-coded `dp` for type. System font
  scaling must apply on top of the in-app size control.
- Set `lineHeight` explicitly, ~1.35–1.5× the font size (the fixture uses `1.4f`).
- The `other > owner` invariant is enforced in code, not left to the caller — see
  `TextSizes.fromOther` and `PresentationPolicy`. Numeric values live in
  `.claude/rules/accessibility.md`.

## State

- Hoist state; keep composables stateless where practical.
- Use `rememberSaveable` for anything that must survive rotation and process death — the
  fixture does this for both `viewing` and `preferred`.
- `LazyColumn` items always take a stable `key` (`key = { it.id }`).
- Prefer `mutableIntStateOf` / `mutableStateOf` with explicit types over inference when the
  primitive specialisation matters.

## Layering

- Presentation **policy** lives in `core/` as pure Kotlin — no Android imports, no
  framework types — so it is unit-testable on the host. `PresentationPolicy` is the model:
  an `object` of pure functions over a `data class`.
- Keep the fixture's honesty annotations. `PresentationPolicy.kt` carries
  `/** Fixture policy. Classifier and thresholds are NOT implemented or calibrated. */` —
  do not delete that comment while the statement is still true.
- Adapters (audio source, ASR engine, speaker classifier) sit behind interfaces; see
  `.claude/rules/architecture.md`.

## Concurrency

- Structured concurrency only. No `GlobalScope`. Scope work to the composable, the
  ViewModel, or the session.
- Cancellation must propagate and release native resources. No unbounded queue, ever —
  audio buffers are bounded by design.
- Never log audio, transcript text, or embeddings.

## Strings and theming

- **New user-facing copy goes in `app/src/main/res/values/strings.xml`**, not inline in Kotlin.
  Resolved in S-05a: all Vietnamese copy now lives in `strings.xml`, and `core/` no longer
  carries user-facing text — `PresentationPolicy.labelKey()` returns a `SpeakerLabel` enum
  that the UI maps to a string resource. There is deliberately **no `values-vi/`**: Phase A
  is Vietnamese-only, so Vietnamese is the default resource set and a parallel `values-vi/`
  would duplicate every string for no behavioural gain.
- Prefer design tokens over new literal hex. The fixture's colours are proposals that have
  **not** been contrast-verified as rendered; adding more raw hex increases the debt.
  Token names are in spec 03 §3.2.
- Respect dark and high-contrast themes. The fixture currently hard-codes
  `lightColorScheme` and the platform theme — also S-05 debt.

## Testing

- JUnit 4 (`junit:junit:4.13.2`) is the **only** configured test library. There is no
  `androidTest` source set, no Compose UI test, no Espresso, no Robolectric. Adding any of
  them is a build-configuration change and needs a decision.
- Test policy functions exhaustively over their input range, as `PresentationPolicyTest`
  does (`for (preferred in -20..100)`), rather than at one happy value.
- See `.claude/rules/testing.md` before writing or running anything.

## Build scripts

- Kotlin DSL (`.kts`). Versions come from `gradle/libs.versions.toml` via `libs.*` aliases
  — never a literal version inside a build script.
- Do not add `buildTypes`, `proguardFiles`, `testOptions`, `lint {}`, `signingConfigs`, or
  a `testInstrumentationRunner` opportunistically; each belongs to a specific slice.
