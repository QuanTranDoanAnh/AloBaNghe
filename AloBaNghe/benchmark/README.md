# PoC benchmark resources
- prompt_catalog_vi.csv: fictional scripted prompts, not real recordings.
- model_candidates.json: candidate discovery references and rights gate, **not downloaded models**.
- templates/: headers and NOT_TESTED call rows, fill using actual consented run data in evidence/private; do not commit private inputs.
- synthetic/: fictional result rows, deliberately includes ASR failure and speaker shrink; only validate arithmetic. Do not call this actual Vietnamese recognition accuracy or phone performance.
  
Example from repository root:
```sh
python tools/evaluate.py asr --manifest benchmark/synthetic/asr_manifest.csv --observations benchmark/synthetic/asr_observations.csv --out evidence/private/synthetic_asr_metrics.json
python tools/evaluate.py speaker --manifest benchmark/synthetic/speaker_manifest.csv --observations benchmark/synthetic/speaker_observations.csv --out evidence/private/synthetic_speaker_metrics.json
```
Output fractions (0.15 = 15%), nearest-rank p50/p95, micro token (Vietnamese syllable-like) WER, CER; failure counted as deletion with explicit coverage. Blank latency means missing; partial null for endpointed. Silence metric reports clips with nonempty text/hour (not multiple ASR text events per clip; record actual event rate on soak separately). Speaker ground-truth vs observed display is independent; report missing separately. No model quality decision is inferred from synthetic input.
