# Same questions, different AI recommendations
### A three-batch exploratory study of UK commercial AI search, 29 December 2026

**Agent Brennan GEO Evidence Lab · LB Marketing · Participant-reported observations, AI-assisted analysis.** This is an original exploratory study, not peer reviewed, an official provider benchmark, or a universal ranking measure.

## Finding
The same set of 18 unbranded UK-commercial questions was submitted in three separate participant-reported Temporary Chats. 54 question records resulted, including two with no usable evidence. Across the 14 questions with usable and comparable results in all three batches, the mean three-way intersection/union was **71.3% for named candidates, 66.5% for explicit recommendations, and 67.6% for reported citation-table URLs**. Candidate sets were identical across all three in 6/14 questions; recommendation sets in 5/14; reported citation URL sets in 5/14.

| Metric (reported, recounted manually) | A | B | C | Total |
|---|---:|---:|---:|---:|
| Question records | 18 | 18 | 18 | 54 |
| Relevant or partial evidence | 18 | 18 | 16 | 52 |
| Business/product mention instances, including partial matches | 122 | 101 | 91 | 314 |
| Recommendation instances | 52 | 48 | 41 | 141 |
| Reported citation-table URL rows | 103 | 81 | 74 | 258 |

Batch B's generated headline indicated 95 named mentions, but its own rows added to 101. Batch C's generated headline indicated 38 recommendations, but its rows added to 41. We retained the independently recounted values, not the generated totals. This is why research must audit its own numbers.

### Changes worth investigating
- Flat-roof repair: candidates 10 → 1 → 1. Upholstery cleaning: 10 → 1 → 1. In both, the last two runs retained the same single business. Omission does not demonstrate reduced underlying visibility or relevance.
- Removals: 7 → 12 → no usable evidence. Repairable backpacks: 3 → 3 → no usable evidence. Missing retrieval is not a zero-visibility measurement.
- Vacuum parts: 6 → 6 → 11 candidates but stable recommendation set. In standing desks and translation, cited URL sets stayed the same despite different recommendation choices.
- Backup services: reported 11 → 1 → 3; the final answer itself identified cross-question source attribution uncertainty. Excluded from pooled comparison.
- Helpdesk: eligibility shifted between UK-headquartered and UK-serving businesses. The 12 international product mentions were retained as partial matches but this question is excluded from pooled similarity.

## Method
One participant manually submitted the same multi-question prompt three times on 29 December 2026. The participant confirmed GPT-6.2 Sol Instant, fresh Temporary Chat and Search for all three, signed in as required for the named model; these settings are participant-reported, not independently inspected. Copies were supplied around 10:08, 10:15 and 10:32 UTC; exact separate submission and completion times and actual localisation were not captured. No API substitutes, automated consumer extraction or proprietary retrieval telemetry. The prompt asked for the exact 18 original unbranded questions, live web search, candidate entities in presented order, recommendations and reasons, listed citation URLs and limitations. The questions are from the earlier frozen [30-question panel](https://github.com/Akitalife/agent-brennan-geo-lab/tree/main/replication-kit); this batch method is separate and exploratory. See [questions.csv](questions.csv) for the exact 18 question texts.

Final lists were manually coded from participant-provided descriptions. Obvious name variants were matched only where the product or business was explicitly identified and its listed URL matched. Citation URL rows were counted from the participant's supplied citation tables, not all retrieved results. Different URL spellings/paths are distinct (including www variants). Actual source-panel completeness and claims were not independently verified. Named business instances, recommendation instances and URL rows are not equivalent to unique entities, endorsement, rank or source reliability.

The final output included supplementary retries; B reported 37 search submissions in six batches, C 34 in four. Those counts are model-reported and not independently observed. B initially had empty records and recovered; C retained two. These are three conversations, **not 54 independent conversations**. This design cannot isolate query-to-source attribution, or distinguish retrieval variability from generation variability. Post-hoc exclusion of S04 (qualification changed), L04 and R02 (unmeasured in C), and P05 (unresolved attribution in C) leaves 14 comparable three-run sets. No missing comparison values turned into zeros. For each comparable question compute number of elements common to all three / number present in any of the three; take the unweighted average of these 14 ratios. This differs from a pairwise mean. Exact-name/URL observations and original provider output remain private; public aggregated counts allow reproducing calculations, not independent verification of initial coding.

## Reproduce the summary
- [aggregate.csv](aggregate.csv): anonymised question-level counts, intersection/union and excluded rows.
- [questions.csv](questions.csv): exact frozen questions used.
- [reproduce.py](reproduce.py): deterministic local recomputation, no network or paid API.
```bash
python reproduce.py
```
The aggregate is not a named provider dataset. Human participant approved this aggregate publication. No raw provider answers, identities, account data or business-specific results in the published artefacts. AI-assisted research and analysis; no provider endorsement or claim that a separate publication licence was granted. LB Marketing made and sponsors the research; a client appeared in one exploratory list, so conflicts are possible. No targeted preferential selection requested, and no named client result is used in the public analysis.

## Implications and limitations
A question's AI recommendation may vary even if names or referenced URLs do not. A single report is therefore insufficient to establish stable visibility. Keep exact query and settings, collect separate timed repeats, distinguish successful, partial and unavailable evidence, distinguish mentions/recommendations/citations, and retain failed observations. Observed differences cannot be attributed to SEO, domain age, query length, time of day, provider model reasoning or any individual cause. With a small same-day participant batch sample, sector-level generalisation and uncertainty estimates are not warranted. Independent replication is welcomed.

The preregistered [named-model independent repeat panel](https://github.com/Akitalife/agent-brennan-geo-lab/tree/main/replication-kit) remains separate (12/90 completed as last verified, no matched repeat pairs). The present three same-day batched outputs do not fill those slots. Next: independent exact-question repeated studies of retrieval failures and large contractions, separated across dates and comparable settings.

[Research Lab](https://agentbrennan.com/ai-search-research-lab/) · [GEO Blog](https://agentbrennan.com/geo-blog/)
