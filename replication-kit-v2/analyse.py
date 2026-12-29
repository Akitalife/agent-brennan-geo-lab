"""Offline v2 validator and aggregate-only analysis. Python 3.10+."""
import argparse,csv, hashlib,itertools,json,statistics
from collections import Counter,defaultdict
from datetime import datetime
from pathlib import Path
from urllib.parse import urlsplit

SCHEMA = {
'questions.csv':'query_id intent exact_query',
'planned_slots.csv':'order slot_id query_id exact_query engine run_number',
'run_log.csv':'slot_id query_id exact_query engine run_number attempt_number run_id chat_token timestamp status visible_model surface_notes setting_stratum login_state session_mode fresh_chat memory_disabled custom_instructions_disabled device region region_notes searched_web citation_coverage entity_coverage citation_count brand_or_domain_mentioned target_cited recommendation_language source_types_observed notes',
'links.csv':'run_id ordinal kind exact_url source_type notes',
'entities.csv':'run_id ordinal role name notes'}
FROZEN = {'questions.csv': 'a0dff5d7bee45a45676cdbb816e5d6ed0e52854c32b857191b46e73657b9ef22', 'planned_slots.csv': 'c8ca8d7186ac08d93a2ba650bf3fcfb9114babbc3b755bcb276def88622914c2'}
ENGINES=('ChatGPT','Perplexity','Gemini')
TRI={'yes','no','unknown'}
COV={'complete','partial','unassessed'}
STATUS={'completed','partial','quota','unavailable','error'}
LINKS={'inline_citation','source_card','retrieved_result'}
TYPES={'official','academic','news','review','forum','commercial','government','other','unknown'}
ROLES={'candidate','recommended','other'}

def require(b,msg):
    if not b: raise ValueError(msg)
def read(root,name):
    with (root/name).open(encoding='utf-8-sig',newline='') as f:
        r=csv.DictReader(f); require(r.fieldnames==SCHEMA[name].split(),f'{name}: wrong header')
        rows=list(r)
        require(all(None not in x and all(v is not None for v in x.values()) for x in rows),f'{name}: malformed row')
        return rows
def integer(s): return int(s) if s.isdigit() and int(s)>0 else 0
def date(s):
    try:
        t=datetime.fromisoformat(s.replace('Z','+00:00'))
        require(t.tzinfo is not None and t.utcoffset() is not None,'timezone required')
        return t
    except (ValueError,TypeError): raise ValueError('timestamp must include explicit timezone')
def host(u):
    if not u:return None
    try:
        p=urlsplit(u)
        require(p.scheme in {'http','https'} and p.hostname and not p.username and not p.password and not any(c.isspace() for c in u),'invalid public URL')
        require(p.hostname not in {'localhost'} and not p.hostname.endswith(('.local','.internal')),'nonpublic hostname')
        return p.hostname.lower()
    except ValueError: raise ValueError('invalid public URL; review private data before recording')
def norm(name):return ' '.join(name.casefold().split())
def rate(a,b):return {'numerator':a,'denominator':b,'rate':round(a/b,6) if b else None}
def stats(vals):return {'n':len(vals),'mean':round(statistics.mean(vals),6) if vals else None,'min':min(vals) if vals else None,'max':max(vals) if vals else None}
def jaccard(a,b):
    return len(a&b)/len(a|b) if a|b else None
def eligible(r):
    return (r['status']=='completed' and r['session_mode'] in {'temporary','incognito'} and
            all(r[k]=='yes' for k in ('fresh_chat','memory_disabled','custom_instructions_disabled')) and
            r['region']=='UK' and r['region_notes'].strip() and r['login_state']!='unknown' and
            r['visible_model'].strip() and r['surface_notes'].strip() and r['device'].strip())
