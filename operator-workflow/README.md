# GEO Operator Workflow

A free, operator-owned companion to [Agent Brennan GEO Lab](https://geo.agentbrennan.com/platform) and its production [MCP v3 connector](https://geo.agentbrennan.com/mcp/v3).

It turns one approved website audit into a bounded workflow: **plan → approve → execute → verify → export**, then recommends a recovery step for each unmeasured surface. The workflow writes three local artefacts, not edits to a customer website. The existing ChatGPT app remains read-only. No consumer-account automation, unattended paid provider calls, automatic publishing or ranking promises.

## How to use

Python 3.11+; no account or API key needed for the public connector. Install dependencies only for the optional remote-run command:

```bash
python -m pip install -r requirements.txt
python workflow.py plan my-audit example.com --question "Which UK providers offer online appointment booking software for small businesses?" --mode automatic
```

Planning requires no network. Inspect the exact public question, domain, collection mode and plan SHA-256. The runner sends the approved scope to the existing GEO service. Do not include personal, confidential or authentication data.

```bash
python workflow.py run my-audit --approve <displayed-plan-hash> --approve-live
```

The default mode is `supplied_only` (remote audit uses only supplied evidence and makes no provider requests); provide a JSON object with `observations`, `pages` and/or `planned_queries` using the MCP's current schemas through `--evidence path.json`. Remote execution still contacts the GEO MCP server. Automatic collection requires an additional explicit flag and uses the current shared free provider safeguards. The tool does not give model-level consumer account control or guarantee free capacity.

Already have an exported structured GEO audit report? Use an operator-approved local plan with the corresponding domain and mode:

```bash
python workflow.py review my-audit /path/to/report.json --approve <displayed-plan-hash>
```

Planning and local review need only Python's standard library; **no network**. This verifies structure and scope, not the authenticity of an independently supplied report. The receipt records local import, not a remote call.

## Outputs and recovery

- `plan.json` fixes scope and permissions.
- `attempt.json` is written before dispatch; an ambiguous failure cannot silently trigger another call.
- `report.json` keeps the structured response locally; do not publish it automatically.
- `actions.csv` contains the report's actual website findings, proposed actions and verification instructions (spreadsheet formula injection guarded).
- `receipt.json` includes checksums, observed/unmeasured sections, and corrective next steps. A checksum detects later differences, but is not a cryptographic signature from a provider.

Successful reruns of the same folder verify the persisted files without further provider calls. If only the report exists with its matching attempt record, exports can resume locally; unexpected partial/corrupt outputs stop rather than regenerate or re-call silently. If an execution may have reached the server but no report was saved, inspect manually and create a **new** approved plan only when appropriate.

## Capability boundaries

| Area | Implemented evidence |
|---|---|
| Action | Actual MCP request and local report/checklist/receipt file creation |
| Autonomy and planning | One scoped audit, conditional recovery choices and final evidence validation |
| Reliability | Fixed scope, no duplicate retries, integrity checks, fail-closed mismatch handling |
| Adaptation | Explicit missing-measurement recovery steps, local review and resume |
| Operator control | Plan preview, digest approval, no paid fallback, user-owned local outputs |
| Interoperability | Public MCP 1.29.0 client, JSON and CSV. Works outside ChatGPT |
| Safety | No website edits, payment, publication, credential collection or hidden retries |

This is a domain-limited workflow, not an autonomous operator over a customer's website. The hosted MCP implementation may attempt multiple distinct free providers within its own bounded audit. The companion itself dispatches at most one audit call per approved plan. It does not change the published MCP tool schemas.

## Verification

```bash
python -m unittest -v
```

Twelve local regression tests pass, covering scope/approval, live opt-in, ambiguous execution, missing evidence, inconsistent responses, local import, resumption and export integrity. On 28 December 2026, the actual live MCP connector returned a supplied-only audit for agentbrennan.com; the companion successfully reviewed that structured report and exported a local receipt. It correctly reported all surfaces unmeasured rather than inventing data. The direct SDK transport was not independently tested end-to-end from the development environment because its SOCKS dependency was unavailable; requirements include the optional SOCKS transport dependency for users who need it. No claim of an independent directory score increase.

Do not commit or share your own audit directories without reviewing them. All report material stays on the operator's machine unless they deliberately share it.

### Hosted audit trace (28 December 2026)

The production MCP audit now returns `evidence_status.workflow` with scope validation, web/AI/page collection decisions, prioritisation, measurement status, verification guidance and operator controls. Automatic runs explicitly distinguish reusing supplied observations from attempting bounded web and AI collection or inspecting public pages. The trace describes actual branches, not internal model reasoning or counted provider calls. The public catalogue and `llms.txt` link the companion.

A production `supplied_only` smoke check on 28 December returned `validate_scope: accepted`, web/AI/website `supplied_only` and `unmeasured`, prioritisation with zero evidence-backed actions, and `verify_scope: unavailable`. This is an intentional no-evidence check, not a failed audit of the website and not a visibility measurement. No provider calls, edits or publication were made. In the backend regression suite 248 tests ran: 247 passed and one existing test was skipped. The tests cover actual branch decisions, no network collection in supplied-only mode and the unchanged 12-tool/21-tool manifests. These are operator-run tests, not independent uptime or SLA evidence.

### Adaptive specialist investigation and matched verification

The bounded website inspection now checks a candidate's actual HTML before deciding whether it is suitable. A positively identified 404/410, non-HTML response, or low topical title/heading match can trigger a different strategy: inspect the same site's homepage once and discover actual matching internal links. At most three candidate attempts and 20 seconds are allowed, including duplicate redirects; access denials, security walls, rate limiting and an unconfirmed robots policy cause the strategy to stop, never to route around the restriction. Exact buyer question and surface remain unchanged. No extra provider calls, paid fallback or edits. The audit returns the actual investigation events and a separate verification plan; the web dashboard displays the page strategy in a disclosure. Synthetic recovery and denial scenarios are regression tests, not customer results.

After making an owner-approved change and rerunning the same exact buyer question, compare the two locally retained structured automatic audit reports:

```bash
python verify_changes.py baseline/report.json latest/report.json comparison.json
```

The comparator pairs exact site, query, later dates and exact public URL, checks actual observed HTTP and HTML values and leaves missing values unmeasured. It can distinguish a previous HTTP error from returned HTML, or verify that a prior missing heading, title or observed noindex directive no longer appears. Other changes are reported as differences, not automatically as improvements. It does not establish causal impact, rankings or citations. Six comparison tests bring the companion suite to 18. No network, credentials, automatic website edits or publication.

**Live specialist verification, 28 December 2026 10:14 UTC:** a real automatic audit of the maker's public site returned measured web, AI-answer sample and HTML observation sections. It selected homepage internal-link discovery because candidate metadata was insufficient, inspected two public pages within the three-attempt ceiling, and returned four owner-review actions, each with verification instructions. The test did not perform a site edit, claim a visibility gain, or need an added paid call. The automatic recovery branch itself was exercised in deterministic 404/wrong-topic regression fixtures, together with stop-on-access-restriction and duplicate-redirect budget tests. Full backend run: 252 tests, 251 passes, one pre-existing skip. The operator companion now has 18 passing local tests.


### Persistent, operator-owned goal monitoring (29 December 2026)

The new `monitor.py` is a free local companion that independently checks an approved technical GEO goal over time. It runs with ordinary Python 3.11+ (standard library only). It does not use a language model or make any paid API calls. The operator chooses their execution environment, public domain and one to three URLs, interval, confirmation count and a hard maximum of runs. This is not a change to the free read-only hosted MCP tool.

```bash
python monitor.py plan my-monitor example.com / /geo/ --interval-hours 24 --max-runs 4 --confirmations 2
# Inspect the plan and approve its displayed SHA-256 before any requests.
python monitor.py approve my-monitor <plan-sha256>
python monitor.py tick my-monitor
python monitor.py status my-monitor
# Set a local cron or scheduler to invoke tick regularly; early invocations do nothing.
python monitor.py stop my-monitor
python -m unittest -v
```

Actual goal: confirm a public HTML page has HTTP 200, a title, exactly one H1, a self-canonical and no observed noindex directive on the required number of distinct scheduled checks. These are technical observations, not proof of Google indexing, ranking, citation or quality. The monitor persists the plan, approval and hash-linked, timestamped observations. It skips already-confirmed paths and selects unresolved checks until the goal, run ceiling, access restrictions, uncertainty or operator stop. It confirms the robots policy before each due batch, refuses redirects and never bypasses denials or rate limits. No website edits, automatic publication, credentials or model/provider fees. The local runner accepts owner-authorised public websites only; it is not a hosted arbitrary-URL fetcher. It uses the operator's network configuration.

**Verification:** 30 regression tests pass (18 previous workflow/comparison tests plus 12 new monitor tests). The new harness covers approval, timing, state continuity, stop, bounded requests, recovery prioritisation, robots/access restrictions, redirects, tamper detection and ambiguous dispatch. A genuine £0 live check of [the GEO Blog](https://agentbrennan.com/geo-blog/) at 02:31 UTC on 29 December returned HTTP 200 and all four HTML checks passed. The first of two confirmations was recorded; the second is not yet claimed. At most eight HTTP requests across four scheduled checks for that single path. Demonstrates bounded domain-specific autonomous monitoring with operator control, not continuous strategic goal creation, an external reliability rating, or Alien certification. 


**Scheduled verification result — 29 December 2026, 03:47 UTC:** The same previously approved GEO Blog goal completed with `goal_verified`. Two separate observations (02:31 and 03:47 UTC) confirmed the required technical checks at the same public URL. The monitor stopped its active collection at two confirmations, below its four-run ceiling; four HTTP requests were recorded in total, with £0 paid API spend. No website edits or publication occurred during the monitor run. This is maker-run live technical evidence, not an independent directory evaluation or proof of indexing, rankings or citations.


### Current service, permissions and reliability evidence

See the [dated verification and operator-control reference](./VERIFICATION.md) and [three-run regression evidence](./reproducibility-20261229.json). The reference records actual public endpoint checks, scope and pricing boundaries, reproducible local test outcomes, and explicitly distinguishes currently supported capabilities from remaining work. It is not an external score or SLA.
