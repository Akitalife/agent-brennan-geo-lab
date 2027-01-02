# Public coded data dictionary and analytical boundaries

**Supplement v1.0 | 2 January 2027.** The analysis remains the 1 January 2027 frozen descriptive study. No external review or preregistration is implied.

## Eligibility and collection
- 30 fixed, unbranded UK-oriented commercial questions in six sectors, five questions per sector; 3 participant-operated answers per question (90 answers).
- User reported fresh Temporary Chat, explicit Web Search and same Instant model; no follow-up prompting in qualifying replacements. Browser-assisted observations and nonqualifying captures were excluded. Collection dates 29 December 2026–1 January 2027. Exact execution timestamps were not uniformly available; receipt IDs are not execution times. Nominal repeat IDs must not be interpreted as a chronological experiment.
- The frozen archive had 90 distinct answer-text hashes and 90 distinct receipt identifiers. Original captures contain privately held text and source evidence; the public export does not include them.
- The collector is the investigator, not 90 independent participants. The study is descriptive, not a random market sample, causal test, or general ranking.

## Public fields

| Field | Definition |
|---|---|
| id | Fixed query ID and replicate suffix 1–3, not a conversation or personal identifier |
| question_id, question, sector, repeat | Exact public prompt, sector and nominal repeat |
| offered_ids | Unique normalised named offered options for that answer (C) |
| buyer_selection_ids | Explicit buyer-oriented selections (D), subset of C |
| competitor_context_ids | Exploratory subset of recorded commercial benchmarking/partner picks (K), subset of C; not exhaustively coded; not used for any primary C/D statistic |
| strict_label_ids | Distinct offered labels after case/whitespace/Unicode normalisation only, separate vocabulary before explicit alias reconciliation |
| hypothetical_stockist_ids | Twelve possible-stockist names in R03.3 included in the primary C and excluded in one sensitivity |
| broader_product_example_selection_ids | Two labels in G02.1 treated as potential extra D under an alternative broader interpretation, not in primary D |
| ancillary_register_offer_ids | Four extra names from S01.1 ancillary software-register examples, used only in separate wider C sensitivity, not primary C |
| captured_inline_host_ids | Distinct captured external host tokens in visible answer text; neither a source retrieval log nor a verified citation count |
| source_evidence_kind | How source evidence was available/captured; observational record type |
| pasted_source_panel_has_explicit_destination | Boolean only for pasted source panels; null for all other types. True means at least one recorded explicit external destination, not proof of support |

C labels use question-scoped randomly assigned Cnnn tokens; strict-label Snnn and host Hnnn tokens are independent vocabularies. Do not compare identifiers across questions, or infer a one-to-one mapping between strict labels and normalised names. The unreleased mapping is unnecessary for the reported within-question set calculations.

## Coding policy
- Candidates (C): relevant named provider tables, cards, additional relevant provider lists, shops or explicitly presented installer networks and named buyer selections. A candidate is what an answer presents, not proof the business is suitable or even that the listing is accurate.
- Exclude generic service types, broad generic directories, product/price categories or sources not offered as providers. The unit is the presented brand/offer, not a corporate registration. Separate marketed products may have common ownership. Named options are deduplicated within answer. Explicit observed aliases were reconciled using recorded rules; no blanket fuzzy matching. Strict alternative removes alias reconciliation.
- Buyer selection (D): a dedicated buying shortlist, named prioritised decision section, contact-first list or explicit closing named recommendation. Generic descriptions in broad provider rows, incidental comparisons and product examples are not separately counted; do not infer decisions from order alone. Commercial partnership/competitor benchmarking is outside D.
- K is an auxiliary exploratory code, not an exhaustive census of competitor language. Internal spot checks identified some omitted benchmark examples (S03.1, S03.2, S05.2); all were already covered as relevant candidates. K is not an input to D or C measures. Do not interpret K counts as a market or population estimate.
- Scope cases: S01.1 primary list excludes ancillary free-software register examples; R03.3 includes explicitly unverified possible stockists; E05's partner lists and E01.3's installation-volume shortlist are not buyer choices; L04.1 has no dedicated decision section; G04.3 product examples are not vendor-level choices. G02.1 includes two product-type recommendations excluded from D under the narrow rule, tested under a wider alternative in REVIEW.md. Exact question wording is public; the originally coded labels and raw source context remain private.

## Metrics
- All 3 unordered observation pairs per question. Jaccard = |intersection| / |union|, not position or ranking.
- Primary C: all 90 unordered pairs; mean within question, equal weight across 30 questions. No inferential p-value treating dependent pairs as independent.
- Primary D: only pairs where **both** observed decision sets are nonempty (83 pairs, 29 questions); equal-weight question means. In the same eligible 83 pairs the direct comparison is pair-weighted. A separately reported sensitivity sets one-empty union similarity to zero; both-empty union is undefined.
- Offered occurrence denominator counts each entity once per answer, total 1,270. 617/1,270 is the descriptive share of explicitly selected offered occurrences, **not** the probability of recommendation for a randomly chosen business.
- Question-wise recurrence is counted once per distinct question–offer combination. 266 one-time + 145 two-time + 238 three-time = 649 question–offer combinations. Weighted sum = 1,270. Not 649 unique UK companies.
- Four unavailable Sources options = unavailable panel evidence; not measured zero citations. Source display/inline links are not an underlying retrieval log or claim-support audit. Only 10 of 37 pasted Sources panels contained exact explicit external destinations; 49 historical screenshot/reference sets were not uniformly re-inspected.
- No raw provider answer accuracy, supplier performance, universal ranking or causal influence is inferred. Excluding L01 (a business professionally known to the investigator) is a documented sensitivity. Alternative scopes are separately computed and do not replace the frozen primary result.

## Replication limitations
Public set codes preserve analysis relationships while hiding the original answer and source content. Recalculation validates arithmetic and internal consistency conditional on that coding. Semantic coding requires a separate adjudication process with private inputs; a public replication of fresh questions is a new cohort, not a reconstruction of the historic answers.
