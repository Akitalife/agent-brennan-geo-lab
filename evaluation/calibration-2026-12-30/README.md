# Agent Brennan GEO: independent calibration programme, 30 December 2026

**Two external human-annotated reference studies completed; UK commercial GEO panel preregistered, 0/270 native runs yet.** No paid API usage, no user/customer audit data, no publication of third-party answers or page content. This research does not validate the whole GEO score, claim search-engine improvement or authorize autonomous weight changes.

## 1. Independently labelled entailment component

We evaluated the lexical-overlap proxy and exact-sequence baseline on Stanford Natural Language Inference (SNLI) version 1.0, the data owner's revision cdb5c3d5eed6ead6e5a341c8e56e669bb666725b. The corpus uses human-labelled sentence pairs under CC BY-SA 4.0. [Stanford project and data licence](https://nlp.stanford.edu/projects/snli/) · [dataset card](https://huggingface.co/datasets/stanfordnlp/snli). Citation: Bowman, Angeli, Potts and Manning (2015), *A large annotated corpus for learning natural language inference*, EMNLP. The script loads the official pinned parquet files; hashes, exclusions and entire denominators are recorded. This is a test of a lexical proxy, not a claim to reproduce the old full GEO rubric. No model training or transfer of text into production.

Validation: 9,842 eligible pairs (158 no-consensus rows excluded); test: 9,824 (176 excluded). Total eligible **19,666**. Selection on validation only: 100% overlap was the best qualifying predeclared threshold under a minimum of 100 true positives and 95% Wilson lower precision bound of at least 95%. Test results:

| Rule | Positive decisions | Precision | Recall | False positives | Contradictions wrongly supported |
|---|---:|---:|---:|---:|---:|
| ≥50% word overlap | 4,482 | 51.58% | 68.65% | 2,170 | 973 |
| ≥75% word overlap | 1,480 | 73.72% | 32.39% | 389 | 161 |
| 100% word overlap | 655 | 96.34% | 18.74% | 24 | 11 |
| exact token sequence | 2 | 100% | 0.06% | 0 | 0 |

The selected 100%-overlap rule **failed the held-out precision gate** (Wilson 95% lower bound 94.61%). Exact sequence matched just two examples, with insufficient coverage and lower bound. Therefore no rule is promoted to factual entailment in GEO. Human judgments of caption-style sentences are not current commercial web claims; domain transfer and predictive GEO effectiveness remain unknown. Wilson intervals are descriptive per-example binomial intervals; repeated premises can induce dependence, so these are not population-effect estimates. [SNLI results](snli_results.json) · [frozen protocol](baseline_protocol.json) · [reproduction script](run_snli_baseline.py).

## 2. Human-majority evidence attribution reference

Independently aggregate two tasks in Google's *Attributable to Identified Sources* (AIS) release, repository CC BY 4.0, pinned d3c826d0ab3323fb6f0e17e4414abde98f91bb06. [Official dataset and methods](https://github.com/google-research-datasets/AIS) · [paper](https://arxiv.org/abs/2112.12870). The source files provide majority annotations from five annotators. No protected model-output text or source documents were included in our public results.

| Source task | All rows | Flagged | Uninterpretable (unflagged) | Interpretable | Attributed | Not attributed |
|---|---:|---:|---:|---:|---:|---:|
| QReCC | 1,390 | 3 | 382 | 1,005 | 709 (70.55%) | 296 |
| Wizard of Wikipedia | 997 | 56 | 34 | 907 | 416 (45.87%) | 491 |

Task-specific descriptive aggregates, not a comparison of current ChatGPT, Gemini, Perplexity, or Agent Brennan GEO; multiple rows may share contexts. Individual rater judgments were not released in these files, so inter-rater kappa is not calculated. This reinforces the requirement to distinguish interpretability from attribution and avoid assigning unsupported claims a score. [AIS aggregation](ais_results.json) · [reproduction script](ais_aggregate.py).

## 3. Prospective UK GEO panel

The [frozen question manifest](uk_geo_panel_manifest.json) contains ten publicly identified commercial reference entities, grouped into 30 exact queries across three distinct cohorts (unbranded discovery, brand-specific, domain-qualified). Three named native surfaces and three separate waves form 270 scheduled captures, 90 per wave. Five whole entity groups each in development and held-out batches; choose before measuring and do not tune on the held-out outcomes. This is a convenience sample inspired by prior categories, **not** a representative market benchmark. Ten independent entity clusters, not 270 independent sites. Domain target is an observation reference, not a claim that it deserves recommendation.

The [empty capture ledger](uk_geo_panel_capture.csv) contains 270 NOT_RUN rows. Run only in permitted fresh participant sessions with exact prompt, no follow-ups or custom instructions, consistent UK region and model/retriever label where exposed. Unknown configuration or rights remain marked unknown; do not substitute API observations for native results. Record actual occurrence of links/mentions; retrieval candidates when exposed, not guessed from selected citations. Preserve technical-only evidence separately; no hidden source-access assumptions. Manual capture only in accordance with the respective platform's permissions; never publish raw transcripts or screenshots or aggregate provider-specific metrics until rights are verified. Independent reviewers blinded to technical score and each other's verdicts validate source/answer spans using the [sample artifact template](synthesis_review_template.json); a missing or disputed label remains unscored.

A bounded preflight attempted public technical inspection of all ten reference entities from the local environment. All operations were unavailable without a completed HTML response; **zero technical scores assigned**, no finding that sites were blocked or poor, no alternative fetch retry. The [technical attempt ledger](technical_baseline_results.json) records this coverage limitation. A later production-based investigation is only appropriate when separately initiated using the normal authorised public crawler, without bypassing access policy, and before matching outcome observations. No private visitor data retained for research.

### Calibration and release gates
Report each cohort separately, paired exact-query/surface/wave observations with explicit denominators and censoring. Analyze repeated runs with group-cluster uncertainty, separate retrieval vs citation selection and independently adjudicated faithfulness. For a real-world model, expand to at least 30 independently selected entity clusters and justify a sample size from expected effect and uncertainty. Train/tune on development groups only; an untouched test group, replicates, source-specific citation precision/recall, paired Spearman and uncertainty, kappa on individual ratings, and version drift checks are required for any empirical scoring changes. Compare technical-readiness version with matched outcome observations only; treat connected analytics as a separate covariate. No predictive overall score until outcome calibration, human ground truth, rights and reproducibility are genuinely established. No model self-training on private audits. 

[Reproduce the studies](REPRODUCE.md) · [Panel validator](panel_report.py). The validator explicitly rejects changed queries, duplicate or incomplete planned runs, missing eligibility and unsupported negative citation observations. With no captured runs, it reports null observed rates, not zero visibility.
