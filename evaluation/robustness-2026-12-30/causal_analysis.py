"""Offline paired cluster-randomized analysis and sensitivity helpers.
No live data supplied; synthetic tests only. No network calls."""
import math,random,itertools,statistics
from collections import defaultdict,Counter
from decimal import Decimal
SEED=62020261230
def mean(x):return sum(x)/len(x) if x else None
def holm(pvals):
    ordered=sorted([(k,p) for k,p in pvals.items() if p is not None],key=lambda x:(x[1],x[0]))
    # Include planned but unmeasured hypotheses in family size; do not make them significant.
    m=len(pvals);out={k:None for k in pvals};running=0
    for i,(k,p) in enumerate(ordered):running=max(running,min(1,(m-i)*p));out[k]=running
    return out
def randomization_p(diffs,seed=SEED):
    if not diffs:return None
    obs=abs(sum(diffs));n=len(diffs)
    if n<=18:
        signs=itertools.product((-1,1),repeat=n);denom=2**n
        return sum(abs(sum(d*s for d,s in zip(diffs,sign)))>=obs-1e-12 for sign in signs)/denom
    rng=random.Random(seed);N=20000
    return (1+sum(abs(sum(d*rng.choice((-1,1)) for d in diffs))>=obs-1e-12 for _ in range(N)))/(N+1)
def interval_quantiles(values):
    v=sorted(values)
    if not v:return None
    return [v[int((len(v)-1)*.025)],v[int((len(v)-1)*.975)]]
def cluster_bootstrap(diffs,seed=SEED):
    if len(diffs)<2:return None
    rng=random.Random(seed);return interval_quantiles([mean([rng.choice(diffs) for _ in diffs]) for _ in range(4000)])
def outcome_bounds(value):
    if value is None:return (0.,1.)
    if not isinstance(value,(int,float)) or isinstance(value,bool) or not math.isfinite(value) or not 0<=value<=1:raise ValueError("Outcome must be measured fraction in [0,1] or null")
    return (float(value),float(value))
def paired_effect(rows,planned_regimes):
    """Rows: one fixed matched pair within one prespecified regime. Rates computed
    from a fully captured fixed within-domain repeat set; unknown instead of partial rates.
    No cross-regime pooling. If any pair is censored, no randomization p-value claimed."""
    if not isinstance(planned_regimes,dict):raise ValueError("Frozen planned regime-to-pair roster required")
    expected={(regime,pid):assignment for regime,roster in planned_regimes.items() for pid,assignment in roster.items()}
    strata=defaultdict(list);seen=set()
    for r in rows:
        regime=r["regime"];pid=r["pair_id"]
        if (regime,pid) not in expected or (regime,pid) in seen:raise ValueError("Unplanned regime/pair or duplicate pair")
        if r.get("assignment_verified") is not True or r.get("same_snapshot") is not True or r.get("consent_verified") is not True:raise ValueError("Unverified assignment, consent or model regime")
        frozen=expected[(regime,pid)]
        if (r.get("treat_domain"),r.get("control_domain"))!=tuple(frozen):raise ValueError("Frozen randomized assignment changed")
        if r.get("treat_domain")==r.get("control_domain") or not r.get("treat_domain") or not r.get("control_domain"):raise ValueError("Distinct domain clusters required")
        seen.add((regime,pid));strata[regime].append(r)
    if seen!=set(expected):raise ValueError("Missing planned pairs: supply null outcomes, not omissions")
    results={}
    for regime in planned_regimes:
        vals=strata[regime];diffs=[];lows=[];highs=[];domains=set()
        for r in vals:
            if r["treat_domain"] in domains or r["control_domain"] in domains:raise ValueError("Reused domain cluster within regime")
            domains.update([r["treat_domain"],r["control_domain"]])
            values=[r[k] for k in ("treat_post","treat_pre","control_post","control_pre")]
            b=[outcome_bounds(v) for v in values]
            lows.append(b[0][0]-b[1][1]-b[2][1]+b[3][0]);highs.append(b[0][1]-b[1][0]-b[2][0]+b[3][1])
            if all(v is not None for v in values):diffs.append(values[0]-values[1]-values[2]+values[3])
        complete=bool(vals) and len(diffs)==len(vals)
        results[regime]={"pairs":len(vals),"complete_pairs":len(diffs),"observed_complete_case_effect":mean(diffs),"itt_missing_bounds":[mean(lows),mean(highs)] if vals else None,"randomization_p":randomization_p(diffs) if complete else None,"paired_cluster_bootstrap_95":cluster_bootstrap(diffs) if complete else None,"status":"COMPLETE" if complete else "INCOMPLETE"}
    adjusted=holm({k:v["randomization_p"] for k,v in results.items()})
    for k,v in results.items():v["holm_p"]=adjusted[k]
    return results
