# Verification and coding sensitivity — 2 January 2027

## Computational replication

The primary dataset was frozen after collection. The original archive's SHA-256 is
`026df95051775803cbc7db6bbb2532b505cd0217f331836f8308fa156c3eea66`.
The private file itself is not distributed.

Two internal calculation implementations were run: the original analysis and a separate standard-library exact-fraction recalculation of the coded sets. The latter independently repeated the arithmetic, checked the frozen archive integrity (CRC and all 90 text hashes), verified 90 unique receipt identifiers and 30 matched triples, and spot-checked selected records against captured answer text. This is an **internal computational replication and coding spot check**, not independent human adjudication or academic peer review. No new consumer searches were executed.

The public Python script now verifies 154 frozen summary values, including recurrence, sector results, strict-label overlap, missing-source counts and documented sensitivity calculations. All reported headline values reproduce.

## Additional sensitivity from the internal coding review

The narrow primary definition deliberately requires a dedicated named buying recommendation and excludes incidental product examples. A reasonable alternative is to include two named retailer recommendations inside product examples in G02.1. A second alternative is to include four ancillary software-register examples in S01.1. These alternatives are scoped separately, not combined or retroactively inserted into the frozen result.

| Scope | Named occurrences | Selected occurrences | Selected share | Mean C overlap | Conditional D overlap (question-weighted) | Same 83 eligible pairs: C / D |
|---|---:|---:|---:|---:|---:|---:|
| Frozen primary | 1,270 | 617 | 48.58% | 51.81% | 44.57% | 51.63% / 45.31% |
| Include two extra product-example selections | 1,270 | 619 | 48.74% | 51.81% | 44.96% | 51.63% / 45.72% |
| Include four ancillary register names | 1,274 | 617 | 48.43% | 51.62% | 44.57% | 51.43% / 45.31% |

Eligibility remains 83 decision pairs in both alternatives. The main finding that offered and explicitly selected lists should be treated as distinct measurements persists. This does not establish robustness to all plausible coding choices. Additional human recoding and fresh replication are welcome.

The auxiliary competitor-context field has known incomplete coverage and is not a primary metric. Omitted benchmark examples do not affect the headline C or D measures. The primary values remain unchanged.

## What could overturn or strengthen the results?

A reviewer could independently adjudicate the selection vocabulary and alias rules, run a fresh pre-specified multi-collector matched panel with repeated observations, and report source-support evidence at claim level. The current study does not isolate causal factors, quantify a general business probability, measure internal retrieval, claim cross-engine generalisability or establish statistical representativeness.

The public replication data and code are designed to make disagreements precise and testable.
