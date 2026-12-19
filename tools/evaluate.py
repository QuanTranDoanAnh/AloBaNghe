#!/usr/bin/env python3
"""Offline, aggregate-only PoC metric evaluator. No audio decoding, no model, no network."""
import argparse
import csv
import json
import math
import unicodedata
from collections import Counter
from pathlib import Path

def normalize(text):
    # Punctuation separates tokens; keep diacritics, digits, symbols and negation.
    text = unicodedata.normalize("NFC", text).casefold()
    text = "".join(" " if unicodedata.category(c).startswith("P") else c for c in text)
    return " ".join(unicodedata.normalize("NFC", text).split())

def distance(a, b):
    prev = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        cur = [i]
        for j, y in enumerate(b, 1):
            cur.append(min(cur[-1] + 1, prev[j] + 1, prev[j-1] + (x != y)))
        prev = cur
    return prev[-1]

def rate(n, d):
    return round(n / d, 6) if d else None

def percentile(values, p):
    if not values:
        return None
    return sorted(values)[math.ceil(len(values) * p) - 1]

def summary(values, expected):
    return {"n": len(values), "expected": expected, "coverage": rate(len(values), expected),
            "p50": percentile(values, .50), "p95": percentile(values, .95)}

def read_csv(path, columns, id_col):
    with open(path, encoding="utf-8-sig", newline="") as f:
        rd = csv.DictReader(f)
        if not rd.fieldnames or len(rd.fieldnames) != len(set(rd.fieldnames)) or not set(columns) <= set(rd.fieldnames):
            raise ValueError(f"{Path(path).name}: missing/duplicate columns (requires {', '.join(columns)})")
        rows = {}
        for line, row in enumerate(rd, 2):
            if None in row or any(row[c] is None for c in columns):
                raise ValueError(f"{Path(path).name}: malformed row {line}")
            ident = row[id_col].strip()
            if not ident or ident in rows:
                raise ValueError(f"{Path(path).name}: blank/duplicate ID at row {line}")
            rows[ident] = row
        if not rows:
            raise ValueError(f"{Path(path).name}: no data rows")
        return rows

def pair(manifest, obs):
    if set(manifest) != set(obs):
        raise ValueError(f"Result coverage mismatch: missing={len(set(manifest)-set(obs))}, extra={len(set(obs)-set(manifest))}")
    return [(manifest[k], obs[k]) for k in manifest]

def num(value, label, *, positive=False, optional=False):
    if optional and not value.strip():
        return None
    try:
        v = float(value)
    except (TypeError, ValueError):
        raise ValueError(f"{label}: invalid number") from None
    if not math.isfinite(v) or v < 0 or (positive and v <= 0):
        raise ValueError(f"{label}: invalid finite {'positive' if positive else 'nonnegative'} value")
    return v

ASR_M = ("case_id","split","speaker_id","region","condition","kind","reference","duration_ms")
ASR_O = ("case_id","status","hypothesis","latency_mode","first_partial_ms","final_ms","infer_ms")
SPEAKER_M = ("segment_id","truth")
SPEAKER_O = ("segment_id","predicted","display")

