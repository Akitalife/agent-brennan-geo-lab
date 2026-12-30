import unittest
from causal_analysis import *
class Tests(unittest.TestCase):
    def row(self,**kw):return dict(regime="R1",pair_id="p1",treat_domain="a",control_domain="b",assignment_verified=True,same_snapshot=True,consent_verified=True,treat_pre=.2,treat_post=.6,control_pre=.3,control_post=.3,**kw)
    def test_placebo_and_treatment_estimator(self):
        r=self.row();x=paired_effect([r],{"R1":{"p1":["a","b"]},"R2":{}});self.assertAlmostEqual(x["R1"]["observed_complete_case_effect"],.4);self.assertEqual(x["R1"]["holm_p"],1);self.assertIsNone(x["R2"]["randomization_p"])
        r.update(treat_post=.2);self.assertAlmostEqual(paired_effect([r],{"R1":{"p1":["a","b"]}})["R1"]["observed_complete_case_effect"],0)
    def test_censorship_no_p_value(self):
        r=self.row();r["treat_post"]=None;x=paired_effect([r],{"R1":{"p1":["a","b"]}})["R1"];self.assertEqual(x["status"],"INCOMPLETE");self.assertIsNone(x["randomization_p"]);self.assertAlmostEqual(x["itt_missing_bounds"][0],-.2);self.assertAlmostEqual(x["itt_missing_bounds"][1],.8)
    def test_holm_keeps_unmeasured_hypotheses(self):
        self.assertEqual(holm({"x":.01,"y":.04,"z":None}),{"x":.03,"y":.08,"z":None})
    def test_independent_cluster_and_consent_required(self):
        r=self.row();r["consent_verified"]=False
        with self.assertRaises(ValueError):paired_effect([r],{"R1":{"p1":["a","b"]}})
        r=self.row();s=dict(r,pair_id="p2",control_domain="c")
        with self.assertRaises(ValueError):paired_effect([r,s],{"R1":{"p1":["a","b"],"p2":["a","c"]}})
    def test_omitted_pair_or_swapped_assignment_rejected(self):
        r=self.row()
        with self.assertRaises(ValueError):paired_effect([r],{"R1":{"p1":["a","b"],"p2":["c","d"]}})
        with self.assertRaises(ValueError):paired_effect([r],{"R1":{"p1":["b","a"]}})
    def test_hierarchy_censor_scenarios_reproducible_not_empty(self):
        clusters=[{"success":4,"observed":8,"planned":10},{"success":1,"observed":5,"planned":10}]
        a=hierarchical_sensitivity(clusters,draws=250);self.assertEqual(a,hierarchical_sensitivity(clusters,draws=250));self.assertLess(a["scenarios"]["0.25"]["posterior_mean"],a["scenarios"]["4.0"]["posterior_mean"]);self.assertIsNone(hierarchical_sensitivity([{"success":0,"observed":0,"planned":10}]))
        with self.assertRaises(ValueError):hierarchical_sensitivity(clusters,gold={"tp":1,"fn":1,"tn":1,"fp":1})
    def test_rater_agreement_and_gate(self):
        self.assertEqual(cohen_kappa([("a","a"),("b","b")]),1);self.assertEqual(fleiss_kappa([["a","a","a"],["b","b","b"]]),1);self.assertIsNone(cohen_kappa([("a","a")]))
        self.assertEqual(rater_gate([("a","a"),("b","b")]*15,[True]*10)["gate"],"PASS");self.assertEqual(rater_gate([("a","a")]*40,[True]*10)["gate"],"HOLD")
    def test_bridge_requires_independent_matching_overlap(self):
        r={"group_id":"g","partition":"development","old_version":"a","new_version":"b","old_raw_sha256":"hash","new_raw_sha256":"hash","same_regime":True,"old_score":70,"new_score":75}
        self.assertEqual(version_bridge([r],"a","b")["status"],"UNVALIDATED")
        with self.assertRaises(ValueError):version_bridge([r,{**r,"partition":"held_out"}],"a","b")
        with self.assertRaises(ValueError):version_bridge([{**r,"new_raw_sha256":"other"}],"a","b")
        rows=[{**r,"group_id":str(i),"partition":"development" if i<30 else "held_out"} for i in range(60)]
        self.assertEqual(version_bridge(rows,"a","b")["status"],"REVIEW_CANDIDATE")
if __name__=="__main__":unittest.main()
