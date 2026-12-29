"""Operator-owned, bounded GEO technical evidence monitor; no paid APIs or website edits."""
import argparse
import hashlib
import json
import re
import sys
import urllib.error
import urllib.request
import urllib.robotparser
from datetime import datetime, timezone, timedelta
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
from workflow import public_domain, digest, read, write_once

VERSION = 1
UA = "AgentBrennanGEO-Monitor/1.0"
MAX_BYTES = 1_500_000

def utc():
    return datetime.now(timezone.utc)

def date(s):
    t = datetime.fromisoformat(s)
    if t.tzinfo is None:
        raise ValueError("Timezone required")
    return t

def make_plan(domain, paths, interval=24, runs=4, confirmations=2):
    host = public_domain(domain)
    if not 1 <= len(paths) <= 3 or len(set(paths)) != len(paths):
        raise ValueError("One to three unique public paths required")
    for path in paths:
        if not re.fullmatch(r"/[A-Za-z0-9/_\.~-]{0,180}", path) or "//" in path or any(p in (".","..") for p in path.split("/")):
            raise ValueError("Only plain same-host public paths, no queries or traversal")
    if not 1 <= interval <= 168 or not 2 <= runs <= 14 or not 1 <= confirmations <= runs:
        raise ValueError("Interval 1–168h, 2–14 runs; confirmation count within run cap")
    return {"version":VERSION,"host":host,"paths":paths,"interval_hours":interval,
            "max_runs":runs,"confirmations":confirmations,
            "goal":"public_html_ready","max_http_requests":runs*(len(paths)+1),
            "cost_gbp":0,"model":"none (deterministic HTML evidence)",
            "execution":"operator-owned local environment","site_edits":False,"publication":False,
            "started_at":utc().isoformat()}

def check_plan(plan):
    expected = make_plan(plan["host"],plan["paths"],plan["interval_hours"],plan["max_runs"],plan["confirmations"])
    expected["started_at"] = date(plan["started_at"]).isoformat()
    if expected != plan:
        raise ValueError("Unrecognised or altered plan")

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None

def fetch(url):
    # This is a local CLI, never an internet-facing arbitrary URL fetcher.
    # Operator supplies their own approved public website and local network/proxy.
    req = urllib.request.Request(url, headers={"User-Agent":UA,"Accept-Encoding":"identity"})
    try:
        response=urllib.request.build_opener(NoRedirect()).open(req,timeout=12)
    except urllib.error.HTTPError as e:
        response=e
    with response as r:
        data=r.read(MAX_BYTES+1)
        if len(data)>MAX_BYTES:
            raise ValueError("Response size limit")
        return r.status,dict(r.headers.items()),data

class HTML(HTMLParser):
    def __init__(self):
        super().__init__();self.h1=0;self.in_title=False;self.title=[];self.canon=[];self.robots=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=="h1": self.h1+=1
        if tag=="title": self.in_title=True
        if tag=="link" and "canonical" in (a.get("rel") or "").lower().split(): self.canon.append(a.get("href") or "")
        if tag=="meta" and (a.get("name") or "").lower() in ("robots","googlebot"): self.robots.append(a.get("content") or "")
    def handle_endtag(self,tag):
        if tag=="title": self.in_title=False
    def handle_data(self,data):
        if self.in_title: self.title.append(data)

def inspect(url,status,headers,body):
    headers={k.lower():v for k,v in headers.items()}
    result={"url":url,"status":status,"media":headers.get("content-type",""),"body_sha256":hashlib.sha256(body).hexdigest()}
    if status in (401,403,429) or status in range(300,400):
        return dict(result,outcome="stop",reason="access denied, limited, or redirect requires owner review")
    if status!=200:
        return dict(result,outcome="needs_attention",reason="HTTP status not 200")
    if "text/html" not in result["media"].lower():
        return dict(result,outcome="needs_attention",reason="not HTML")
    p=HTML();p.feed(body.decode("utf-8","replace"))
    noindex=bool(re.search(r"\b(?:noindex|none)\b"," ".join(p.robots+[headers.get("x-robots-tag","")]),re.I))
    title=" ".join("".join(p.title).split())[:250]
    checks={"nonempty_title":bool(title),"one_h1":p.h1==1,"self_canonical":p.canon==[url],"no_noindex_directive":not noindex}
    return dict(result,outcome="ready" if all(checks.values()) else "needs_attention",checks=checks,title=title,h1=p.h1,canonicals=p.canon[:4],
                reason="Observed technical checks only; not rankings or actual indexing")

def verify_history(folder,plan):
    prev=digest(plan); history=[]
    for i,path in enumerate(sorted(folder.glob("run-*.json")),1):
        r=read(path); payload={k:v for k,v in r.items() if k!="sha256"}
        if path.name!=f"run-{i:03}.json" or r["sequence"]!=i or r["previous"]!=prev or r["sha256"]!=digest(payload):
            raise ValueError("History integrity failure")
        prev=r["sha256"];history.append(r)
    return history,prev