def validate(root):
    for name, digest in FROZEN.items():
        require(hashlib.sha256((root/name).read_bytes()).hexdigest()==digest, f'{name}: frozen bytes changed')
    q,p,r,l,e=(read(root,k) for k in SCHEMA)
    questions={x['query_id']:x['exact_query'] for x in q}
    require(len(q)==len(questions)==5,'expected five unique frozen questions')
    slots={x['slot_id']:x for x in p}
    require(len(p)==len(slots)==75,'expected 75 unique planned slots')
    require({(x['engine'],x['query_id'],integer(x['run_number'])) for x in p} ==
            set(itertools.product(ENGINES,questions,range(1,6))),'invalid slot grid')
    require([integer(x['order']) for x in p]==list(range(1,76)),'slot order must be 1..75')
    require(all(questions[x['query_id']]==x['exact_query'] for x in p),'plan prompt mismatch')
    runs={};tokens=set(); attempts=defaultdict(list); strata={}
    for x in r:
        key=x['run_id'];slot=slots.get(x['slot_id'])
        require(key and key not in runs,'duplicate/missing run_id')
        require(slot is not None,'unknown slot')
        require(all(x[k]==slot[k] for k in ['query_id','engine','run_number','exact_query']),'changed frozen question or slot')
        require(integer(x['attempt_number'])>0,'bad attempt number')
        date(x['timestamp'])
        require(x['status'] in STATUS,'invalid status')
        require(x['login_state'] in {'signed_in','signed_out','unknown'},'invalid login state')
        require(x['session_mode'] in {'temporary','incognito','other','unknown'},'invalid session mode')
        require(x['region'] in {'UK','other','unknown'},'invalid region')
        require(all(x[k] in TRI for k in ['fresh_chat','memory_disabled','custom_instructions_disabled','searched_web','brand_or_domain_mentioned']),'invalid tri-state')
        require(x['citation_coverage'] in COV and x['entity_coverage'] in COV,'invalid coverage')
        require(x['recommendation_language'] in {'present','none','unknown'},'invalid recommendation language')
        require(not x['target_cited'],'target not frozen; leave target_cited blank')
        require(x['citation_count'].isdigit() if x['citation_coverage']=='complete' else not x['citation_count'],'citation count only for fully assessed runs')
        if x['status'] in {'completed','partial'}:
            require(x['chat_token'] and x['setting_stratum'] and x['visible_model'] and x['surface_notes'] and x['device'],'missing session provenance')
        if x['chat_token']:
            require(x['chat_token'] not in tokens,'chat token reused');tokens.add(x['chat_token'])
        if x['setting_stratum']:
            sk=(x['engine'],x['setting_stratum'])
            sig=tuple(x[k] for k in ['visible_model','surface_notes','login_state','session_mode','memory_disabled','custom_instructions_disabled','device','region'])
            require(sk not in strata or strata[sk]==sig,'changed settings need separate stratum');strata[sk]=sig
        attempts[x['slot_id']].append(x); runs[key]=x
    for xs in attempts.values():
        xs.sort(key=lambda x:integer(x['attempt_number']))
        require([integer(x['attempt_number']) for x in xs]==list(range(1,len(xs)+1)),'attempt sequence invalid')
        require(all(date(a['timestamp'])<=date(b['timestamp']) for a,b in zip(xs,xs[1:])),'attempt timestamps out of sequence')
        require(not any(x['status']=='completed' for x in xs[:-1]),'rerun of completed slot')
    links=defaultdict(list); ents=defaultdict(list); seen=set()
    for x in l:
        require(x['run_id'] in runs and integer(x['ordinal']) and x['kind'] in LINKS and x['source_type'] in TYPES,'invalid link row')
        k=(x['run_id'],x['kind'],x['ordinal']);require(k not in seen,'duplicate link ordinal');seen.add(k)
        require(x['kind']!='inline_citation' or x['exact_url'],'inline citation requires exact URL')
        host(x['exact_url']);links[x['run_id']].append(x)
    seen=set()
    for x in e:
        require(x['run_id'] in runs and integer(x['ordinal']) and x['role'] in ROLES and norm(x['name']),'invalid entity row')
        k=(x['run_id'],x['role'],x['ordinal']);require(k not in seen,'duplicate entity ordinal');seen.add(k);ents[x['run_id']].append(x)
    for k,x in runs.items():
        citations={z['exact_url'] for z in links[k] if z['kind']=='inline_citation'}
        require(x['citation_coverage']!='unassessed' or not citations,'unassessed citation has positive entries')
        require(x['entity_coverage']!='unassessed' or not ents[k],'unassessed entities have positive entries')
        if x['citation_coverage']=='complete':require(int(x['citation_count'])==len(citations),'citation count does not match distinct exact cited URLs')
        if x['entity_coverage']=='complete':
            require(x['brand_or_domain_mentioned']!='unknown' and x['recommendation_language']!='unknown','completed entity inspection needs yes/no observation')
            require(x['recommendation_language']==('present' if any(y['role']=='recommended' for y in ents[k]) else 'none'),'recommendation coding mismatch')
            require(x['brand_or_domain_mentioned']==('yes' if ents[k] else 'no'),'entity mention coding mismatch')
    return slots,runs,attempts,links,ents

