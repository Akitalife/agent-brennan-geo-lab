import asyncio
import tempfile
import unittest
from pathlib import Path
from workflow import make_plan, verify_plan, digest, write_once, read, evaluate, execute, spreadsheet_cell, review_local

def report(p, statuses=(True,False,False)):
    return {"domain":p["arguments"]["domain"],"measurement_status":"fixture",
            "measured_sections":dict(zip(("website_checks","web_discovery","ai_answers"),statuses)),
            "evidence_status":{"collection_mode":p["arguments"]["mode"],**{k: {"status":"observed" if v else "unmeasured","next_action":"Collect comparable evidence"} for k,v in zip(("website","web","ai"),statuses)}},
            "priority_actions":[{"priority":"high","page_url":"https://example.com/","check":"Fixture","observed":"=malicious formula","action":"Review","verification":"Retest"}],
            "limitations":"Synthetic test fixture; no live evidence.", "verification":"Repeat same exact question."}

class WorkflowTests(unittest.TestCase):
    def setup_plan(self, mode="supplied_only"):
        folder=Path(self.enterContext(tempfile.TemporaryDirectory()))
        p=make_plan("www.example.com","Which UK services meet this need?",mode)
        write_once(folder/"plan.json",p)
        return folder,p
    def test_plan_scope(self):
        p=make_plan("www.example.com","Question?", "supplied_only")
        self.assertEqual(p["arguments"]["domain"],"example.com")
        verify_plan(p)
        p["endpoint"]="https://not-geo.example/mcp"
        with self.assertRaises(ValueError):verify_plan(p)
    def test_reject_private_or_wrong_scope(self):
        for d in ("localhost","foo.local","http://bad.example.com","10.0.0.1","foo.internal","foo.lan"):
            with self.subTest(d=d),self.assertRaises(ValueError):make_plan(d,"","supplied_only")
        with self.assertRaises(ValueError):make_plan("example.com","site:example.com","automatic")
        with self.assertRaises(ValueError):make_plan("example.com","","supplied_only",{"extra":"x"})
    def test_approval_required(self):
        folder,p=self.setup_plan()
        async def never(a): self.fail("should not call")
        with self.assertRaisesRegex(ValueError,"Approve"):asyncio.run(execute(folder,"wrong",False,never))
        self.assertFalse((folder/"attempt.json").exists())
    def test_live_requires_explicit_flag(self):
        folder,p=self.setup_plan("automatic")
        async def never(a): self.fail("should not call")
        with self.assertRaisesRegex(ValueError,"approve-live"):asyncio.run(execute(folder,digest(p),False,never))
    def test_no_retry_after_uncertain_dispatch(self):
        folder,p=self.setup_plan()
        async def fail(a): raise TimeoutError()
        with self.assertRaises(TimeoutError):asyncio.run(execute(folder,digest(p),False,fail))
        async def never(a): self.fail("retry not allowed")
        with self.assertRaisesRegex(ValueError,"No automatic retry"):asyncio.run(execute(folder,digest(p),False,never))
    def test_measured_partial_and_local_receipt(self):
        folder,p=self.setup_plan()
        calls=[]
        async def fake(a):calls.append(a);return report(p)
        result=asyncio.run(execute(folder,digest(p),False,fake))
        self.assertEqual(result["decision"]["status"],"partial")
        self.assertEqual(result["decision"]["missing"],["web_discovery","ai_answers"])
        self.assertEqual(result["audit_tool_calls_recorded"],1)
        self.assertTrue((folder/"report.json").exists())
        self.assertIn("'=malicious formula",(folder/"actions.csv").read_text())
        self.assertEqual(asyncio.run(execute(folder,"",False,fake)),result)
        self.assertEqual(len(calls),1)
        (folder/"actions.csv").write_text("tampered")
        with self.assertRaisesRegex(ValueError,"integrity"):asyncio.run(execute(folder,"",False,fake))
    def test_bad_report_blocks_export(self):
        folder,p=self.setup_plan()
        r=report(p);r["domain"]="wrong.example.com"
        async def invalid(a):return r
        with self.assertRaises(ValueError):asyncio.run(execute(folder,digest(p),False,invalid))
        self.assertFalse((folder/"receipt.json").exists())
    def test_missing_not_zero(self):
        folder,p=self.setup_plan()
        result=evaluate(p,report(p,(False,False,False)))
        self.assertEqual(result["status"],"unmeasured")
        self.assertEqual(len(result["next_steps"]),3)
    def test_scope_flag_mismatch(self):
        folder,p=self.setup_plan()
        r=report(p);r["evidence_status"]["ai"]["status"]="observed"
        with self.assertRaises(ValueError):evaluate(p,r)
    def test_formula_guard(self):
        for s in ("=1+1","+foo","-x","@x"," =x","\tfoo"):
            self.assertTrue(spreadsheet_cell(s).startswith("'"))
    def test_report_resume_without_repeat(self):
        folder,p=self.setup_plan()
        write_once(folder/"attempt.json",{"plan_sha256":digest(p)})
        write_once(folder/"report.json",report(p))
        async def never(a): self.fail("no repeat")
        self.assertEqual(asyncio.run(execute(folder,"",False,never))["decision"]["status"],"partial")
    def test_offline_review_creates_receipt_with_zero_calls(self):
        folder,p=self.setup_plan()
        source=folder/"import.json"; write_once(source,report(p))
        r=review_local(folder,source,digest(p))
        self.assertEqual(r["audit_tool_calls_recorded"],0)
        self.assertEqual(r["report_origin"],"operator_supplied_report")
        self.assertEqual(r["decision"]["status"],"partial")
if __name__=="__main__":unittest.main()
