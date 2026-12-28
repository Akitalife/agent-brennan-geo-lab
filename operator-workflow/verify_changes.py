"""Compare two genuine scoped GEO audit reports locally, without network or edits."""
import argparse
from datetime import datetime
from pathlib import Path
from urllib.parse import urlsplit
from workflow import public_domain, read, write_once, digest

def scope(report):
    if not isinstance(report,dict): raise ValueError("Invalid report")
    d=public_domain(report["domain"])
    e=report.get("evidence_status",{})
    if e.get("collection_mode")!="automatic":
        raise ValueError("Only actual automatic website-inspection reports can be paired")
    q=e.get("ai",{}).get("latest_attempt",{}).get("query")
    if not isinstance(q,str) or not q.strip():
        # Domain-only checks cannot establish a matched buyer-question study.
        raise ValueError("Exact buyer question is required")
    dt=datetime.fromisoformat(report["checked_at"].replace("Z","+00:00"))
    if dt.tzinfo is None: raise ValueError("Timestamp must include timezone")
    pages=report.get("website_readiness",{}).get("public_page_inspection",{}).get("pages")
    if not isinstance(pages,list) or len(pages)>12:
        raise ValueError("Public page inspection unavailable or out of scope")
    indexed={}
    for p in pages:
        if not isinstance(p,dict) or not isinstance(p.get("url"),str):raise ValueError("Invalid page")
        u=urlsplit(p["url"])
        if u.scheme!="https" or u.hostname not in (d,"www."+d) or u.username or u.password or u.port is not None or u.query or u.fragment:
            raise ValueError("Page URL outside public target scope")
        if p["url"] in indexed:raise ValueError("Duplicate page URL")
        indexed[p["url"]]=p
    return d,q,dt,indexed

def valid_fact(key,val):
    if key=="http_status": return type(val) is int and 100<=val<=599
    if key=="h1_count": return type(val) is int and 0<=val<=500
    if key=="noindex_observed": return type(val) is bool
    if key in ("title","meta_description","canonical"):return isinstance(val,str) and len(val)<=4096
    return False

def compare_reports(old,new):
    d,q,t0,before=scope(old); d2,q2,t1,after=scope(new)
    if (d,q)!=(d2,q2):raise ValueError("Different domain or exact buyer question; do not compare")
    if t1<=t0:raise ValueError("Comparison requires a later dated report")
    rows=[]
    for url in sorted(before.keys()|after.keys()):
        p0,p1=before.get(url),after.get(url)
        if not p0 or not p1:
            rows.append({"url":url,"status":"unmatched","reason":"Exact URL not observed in both reports; no improvement inferred."})
            continue
        metrics=[]
        for key in ("http_status","title","h1_count","meta_description","canonical","noindex_observed"):
            a=p0.get(key); b=p1.get(key)
            acceptable=("observed","http_response") if key=="http_status" else ("observed",)
            if p0.get("status") not in acceptable or p1.get("status") not in acceptable or not valid_fact(key,a) or not valid_fact(key,b):
                metrics.append({"check":key,"status":"unmeasured","reason":"Comparable observed values unavailable."})
                continue
            category="unchanged" if a==b else "changed"
            # Only specific objectively comparable checks can clear a finding.
            # A change in title, metadata or canonical alone is NOT an improvement.
            if key=="noindex_observed" and a is True and b is False:
                category="previous_noindex_not_observed"
            elif key=="h1_count" and a==0 and b>0:
                category="previous_missing_h1_now_observed"
            elif key=="title" and not a.strip() and b.strip():
                category="previous_missing_title_now_observed"
            elif key=="http_status" and a>=400 and b==200 and p1.get("status")=="observed":
                category="previous_http_error_now_html_observed"
            metrics.append({"check":key,"status":category,"before":a,"after":b})
        rows.append({"url":url,"status":"paired","checks":metrics})
    return {"schema_version":1,"domain":d,"exact_question":q,"before_checked_at":t0.isoformat(),"after_checked_at":t1.isoformat(),
            "before_report_sha256":digest(old),"after_report_sha256":digest(new),
            "paired_urls":sum(x["status"]=="paired" for x in rows),"pages":rows,
            "limitations":"Comparison of supplied inspection reports; provenance not independently authenticated. A changed check is not proof of the cause or improvement in rankings, AI citations, traffic or sales. New and missing URLs remain unmatched. Compare native search observations separately under matched conditions."}

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument("baseline",type=Path); p.add_argument("latest",type=Path); p.add_argument("output",type=Path)
    a=p.parse_args()
    try:
        value=compare_reports(read(a.baseline),read(a.latest));write_once(a.output,value)
        print(f"Compared {value['paired_urls']} exact URL pair(s); saved {a.output}")
    except (ValueError,KeyError,TypeError,OSError) as exc:
        p.exit(1,f"Stopped: {exc}\n")
if __name__=="__main__":main()