def beta_log(a,b):return math.lgamma(a)+math.lgamma(b)-math.lgamma(a+b)
def betalognorm(y,n,a,b):return beta_log(y+a,n-y+b)-beta_log(a,b)
def hierarchical_sensitivity(clusters, *, gold=None,draws=2000,seed=SEED):
    """Secondary descriptive per-arm/per-regime posterior. Hyperprior grid over mu
    and concentration, beta-binomial cluster rates, independent beta censor model.
    Missing outcome risk varies by preregistered odds multipliers 0.25,1,4.
    Optional rater sensitivity/specificity drawn from independently adjudicated
    gold confusion counts. No unverified rating error correction or causal claim."""
    if not clusters:return None
    for c in clusters:
        if any(type(c[k]) is not int for k in ("success","observed","planned")) or not 0<=c["success"]<=c["observed"]<=c["planned"] or c["planned"]==0:raise ValueError("Invalid counts")
    if not any(c["observed"] for c in clusters):return None
    grid=[]
    for mi in range(1,40):
        mu=mi/40
        for kap in (2,5,10,20,50):
            lw=sum(betalognorm(c["success"],c["observed"],mu*kap,(1-mu)*kap) for c in clusters)
            grid.append((mu,kap,lw))
    top=max(x[2] for x in grid);weights=[math.exp(v-top) for _,_,v in grid];rng=random.Random(seed)
    samples={str(k):[] for k in (.25,1.,4.)};censor=[];corrected=gold is not None
    if gold is not None:
        if any(type(gold.get(k)) is not int or gold[k]<0 for k in ("tp","fn","tn","fp")) or gold["tp"]+gold["fn"]<30 or gold["tn"]+gold["fp"]<30:raise ValueError("Independent gold calibration insufficient")
    omitted=0
    for _ in range(draws):
        mu,kap,_=rng.choices(grid,weights=weights,k=1)[0]
        se=sp=None
        if corrected:
            se=rng.betavariate(gold["tp"]+.5,gold["fn"]+.5);sp=rng.betavariate(gold["tn"]+.5,gold["fp"]+.5)
            if se+sp<=1.01:omitted+=1;continue
        rates={k:[] for k in samples};miss=[]
        for c in clusters:
            y,n,t=c["success"],c["observed"],c["planned"];p=rng.betavariate(y+mu*kap,n-y+(1-mu)*kap);m=rng.betavariate(t-n+.5,n+.5);miss.append(m)
            if corrected:p=max(0,min(1,(p+sp-1)/(se+sp-1)))
            for k in rates:
                kf=float(k);missing=kf*p/(1-p+kf*p);rates[k].append((1-m)*p+m*missing)
        censor.append(mean(miss))
        for k in samples:samples[k].append(mean(rates[k]))
    return {"clusters":len(clusters),"draws_retained":draws-omitted,"censoring_posterior_95":interval_quantiles(censor),"rater_error_adjusted":corrected,"scenarios":{k:{"posterior_mean":mean(v),"credible_95":interval_quantiles(v)} for k,v in samples.items()},"note":"Model-based descriptive sensitivity, not causal lift. Regime and arm must be separate. Missingness odds multipliers are assumptions, not learned MNAR parameters."}
def cohen_kappa(pairs):
    if not pairs:return None
    n=len(pairs);labels=set(itertools.chain.from_iterable(pairs));po=sum(x==y for x,y in pairs)/n;pe=sum(sum(x==l for x,_ in pairs)*sum(y==l for _,y in pairs)/n**2 for l in labels)
    return (po-pe)/(1-pe) if pe<1 else None
def fleiss_kappa(rows):
    if not rows:return None
    n=len(rows[0]);N=len(rows)
    if n<2 or any(len(r)!=n for r in rows):raise ValueError("Constant rater count required")
    labels=Counter(itertools.chain.from_iterable(rows));pbar=sum(sum(v*(v-1) for v in Counter(r).values())/(n*(n-1)) for r in rows)/N;pe=sum((v/(N*n))**2 for v in labels.values())
    return (pbar-pe)/(1-pe) if pe<1 else None
def rater_gate(pairs,gold_correct):
    k=cohen_kappa(pairs);a=mean(gold_correct);return {"reviewed":len(pairs),"kappa":k,"gold_n":len(gold_correct),"gold_accuracy":a,"gate":"PASS" if len(pairs)>=30 and len(gold_correct)>=10 and k is not None and k>=.8 and a is not None and a>=.9 else "HOLD"}

def version_bridge(rows,old_version,new_version):
    """Offset bridge fit on development entity clusters, evaluated only on
    untouched held-out clusters with matched raw evidence hash and declared versions.
    At least 30 distinct groups in each split. No automatic conversion or release."""
    splits={"development":{},"held_out":{}};seen=set()
    for row in rows:
        gid=row["group_id"];split=row["partition"]
        if split not in splits or gid in seen or row.get("old_version")!=old_version or row.get("new_version")!=new_version or not row.get("same_regime") or not row.get("old_raw_sha256") or row.get("old_raw_sha256")!=row.get("new_raw_sha256"):raise ValueError("Invalid, duplicate or non-equivalent bridge record")
        seen.add(gid)
        a,b=row.get("old_score"),row.get("new_score")
        if a is None or b is None:continue
        if any(not isinstance(x,(int,float)) or not math.isfinite(x) or not 0<=x<=100 for x in (a,b)):raise ValueError("Invalid score")
        splits[split][gid]=b-a
    counts={k:len(v) for k,v in splits.items()}
    if min(counts.values())<30:return {"status":"UNVALIDATED","complete_clusters":counts,"transfer":None}
    train=list(splits["development"].values());hold=list(splits["held_out"].values())
    offset=mean(train);interval=interval_quantiles(train)
    coverage=sum(interval[0]<=d<=interval[1] for d in hold)/len(hold)
    mae=mean([abs(d-offset) for d in hold])
    return {"status":"REVIEW_CANDIDATE" if coverage>=.90 and mae<=5 else "HOLD","complete_clusters":counts,"offset_estimate":offset,"development_transfer_interval":interval,"heldout_coverage":coverage,"heldout_mae":mae,"note":"Empirical transfer interval, not a confidence interval or approval to compare unlike constructs. Do not convert historical results until independent review."}