def asr_evaluate(manifest_path, obs_path):
    pairs = pair(read_csv(manifest_path, ASR_M, "case_id"), read_csv(obs_path, ASR_O, "case_id"))
    splits = {m["split"] for m, _ in pairs}
    modes = {o["latency_mode"] for _, o in pairs}
    if len(splits) != 1 or not splits <= {"discovery","calibration","heldout","release"}:
        raise ValueError("Use exactly one valid split per evaluation")
    if len(modes) != 1 or not modes <= {"STREAMING","ENDPOINTED"}:
        raise ValueError("Use exactly one valid latency mode per evaluation")
    mode = next(iter(modes))
    rows = []
    for m, o in pairs:
        if m["kind"] not in {"speech","silence"} or o["status"] not in {"OK","FAIL"}:
            raise ValueError("Invalid kind or status")
        if not all(m[k].strip() for k in ("speaker_id","region","condition")):
            raise ValueError("Empty grouping field")
        duration = num(m["duration_ms"], "duration_ms", positive=True)
        ref, hyp = normalize(m["reference"]), normalize(o["hypothesis"])
        speech = m["kind"] == "speech"
        if speech != bool(ref):
            raise ValueError("Speech must have reference; silence must not")
        if m["kind"] == "silence" and m["reference"].strip():
            raise ValueError("Silence reference must be empty")
        times = [num(o[k], k, optional=True) for k in ("first_partial_ms","final_ms","infer_ms")]
        first, final, infer = times
        # An unsuccessful inference cannot masquerade as a valid blank utterance.
        if o["status"] == "FAIL":
            if o["hypothesis"].strip() or any(t is not None for t in times):
                raise ValueError("FAIL requires empty hypothesis/timings; preserve raw failure elsewhere")
        elif speech and not hyp:
            raise ValueError("OK speech needs meaningful final; use FAIL for empty recognition")
        if mode == "ENDPOINTED" and first is not None:
            raise ValueError("Endpointed mode cannot report true streaming first partial")
        # first from onset; final from offset. If both recorded, final absolute cannot precede partial.
        if speech and first is not None and final is not None and first > duration + final:
            raise ValueError("First partial after final (check monotonic clocks/duration)")
        rows.append({"speech": speech, "ok": o["status"]=="OK", "ref": ref,
                     "hyp": hyp, "duration": duration, "first": first, "final": final, "infer": infer,
                     "region": m["region"], "condition": m["condition"]})
    def agg(rr):
        speech = [r for r in rr if r["speech"]]
        silence = [r for r in rr if not r["speech"]]
        tok = sum(len(r["ref"].split()) for r in speech)
        chars = sum(len(r["ref"].replace(" ","")) for r in speech)
        ewords = sum(distance(r["ref"].split(),r["hyp"].split()) for r in speech)
        echars = sum(distance(r["ref"].replace(" ",""),r["hyp"].replace(" ","")) for r in speech)
        false = sum(bool(r["hyp"]) for r in silence)
        hours = sum(r["duration"] for r in silence) / 3600000
        expected = len(speech)
        first = [r["first"] for r in speech if r["first"] is not None]
        final = [r["final"] for r in speech if r["final"] is not None]
        rtf = [r["infer"]/r["duration"] for r in speech if r["infer"] is not None]
        return {"speech_cases": expected, "speech_ok": sum(r["ok"] for r in speech),
                "speech_fail": sum(not r["ok"] for r in speech),
                "speech_coverage": rate(sum(r["ok"] for r in speech), expected),
                "word_edits": ewords, "reference_tokens": tok, "wer_vi": rate(ewords,tok),
                "char_edits": echars, "reference_chars": chars, "cer": rate(echars,chars),
                "first_partial_ms": None if mode=="ENDPOINTED" else summary(first,expected),
                "final_latency_ms": summary(final,expected), "rtf": summary(rtf,expected),
                "silence_cases": len(silence), "silence_fail": sum(not r["ok"] for r in silence),
                "silence_hours": hours, "silence_false_text_clip_count": false,
                "silence_false_text_clips_per_hour": rate(false,hours)}
    return {"format":"alobanghe.asr.metrics.v1", "split": next(iter(splits)),
            "latency_mode": mode, "n_cases": len(rows), "aggregate": agg(rows),
            "by_condition": {k:agg([r for r in rows if r["condition"]==k]) for k in sorted({r["condition"] for r in rows})},
            "by_region": {k:agg([r for r in rows if r["region"]==k]) for k in sorted({r["region"] for r in rows})},
            "limits":"Fractions, not percentages; silence is clips with false text, not utterance event rate. No inference/device/license/threshold validation. Real evidence must include provenance."}

