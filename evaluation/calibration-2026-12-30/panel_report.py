"""Validate an eligible private-coded ledger and report only aggregate cohort observations.
No external requests; never includes personal data, source text, answer text or artifact references in output.
"""
import csv,json,datetime,hashlib,sys
from pathlib import Path
from collections import defaultdict,Counter
ROOT=Path(__file__).resolve().parent
def report(manifest, rows):
    qs=manifest["queries"]
    assert manifest["frozenQueriesSHA256"]==hashlib.sha256(json.dumps(qs,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()
    expected={(f"W{wave}-{sidx+1}-{q['queryId']}"):(wave,surface,q) for wave in range(1,manifest["plannedWaves"]+1) for sidx,surface in enumerate(manifest["surfaces"]) for q in qs}
    seen=set();out=defaultdict(lambda:{"planned":0,"status":Counter(),"citation_yes":0,"citation_no":0,"mention_yes":0,"mention_no":0,"candidate_exposed":0,"candidate_not_exposed":0})
    for r in rows:
        rid=r["run_id"]
        if rid not in expected or rid in seen:raise ValueError("Unexpected/duplicate run ID")
        seen.add(rid);w,s,q=expected[rid]
        for k in ("queryId","groupId","partition","cohort","question","targetName","targetDomain","referenceURL"):
            if r[k]!=str(q[k]):raise ValueError("Frozen query fields changed")
        if r["surface"]!=s or int(r["wave"])!=w:raise ValueError("Surface/wave changed")
        status=r["status"];allowed={"NOT_RUN","CENSORED","UNMEASURED","CAPTURED"}
        if status not in allowed:raise ValueError("Unknown status")
        g=out[(q["partition"],q["cohort"],s,w)];g["planned"]+=1;g["status"][status]+=1
        if status!="CAPTURED":continue
        if r["rights_status"]!="ELIGIBLE" or r["fresh_session_confirmed"]!="YES" or r["region_confirmed"]!="UK" or not r["capture_artifact_ref"] or not r["model_snapshot"] or not r["retriever_snapshot"]:
            raise ValueError("Capture does not meet permission or matched-session provenance contract; use UNMEASURED")
        t=datetime.datetime.fromisoformat(r["captured_at_utc"].replace("Z","+00:00"))
        if t.tzinfo is None or t<datetime.datetime.fromisoformat(manifest["frozenAt"]):raise ValueError("Capture timestamp predates manifest or lacks zone")
        c=r["target_url_cited"];m=r["target_mentioned"]
        for value in (c,m,r["candidate_sources_exposed"]):
            if value not in ("YES","NO","UNMEASURED"):raise ValueError("Invalid/blank capture outcome")
        if c in ("YES","NO"):
            if r["independent_source_review_confirmed"]!="YES" or not r["target_citation_evidence_ref"]:raise ValueError("Citation measurement lacks review/reference")
            if c=="NO" and r["source_capture_complete"]!="YES":raise ValueError("Cannot infer non-citation from incomplete sources")
            g["citation_yes" if c=="YES" else "citation_no"]+=1
        if m in ("YES","NO"):
            if r["independent_mention_review_confirmed"]!="YES":raise ValueError("Mention needs independent answer review")
            g["mention_yes" if m=="YES" else "mention_no"]+=1
        if r["candidate_sources_exposed"] in ("YES","NO"):g["candidate_exposed" if r["candidate_sources_exposed"]=="YES" else "candidate_not_exposed"]+=1
    if seen!=set(expected):raise ValueError("Missing planned run records")
    groups=[]
    for (partition,cohort,surface,wave),g in sorted(out.items()):
        n=g["planned"];known=g["citation_yes"]+g["citation_no"]
        groups.append({"partition":partition,"cohort":cohort,"surface":surface,"wave":wave,**g,"citation_measured":known,"citation_observed_rate":g["citation_yes"]/known if known else None,"citation_missing_data_bounds":[g["citation_yes"]/n,(g["citation_yes"]+n-known)/n],"note":"Bounds over planned runs, not population confidence intervals. No native retrieval inferred from citations."})
    return {"schema":"geo-panel-aggregate-v1","manifest_hash":manifest["frozenQueriesSHA256"],"planned_runs":len(expected),"captured_runs":sum(r["status"]=="CAPTURED" for r in rows),"groups":groups,"limitations":"Pilot has only ten entity clusters. No cross-cohort pooling, provider-version equivalence or weight calibration from incomplete observations; no actual metrics if denominator is empty."}
if __name__=="__main__":
    manifest=json.loads((ROOT/"uk_geo_panel_manifest.json").read_text())
    path=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/"uk_geo_panel_capture.csv"
    rows=list(csv.DictReader(path.open(newline="",encoding="utf-8")))
    print(json.dumps(report(manifest,rows),indent=2))
