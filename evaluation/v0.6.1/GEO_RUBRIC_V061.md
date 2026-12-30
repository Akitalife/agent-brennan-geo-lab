# Agent Brennan GEO — evaluation 0.6.1-beta
Amendment to the 0.6.0-beta specification, 30 December 2026. The earlier release and its synthetic fixture results remain available. Weights and caps have not changed; these are engineering constraints, not empirically validated ranking weights.

## Scope, completeness and bounds
Technical completeness is independent from overall GEO completeness and synthesis coverage. Show COMPLETE/PARTIAL, measured technical observations / total technical observations, weighted coverage, observed points / measured maximum, and explicitly technical-only raw and capped bounds. Overall GEO remains INCOMPLETE with no number. A technical 100–100 is permissible only if every selected technical observation passes, not if any attempted page, course of inspection, or gate is censored/unknown. An interrupted selected attempt is included, not silently dropped; the page/time budget excludes unselected URLs and is not a claim that the entire site was tested. Canonical clusters are weighted equally per gate, with each distinct inspected member sharing its cluster weight; observed failures and missing members cannot disappear behind a preferred URL. Raw bounds are earned points and earned plus missing weight; capped bounds account for the strictest confirmed/potential failure cap. Both rounded outwards. Partial coverage cannot display 100%. The unvalidated overall score is withheld even when technical coverage is complete.

## Explicit state precedence
| Input | Observation status | Gate treatment |
|---|---|---|
| Direct valid observation proves prerequisite | PASS | Earn measured weight |
| Direct contradictory measured fact, e.g. actual noindex | CONFIRMED_FAIL | Zero that observation; apply its cap |
| Access denied, throttled, interrupted, unavailable, policy file unavailable or transient retry unresolved | CENSORED | No credit, no fault inference; widen bounds |
| Required field absent, canonical not resolved, complex/unavailable interpretation without explicit access censorship | UNKNOWN_GATE | No credit, no fault inference; widen bounds |
| Mixed observations | CONFIRMED_FAIL > CENSORED > UNKNOWN_GATE > PASS | Precedence determines summary and confirmed ceilings; each unresolved member stays in coverage denominator and withholds technical total |

For an eligible plain HTTP 502/504 with no Retry-After, same exact requested URL (no redirect), one same-URL retry may occur after 250 ms within the existing five-attempt and 20-second limits. Each attempt rechecks existing permitted robots/DNS/TLS safeguards. A successful retry supersedes the first transient for current scoring; both remain in the local audit trail. An inconsistent or unsuccessful retry is quarantined and does not create a defect even if second response was 404. Never retry or work around explicit access restrictions, 429/503 or Retry-After, unknown robots policy, security challenges, or an unresolved failed attempt. No automatic future fetch after quarantine: recheck only in a separately initiated audit respecting any Retry-After and permission. Transient data is not a website failure.

## Reachable cap proof
Single-cluster individual failure maximum without cap = 100 minus its category weight.

| Gate | Weight | Raw maximum after sole failure | Cap | Binds? |
|---|---:|---:|---:|---|
| Fetchability | 25 | 75 | 29 | Yes |
| Search eligibility | 25 | 75 | 39 | Yes |
| Canonical | 20 | 80 | 59 | Yes |
| Crawler policy | 15 | 85 | 69 | Yes |
| Extractable text | 15 | 85 | 49 | Yes |

All five caps bind alone in the abstract lattice. When multiple failures coexist, raw reachable maximum = 100 minus summed failed weights (or per-cluster weighted losses). Final maximum = min(raw maximum, all confirmed caps). Some caps become redundant in combinations; this is expected, not a contradictory cap. Fetch failure can make dependent observations unknown; actual output is partial rather than assuming those dependencies fail or pass. The machine-readable cap matrix enumerates all 32 abstract binary combinations; exhaustive implementation tests enumerate all 1,024 four-state combinations and compare bounds against every possible completion. These tests establish arithmetic consistency only.

## Conservative URL identity
Parameter removal allowlist is deliberately empty, and no fragment is discarded (hash-based sites can have distinct states). The conservative public crawler does not fetch query-string URLs. Preserve URL suffix, parameter names/values/order, fragment and host. Do not guess equivalence for UTM, gclid, locale, currency, paging, product variations or any other parameter. Merge only when a completed observed redirect chain proves identity or an independently fetched self-canonical destination corroborates a same-parameter declared canonical with unambiguous declarations. Parameter-changing canonical declarations do not pass solely because a target was fetched; no response-equivalence proof means distinct identity. Log alias source, destination, verification basis and checked time where available; stripped_params is empty. This remains audit-local, not a data-retention policy change.

## Synthesis operational contract
The live answer panel declares UNSCORED_SYNTHESIS and shows whether exact answer text was captured, citation URL count, inline citation-marker count and independently reviewed claims (currently zero). Marker presence does not verify span-to-source mapping. Inconsistent citation metadata is separately flagged and selection withheld. To report SAMPLED_SYNTHESIS_REVIEWED in the offline harness, require eligible exact answer text and SHA-256, captured query/run/surface/timestamp, a frozen preselected set of unique claim IDs and sampling protocol, exact answer offsets, eligible captured source URL/text/hash/timestamp with exact quote offsets, and two distinct independently recorded human verdicts naming valid passage IDs (SUPPORTED, CONTRADICTED, INSUFFICIENT). Unresolved, contradictory reviewer labels or absent artifacts remain UNSCORED_SYNTHESIS; a completed sampled audit passes only when all sampled claims are supported. Report count reviewed/required and all verdict counts. No inference to unsampled claims; a hash proves artifact identity, not human independence or semantic truth. Reviewer independence and data eligibility require research governance. No actual human calibration set is claimed. No new private audit retention, provider spend, or automatic training.

## Change impact
No weight/cap changes. New observation-state precedence, more conservative identity, interrupted-attempt accounting, bounded retry/quarantine, technical-only coverage and synthesis artifact checks. Expected changes on fixed fixtures: all existing technical complete/withheld decisions retained; blocked/unknown results cannot become 100–100; interrupted additional attempt reduces coverage; contradictory alias member binds the correct cap; tracking parameters stay distinct; only a verified completed retry can restore current coverage. All fixture outputs and cap arithmetic are synthetic, not measured ranking improvements.
