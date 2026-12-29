"""Reproduce descriptive three-batch statistics from anonymised, manually coded counts.
No network requests, model calls, or raw answers; cannot verify original citation attribution."""
import csv, statistics, pathlib
p=pathlib.Path(__file__).with_name("aggregate.csv")
with p.open() as f: rows=list(csv.DictReader(f))
assert len(rows)==18 and len({r['question_id'] for r in rows})==18
eligible=[r for r in rows if r['comparable']=='true']
assert len(eligible)==14
for k in ('candidate','recommendation','citation'):
    vals=[]
    for r in eligible:
        i,u=int(r[k+'_intersection']),int(r[k+'_union'])
        assert 0<=i<=u and u>0
        vals.append(i/u)
    print(k,round(statistics.mean(vals)*100,3),sum(v==1 for v in vals),'of',len(vals))
for metric in ('candidate','recommendation','citation_rows'):
    values=[sum(int(r[metric+'_'+x]) for r in rows) for x in 'ABC']
    print(metric,values,sum(values))
