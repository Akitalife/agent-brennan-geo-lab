"""Regression tests use invented, non-measured evidence; never publish as observations."""
import csv, shutil, tempfile, unittest
from pathlib import Path
from analyse import SCHEMA, analyse, read, jaccard
BASE=Path(__file__).resolve().parent
class TestKit(unittest.TestCase):
 def setUp(self):
    self.t=tempfile.TemporaryDirectory(); self.root=Path(self.t.name)
    for k in SCHEMA:shutil.copyfile(BASE/k,self.root/k)
    self.p=read(self.root,'planned_slots.csv')
 def tearDown(self): self.t.cleanup()
 def append(self, name, row):
    with (self.root/name).open('a',encoding='utf-8',newline='') as f:
        csv.DictWriter(f,SCHEMA[name].split()).writerow(row)
 def record(self, slot=None, **changes):
    s=slot or self.p[0]; x=dict.fromkeys(SCHEMA['run_log.csv'].split(),'')
    x.update({k:s[k] for k in ('slot_id','query_id','exact_query','engine','run_number')})
    x.update(attempt_number='1',run_id='synthetic-'+s['slot_id'],chat_token='chat-'+s['slot_id'],timestamp='2026-12-29T12:00:00+00:00',status='completed',visible_model='fixture-model',surface_notes='fixture',setting_stratum='fixture-01',login_state='signed_out',session_mode='incognito',fresh_chat='yes',memory_disabled='yes',custom_instructions_disabled='yes',device='desktop',region='UK',region_notes='fixture only',searched_web='yes',citation_coverage='complete',entity_coverage='complete',citation_count='0',brand_or_domain_mentioned='no',recommendation_language='none')
    x.update(changes);self.append('run_log.csv',x);return x
 def test_blank_templates(self):
    a=analyse(self.root);self.assertEqual(a['planned_slots'],75);self.assertEqual(a['eligible_independent_slots'],0);self.assertIsNone(a['all_eligible_descriptive']['any_citation']['rate']);self.assertFalse(a['full_coverage_gate_met'])
 def test_one_observed_zero(self):
    self.record();a=analyse(self.root);self.assertEqual(a['eligible_independent_slots'],1);self.assertEqual(a['all_eligible_descriptive']['any_citation']['rate'],0)
 def test_changed_prompt(self):
    self.record(exact_query='changed');self.assertRaises(ValueError,analyse,self.root)
 def test_duplicate_run(self):
    self.record();self.record();self.assertRaises(ValueError,analyse,self.root)
 def test_duplicate_chat(self):
    a=self.record();self.record(self.p[1],chat_token=a['chat_token']);self.assertRaises(ValueError,analyse,self.root)
 def test_no_timezone(self):
    self.record(timestamp='2026-12-29T12:00:00');self.assertRaises(ValueError,analyse,self.root)
 def test_unknown_coverage_not_zero(self):
    self.record(citation_coverage='unassessed',citation_count='');a=analyse(self.root);self.assertIsNone(a['all_eligible_descriptive']['any_citation']['rate'])
 def test_unknown_with_fake_zero_rejected(self):
    self.record(citation_coverage='unassessed');self.assertRaises(ValueError,analyse,self.root)
 def test_wrong_citation_count(self):
    self.record(citation_count='2');self.assertRaises(ValueError,analyse,self.root)
 def test_changed_frozen_bytes(self):
    with (self.root/'questions.csv').open('a') as f:f.write('\n')
    self.assertRaises(ValueError,analyse,self.root)
 def test_partial_region_excluded(self):
    self.record(region='unknown');a=analyse(self.root);self.assertEqual(a['completed_slots'],1);self.assertEqual(a['eligible_independent_slots'],0)
 def test_repeat_completed_refused(self):
    self.record();self.record(attempt_number='2',run_id='retry',chat_token='new');self.assertRaises(ValueError,analyse,self.root)
 def test_two_matched_nonempty_sets(self):
    a=self.record(citation_count='1',brand_or_domain_mentioned='yes',recommendation_language='present')
    slot=next(x for x in self.p if x['engine']==a['engine'] and x['query_id']==a['query_id'] and x['run_number']=='2')
    b=self.record(slot,citation_count='1',brand_or_domain_mentioned='yes',recommendation_language='present',timestamp='2026-12-30T12:00:00+00:00')
    for x in (a,b):
        self.append('links.csv',dict(run_id=x['run_id'],ordinal='1',kind='inline_citation',exact_url='https://example.com/fixture',source_type='other',notes='synthetic'))
        for role in ('candidate','recommended'):
            self.append('entities.csv',dict(run_id=x['run_id'],ordinal='1',role=role,name='Synthetic example entity',notes='fixture'))
    j=analyse(self.root)['within_engine_pairs'][a['engine']]
    self.assertEqual(j['citation_hostname']['pairwise_jaccard']['mean'],1);self.assertEqual(j['recommended']['pairwise_jaccard']['n'],1)
 def test_empty_union(self):
    self.assertIsNone(jaccard(set(),set()));self.assertEqual(jaccard(set(),{'a'}),0)
 def test_full_grid_gate(self):
    for s in self.p:self.record(s)
    a=analyse(self.root);self.assertTrue(a['full_coverage_gate_met']);self.assertEqual(a['eligible_independent_slots'],75)
 def test_mixed_settings(self):
    first=self.record();slot=next(x for x in self.p if x['engine']==first['engine'] and x['slot_id']!=first['slot_id'])
    self.record(slot,visible_model='second fixture',setting_stratum='fixture-02')
    a=analyse(self.root);self.assertEqual(a['eligible_independent_slots'],2);self.assertEqual(a['single_stratum_slots'],0)
 def test_invalid_setting_reuse(self):
    a=self.record();slot=next(x for x in self.p if x['engine']==a['engine'] and x['slot_id']!=a['slot_id']);self.record(slot,visible_model='changed');self.assertRaises(ValueError,analyse,self.root)
if __name__=='__main__':unittest.main()
