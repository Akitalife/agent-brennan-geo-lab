"""Offline reproducible human-labelled lexical counterexample study. No training/API requests."""
import hashlib,json,math,re,sys
from pathlib import Path
from collections import Counter
import pyarrow.parquet as pq
ROOT=Path(__file__).resolve().parent
STOP=set("a an the is are was were be been being of to for with from by in on at and or as it this that these those".split())
NAMES={0:"entailment",1:"neutral",2:"contradiction"}
def tokens(s):return re.findall(r"[a-z0-9]+",s.casefold())
def overlap(p,h):
    hp=set(tokens(h))-STOP; pp=set(tokens(p))-STOP
    return len(hp&pp)/len(hp) if hp else 0.0
def exact(p,h):return bool(tokens(h)) and tokens(p)==tokens(h)
def wilson(a,n):
    if not n:return None
    z=1.959963984540054;p=a/n;d=1+z*z/n;mid=(p+z*z/(2*n))/d;half=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d
    return [round(max(0,mid-half),6),round(min(1,mid+half),6)]
def evaluate(path):
    data=pq.read_table(path,columns=["premise","hypothesis","label"]).to_pylist()
    excluded=sum(r["label"]==-1 for r in data)
    rows=[r for r in data if r["label"] in NAMES]
    assert len(rows)+excluded==len(data)
    counts=Counter(NAMES[r["label"]] for r in rows)
    preds={"overlap_0.50":[], "overlap_0.75":[], "overlap_1.00":[],"exact_sequence":[]}
    for r in rows:
        p,h,label=r["premise"],r["hypothesis"],NAMES[r["label"]];s=overlap(p,h)
        for k,t in [("overlap_0.50",.50),("overlap_0.75",.75),("overlap_1.00",1.0)]:preds[k].append((label,s>=t))
        preds["exact_sequence"].append((label,exact(p,h)))
    results={}
    for name,values in preds.items():
        selected=Counter(label for label,match in values if match)
        tp=selected["entailment"];fp=selected["neutral"]+selected["contradiction"];fn=counts["entailment"]-tp;tn=len(rows)-tp-fp-fn;n=tp+fp
        results[name]={"selected":n,"tp":tp,"fp":fp,"fn":fn,"tn":tn,"false_positive_neutral":selected["neutral"],"false_positive_contradiction":selected["contradiction"],"precision":round(tp/n,6) if n else None,"precision_wilson_95":wilson(tp,n),"recall":round(tp/counts["entailment"],6),"coverage":round(n/len(rows),6),"precision_gate_met":bool(tp>=100 and n and wilson(tp,n)[0]>=0.95)}
    return {"sha256":hashlib.sha256(path.read_bytes()).hexdigest(),"rows_total":len(data),"excluded_no_consensus":excluded,"n":len(rows),"gold_counts":dict(counts),"models":results}
def main():
    protocol=(ROOT/"baseline_protocol.json").read_bytes()
    validation=evaluate(ROOT/"validation.parquet")
    viable=[(k,r["recall"]) for k,r in validation["models"].items() if r["precision_gate_met"]]
    selected=max(viable,key=lambda x:x[1])[0] if viable else None
    held=evaluate(ROOT/"test.parquet")
    report={"schema":"geo-external-entailment-benchmark-v1","protocol_sha256":hashlib.sha256(protocol).hexdigest(),"validation":validation,"selection_from_validation":selected,"held_out_test":held,"selected_held_out_gate_met":held["models"][selected]["precision_gate_met"] if selected else False,"scope":"SNLI human-labelled sentence pairs; no model training; not GEO visibility or citation entailment on commercial web pages.","release_decision":"No production promotion. Independent GEO-domain outcome and passage review still required."}
    print(json.dumps(report,indent=2))
if __name__=="__main__":main()
