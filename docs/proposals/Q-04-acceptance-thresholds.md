# Q-04 proposal — KPIs, false-shrink denominator, acceptance thresholds, sample sizes

**Status:** **confirmed by the owner 2026-12-20** (`DEC-16`) · **Date:** 2026-12-20 · **Author:** Engineering under delegated
design authority · **Owner action:** one confirmation, or corrections

PoC v1.1 §4.4 already carries threshold *hypotheses* and states "Q-04 owner gate before
release". This proposal promotes them to acceptance thresholds, **adjusted in three places**
where `EV-16`'s measured hardware makes the inherited target unachievable or unsafe. Every
deviation is marked and argued; everything else is adopted as written.

## 1. Accuracy — adopted unchanged

| Metric | Feasibility screen | **Phase A release acceptance** | Change |
|---|---:|---:|---|
| WER-VI | quiet ≤15%, household ≤22% | **quiet ≤8%, household ≤15%** | adopted |
| CER | ≤12% quiet | **≤5% quiet** | adopted |
| Critical exact match | ≥90% | **≥98% numbers/dates · ≥99% negations** | adopted |

**Critical exact match is proposed as the PRIMARY gate, ranked above WER.** For this product a
mis-transcribed `không` inverts the meaning of a sentence, and a wrong number or time defeats
the entire purpose of the caption. A candidate with better WER but worse negation accuracy
must lose. WER is a ranking aid; critical-span accuracy is the product.

## 2. Latency — one deviation

| Metric | Spec release target | **Proposed** | Change |
|---|---:|---:|---|
| First meaningful partial (p95) | ≤1s *if true streaming* | **≤1.5s where genuinely streaming; `N/A` for endpointed engines** | relaxed |
| Final latency (p95) | ≤1.5s | **≤2.5s** | **relaxed — deviation** |
| Coverage | 100% or accepted exception | **100% or accepted exception** | adopted |

**Deviation, argued:** the reference device is a **UNISOC UMS9230H with no NPU and no usable
DSP**, so inference is CPU-only on `arm64-v8a` (`EV-16`). A p95 *final* latency of 1.5 s for a
30M-parameter transducer under household noise is not reachable on that silicon. Adopting it
would create a gate that cannot be passed on the only approved reference device — which
invites either indefinite blockage or quiet goalpost-moving later, both worse than setting an
honest number now. **≤2.5s p95 is proposed as the Phase A release threshold**, with endpoint
length reported alongside so the figure is interpretable. If a later device baseline has an
accelerator, tightening is a separate decision.

## 3. Resource — tightened, because of the measured device

| Metric | Spec release target | **Proposed** | Change |
|---|---:|---:|---|
| Peak app PSS | ≤500MB | **≤350MB at p95 sampled · ≤450MB absolute** | **tightened — deviation** |
| Model + app footprint | ≤200MB | **≤200MB** | adopted |
| RTF (p95, sustained) | ≤0.7 | **≤0.7 target · >1.0 disqualifying** | adopted |
| Soak | ≥120min no crash/ANR | **≥120min** | adopted |
| Battery | ≤15pp/hour | **≤15pp/hour + screen-only control** | adopted |

**Deviation, argued:** `EV-16` measured **3.66 GiB total with only ~1.1 GiB available**. A
500MB resident app is roughly 45% of free memory on a device whose vendor applies aggressive
background management. The realistic failure is not slowness but the **low-memory killer
ending the session mid-conversation** — for a live-captioning assistive app that is a
catastrophic, silent failure. Staying near a third of available memory is the practical
survival threshold, so the budget is tightened rather than inherited.

## 4. Speaker false-shrink denominator — the question's specific ask

Adopted exactly as PoC v1.1 §5 defines it, stated here unambiguously:

```
false_shrink_rate = (true OTHER segments rendered SMALL or HIDDEN) / (ALL true OTHER segments)
```

- **Denominator is all true-OTHER segments** — not just classified ones, not just non-missing ones.
- **`MISSING` is counted and reported separately** as a missed-text indicator and is **never**
  folded into the denominator or the numerator. It is a different defect.
- **UNKNOWN-shrink count must be exactly 0.** Not a rate — a count. Any UNKNOWN rendered small
  or hidden is a direct violation of `DEC-14` and fails the gate outright.

| Metric | Feasibility (exploration only) | **Phase A release acceptance** |
|---|---:|---:|
| False-shrink rate (true OTHER) | <2% | **≤1%** |
| Classification accuracy | ≥80% owner recall | **≥95%** |
| UNKNOWN rendered small/hidden | 0 | **0 (absolute)** |

Report the full true × predicted matrix, owner recall and precision, UNKNOWN coverage, missing
segments, and a Wilson interval **labelled descriptive**, with cluster dependence stated —
repeated family voices are not independent samples. **`0/400` is reported as a denominator,
never as zero risk.**

## 5. Sample sizes — adopted

| Scope | **Proposed minimum** |
|---|---|
| ASR calibration | ≥120 utterances, speaker-disjoint from held-out |
| Speaker calibration | ≥10 owners + non-owners, disjoint from the test group |
| Speaker test | ≥20 enrolled owners × (20 self + ≥20 other) → **≥400 labelled non-owner segments** |
| Accessibility formative | 5–8 target users, varied hearing / vision / digital familiarity |
| Accessibility release | ≥20 participants · ≥95% self-start and comprehension · SUS ≥85 optional, never replacing comprehension |

Calibration and held-out splits are never mixed, and **no speaker appears in both**.

## 6. Device matrix — flagged, expands scope

The Y04 is mandatory for `G0` and a fallback device never substitutes for it. **For release I
propose a minimum of three devices**: the Y04 (UNISOC, 4 GB, API 35), one mid-range
Snapdragon/MediaTek at 4–6 GB, and one `minSdk 29`-era device. One device cannot evidence
behaviour across the ABI, accelerator and memory diversity of the target market, and the Y04
is an unusually constrained part.

**This expands scope and cost, so it is the owner's call, not mine** — it is proposed, not
decided, and it remained undecided when the owner confirmed DEC-16. **Until it is decided,
Phase A release claims are scoped to the Vivo Y04 alone.** If the owner declines, Phase A release claims must be explicitly scoped to the Y04.

## 7. Not in scope

Thresholds here are acceptance criteria, not a schedule. They do not authorise PoC-01, do not
license any model, and do not alter any `AC-xxx` oracle — the oracles already defer to
"ngưỡng PoC được duyệt" (approved PoC thresholds), which this proposal supplies.
