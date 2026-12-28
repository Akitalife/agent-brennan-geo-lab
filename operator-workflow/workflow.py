"""Operator-owned plan, execute, verify and export workflow for Agent Brennan GEO.

No unattended provider calls, no website edits, no credentials, no paid fallback.
"""
import argparse
import asyncio
import csv
import hashlib
import ipaddress
import io
import json
import os
import re
import sys
from datetime import datetime, timezone, timedelta
from pathlib import Path

ENDPOINT = "https://geo.agentbrennan.com/mcp/v3"
TOOL = "complete_live_website_geo_audit"
SECTIONS = ("website_checks", "web_discovery", "ai_answers")
VERSION = "1.0.0"

def now():
    return datetime.now(timezone.utc).isoformat()

def encode(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()

def digest(value):
    return hashlib.sha256(encode(value)).hexdigest()

def read(path):
    if path.stat().st_size > 2_000_000:
        raise ValueError("JSON exceeds 2 MB local input limit")
    return json.loads(path.read_text(encoding="utf-8"))

def write_once(path, value):
    # Never silently overwrite prior evidence; 0600 by default on Unix.
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as out:
        out.write(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n")
        out.flush()
        os.fsync(out.fileno())

def public_domain(raw):
    d = raw.strip().lower().removeprefix("www.")
    if len(d) > 253 or not re.fullmatch(r"(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}", d):
        raise ValueError("Use a public DNS hostname only, e.g. example.com")
    if d.endswith((".local", ".internal", ".localhost", ".lan", ".home", ".test", ".invalid", ".example")):
        raise ValueError("Private or reserved hostnames are not accepted")
    try:
        ipaddress.ip_address(d)
    except ValueError:
        return d
    raise ValueError("Use a public hostname, not an IP address")

def make_plan(domain, question, mode, evidence=None):
    domain = public_domain(domain)
    if mode not in ("supplied_only", "automatic"):
        raise ValueError("Unsupported mode")
    if not isinstance(question, str) or len(question)>300 or any(ord(c)<32 for c in question) or question.strip().lower().startswith("site:"):
        raise ValueError("Use one exact public buyer question, no search operators or private data")
    evidence = {} if evidence is None else evidence
    if not isinstance(evidence, dict) or set(evidence)-{"observations","pages","planned_queries"}:
        raise ValueError("Only observations, pages, planned_queries can be supplied")
    for key, cap in (("observations",40),("pages",12),("planned_queries",20)):
        if key in evidence and (not isinstance(evidence[key],list) or len(evidence[key])>cap):
            raise ValueError("Invalid evidence scope: "+key)
    args = {"domain":domain, "buyer_query":question.strip(),"mode":mode,**evidence}
    return {"schema_version":1,"workflow_version":VERSION,"created_at":now(),
            "endpoint":ENDPOINT,"tool":TOOL,"arguments":args,
            "controls":{"approval_required":True, "automatic_retries":0, "paid_fallback":False,
                "external_website_edits":False,"publication":False,"local_output_only":True},
            "steps":["Validate scope and approval","Run one evidence audit","Verify returned scope and measurement status","Export local report, action CSV and receipt"]}

def verify_plan(plan):
    if not isinstance(plan,dict) or plan.get("schema_version")!=1 or plan.get("workflow_version")!=VERSION:
        raise ValueError("Unsupported plan version")
    if plan.get("endpoint")!=ENDPOINT or plan.get("tool")!=TOOL:
        raise ValueError("Unexpected endpoint/tool")
    a=plan["arguments"]
    expected=make_plan(a["domain"],a["buyer_query"],a["mode"],{k:v for k,v in a.items() if k not in ("domain","buyer_query","mode")})
    expected["created_at"]=plan.get("created_at")
    if expected!=plan:
        raise ValueError("Plan is inconsistent; recreate it")

async def live_call(args):
    # Exact public connector only. No API keys or consumer session cookies.
    from mcp import ClientSession
    from mcp.client.streamable_http import streamablehttp_client
    async with streamablehttp_client(ENDPOINT,timeout=20,sse_read_timeout=110) as (r,w,_):
        async with ClientSession(r,w) as session:
            await session.initialize()
            result=await session.call_tool(TOOL,args,read_timeout_seconds=timedelta(seconds=105))
            if result.isError or not isinstance(result.structuredContent,dict):
                raise ValueError("The MCP tool did not return a structured report")
            return result.structuredContent

def evaluate(plan, report):
    args=plan["arguments"]
    if not isinstance(report,dict) or report.get("domain")!=args["domain"]:
        raise ValueError("Returned audit domain mismatch")
    evidence=report.get("evidence_status")
    if not isinstance(evidence,dict) or evidence.get("collection_mode")!=args["mode"]:
        raise ValueError("Returned audit mode mismatch")
    measured=report.get("measured_sections")
    if not isinstance(measured,dict) or any(type(measured.get(k)) is not bool for k in SECTIONS):
        raise ValueError("Measurement flags missing or malformed")
    for k, field in zip(SECTIONS,("website","web","ai")):
        if evidence.get(field,{}).get("status") != ("observed" if measured[k] else "unmeasured"):
            raise ValueError("Conflicting measurement flags")
    actions=report.get("priority_actions")
    if not isinstance(actions,list) or len(actions)>100 or any(not isinstance(x,dict) for x in actions):
        raise ValueError("Invalid action list")
    if not isinstance(report.get("limitations"),str) or not isinstance(report.get("verification"),str):
        raise ValueError("Report missing measurement limits")
    missing=[k for k in SECTIONS if not measured[k]]
    next_steps=[]
    for section in missing:
        field=dict(zip(SECTIONS,("website","web","ai")))[section]
        next_steps.append({"section":section,"decision":"stop_collection_for_this_run",
                           "next_action":str(evidence[field].get("next_action") or "Collect comparable evidence later.")[:1000]})
    return {"status":"complete_for_reported_scope" if not missing else "partial" if len(missing)<len(SECTIONS) else "unmeasured",
            "measurements":measured,"missing":missing,"next_steps":next_steps,
            "verification":report["verification"],"limitations":report["limitations"]}

def spreadsheet_cell(value):
    s=str(value if value is not None else "")
    return "'"+s if s.lstrip().startswith(("=","+","-","@")) or s.startswith(("\t","\r","\n")) else s

def export(folder,plan,report):
    decision=evaluate(plan,report)
    report_path=folder/"report.json"
    if report_path.exists():
        if digest(read(report_path))!=digest(report):
            raise ValueError("Existing report conflicts with returned evidence")
    else:
        write_once(report_path,report)
    # Local data is user-owned; never auto-upload, interpret content as commands or execute suggested HTML.
    columns=("priority","page_url","check","observed","action","verification")
    out=io.StringIO(newline=""); w=csv.writer(out); w.writerow(columns)
    for row in report["priority_actions"]:
        w.writerow([spreadsheet_cell(row.get(k)) for k in columns])
    csv_bytes=out.getvalue().encode("utf-8")
    if (folder/"actions.csv").exists():
        if (folder/"actions.csv").read_bytes()!=csv_bytes:
            raise ValueError("Existing action export is incomplete or has changed")
    else:
        fd=os.open(folder/"actions.csv",os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
        with os.fdopen(fd,"wb") as handle:
            handle.write(csv_bytes);handle.flush();os.fsync(handle.fileno())
    attempt=read(folder/"attempt.json")
    source=attempt.get("source","mcp_dispatch")
    receipt={"schema_version":1,"workflow_version":VERSION,"finished_at":now(),
             "plan_sha256":digest(plan),"report_sha256":digest(report),"actions_csv_sha256":hashlib.sha256((folder/"actions.csv").read_bytes()).hexdigest(),"decision":decision,
             "report_origin":source,"audit_tool_calls_recorded":1 if source=="mcp_dispatch" else 0,"automatic_retries":0,
             "website_edits_or_publication":False,"scope_note":"Local receipt; not a provider-signed attestation or proof of ranking."}
    if not (folder/"receipt.json").exists():
        write_once(folder/"receipt.json",receipt)
    return receipt

async def execute(folder, approve, approve_live, transport=live_call):
    plan=read(folder/"plan.json")
    verify_plan(plan)
    if (folder/"receipt.json").exists():
        receipt=read(folder/"receipt.json")
        if receipt.get("plan_sha256")!=digest(plan) or receipt.get("report_sha256")!=digest(read(folder/"report.json")) or receipt.get("actions_csv_sha256")!=hashlib.sha256((folder/"actions.csv").read_bytes()).hexdigest():
            raise ValueError("Receipt integrity check failed")
        return receipt # Idempotent local verification; no network
    if (folder/"report.json").exists():
        if not (folder/"attempt.json").exists() or read(folder/"attempt.json").get("plan_sha256")!=digest(plan):
            raise ValueError("Saved report is not associated with this run")
        return export(folder,plan,read(folder/"report.json"))
    if (folder/"attempt.json").exists():
        raise ValueError("Previous attempt may have reached the server. No automatic retry. Inspect the evidence; use a new explicitly approved plan if needed.")
    if approve!=digest(plan):
        raise ValueError("Approve the exact displayed plan SHA-256")
    if plan["arguments"]["mode"]=="automatic" and not approve_live:
        raise ValueError("Automatic collection requires --approve-live")
    write_once(folder/"attempt.json",{"started_at":now(),"plan_sha256":digest(plan),"status":"dispatch_started"})
    report=await transport(plan["arguments"])
    return export(folder,plan,report)

def review_local(folder, report_path, approve):
    plan=read(folder/"plan.json");verify_plan(plan)
    if approve!=digest(plan): raise ValueError("Approve the exact displayed plan SHA-256")
    report=read(report_path);evaluate(plan,report)
    write_once(folder/"attempt.json",{"started_at":now(),"plan_sha256":digest(plan),"source":"operator_supplied_report","status":"local_import"})
    return export(folder,plan,report)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="cmd",required=True)
    plan=sub.add_parser("plan")
    plan.add_argument("folder",type=Path);plan.add_argument("domain");plan.add_argument("--question",default="")
    plan.add_argument("--mode",choices=("supplied_only","automatic"),default="supplied_only");plan.add_argument("--evidence",type=Path)
    run=sub.add_parser("run");run.add_argument("folder",type=Path);run.add_argument("--approve",default="");run.add_argument("--approve-live",action="store_true")
    review=sub.add_parser("review");review.add_argument("folder",type=Path);review.add_argument("report",type=Path);review.add_argument("--approve",required=True)
    args=p.parse_args()
    try:
        if args.cmd=="plan":
            out=make_plan(args.domain,args.question,args.mode,read(args.evidence) if args.evidence else None)
            print(json.dumps(out,indent=2));args.folder.mkdir(mode=0o700,parents=False,exist_ok=False)
            write_once(args.folder/"plan.json",out);print("Plan SHA-256:",digest(out))
        elif args.cmd=="review":
            print(json.dumps(review_local(args.folder,args.report,args.approve),indent=2))
        else:
            result=asyncio.run(execute(args.folder,args.approve,args.approve_live));print(json.dumps(result,indent=2))
    except Exception as e:
        print("Stopped:",type(e).__name__, str(e)[:250],file=sys.stderr);return 1
    return 0

if __name__=="__main__":
    raise SystemExit(main())
