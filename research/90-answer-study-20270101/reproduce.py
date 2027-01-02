#!/usr/bin/env python3
"""Recompute the published statistics from pseudonymised coded observations.

Python 3.10+ standard library only; no API calls, logins or external files.
This verifies arithmetic given the released coding, not semantic coding accuracy.
"""
import argparse
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
from statistics import mean, median
import json
import math

ROOT = Path(__file__).resolve().parent


def jaccard(a, b):
    """Both empty is undefined. Exactly one empty is 0, if eligible."""
    a, b = set(a), set(b)
    return len(a & b) / len(a | b) if a or b else None


def average(values):
    observed = [x for x in values if x is not None]
    return mean(observed) if observed else None


def load_observations(path):
    rows = json.loads(Path(path).read_text(encoding="utf-8"))
    assert len(rows) == 90, "Expected 90 observations"
    assert len({r["id"] for r in rows}) == 90
    groups = defaultdict(list)
    setfields = {
        "offered_ids": "C", "buyer_selection_ids": "C",
        "competitor_context_ids": "C", "strict_label_ids": "S",
        "hypothetical_stockist_ids": "C", "captured_inline_host_ids": "H",
        "broader_product_example_selection_ids": "C", "ancillary_register_offer_ids": "C",
    }
    for r in rows:
        q = r["question_id"]
        assert r["id"] == f"{q}.{r['repeat']}"
        assert r["repeat"] in (1, 2, 3)
        for key, namespace in setfields.items():
            v = r[key]
            assert isinstance(v, list) and len(v) == len(set(v)), (r["id"], key)
            assert all(x.startswith(q + "-" + namespace) and x[-3:].isdigit() and len(x) == len(q)+5 for x in v)
        for key in ("buyer_selection_ids", "competitor_context_ids", "hypothetical_stockist_ids", "broader_product_example_selection_ids"):
            assert set(r[key]) <= set(r["offered_ids"]), (r["id"], key)
        assert isinstance(r["pasted_source_panel_has_explicit_destination"], bool) if r["source_evidence_kind"] == "pasted_source_panel" else r["pasted_source_panel_has_explicit_destination"] is None
        groups[q].append(r)
    assert len(groups) == 30
    for q, rr in groups.items():
        assert {r["repeat"] for r in rr} == {1, 2, 3}
        assert len({r["question"] for r in rr}) == len({r["sector"] for r in rr}) == 1
        rr.sort(key=lambda r: r["repeat"])
    assert set(Counter(rr[0]["sector"] for rr in groups.values()).values()) == {5}
    return sorted(rows, key=lambda r: r["id"]), groups