def speaker_evaluate(manifest_path, obs_path):
    pairs = pair(read_csv(manifest_path,SPEAKER_M,"segment_id"),read_csv(obs_path,SPEAKER_O,"segment_id"))
    roles=("OWNER","OTHER","UNKNOWN")
    matrix={r:{c:0 for c in roles} for r in roles}
    shrinks=unknown_shrinks=missing=other_missing=policy_mismatch=hidden=0
    for m,o in pairs:
        truth,pred,display=m["truth"],o["predicted"],o["display"]
        if truth not in roles or pred not in roles or display not in {"LARGE","SMALL","HIDDEN","MISSING"}:
            raise ValueError("Invalid truth/predicted/display")
        matrix[truth][pred]+=1
        shrinks += truth=="OTHER" and display in {"SMALL","HIDDEN"}
        unknown_shrinks += truth=="UNKNOWN" and display in {"SMALL","HIDDEN"}
        policy_mismatch += pred != "OWNER" and display in {"SMALL","HIDDEN"}
        missing += display=="MISSING"
        other_missing += truth=="OTHER" and display=="MISSING"
        hidden += display=="HIDDEN"
    n=len(pairs)
    owner_n=sum(matrix["OWNER"].values())
    other_n=sum(matrix["OTHER"].values())
    unknown_n=sum(matrix["UNKNOWN"].values())
    owner_pred=sum(matrix[r]["OWNER"] for r in roles)
    # Wilson descriptive interval; clustered segments and sampling limit inference.
    wilson=None
    if other_n:
        p=shrinks/other_n; z=1.96
        den=1+z*z/other_n; ctr=(p+z*z/(2*other_n))/den
        rad=z*math.sqrt(p*(1-p)/other_n+z*z/(4*other_n*other_n))/den
        wilson=[round(max(0,ctr-rad),6),round(min(1,ctr+rad),6)]
    return {"format":"alobanghe.speaker.metrics.v1","n_segments":n,"matrix":matrix,
            "classification_accuracy":rate(sum(matrix[r][r] for r in roles),n),
            "owner_precision":rate(matrix["OWNER"]["OWNER"],owner_pred),
            "owner_recall":rate(matrix["OWNER"]["OWNER"],owner_n),
            "predicted_unknown_rate":rate(sum(matrix[r]["UNKNOWN"] for r in roles),n),
            "other_false_shrink":shrinks,"true_other_n":other_n,
            "other_false_shrink_rate":rate(shrinks,other_n), "descriptive_wilson_95":wilson,
            "truth_unknown_shrink":unknown_shrinks, "true_unknown_n":unknown_n,
            "predicted_nonowner_shrink_policy_violations":policy_mismatch,
            "hidden_any":hidden,"missing_any":missing,"other_missing":other_missing,
            "limits":"Fractions not percentages. Missing is separate failure signal; interval descriptive, correlated segments/representativeness not established. Does not prove model or device gate."}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("kind", choices=["asr","speaker"])
    p.add_argument("--manifest",required=True,type=Path)
    p.add_argument("--observations",required=True,type=Path)
    p.add_argument("--out",type=Path,required=True)
    args=p.parse_args()
    try:
        metrics=(asr_evaluate if args.kind=="asr" else speaker_evaluate)(args.manifest,args.observations)
        # Explicitly distinguish generated fixture-based metrics from unverified run observations.
        metrics["evidence_class"]="SYNTHETIC_FIXTURE" if "synthetic" in args.manifest.parts or "synthetic" in args.observations.parts else "UNATTESTED_INPUT"
        if args.out.resolve() in {args.manifest.resolve(),args.observations.resolve()}:
            raise ValueError("Output cannot overwrite input")
        args.out.parent.mkdir(parents=True,exist_ok=True)
        args.out.write_text(json.dumps(metrics,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        print(f"Scored {args.kind}: {args.out} ({metrics['evidence_class']}); not a device PASS")
    except (OSError,ValueError) as exc:
        p.exit(2,f"INVALID/BLOCKED: {exc}\n")
if __name__=="__main__":
    main()
