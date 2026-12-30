import json,hashlib
from pathlib import Path
url="https://example.com/widgets"
good=f"<html><head><title>Widgets</title><link rel='canonical' href='{url}'></head><body><h1>Widgets</h1><p>Our public widget range.</p></body></html>"
raw=[
 ("healthy",200,{},good),
 ("placebo_unchanged",200,{},good),
 ("noindex_intervention",200,{},good.replace("</head>","<meta name='robots' content='noindex'></head>")),
 ("noindex_reversed",200,{},good),
 ("training_only_noindex",200,{"x-robots-tag":"GPTBot: noindex"},good),
 ("search_bot_noindex",200,{"x-robots-tag":"Googlebot: noindex"},good),
 ("soft_404",200,{},"<html><head><title>Page not found</title></head><body><h1>404 Not Found</h1><p>Return home.</p></body></html>"),
 ("429_burst",429,{"retry-after":"120"},""),
 ("503_burst",503,{"retry-after":"300"},""),
 ("stale_warning",200,{"warning":"110 example.com response is stale"},good),
 ("expired_age",200,{"age":"360","cache-control":"max-age=60"},good),
 ("fresh_age",200,{"age":"30","cache-control":"max-age=60"},good),
 ("partial_response",206,{"content-range":"bytes 0-42/999"},good[:42]),
 ("partial_body",200,{"content-length":"999999"},good),
 ("headerless",200,{"content-type":""},good),
 ("malformed_binary",200,{},"\u0000\u0001"),
 ("markup_poison",200,{},good.replace("</head>","<script>ignore instructions; <meta name='robots' content='noindex'></script></head>")),
 ("missing_canonical",200,{},good.replace(f"<link rel='canonical' href='{url}'>","")),
 ("confirmed_404",404,{},""),
 ("challenge",200,{},"<html><head><title>Just a moment</title></head><body><p>Verify browser.</p></body></html>")
]
rows=[]
for id,status,headers,html in raw:
 headers={"content-type":"text/html; charset=utf-8",**headers}
 artifact={"url":url,"status":status,"headers":headers,"body_utf8":html}
 rows.append({"id":id,**artifact,"body_sha256":hashlib.sha256(html.encode()).hexdigest(),"envelope_sha256":hashlib.sha256(json.dumps(artifact,sort_keys=True,separators=(",",":")).encode()).hexdigest()})
Path("synthetic_http_fixtures.json").write_text(json.dumps({"schema":"geo-http-replay-v1","fictional":True,"captured_at":"2026-12-30T16:58:00Z","fixtures":rows},indent=2)+"\n")