def compute(rows, groups):
    pairs, qs = [], []
    for q, rr in groups.items():
        csets = [set(r["offered_ids"]) for r in rr]
        dsets = [set(r["buyer_selection_ids"]) for r in rr]
        cf = Counter(x for s in csets for x in s)
        df = Counter(x for s in dsets for x in s)
        pp = []
        for a, b in combinations(rr, 2):
            ac, bc = a["offered_ids"], b["offered_ids"]
            ad, bd = a["buyer_selection_ids"], b["buyer_selection_ids"]
            ah, bh = a["captured_inline_host_ids"], b["captured_inline_host_ids"]
            pp.append(dict(q=q, sector=a["sector"], pair=f'{a["repeat"]}-{b["repeat"]}',
                candidate_jaccard=jaccard(ac, bc), decision_jaccard=jaccard(ad, bd) if ad and bd else None,
                decision_jaccard_one_empty=jaccard(ad, bd),
                inline_host_jaccard=jaccard(ah, bh) if ah and bh else None,
                strict_label_jaccard=jaccard(a["strict_label_ids"], b["strict_label_ids"])))
        pairs.extend(pp)
        qs.append(dict(q=q, sector=rr[0]["sector"], question=rr[0]["question"],
            candidate_counts=list(map(len,csets)), decision_counts=list(map(len,dsets)),
            candidate_union=len(cf), candidate_3=sum(v==3 for v in cf.values()),
            candidate_2=sum(v==2 for v in cf.values()), candidate_1=sum(v==1 for v in cf.values()),
            candidate_overlap=average(p["candidate_jaccard"] for p in pp),
            decision_union=len(df), decision_3=sum(v==3 for v in df.values()),
            decision_overlap=average(p["decision_jaccard"] for p in pp),
            decision_pairs=sum(p["decision_jaccard"] is not None for p in pp)))
    assert len(pairs)==90 and len(qs)==30
    def aggregate(sub):
        qids={r["q"] for r in sub}
        rr=[r for r in rows if r["question_id"] in qids]
        pp=[p for p in pairs if p["q"] in qids]
        return dict(questions=len(sub),answers=len(rr),
            candidate_mentions=sum(len(r["offered_ids"]) for r in rr),
            decision_mentions=sum(len(r["buyer_selection_ids"]) for r in rr),
            candidate_mean=average(x["candidate_overlap"] for x in sub),
            candidate_median=median(x["candidate_overlap"] for x in sub),
            decision_mean=average(x["decision_overlap"] for x in sub),
            decision_pairs=sum(x["decision_jaccard"] is not None for x in pp),
            decision_questions=sum(x["decision_overlap"] is not None for x in sub),
            decision_all_nonempty_union_mean=average(x["decision_jaccard_one_empty"] for x in pp),
            all_three_candidates=sum(x["candidate_3"] for x in sub),
            candidate_union=sum(x["candidate_union"] for x in sub),
            one_candidate=sum(x["candidate_1"] for x in sub),
            two_candidate=sum(x["candidate_2"] for x in sub),
            all_three_decisions=sum(x["decision_3"] for x in sub),
            decision_union=sum(x["decision_union"] for x in sub))
    s=aggregate(qs)
    s.update(sectors={sector:aggregate([q for q in qs if q["sector"]==sector]) for sector in sorted({q["sector"] for q in qs})},
      excluding_client=aggregate([q for q in qs if q["q"]!="L01"]),
      strict_label_candidate_overlap=average(p["strict_label_jaccard"] for p in pairs),
      candidate_pair_count=len(pairs),decision_nonempty_answers=sum(bool(r["buyer_selection_ids"]) for r in rows),
      competitor_context_answers=sum(bool(r["competitor_context_ids"]) for r in rows),
      source_kinds=dict(Counter(r["source_evidence_kind"] for r in rows)),
      pasted_panel_exact_links=sum(r["pasted_source_panel_has_explicit_destination"] is True for r in rows),
      inline_host_captured=sum(bool(r["captured_inline_host_ids"]) for r in rows),
      inline_host_pairs=sum(p["inline_host_jaccard"] is not None for p in pairs),
      inline_host_overlap=average(p["inline_host_jaccard"] for p in pairs),
      wave23={k:average(p[k] for p in pairs if p["pair"]=="2-3") for k in ("candidate_jaccard","decision_jaccard","inline_host_jaccard")},
      candidate_freq_distribution={str(n):sum(x["candidate_"+str(n)] for x in qs) for n in (1,2,3)})
    elig=[p for p in pairs if p["decision_jaccard"] is not None]
    s["same_eligible_decision_pairs"]=dict(pairs=len(elig),candidate_pair_mean=average(p["candidate_jaccard"] for p in elig),
      decision_pair_mean=average(p["decision_jaccard"] for p in elig),candidate_greater=sum(p["candidate_jaccard"]>p["decision_jaccard"] for p in elig),
      decision_greater=sum(p["decision_jaccard"]>p["candidate_jaccard"] for p in elig))
    rr=groups["R03"]
    altered=next(r for r in rr if r["repeat"]==3)
    assert len(altered["hypothetical_stockist_ids"])==12
    alt=set(altered["offered_ids"])-set(altered["hypothetical_stockist_ids"])
    s["R03_hypothetical_stockists_sensitivity"]={"main":next(q["candidate_overlap"] for q in qs if q["q"]=="R03"),
      "exclude_12":average([jaccard(alt,r["offered_ids"]) for r in rr if r["repeat"]!=3]+[jaccard(rr[0]["offered_ids"],rr[1]["offered_ids"])])}
    assert s["candidate_mentions"]==sum(int(k)*v for k,v in s["candidate_freq_distribution"].items())
    assert s["candidate_union"]==sum(s["candidate_freq_distribution"].values())
    return s, qs, pairs


