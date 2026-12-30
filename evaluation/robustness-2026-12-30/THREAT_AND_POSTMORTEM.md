# Threat model and change-impact ledger (0.6.2 beta)

Public release review, 30 December 2026. Findings below are confirmed code/test vulnerabilities or documented prior behavior, not evidence of exploitation, outage or malicious customers. Keep this ledger append-only by version, including root cause, impact, remediation and regression. Never publish secrets, exploit payloads tied to real systems, private audit data or restricted-provider logs.

| Finding | Root cause / possible impact | Mitigation / test |
|---|---|---|
| 0.5.2 search-only provisional number | Composite blended incomplete fetch with external search credit | 0.6 separates score and coverage; Google blocked fixture withheld |
| 0.6.0 aliases and interrupted attempt omitted | URL-normalization and chosen representative hid unresolved observations | 0.6.1 preserves parameters, cluster member ledger, interrupted selected events; exhaustive 1,024-state tests |
| 0.6.1 HTTP 200 error template | Status alone could pass fetch gate even if HTML was error page | 0.6.2 title+H1 soft-error heuristic quarantines, no confirmed absent claim; healthy 404 tutorial negative control |
| 0.6.1 stale/partial response integrity | Missing checks for cache warning, declared freshness and mismatched body | Quarantine explicit stale/partial/body-length mismatch; fresh-age placebo |
| 0.6.1 training-only scoped noindex | Header-level noindex parsed as universal | Scope-specific handling; training-bot-only directive not search failure; named search agent noindex recorded |
| 0.6.1 mixed crawler-policy snapshots | First matching row wins, order-sensitive | Conflicting allow/disallow becomes unknown, unavailable policy censored, permutations invariant |
| 0.6.1 long canonical cycle / duplicate URL conflict | Two-node loop logic and single map overwrite | Detect longer cycles; conflicting duplicate evidence unresolved; deterministic cluster representative and raw URL identity |
| 0.6.1 malformed observation envelope | Unchecked arrays/shape could throw | Quarantine malformed score input and suppress score; regression checks for invalid URLs/shapes |
| Prompt/markup spoof, rate limiting | Hidden or adversarial text cannot be interpreted as authority; access restrictions can conceal evidence | Parser ignores script/template metadata; HTML rendering escapes content; existing bounded same-URL 502/504 retry only, no Retry-After/429/503 workaround; synthetic challenge and no-op fixtures |

Known residual risks: soft errors have no universal signature; cache headers can lie; server HTML is not rendered browser or index state; source content may be wrong, hidden text may evade simple structural checks, source/model metadata may be unavailable. Do not infer truth or semantic integrity from source links. Never impersonate search crawlers, weaken robots restrictions, or infer failure from censored evidence. No whole score calibrated. Independent external replication is invited by the public specification and fixture runner; no independent replication is claimed or implied. New escaped bugs should receive versioned regression and narrowly scoped release, with independent outcome calibration required for any weight change.