def analyse(root):
    slots,runs,attempts,links,ents=validate(root)
    completed=[x for x in runs.values() if x['status']=='completed']
    controlled=[x for x in completed if eligible(x)]
    # A single stratum per engine: more than one is not a fully matched pilot.
    by_engine=defaultdict(set)
    for x in controlled:by_engine[x['engine']].add(x['setting_stratum'])
    fixed=[x for x in controlled if len(by_engine[x['engine']])==1]
    def cite_set(x):return {host(z['exact_url']) for z in links[x['run_id']] if z['kind']=='inline_citation'}
    def entity_set(x,role):return {norm(z['name']) for z in ents[x['run_id']] if z['role']==role}
    def measured_cite(x):return x['searched_web']=='yes' and x['citation_coverage']=='complete'
    def measured_entity(x):return x['entity_coverage']=='complete'
    def summaries(xs):
        inspected=[x for x in xs if measured_entity(x)]
        cite=[x for x in xs if measured_cite(x)]
        search=[x for x in xs if x['searched_web']!='unknown']
        return {'eligible_runs':len(xs),'web_search':rate(sum(x['searched_web']=='yes' for x in search),len(search)),
                'search_unknown':len(xs)-len(search),'citation_assessable':len(cite),
                'any_citation':rate(sum(int(x['citation_count'])>0 for x in cite),len(cite)),
                'distinct_inline_citations':stats([int(x['citation_count']) for x in cite]),
                'entity_assessable':len(inspected),'any_mention':rate(sum(x['brand_or_domain_mentioned']=='yes' for x in inspected),len(inspected)),
                'any_recommendation':rate(sum(x['recommendation_language']=='present' for x in inspected),len(inspected)),
                'source_type_occurrences':dict(sorted(Counter(z['source_type'] for x in cite for z in links[x['run_id']] if z['kind']=='inline_citation').items())),
                'source_cards_observed':sum(z['kind']=='source_card' for x in xs for z in links[x['run_id']]),
                'retrieval_links_observed':sum(z['kind']=='retrieved_result' for x in xs for z in links[x['run_id']])}
    names=('citation_hostname','candidate','recommended')
    def pair_metrics(pairs):
        obs={k:[] for k in names}; eligible_pairs=Counter()
        for a,b in pairs:
            for n in names:
                if n=='citation_hostname':
                    if not (measured_cite(a) and measured_cite(b)):continue
                    x,y=cite_set(a),cite_set(b)
                else:
                    if not (measured_entity(a) and measured_entity(b)):continue
                    x,y=entity_set(a,n),entity_set(b,n)
                eligible_pairs[n]+=1;v=jaccard(x,y)
                if v is not None:obs[n].append(v)
        return {n:{'pairwise_jaccard':stats(obs[n]),'assessed_pairs':eligible_pairs[n],'empty_union_pairs':eligible_pairs[n]-len(obs[n])} for n in names}
    within=[(a,b) for a,b in itertools.combinations(controlled,2) if a['engine']==b['engine'] and a['query_id']==b['query_id'] and a['setting_stratum']==b['setting_stratum'] and a['run_number']!=b['run_number']]
    cross=[(a,b) for a,b in itertools.combinations(fixed,2) if a['engine']!=b['engine'] and a['query_id']==b['query_id'] and a['run_number']==b['run_number']]
    complete_gate=len(fixed)==75
    return {'protocol':'UK multi-engine pilot v2','planned_slots':len(slots),'attempted_slots':len(attempts),
            'attempts':len(runs),'attempt_status':dict(sorted(Counter(x['status'] for x in runs.values()).items())),
            'completed_slots':len(completed),'eligible_independent_slots':len(controlled),'single_stratum_slots':len(fixed),
            'full_coverage_gate_met':complete_gate,'data_quality_review_required':True,
            'engine_strata_counts':{eng:len(by_engine[eng]) for eng in ENGINES},
            'all_eligible_descriptive':summaries(controlled),
            'by_engine_descriptive':{eng:summaries([x for x in controlled if x['engine']==eng]) for eng in ENGINES},
            'within_engine_pairs':{eng:pair_metrics([(a,b) for a,b in within if a['engine']==eng]) for eng in ENGINES},
            'cross_engine_pairs':{f'{a} / {b}':pair_metrics([(r,s) for r,s in cross if {r['engine'],s['engine']}=={a,b}]) for a,b in itertools.combinations(ENGINES,2)},
            'input_sha256':{k:hashlib.sha256((root/k).read_bytes()).hexdigest() for k in SCHEMA},
            'limits':'Descriptive convenience pilot, no universal rank, no causal result. Consumer search indications and participant provenance are not independently authenticated. No source URLs, answers or entity names in aggregate output.'}
def main():
    p=argparse.ArgumentParser();p.add_argument('directory',type=Path);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    if a.out.exists():raise SystemExit('Refusing to overwrite existing report; choose a versioned path')
    try: result=analyse(a.directory)
    except (ValueError,OSError,KeyError) as e:raise SystemExit('Validation failed: '+str(e))
    a.out.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(f"Validated {result['eligible_independent_slots']}/{result['planned_slots']} eligible slots; aggregate saved.")
if __name__=='__main__':main()
