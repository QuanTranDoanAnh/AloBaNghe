#!/usr/bin/env python3
"""Structural checks for repository baseline and phased decisions (not product acceptance)."""
import json, re, sys, xml.etree.ElementTree as ET
from pathlib import Path
root=Path(__file__).resolve().parent.parent
docs=root/"docs"
err=[]
def load(n): return json.loads((docs/n).read_text(encoding="utf-8"))
def chk(cond,msg):
    if not cond: err.append(msg)
def idx(seq,name):
    ids=[x["id"] for x in seq]
    chk(len(set(ids))==len(ids),f"duplicate {name} IDs")
    return {x["id"]:x for x in seq}
sources=idx(load("sources/index.json"),"source"); ev=idx(load("evidence.json"),"evidence")
de=idx(load("decisions.json"),"decision"); q=idx(load("questions.json"),"question")
req=idx(load("requirements.json"),"requirement"); sl=idx(load("slices.json"),"slice")
orig=idx(load("archive/v1.0/requirements.json"),"original requirement")
# Owner-authorized status promotions from the v1.0 archive baseline: id -> (from, to).
# ACCEPTANCE ORACLES REMAIN IMMUTABLE UNCONDITIONALLY - only the status half is promotable,
# and only by a transition recorded here. Everything not listed stays pinned to the archive.
PROMOTED={"REQ-017":("proposed","confirmed")}  # owner 2026-12-20, CHG-14 (S-05 design basis)
for key,old in orig.items():
    chk(key in req,f"Missing historical requirement {key}")
    if key in req:
        chk(req[key]["acceptance"]==old["acceptance"],f"Unexpected change to historical oracle {key}")
        allowed=PROMOTED.get(key)
        chk(req[key]["status"]==old["status"] or (allowed is not None and (old["status"],req[key]["status"])==allowed),
            f"Unexpected change to historical status {key}")
for key,v in sources.items(): chk((root/v["path"]).is_file(),f"Missing source {key}")
for key,v in ev.items(): chk(v["source_id"] in sources,f"Broken evidence source {key}")
for key,r in req.items():
    chk(set(r["evidence_ids"])<=set(ev) and set(r["decision_ids"])<=set(de) and bool(r["acceptance"]),f"Bad requirement basis/oracle {key}")
for key,v in q.items(): chk(set(v["requirement_ids"])<=set(req),f"Bad question ref {key}")
for key,x in sl.items():
    chk(set(x["requirement_ids"])<=set(req) and set(x["question_ids"])<=set(q) and set(x["depends_on"])<=set(sl),f"Bad slice dependency/ref {key}")
    for p in x["context_paths"]: chk((root/p).is_file(),f"Missing context {p}")
cfg=json.loads((root/".startup/config.json").read_text())
for key,x in sl.items(): chk(set(x["checks"])<=set(cfg["verification_commands"]),f"Undefined checks {key}")
def walk(k,seen):
    if k in seen: err.append("Slice dependency cycle "+k); return
    for b in sl[k]["depends_on"]:
        if b in sl: walk(b,seen|{k})
for k in sl: walk(k,set())
def deps(k):
    found=set()
    def visit(x):
        for b in sl[x]["depends_on"]:
            if b in sl and b not in found: found.add(b);visit(b)
    visit(k);return found
chk(req["REQ-006"]["status"]=="confirmed" and req["REQ-006"]["release"]=="B","Call intent lost")
chk(not {"S-04","S-08","S-10"} & deps("S-09"),"Call slice blocks Phase A release")
chk("REQ-006" not in sl["S-09"]["requirement_ids"],"Call intent in Phase A release")
# DEC-09 superseded by DEC-13 on owner instruction 2026-12-20 (CHG-08). The guard protects the OWNER
# DEVICE DECISION, which DEC-13 restates and keeps in force; it is moved, not dropped. DEC-09 is pinned
# to "superseded" so it cannot be silently reinstated or deleted, and DEC-13 must stay confirmed so the
# Phase A reference device is never left without a confirmed decision.
chk(de["DEC-08"]["status"]==de["DEC-13"]["status"]=="confirmed","Owner decision missing")
chk(de.get("DEC-09",{}).get("status")=="superseded" and de.get("DEC-13",{}).get("supersedes")=="DEC-09","Device supersession broken")
# Q-08 resolved by owner decision 2026-12-20 on EV-16 evidence (CHG-07). Guard retained, direction
# flipped: it now prevents Q-08 being silently REOPENED, as it previously prevented premature closure.
chk(q["Q-01"]["status"]==q["Q-02"]["status"]==q["Q-08"]["status"]=="resolved","Scope/device decision mismatch")
manifest=ET.parse(root/"app/src/main/AndroidManifest.xml").getroot()
# Invariant 7 is UNCHANGED: src/main stays at zero permissions and zero services, so every
# RELEASE build carries no device capability. The ASR-A0 probe did NOT relax this (DEC-19).
chk(not manifest.findall("uses-permission"),"Fixture unexpectedly requests permissions")
chk(not manifest.findall(".//service"),"Fixture contains unexpected service")
# Invariant 12 (DEC-19, CHG-17): the DEBUG-only manifest may declare EXACTLY RECORD_AUDIO and
# nothing else, because android.speech.SpeechRecognizer requires it at class level. This is an
# allow-list, not a relaxation: any additional permission, or any service, still fails. The
# debug manifest is optional -- absent is fine; present-but-wider is not.
ANDROID_NAME="{http://schemas.android.com/apk/res/android}name"
dbg=root/"app/src/debug/AndroidManifest.xml"
if dbg.exists():
    d=ET.parse(dbg).getroot()
    perms={e.attrib.get(ANDROID_NAME) for e in d.findall("uses-permission")}
    chk(perms<={"android.permission.RECORD_AUDIO"},
        f"Debug manifest declares unauthorized permissions: {sorted(perms-{'android.permission.RECORD_AUDIO'})}")
    chk(not d.findall(".//service"),"Debug manifest contains unexpected service")
models=json.loads((root/"benchmark/model_candidates.json").read_text())
chk(any(x["id"]=="ASR-X1" and x["status"]=="EXCLUDED_PENDING_RIGHTS" for x in models["candidates"]),"Restricted model gate missing")
files=list(docs.glob("AloBaNghe_*.md"))
chk(len(files)==5,"Expected original four specs plus detailed PoC")
for p in files:
    t=p.read_text(encoding="utf-8")
    for rid in re.findall(r"REQ-\d{3}",t): chk(rid in req,f"Unknown requirement {rid} in {p.name}")
    chk(t.count("```")%2==0,f"Unbalanced fenced block {p.name}")
print(f"Specs={len(files)}, requirements={len(req)}, decisions={len(de)}, evidence={len(ev)}, questions={len(q)}, slices={len(sl)}")
print(f"Open P0 questions={sum(v['status']=='open' and v['priority']=='P0' for v in q.values())}; Phase A call dependency: none")
print("STRUCTURAL VALIDATION:", "FAIL" if err else "PASS")
for e in err: print("ERROR:",e)
print("NOT VERIFIED: Android compilation/install, actual Vivo device, ASR, speaker, call compatibility, accessibility user tests, product acceptance.")
sys.exit(bool(err))
