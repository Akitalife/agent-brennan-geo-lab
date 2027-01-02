# From Being Listed to Being Recommended — public replication package

**Lee Brennan · 1 January 2027 study · replication supplement v1.0, 2 January 2027**

[Research article](https://agentbrennan.com/being-listed-is-not-being-recommended-ai-search-study/) · [Published 12-page research report](https://agentbrennan.com/wp-content/uploads/2027/01/From-Being-Listed-to-Being-Recommended-90-Answer-Study-2027.pdf)

This package allows anyone to reproduce the **arithmetic from the actual coded 90-answer panel**, without API calls, a paid subscription, or access to private conversations. The release does not create new observations and does not change the frozen primary analysis.

| Measure | Result |
|---|---:|
| Fixed UK questions × participant-operated observations | 30 × 3 |
| Named offer occurrences, deduplicated within answers | 1,270 |
| Explicit buyer-selection occurrences | 617 (48.6% of offered occurrences) |
| Mean named-offer Jaccard similarity | 51.8% |
| Identical named-offer sets | 0 of 90 within-question pairs |
| Conditional buyer-selection overlap, equal-weighted questions | 44.6% (29 questions; 83 eligible pairs) |
| Comparison on the same 83 eligible pairs, pair-weighted | 51.6% offers; 45.3% buyer selection |
| Explicitly unavailable Sources panel | 4 answers, not zero citations |

## Reproduce

Clone/download this repository, open this directory, and run with Python 3.10+:

```bash
python3 reproduce.py
python3 -m unittest -v
python3 reproduce.py --output my-results.json
```

The script validates all 90 rows and 30 complete question triples, recalculates Jaccard overlaps, recurrence, sector and exclusion sensitivities, and compares **154 numeric or discrete leaf values** to the frozen expected aggregates. A mismatched measure raises an error. The optional output includes the question and pair results and both additional coding sensitivities; it can be regenerated rather than downloaded.

| File | Contents |
|---|---|
| observations.json | 90 coded, pseudonymised observation rows; question-scoped opaque set identifiers |
| questions.csv | All 30 exact fixed prompts and sectors |
| CODEBOOK.md | Field definitions, coding policies, estimand and limitations |
| expected_results.json | Frozen aggregate output from original analysis |
| reproduce.py | Offline recalculation and exact/tolerant comparison |
| test_reproduce.py | Regression and invalid-input checks |
| REVIEW.md | Dated internal replication, scope sensitivities and limitations |
| SHA256SUMS | Integrity manifest for the files above |

### What is and is not open

The released set identifiers and question-level data preserve the counts and within-question set relationships. They are **not** original answer transcripts, citation URLs, session/receipt identifiers, IP addresses, or participant details. Tokens are random and scoped to each question, so one cannot infer provider identity or compare it across questions. Public examples already named in the report may nevertheless reveal some set relationships.

We have retained the original captures privately with their provenance and checksums. The public release is sufficient to reproduce the published numeric analysis **conditional on the coding**. It cannot establish that every name was correctly selected from its underlying answer or that the sources support claims. Independent recoding of the original evidence under agreed privacy safeguards is an additional validation step, not something claimed here.

## Citation

Brennan, L. (2027). *From Being Listed to Being Recommended: A 90-answer study of commercial provider discovery and buyer recommendations in ChatGPT Search*. First edition, 1 January 2027. Agent Brennan GEO. Public replication supplement, 2 January 2027.

We welcome methodological criticism and repeat studies. Report the specific item, rule and expected change using the [research feedback issue route](https://github.com/Akitalife/agent-brennan-geo-lab/issues/new/choose). Do not upload private conversations or third-party answer text. The report remains Lee Brennan's copyrighted work; this supplemental package is provided for inspection and reproduction of the reported calculations, not as a new blanket license of the book or original captures.

No independent academic peer review is claimed.
