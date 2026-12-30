# Agent Brennan GEO audit index v0.7 beta

**Scope:** a proprietary, versioned operational audit index for the inspected page clusters and one exact unbranded customer question. Not a universal GEO ranking, prediction of citation probability, or independently validated model. The owner has explicitly selected product-specific readiness hypotheses; causal impact and weights remain research questions. The v0.6.3 technical gates, caps and missing-data semantics remain in force.

| Component | Available points | Direct observation |
|---|---:|---|
| Website SEO and GEO foundations | 48 | Lower of complete gated technical eligibility and direct on-page checklist score. |
| Agent readiness: usable llms.txt | 5 | Verified HTTP 200 plain-text guide with Markdown heading and links, no raw/escaped HTML or replacement characters. Confirmed missing or structurally poor guide earns zero; unavailable is unmeasured. Syntax check only, not a proof of truth, link health, or actual crawler adoption. |
| Agent readiness: published connection pointer | 2 | Observed same-domain HTTPS or relative public MCP/A2A metadata route in returned HTML; no endpoint invoked, no functionality or security certification inferred. A credential-bearing, queried, nonmatching or external link is not eligible. |
| Public trust and establishment | 10 | Two points each for observed contact route, identity/About route, review pointer, external/social link route, and verified domain appearance in a separately qualified lookup. The bounded checked page set is explicitly identified; pointers do not verify reviews or endorse businesses. Domain age is observed separately; no bonus for longevity. |
| Exact-question web discovery | 15 | Target-domain list hit rate; minimum two different result lists and ten unique eligible URLs. Source-list overlap is not independent-engine proof. |
| Search-enabled AI citation | 20 | A complete, consistent, verified search-enabled API answer links to the domain; does not represent native consumer surfaces. Native consumer evidence, synthesis adjudication and Google performance are separately reported. |

## Aggregation and uncertainty

Points = sum(weight × measured component fraction). Apply the strictest confirmed technical gate cap. No final combined score unless all required components are measured and technical gates are resolved, and query cohort is unbranded. Unknowns earn no provisional points; report coverage and worst/best bounds. On a complete run the final score is the floored capped total. The 65-point website/agent/public-trust foundation is separately normalised to 100 only when complete; otherwise fall back to measured direct site-readiness or explicit observed counts, not a search-only 0/100. Preserve the distinction between readiness and actual discoverability.

## Search breadth update

Aim for 20 distinct exact-question URLs from at most five already-authorised hard-zero-spend providers, at most one request per eligible provider, stopping when the link target and comparison minimum are met. Existing quotas, provider cooldowns, no-spend failsafes and permissions are unchanged. Report actual distinct eligible links, matches, lists and source completion separately. Do not pool domain-qualified queries, transient live-only links or source-provider API results with native consumer answers.

## Research hypothesis and governance

Agent accessibility, documented connection routes, readable guides, accurate site identity and useful content are hypotheses for improved agent usability, not claims of measured rank uplift. The research programme should classify sources by official standards, primary technical documentation, experimental evidence, and unvalidated opinion; pre-register agent tasks and ground truth, measure navigation success, information extraction accuracy, security failures, latency, citation correctness and actual search outcomes by regime. Never execute arbitrary advertised endpoints in an ordinary free audit. For any more advanced connection validation, require separately scoped public protocol checks, least privilege, time/size limits and no private credentials. Stage proposed weight changes only after reproducible counterfactual tests and independent held-out evidence. No automated self-confirming reweighting and no raw private customer audit training. See earlier v0.6 and robustness/calibration documents for exact gate and governance contracts.

## Release tests

56 JavaScript and 53 Python product tests passed, including complete combined-score calculation, incomplete evidence, technical cap, malformed/missing guide, safe published connection pointer, URL deduplication, 20-link target and dashboard asset fingerprint checks. These are implementation tests, not predictive validation. No additional paid calls.
