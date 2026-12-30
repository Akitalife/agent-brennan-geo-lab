# SEO foundation scorecard v1 — 30 December 2026

This is an operational measurement supplement to the v0.6.3 technical rubric, not a validated search-ranking model. The technical eligibility weights and gates are unchanged. The universal combined GEO visibility score remains unscored pending independent calibration.

## Separate metrics

1. Gated technical SEO eligibility (existing v0.6.3 calculation; incomplete required data withholds the rating).
2. On-page SEO checklist: title presence and one title declaration, description presence and non-repetition, main heading, secure URL, internal links, language, viewport, image alt-attribute presence, and title/description distinctness across comparable inspected URL clusters. Each applicable observed check is a binary checklist observation. Unmeasured checks do not become passes or failures; not-applicable checks are excluded. The denominator is the applicable checklist observations. The final checklist percentage is available only when none are unknown. This is not a quality assessment of the text, a ranking weight, a guarantee of indexing, or an accessibility certification.
3. GEO website readiness = min(complete gated technical SEO score, complete on-page checklist percentage). The minimum is a non-compensatory engineering convention; no empirical causal ranking weight is asserted. Scope is the inspected pages, not an entire domain. If either input is incomplete, show actual observed counts only.
4. Exact-query web discovery is measured separately as distinct result-list hit rate with separate distinct URL counts. Automatic AI answer links, native captures, connected Google performance and claim-level synthesis remain separate. No observed source result establishes a universal GEO rank.

## Missing data and identity

Use the v0.6.3 proof-based URL clusters. Conflicting, censored or unobserved HTML does not earn SEO points. The checklist treats no content images or unavailable duplicate comparisons as not applicable only when that condition is observed. Distinct titles/descriptions are tested across comparable clusters; missing observations are not proof of uniqueness. Optional markup, llms.txt, domain age and review pointers are not ranking points. Readiness measures a limited set of engineering checks only.

## Collection changes

Domain-only audits inspect the homepage plus returned eligible same-site discovery candidates within the existing maximum five page attempts and 20-second inspection budget. No extra search or AI request is required. Access restrictions still stop inspection. No claim of full-site coverage or representative sampling.

## Release checks

55 JavaScript test cases and 48 Python inspection/search-collection tests passed, including synthetic duplicate title, conflicting or censored evidence, SEO-only headline, domain-only breadth and homepage fallback. These are software behavior tests, not measured search lift. No external ranking outcome or self-reinforcing training claims follow from this release.

Official search documentation: https://developers.google.com/search/docs/fundamentals/ai-optimization-guide
