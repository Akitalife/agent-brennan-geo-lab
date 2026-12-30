"""Aggregate public human-majority annotations only; no source material or model outputs republished."""
import csv,json,hashlib
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).resolve().parent
result={"schema":"geo-ais-external-attribution-reference-v1","dataset":"Google Research AIS","revision":"d3c826d0ab3323fb6f0e17e4414abde98f91bb06","license":"CC BY 4.0","method":"Separate tasks, exclude flagged and uninterpretable outputs from conditional attribution denominator; count human majority annotations as released. No individual outputs or source text. Not our GEO engine and not a representative current search sample.","tasks":{}}
for name in ["ann_qrecc.csv","ann_wow.csv"]:
 p=ROOT/name
 rows=list(csv.DictReader(p.open(encoding="utf-8-sig",newline="")))
 flags=Counter(r["Flagged"] for r in rows)
 unflagged=[r for r in rows if r["Flagged"]=="0"]
 assert all(r["INT"] in ("0","1") for r in unflagged)
 interpretable=[r for r in unflagged if r["INT"]=="1"]
 assert all(r["INT & AIS"] in ("0","1") for r in interpretable)
 supported=sum(r["INT & AIS"]=="1" for r in interpretable)
 majority=Counter(r["# agree (AIS)"] for r in interpretable)
 result["tasks"][name]={"sha256":hashlib.sha256(p.read_bytes()).hexdigest(),"rows":len(rows),"flag_counts":dict(flags),"unflagged":len(unflagged),"uninterpretable":len(unflagged)-len(interpretable),"attribution_denominator":len(interpretable),"attributed":supported,"not_attributed":len(interpretable)-supported,"attribution_fraction":round(supported/len(interpretable),6) if interpretable else None,"majority_agreement_counts":dict(majority),"kappa":None,"kappa_reason":"Individual ratings unavailable in this release; majority counts do not establish Cohen's kappa."}
print(json.dumps(result,indent=2))
