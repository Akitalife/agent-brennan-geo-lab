import copy,json,tempfile,unittest
from pathlib import Path
from reproduce import ROOT, jaccard, load_observations, compute, compare, coding_sensitivities

class TestReplication(unittest.TestCase):
    def setUp(self):
        self.rows,self.groups=load_observations(ROOT/'observations.json')
    def test_jaccard(self):
        self.assertIsNone(jaccard([],[]))
        self.assertEqual(jaccard([],['A']),0)
        self.assertEqual(jaccard(['A','B'],['B','C']),1/3)
        self.assertEqual(jaccard(['A'],['A']),1)
    def test_frozen(self):
        summary,qs,pairs=compute(self.rows,self.groups)
        self.assertEqual(compare(json.loads((ROOT/'expected_results.json').read_text()),summary),154)
        self.assertEqual(len(qs),30)
        self.assertEqual(len(pairs),90)
        self.assertEqual(sum(p['candidate_jaccard']==1 for p in pairs),0)
    def test_broader_scope(self):
        a=coding_sensitivities(self.rows)
        self.assertEqual(a['broader_product_example']['decision_mentions'],619)
        self.assertAlmostEqual(a['broader_product_example']['decision_mean'],0.44960483149737996)
        self.assertEqual(a['include_ancillary_register_names']['candidate_mentions'],1274)
        self.assertAlmostEqual(a['include_ancillary_register_names']['candidate_mean'],0.516216867873427)
    def test_duplicate_rejected(self):
        bad=copy.deepcopy(self.rows);bad[1]=bad[0]
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'bad.json';p.write_text(json.dumps(bad))
            with self.assertRaises(AssertionError):load_observations(p)
    def test_invalid_selection_rejected(self):
        bad=copy.deepcopy(self.rows)
        bad[0]['buyer_selection_ids'].append(bad[0]['question_id']+'-C999')
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'bad.json';p.write_text(json.dumps(bad))
            with self.assertRaises(AssertionError):load_observations(p)
    def test_mutated_result_rejected(self):
        s,_,_=compute(self.rows,self.groups)
        s['decision_mentions']-=1
        with self.assertRaises(AssertionError):compare(json.loads((ROOT/'expected_results.json').read_text()),s)

if __name__=='__main__': unittest.main()