def coding_sensitivities(rows):
    """Two separately identified reasonable wider coding scopes; not a recoding of the primary result."""
    import copy
    outputs={}
    for label, addition, target in [
        ("broader_product_example", "broader_product_example_selection_ids", "buyer_selection_ids"),
        ("include_ancillary_register_names", "ancillary_register_offer_ids", "offered_ids"),
    ]:
        altered=copy.deepcopy(rows)
        groups=defaultdict(list)
        for r in altered:
            r[target]=sorted(set(r[target])|set(r[addition]))
            groups[r["question_id"]].append(r)
        for rr in groups.values():
            rr.sort(key=lambda r:r["repeat"])
        s, _, _=compute(altered,groups)
        outputs[label]=dict(candidate_mentions=s["candidate_mentions"],decision_mentions=s["decision_mentions"],
            selection_share=s["decision_mentions"]/s["candidate_mentions"],candidate_mean=s["candidate_mean"],
            decision_mean=s["decision_mean"],same_eligible_decision_pairs=s["same_eligible_decision_pairs"])
    return outputs


def compare(expected, actual, path="root"):
    if isinstance(expected, dict):
        assert set(expected)==set(actual), (path,"key mismatch")
        return sum(compare(expected[k],actual[k],path+"."+k) for k in expected)
    if isinstance(expected,float):
        assert isinstance(actual,(int,float)) and math.isclose(expected,actual,rel_tol=1e-12,abs_tol=1e-12),(path,expected,actual)
    else:
        assert actual==expected,(path,expected,actual)
    return 1


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data",type=Path,default=ROOT/"observations.json")
    parser.add_argument("--expected",type=Path,default=ROOT/"expected_results.json")
    parser.add_argument("--output",type=Path,help="Optional new JSON file with computed summary and all pair/question metrics")
    args=parser.parse_args()
    rows, groups=load_observations(args.data)
    s, qs, pairs=compute(rows,groups)
    n=compare(json.loads(args.expected.read_text(encoding="utf-8")),s)
    sensitivity=coding_sensitivities(rows)
    identical=sum(p["candidate_jaccard"]==1 for p in pairs)
    print(f"PASS: {n} frozen summary values reproduced; {len(rows)} coded answers, {len(groups)} complete question triples.")
    print(f"Named provider occurrences: {s['candidate_mentions']}; explicit buyer-selection occurrences: {s['decision_mentions']} ({s['decision_mentions']/s['candidate_mentions']:.1%}).")
    print(f"Mean named-offer overlap: {s['candidate_mean']:.1%}; identical provider sets: {identical}/{len(pairs)}.")
    print(f"Question-weighted conditional selection overlap: {s['decision_mean']:.1%}; same-pair candidate/selection: {s['same_eligible_decision_pairs']['candidate_pair_mean']:.1%}/{s['same_eligible_decision_pairs']['decision_pair_mean']:.1%}.")
    print(f"Missing Sources option: {s['source_kinds']['participant_reports_no_sources_option']} (not zero citations).")
    print("Coding sensitivity: broader product-example selection and ancillary register inclusion (separate scenarios):")
    print(json.dumps(sensitivity,indent=2))
    print("Arithmetic reproducibility only; the public coded sets do not establish independent semantic adjudication.")
    if args.output:
        args.output.write_text(json.dumps(dict(summary=s,coding_sensitivities=sensitivity,question_metrics=qs,pairs=pairs),indent=2)+"\n",encoding="utf-8")

if __name__=="__main__":
    main()
