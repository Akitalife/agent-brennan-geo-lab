# GEO 0.6.3 security and evidence-integrity follow-up

Supersedes 0.6.2 for new technical evaluations; [earlier robustness and causal-study protocol](../robustness-2026-12-30/) remains frozen. Weights and caps unchanged; no causal lift claims. Prior 20 synthetic artifacts plus two new raw metadata boundary examples are reproduced using production parser and independent reference scorer. All 22 normalized gate projections and response hashes verified, repeated runs byte-identical in this runtime (not cross-OS verified).

Additional pre-release review identified three edge conditions:
- Multiple X-Robots-Tag header fields were flattened, so a named training-agent directive could inadvertently mask a separate general noindex header. Preserve the field boundaries, reset scope per line; genuine general noindex binds.
- Body-only canonical or robots markup could be mistaken for authoritative head metadata. Ignore body canonical and mark ambiguous body-only search directive unknown rather than assigning a false pass/fail. Valid head and HTTP fields still apply.
- Stale cache marker was not part of duplicate observation key. Preserve the separate quarantined observation, so both page orders withhold the total.

Regression tests added to original 0.6.2 suite. 48 JS, 54 Python product tests and eight statistical/governance synthetic tests passed; 900 deterministic page/policy permutations, 1,024 gate-state combinations, and 22 raw synthetic HTTP replay fixtures. These are implementation tests, not validation of actual search outcomes. The external calibration programme remains separate, with 0/270 UK native observations and zero causal-trial enrolments. Real human-grounded and randomized results remain unmeasured.

Run python reference_replay.py to verify the raw hashes and independently reproduce the one-URL gate projections from the frozen parsed ledger. Production parser runner takes the actual source checkout as argument. The manifest pins file hashes and runtime versions; no private audit or restricted-provider data is archived.