def state(plan,history):
    counts={p:0 for p in plan["paths"]}; blocked=False
    for run in history:
        for p,record in run["pages"].items():
            if p not in counts: raise ValueError("Unexpected history path")
            if record["outcome"]=="ready":counts[p]+=1
            else:counts[p]=0
            if record["outcome"]=="stop":blocked=True
        if run["decision"]=="stop_access_or_uncertain":blocked=True
    done=all(v>=plan["confirmations"] for v in counts.values())
    if blocked:status="stopped_review_required"
    elif done:status="goal_verified"
    elif len(history)>=plan["max_runs"]:status="run_cap_reached"
    else:status="pending"
    next_due=(date(history[-1]["checked_at"])+timedelta(hours=plan["interval_hours"])).isoformat() if history else plan["started_at"]
    return {"status":status,"confirmation_counts":counts,"runs":len(history),"max_runs":plan["max_runs"],"next_due":next_due,
            "http_requests_recorded":sum(r["requests"] for r in history),"paid_api_spend_gbp":0}

def tick(folder,transport=fetch,clock=utc):
    plan=read(folder/"plan.json");check_plan(plan)
    if (folder/"approval.json").exists() is False or read(folder/"approval.json").get("plan_sha256")!=digest(plan):
        raise ValueError("Exact approved plan required")
    if (folder/"STOP").exists():return {"status":"operator_stopped"}
    if (folder/"attempt.json").exists():raise ValueError("Unresolved dispatch attempt; operator review required")
    lock=folder/"dispatch.lock"
    lock.mkdir(mode=0o700) # exclusive, crash stops future dispatch until operator reviews
    try:
        history,prev=verify_history(folder,plan); s=state(plan,history); t=clock()
        if s["status"]!="pending" or t<date(s["next_due"]):return s
        paths=[p for p,c in s["confirmation_counts"].items() if c<plan["confirmations"]]
        write_once(folder/"attempt.json",{"sequence":len(history)+1,"started_at":t.isoformat(),"previous":prev})
        base="https://"+plan["host"];pages={};requests=0;decision="continue_until_goal_or_cap";note=""
        try:
            requests+=1
            status,headers,body=transport(base+"/robots.txt")
            if status!=200:raise ValueError("Robots policy not confirmed")
            rp=urllib.robotparser.RobotFileParser();rp.parse(body.decode("utf-8","replace").splitlines())
            for path in paths:
                if (folder/"STOP").exists():
                    decision="stop_access_or_uncertain";note="Operator stopped";break
                if not rp.can_fetch(UA,base+path):
                    pages[path]={"url":base+path,"outcome":"stop","reason":"robots disallows access"}
                    decision="stop_access_or_uncertain";break
                requests+=1
                a,b,c=transport(base+path);pages[path]=inspect(base+path,a,b,c)
                if pages[path]["outcome"]=="stop":decision="stop_access_or_uncertain";break
        except Exception as exc:
            decision="stop_access_or_uncertain";note=type(exc).__name__+": "+str(exc)[:160]
        record={"sequence":len(history)+1,"previous":prev,"checked_at":t.isoformat(),"pages":pages,
                "requests":requests,"decision":decision,"note":note}
        record["sha256"]=digest(record)
        write_once(folder/f"run-{record['sequence']:03}.json",record)
        (folder/"attempt.json").unlink()
        return state(plan,history+[record])
    finally:lock.rmdir()

def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest="cmd",required=True)
    a=sub.add_parser("plan");a.add_argument("folder",type=Path);a.add_argument("domain");a.add_argument("paths",nargs="+");a.add_argument("--interval-hours",type=int,default=24);a.add_argument("--max-runs",type=int,default=4);a.add_argument("--confirmations",type=int,default=2)
    a=sub.add_parser("approve");a.add_argument("folder",type=Path);a.add_argument("sha")
    for cmd in ("tick","status","stop"):
        a=sub.add_parser(cmd);a.add_argument("folder",type=Path)
    a=p.parse_args();folder=a.folder
    try:
        if a.cmd=="plan":
            plan=make_plan(a.domain,a.paths,a.interval_hours,a.max_runs,a.confirmations)
            folder.mkdir(mode=0o700);write_once(folder/"plan.json",plan);result={"plan":plan,"sha256":digest(plan)}
        else:
            plan=read(folder/"plan.json");check_plan(plan)
            if a.cmd=="approve":
                if a.sha!=digest(plan):raise ValueError("Digest mismatch")
                write_once(folder/"approval.json",{"plan_sha256":a.sha,"approved_at":utc().isoformat()});result={"status":"approved"}
            elif a.cmd=="tick":result=tick(folder)
            elif a.cmd=="status":result=state(plan,verify_history(folder,plan)[0]);result["operator_stopped"]=(folder/"STOP").exists()
            else:write_once(folder/"STOP",{"stopped_at":utc().isoformat()});result={"status":"operator_stopped"}
        print(json.dumps(result,indent=2));return 0
    except Exception as e:
        print("Stopped:",type(e).__name__,str(e)[:250],file=sys.stderr);return 1
if __name__=="__main__":raise SystemExit(main())
