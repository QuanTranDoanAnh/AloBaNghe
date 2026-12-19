# Codex kickoff — AloBaNghe (direct-first)

Open this extracted repo folder in VS Code/Android Studio or local Codex CLI. Do not open a different project or the generic skill repository. If the independently versioned startup-engineering skill is installed locally, invoke $startup-engineering. Otherwise AGENTS.md and this file give the same project guardrails; install toolkit separately if desired. No external service, remote Git or cloud audio upload needed.

## First prompt (copy to Codex)
```text
You are the Android technical lead and accessibility engineer for AloBaNghe.
Read AGENTS.md, .startup/config.json, .startup/state.json, docs/intent.md,
docs/spec.md, docs/architecture.md, docs/decisions.json, docs/questions.json,
docs/requirements.json, docs/slices.json and the detailed PoC v1.1 spec.
The owner explicitly approved phased delivery (direct listening first) and
Vivo Y04 reported Funtouch OS 15. Do not assume actual Android/API/ABI.
Current repo is a non-listening Compose fixture and host benchmark tools, not an app MVP.

Work on S-00 only. Inspect git status and tooling; execute host unit tests and
structural validation. If SDK/Gradle/JDK17 missing, report BLOCKED and give
manual setup steps rather than silently installing or pretending to build.
Generate a real pinned Gradle wrapper only with authorized trusted tooling.
When I explicitly allow and connect the physical phone, use the read-only
ADB device probe, compile/lint/test/install debug fixture, then request a
manual launch/visual review. Keep all real profiles/participant/audio private.
Report actual output/checks, not predictions. Resolve Q-08 with evidence only.
If unavailable, keep device gate BLOCKED. Do not build capture/enrollment
features yet; ask me Q-03/Q-04/Q-05 before advancing affected slices.
Maintain IDs and acceptance oracles. No remote call audio capture, Accessibility
API bypass, cloud fallback, or model with unverified license. ASR-X1 excluded.
Do not mark a slice accepted, ship, push or upload private voice data.
Update .startup/state.json with evidence, blocker and next step.
```

## Verification loop
- Use `python tools/validate_repo.py` and `python -m unittest discover -s tests -v`.
- Real Android check: `python tools/android_check.py` once configured. No dummy green Android check.
- If toolkit installed: find skill-root/scripts/toolkit.py (not part of repo), run
  from repo root: `python <toolkit.py> lint --project . --slice S-00 --ready`,
  `python <toolkit.py> context --project . --slice S-00`,
  `python <toolkit.py> verify --project . --slice S-00` **only when prerequisites/permission and actual device are available**.
  CLI requires --project; check `--help` after toolkit upgrades. Python config uses "python" in PATH. 
- For later slices set actual meaningful commands (evaluator scoring evidence and Android integration tests) in .startup/config.json and do readiness lint first; planned commands not proof. Save command evidence in .startup/runs and owner acceptance separately. Max 3 bounded repairs; no test weakening. 
- S-02/S-03/S-05 are independent discovery tracks gated by device and relevant decisions; S-06 is first real vertical slice. Phase B call compatibility not a Phase A blocker.
