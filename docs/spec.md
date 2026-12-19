# Current functional specification view (Phase A)
See original `AloBaNghe_02_Product_Functional_Specification_v1.0.md` for detailed flows and `requirements.json` as canonical status, ID and oracle. See intent.md and DEC-08/09 for current scope.

| Release | Requirements | Decision |
|---|---|---|
| A / direct | REQ-001..005 (confirmed), REQ-007..012, REQ-015..018 (proposed) | Develop direct PoC then MVP; thresholds and privacy/enrollment design to review |
| B / external call | REQ-006 (confirmed intent), REQ-013..014 (proposed) | Deferred from A; PoC-03 independent gate |
| Later | REQ-019/020 deferred | No TTS/own calls in A |

Release A screen priority: setup/ready/active/stopped/error with a single large start/stop action, other/unknown large, owner relatively smaller, scroll and text-size adjustment. Hide the call action in Phase A UI rather than claim integration. Historical SCR-04/05 remain Phase B. Actual UI should only mark listening if audio input available. Foreground-only initial design; no background capture, audio file persistence or automatic cloud fallback.

Repository starter has a **non-listening sample conversation**; no mic/Internet permission, model, enrollment or real caption event. No behavioral requirement is accepted by that fixture. AC-001..020 retained; detailed PoC tests are supplementary evidence scenarios, not substitute acceptance. 
