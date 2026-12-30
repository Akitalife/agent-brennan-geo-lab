# Agent Brennan GEO v0.8 beta: earned evidence score
2026-12-30. This is an operational product rubric, not an empirically calibrated search ranking or predicted citation probability. Version 0.7 remains immutable. Do not compare numeric changes across versions as SEO gains.

## Fixed point budget
| Category | Max | Explicit checks |
|---|---:|---|
| SEO foundations | 30 | 25 gated technical/on-page checklist; 5 observed sitemap |
| Answerability & content | 18 | captured candidate passage 4; readable blocks 3; long-content sections 3; main landmark 2; non-empty headings 1; hierarchy 1; JSON-LD syntax hygiene 2; fragment destinations 2 |
| Agent readiness | 7 | valid optional llms.txt 5; published same-domain agent endpoint pointer 2 |
| Trust & establishment | 15 | contact 2; identity/About 2; review pointers 2; external/social routes 2; observed domain lookup 2; corroborating exact-linked public channels 5 |
| Exact-question web discovery | 15 | exact query list match rate; coverage min(1, list count/2, unique eligible URL count/10) |
| AI visibility | 15 | confirmed search-enabled API citation 10; repeated native citation evidence 5 |

Each check has maximum w, observed fraction f and assessed coverage c, each bounded 0–1. Earned = w*f*c. Missing evidence earns zero *available* points, not a confirmed negative. The integer headline floors the sum and applies the strictest confirmed technical cap. Coverage is the sum of w*c. The possible upper bound is ceil(earned + 100 − coverage), capped at the confirmed cap. A fully uninspected site does not receive an overall numeric headline. The full SEO rating uses the lower of gated technical and on-page scores; partial contributes the lower of the observed technical fraction, passed on-page fraction, and shared coverage. No renormalisation to 100. Partial and complete states are explicitly marked. Branded or domain-qualified lookup does not earn unbranded discovery/AI points. The executive score and hero use identical calculation.

The content category measures structural and passage availability only. A captured excerpt is a candidate, not an entailment judgment. Numbers, quotations and arbitrary tables do not receive automatic points simply for existing. Valid absent JSON-LD is not a defect. The agent guide is optional and hypothesis-led; malformed or absent gets no guide points, not a search eligibility failure. A pointer is not proof a server is reachable or safe.

Corroborating sources are exact domain-linked matches from bounded completed public channels, not necessarily independent editorial endorsement. Coverage saturates at three completed channels and earned match credit at three; unavailable channels stay unknown. Public review pointers are not verified reviews. Registration date, live-only sources not licensed for scoring, connected private Google metrics and other context remain separate; no double counting, no ranking bonus from unrelated references.

Native citation component: at least two distinct full captured answers per surface, exact original question and matching URL; three surfaces for full coverage. Per-surface hit rate equally weighted; duplicates excluded. User-supplied evidence not independently authenticated. One verified API answer is a narrower real observation, not an independent consumer capture. No extra calls in v0.8.

## Research calibration
Primary research https://arxiv.org/abs/2311.09735 (KDD 2024) motivates studying answer passages, statistics and quotations, with domain-specific effects. Official guidance https://developers.google.com/search/docs/fundamentals/ai-optimization-guide supports foundational SEO and valuable content, not special GEO markup or a universal checklist. The above beta weights are engineering choices; alternative weighting, actual content support, third-party provenance/authority, ranking position and multi-run surface effects remain preregistered candidates. Require independent claim/span review and held-out, entity/query-separated evaluation before changing weights. Compare v0.7/v0.8 on matched frozen captures and publish the bridge; no automatic unreviewed model weight promotion or customer audit record retention. Only licensed independent public research data may be used. No private customer data used for training.

## Change impact
Old headline could show site-only normalised readiness despite absent buyer or AI evidence. New headline is always the fixed 100-point earned metric after actual inspection; a strong accessible website with no observed buyer visibility cannot receive 100. Example synthetic fixture with perfect structural SEO/content, only contact signal, no buyer match, API unverified and no native evidence earns 50/100 with 82% assessed, possible 50–68. This is not a measured site ranking. Regression tests check lost points, coverage, confirmed caps, incomplete evidence and matched-only cohorts.
