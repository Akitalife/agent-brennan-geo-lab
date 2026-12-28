import copy,unittest
from verify_changes import compare_reports

def make(when, pages, query="Which GEO labs offer evidence?"):
    return {"domain":"example.com","checked_at":when,
           "evidence_status":{"collection_mode":"automatic","ai":{"latest_attempt":{"query":query}}},
           "website_readiness":{"public_page_inspection":{"pages":pages}}}

P={"url":"https://example.com/geo","status":"observed","http_status":200,"title":"","h1_count":0,"meta_description":"initial","canonical":"","noindex_observed":True}

class VerifyTests(unittest.TestCase):
    def test_real_fields_not_causal(self):
        old=make("2026-12-26T12:00:00Z",[P]); new=make("2026-12-27T12:00:00Z",[{**P,"title":"GEO research","h1_count":1,"meta_description":"Changed","canonical":P["url"],"noindex_observed":False}])
        r=compare_reports(old,new); c={v["check"]:v["status"] for v in r["pages"][0]["checks"]}
        self.assertEqual(c["title"],"previous_missing_title_now_observed")
        self.assertEqual(c["h1_count"],"previous_missing_h1_now_observed")
        self.assertEqual(c["noindex_observed"],"previous_noindex_not_observed")
        self.assertEqual(c["canonical"],"changed")
        self.assertEqual(c["meta_description"],"changed")
        self.assertIn("not proof",r["limitations"])
    def test_missing_html_not_zero(self):
        old=make("2026-12-26T12:00:00Z",[P]); new=make("2026-12-27T12:00:00Z",[{**P,"status":"http_response","http_status":403}])
        r=compare_reports(old,new);c={v["check"]:v["status"] for v in r["pages"][0]["checks"]}
        self.assertEqual(c["title"],"unmeasured");self.assertEqual(c["noindex_observed"],"unmeasured")
    def test_unmatched_not_failure(self):
        old=make("2026-12-26T12:00:00Z",[P]); new=make("2026-12-27T12:00:00Z",[{**P,"url":"https://example.com/new"}])
        r=compare_reports(old,new);self.assertEqual(r["paired_urls"],0);self.assertTrue(all(x["status"]=="unmatched" for x in r["pages"]))
    def test_reject_query_change(self):
        old=make("2026-12-26T12:00:00Z",[P]); new=make("2026-12-27T12:00:00Z",[P],query="Different?")
        with self.assertRaises(ValueError):compare_reports(old,new)
    def test_reject_same_time_and_external_url(self):
        old=make("2026-12-26T12:00:00Z",[P]);new=copy.deepcopy(old)
        with self.assertRaises(ValueError):compare_reports(old,new)
        new=make("2026-12-27T12:00:00Z",[{**P,"url":"https://other.example.org/"}])
        with self.assertRaises(ValueError):compare_reports(old,new)
    def test_http_error_explicitly_recovers(self):
        old=make("2026-12-26T12:00:00Z",[{**P,"status":"http_response","http_status":404}]);new=make("2026-12-27T12:00:00Z",[P])
        r=compare_reports(old,new); c={v["check"]:v["status"] for v in r["pages"][0]["checks"]}
        self.assertEqual(c["http_status"],"previous_http_error_now_html_observed");self.assertEqual(c["title"],"unmeasured")
if __name__=="__main__":unittest.main()
