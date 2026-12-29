# Agent Brennan GEO — Open Measurement Kit v2
**Protocol frozen 29 December 2026 | UK cross-engine pilot | 0/75 measured at registration**

A new manual consumer-AI experiment. It does not replace the [v1 kit](../replication-kit/README.md), the [three-batch exploratory study](../research/three-batch-20261229/README.md), or the existing [90-answer ChatGPT panel](https://github.com/Akitalife/Akitalife/tree/main/research/uk-ai-search-index/panel-v2/chatgpt-repeat-study-20261224). Those data remain separate. No paid tools or APIs, and no automated collection of consumer outputs.

## Research question
How stable are visible citations, named options and specific recommendations when the same unbranded UK question is asked independently across ChatGPT Search, Perplexity and Gemini? Where do the sources converge, and where does evidence become unavailable? The design compares observable answer behaviour, not hidden ranking algorithms, medical/financial quality, or causal GEO effects.

Five fixed questions × three native consumer search surfaces × five independent waves = 75 **planned slots**, not 75 completed results. Topics are deliberately varied; this convenience pilot is not a representative sample of all UK buyers. Health/finance queries are research observations, not personalised advice. No target brand is preselected. The pilot's prompts include both commercial and informational intent; report this distinction.

## Before you begin
1. Open [questions.csv](questions.csv) and [planned_slots.csv](planned_slots.csv). Copy the exact query text only; no research instruction, follow-up, brand name, plugin, system prompt or rephrasing.
2. Manually choose one normal consumer search surface per engine. ChatGPT: fresh Temporary Chat, Search on, GPT-6.2 Sol Instant if actually available. Perplexity: fresh incognito or temporary/anonymous permitted session; select one visible model/mode and stick to it. Gemini: temporary chat or fully logged-out fresh incognito, with search/grounding available. If a surface is unavailable, record the blocker; never substitute an API response or another model silently.
3. Set UK intent/locale and UK English where the interface supports it. Record observed localisation (not an inferred physical location), device type, login state, visible model label, visible search mode, memory and custom-instruction state. Temporary chats are not proof of anonymity; some settings may still apply. Disable custom instructions before collection, and verify the fresh session. Do not bypass quotas, security or provider restrictions. If a model, surface, region, memory or settings change, use a separate stratum, never merge silently.
4. Follow the frozen schedule order. Waves are separate collection windows, preferably separate calendar dates; aim for the same time of day and record actual times. The engine order rotates by question and wave to reduce order confounding. Do not rerun a completed slot to improve an answer. If prevented by rate-limits, note the failed attempt and retry only in a later ordinary available window under the same conditions.
5. Record the timestamp including UTC offset, one unique local run ID and a unique locally assigned chat token per fresh session (not a provider conversation ID), whether search was visible, completion status and coverage. Inspect the answer and visible source controls before closing. No more than one query per conversation.
6. Log one attempt per row in **private** copies of `run_log.csv`, `links.csv`, and `entities.csv`. Retain exact cited HTTP(S) URLs locally with order and source type; keep source-card destinations separate from inline claim citations and ordinary retrieved results. Record all attempted slots including incomplete or blocked. No sources shown after a complete inspection is an observed zero only for that inspected class, never proof that a site cannot be discovered. Unknown or partial coverage is not zero.
7. Record the entities exactly as displayed: named candidates, explicit recommendations, and other mentions separately; never infer aliases or rank from presentation order. A recommendation is an explicit or conditional endorsement in the answer, not any mention or citation. Privately capture a short supporting phrase if permitted; never publish full answers or identifiable personal data. All provider-derived material must comply with the applicable terms, including any restrictions on collection and publication. If permission for public sharing of raw URLs/text is not established, publish only permitted anonymised aggregates and the protocol/code, not the raw records. No credentials, tokens, private URLs, account IDs, source screenshots or customer data in the public repo.
8. Close the conversation. Move to next slot. If you prefer, send the manually captured answer and time privately to the research coordinator for coding; do not ask the AI to first run an analytical wrapper or generate its own citations table.

## Files and analysis
- [FIELD_GUIDE.md](FIELD_GUIDE.md): schema, collection status, coding and publication rules.
- `questions.csv`: five frozen exact UK questions.
- `planned_slots.csv`: 75 ordered immutable slots; this is a schedule, not data.
- `run_log.csv`, `links.csv`, `entities.csv`: blank templates; keep filled data private and append-only. No synthetic observations in the public dataset.
- `analyse.py`: strict offline validation and aggregate-only output. No network or third-party dependencies. The tests use **synthetic data only**.

Run in Python 3.10+:
```sh
python -m unittest -v
python analyse.py . --out aggregate.json
```
The JSON reports overall attempted/complete/eligible slots, explicit search rate, citation assessability, recommendation/mention rates, average distinct citation URL count where fully inspected, source-type counts, and pairwise Jaccard overlap for exact domain and entity sets, separated by within-engine repeated runs and same-wave cross-engine pairs. Empty-union pairs are unassessed, not 100% agreement. Every metric has a denominator; unmatched settings or unassessed evidence are excluded from the relevant comparisons. The output contains no individual company names, cited URLs, user chat IDs or full answer text; manual review for provider rights still applies. This validator checks structure and provenance, not truth, actual search or independent authentication.

**Completion gate:** finish the 75 slots with five eligible independent runs per query per engine, report all failures and audit data quality. Do not move to the broader 20–30 query / additional-engine study before reviewing the pilot and publishing its limitations. Results may be descriptive before full coverage, not final or causal. Do not conflate different engines or count this pilot as part of the 90-answer panel. No endorsement, peer review or claims of unprecedented novelty implied.
