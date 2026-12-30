"""Independent normative scorer for the published one-URL synthetic fixture contract.
No network, no production code, no external dependencies. Replays gate result from
frozen parsed ledger and verifies raw response hashes. Does not claim to recreate
all production HTML parsing or real search responses."""
import hashlib,json,math
from pathlib import Path
ROOT=Path(__file__).resolve().parent
WEIGHT={"fetch":25,"index":25,"canonical":20,"crawl":15,"readable":15}
CAP={"fetch":29,"index":39,"canonical":59,"crawl":69,"readable":49}
def replay(p):
    code=p.get("http_status");status=p.get("status")
    f="PASS" if status=="observed" and code==200 and p.get("evidence_integrity")!="QUARANTINED" else "CONFIRMED_FAIL" if status=="http_response" and code in (404,410) else "CENSORED" if status in ("unavailable","excluded","started") or code in (401,403,408,425,429,451,500,502,503,504) else "UNKNOWN_GATE"
    dep="UNKNOWN_GATE" if f=="CONFIRMED_FAIL" else f
    states={"fetch":f,"index":dep,"canonical":dep,"crawl":dep,"readable":dep}
    if f=="PASS":
        states.update(index="CONFIRMED_FAIL" if p.get("noindex_observed") is True else "PASS" if p.get("noindex_observed") is False else "UNKNOWN_GATE",canonical="PASS" if p.get("canonical")==p["url"] and p.get("markup_signals",{}).get("canonical_elements")==1 else "UNKNOWN_GATE",crawl="PASS",readable="PASS" if (p.get("body_word_count") or 0)>0 else "CONFIRMED_FAIL" if p.get("body_word_count")==0 else "UNKNOWN_GATE")
    earned=sum(WEIGHT[k] for k,v in states.items() if v=="PASS");measured=sum(WEIGHT[k] for k,v in states.items() if v in ("PASS","CONFIRMED_FAIL"));fail=min([100]+[CAP[k] for k,v in states.items() if v=="CONFIRMED_FAIL"]);worst=min([fail]+[CAP[k] for k,v in states.items() if v in ("CENSORED","UNKNOWN_GATE")]);lo,hi=earned,earned+100-measured
    return {"status":"COMPLETE" if measured==100 else "PARTIAL","score":min(earned,fail) if measured==100 else None,"overall":None,"coverage":measured,"measured":sum(v in ("PASS","CONFIRMED_FAIL") for v in states.values()),"total":5,"raw":[lo,hi],"bounds":[min(lo,worst),min(hi,fail)],"cap":fail,"gates":[list(x) for x in states.items()]}
def verify():
    raw=json.loads((ROOT/"synthetic_http_fixtures.json").read_text());parsed=json.loads((ROOT/"synthetic_parsed_ledger.json").read_text());expected=json.loads((ROOT/"synthetic_score_results.json").read_text())
    for x in raw["fixtures"]:
        assert hashlib.sha256(x["body_utf8"].encode()).hexdigest()==x["body_sha256"]
        env={k:x[k] for k in ("url","status","headers","body_utf8")}
        assert hashlib.sha256(json.dumps(env,sort_keys=True,separators=(",",":")).encode()).hexdigest()==x["envelope_sha256"]
    out=[{"id":x["id"],**replay(x["page"])} for x in parsed["rows"]]
    assert out==expected["rows"]
    return len(out)
if __name__=="__main__":print(f"Verified {verify()} frozen synthetic gate projections and raw artifact hashes.")
