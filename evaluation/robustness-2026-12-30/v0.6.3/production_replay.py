"""Run against Agent Brennan production parser checkout; no HTTP calls."""
import asyncio,sys,json,hashlib
from pathlib import Path
from unittest.mock import patch,AsyncMock
root=Path(__file__).resolve().parent
sys.path.insert(0,str(Path(sys.argv[1]).resolve()))
import geo_page_inspection as gpi
async def main():
 f=json.loads((root/"synthetic_http_fixtures.json").read_text())
 rows=[]
 for x in f["fixtures"]:
  b=x["body_utf8"].encode()
  assert hashlib.sha256(b).hexdigest()==x["body_sha256"]
  with patch.object(gpi,"public_fetch",new=AsyncMock(return_value=(x["status"],x["headers"],b,x["url"],[],None))):
   p=await gpi.inspect_one({"url":x["url"]},"example.com","widgets",{})
  keep={k:p[k] for k in ("url","status","http_status","reason","evidence_integrity","noindex_observed","noindex_scopes","canonical","body_word_count","retry_after") if k in p}
  if "markup_signals" in p:keep["markup_signals"]={"canonical_elements":p["markup_signals"]["canonical_elements"]}
  rows.append({"id":x["id"],"page":keep})
 (root/"synthetic_parsed_ledger.json").write_text(json.dumps({"schema":"geo-parsed-replay-v1","fictional":True,"rows":rows},indent=2)+"\n")
asyncio.run(main())
