import csv,json,unittest,datetime,copy
from pathlib import Path
from panel_report import report
ROOT=Path(__file__).resolve().parent
class PanelTests(unittest.TestCase):
    def setUp(self):
        self.m=json.loads((ROOT/"uk_geo_panel_manifest.json").read_text())
        self.r=list(csv.DictReader((ROOT/"uk_geo_panel_capture.csv").open(newline="",encoding="utf-8")))
    def test_empty_is_not_zero_visibility(self):
        x=report(self.m,self.r);self.assertEqual(x["captured_runs"],0);self.assertEqual(x["planned_runs"],270)
        self.assertTrue(all(g["citation_observed_rate"] is None and g["citation_missing_data_bounds"]==[0,1] for g in x["groups"]))
    def test_frozen_query_and_duplicate_rejected(self):
        for mut in (lambda r:r[0].update(question="changed"),lambda r:r[0].update(run_id=r[1]["run_id"])):
            x=copy.deepcopy(self.r);mut(x)
            with self.assertRaises(ValueError):report(self.m,x)
    def test_missing_rights_and_incomplete_negative_rejected(self):
        x=copy.deepcopy(self.r);x[0].update(status="CAPTURED")
        with self.assertRaises(ValueError):report(self.m,x)
        x[0].update(rights_status="ELIGIBLE",fresh_session_confirmed="YES",region_confirmed="UK",capture_artifact_ref="synthetic",model_snapshot="not exposed",retriever_snapshot="not exposed",captured_at_utc="2027-01-01T00:00:00Z",target_url_cited="NO",target_mentioned="UNMEASURED",candidate_sources_exposed="UNMEASURED",independent_source_review_confirmed="YES",target_citation_evidence_ref="synthetic",source_capture_complete="NO")
        with self.assertRaises(ValueError):report(self.m,x)
        x[0]["source_capture_complete"]="YES";res=report(self.m,x)
        group=next(g for g in res["groups"] if g["citation_measured"]==1)
        self.assertEqual(group["citation_observed_rate"],0);self.assertEqual(res["captured_runs"],1)
if __name__=="__main__":unittest.main()
