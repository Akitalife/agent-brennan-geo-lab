import tempfile
import unittest
from datetime import timedelta
from pathlib import Path
from unittest.mock import patch
import monitor as m
from workflow import digest,read,write_once

class TestMonitor(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.folder=Path(self.temp.name)
        self.plan=m.make_plan("example.com",["/","/geo/"],1,4,2)
        write_once(self.folder/"plan.json",self.plan)
        self.start=m.date(self.plan["started_at"]);self.calls=[]
    def tearDown(self):self.temp.cleanup()
    def approve(self):write_once(self.folder/"approval.json",{"plan_sha256":digest(self.plan)})
    def tick(self,h=0):return m.tick(self.folder,self.fetch,lambda:self.start+timedelta(hours=h))
    def fetch(self,url):
        self.calls.append(url)
        if url.endswith("robots.txt"):return 200,{},b"User-agent: *\nAllow: /"
        return 200,{"Content-Type":"text/html"},f'<title>GEO</title><h1>GEO</h1><link rel="canonical" href="{url}">'.encode()
    def test_approval(self):
        with self.assertRaises(ValueError):self.tick()
        self.assertEqual(self.calls,[])
    def test_goal_and_due(self):
        self.approve();self.assertEqual(self.tick()["runs"],1)
        self.assertEqual(self.tick(.5)["runs"],1)
        self.assertEqual(self.tick(1)["status"],"goal_verified")
        self.assertEqual(self.tick(2)["runs"],2)
        self.assertEqual(len(self.calls),6)
    def test_robot_denial(self):
        self.approve()
        self.fetch=lambda url:(200,{},b"User-agent: *\nDisallow: /")
        self.assertEqual(self.tick()["status"],"stopped_review_required")
        self.assertEqual(self.tick(1)["http_requests_recorded"],1)
    def test_security_wall(self):
        self.approve();old=self.fetch
        self.fetch=lambda url:old(url) if url.endswith("robots.txt") else (403,{},b"")
        self.assertEqual(self.tick()["status"],"stopped_review_required")
        self.assertEqual(self.tick(1)["http_requests_recorded"],2)
    def test_adaptive_selection(self):
        self.approve();old=self.fetch
        self.fetch=lambda url:(404,{},b"") if url.endswith("/geo/") else old(url)
        self.tick();self.tick(1);self.calls.clear()
        self.fetch=old
        self.tick(2);self.assertNotIn("https://example.com/",self.calls)
        self.assertEqual(self.tick(3)["status"],"goal_verified")
    def test_tamper(self):
        self.approve();self.tick()
        p=self.folder/"run-001.json";r=read(p);r["requests"]=0;p.write_text(__import__("json").dumps(r))
        with self.assertRaises(ValueError):self.tick(1)
    def test_stop(self):
        self.approve();write_once(self.folder/"STOP",{})
        self.assertEqual(self.tick()["status"],"operator_stopped");self.assertEqual(self.calls,[])
    def test_ambiguous_dispatch(self):
        self.approve();write_once(self.folder/"attempt.json",{})
        with self.assertRaises(ValueError):self.tick()
        self.assertEqual(self.calls,[])
    def test_redirect_stop(self):
        self.assertEqual(m.inspect("https://example.com/",301,{},b"")["outcome"],"stop")
    def test_noindex(self):
        r=m.inspect("https://example.com/",200,{"content-type":"text/html","X-Robots-Tag":"noindex"},b"<title>x</title><h1>x</h1>")
        self.assertFalse(r["checks"]["no_noindex_directive"])
    def test_scope(self):
        for path in ["//foo","/../foo","/a?token=x","https://other.com/"]:
            with self.assertRaises(ValueError):m.make_plan("example.com",[path])
    def test_cap(self):
        self.approve();old=self.fetch
        self.fetch=lambda url:old(url) if url.endswith("robots.txt") else (404,{},b"")
        for h in range(4):s=self.tick(h)
        self.assertEqual(s["status"],"run_cap_reached")
        self.assertEqual(s["http_requests_recorded"],12)

if __name__=="__main__":unittest.main()
