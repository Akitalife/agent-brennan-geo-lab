# Operator controls, service checks and reproducible evidence

**Verified 29 December 2026 (UTC).** This is first-party, dated technical evidence about Agent Brennan GEO, not a directory score, external certification, contractual service-level agreement, or guarantee of search results.

## Availability checkpoint

A single public observation on 29 December around 15:20–15:21 UTC:

| Public surface | Observed result |
|---|---|
| [GEO dashboard](https://geo.agentbrennan.com/platform) | HTTP 200, HTML |
| [Public catalogue](https://geo.agentbrennan.com/api/v1/geo-catalogue) | HTTP 200, JSON successfully parsed |
| [AI-readable index](https://geo.agentbrennan.com/llms.txt) | HTTP 200, text |
| [Terms](https://geo.agentbrennan.com/geo-terms) | HTTP 200, HTML |
| [WordPress installation preview and pricing](https://geo.agentbrennan.com/pro) | HTTP 200, HTML; paid subscriptions closed |
| [Researcher's GEO Blog](https://agentbrennan.com/geo-blog/) | HTTP 200, HTML |
| [MCP v3](https://geo.agentbrennan.com/mcp/v3) | JSON-RPC initialize 200, initialized notification 202, tools/list 200; 12 tools, all declared read-only |

These checks exercised entry points, not availability over time or all dependent providers. No purchases, site edits, generated-answer calls or additional paid API calls were made. For incidents contact info@agentbrennan.com. There is not yet a measured availability history, external SLA or certification.

## Deterministic verification

The six public source/test files were matched against their GitHub blob hashes. The operator workflow, local technical goal monitor and matched verification regression suite was then independently **repeated three times in the same maker-controlled Python 3.12.16 environment**: 30/30 passed each time, 90 passing test executions in total, with exactly identical sorted test-status SHA-256 digests. The [machine-readable dated record](./reproducibility-20261229.json) contains file hashes, test names, per-run results and the digest.

Reproduce from this directory:

```sh
python -m unittest -v
```

These deterministic tests cover scope approval, no silent duplicate dispatch, local recovery, denial and robot-policy stopping, timing, tamper detection, fixed-scope verification, missing evidence, and safe CSV export. They are not live LLM repeatability benchmarks, service uptime estimates or independently conducted tests. A separate live, operator-owned goal monitor verified the same public page in two scheduled checks and stopped at the required confirmation count; see [workflow evidence](./README.md).

## Permissions and data boundaries

| Surface | Scope and operator control | Outside scope |
|---|---|---|
| Public MCP / free ChatGPT app | Read-only audit, public questions or supplied evidence, bounded provider availability, actual branch decisions and measurement status | No WordPress or account modification, no consumer conversation access, no automatic paid fallback |
| Free signed-in GEO workspace | User-controlled project history, export/delete, opt-in weekly checks that can be stopped; Google access separately authorised and read-only | No silent private Google data imports, site changes or paid overages |
| Local operator workflow | Explicit domain/question/mode plan, scope digest approval, reconciliation and local JSON/CSV receipts; optional live collection requires additional approval | No general-purpose shell or website write authority granted by the companion |
| Local goal monitor | Approved public paths, interval, maximum runs, confirmation target, hash-linked history, operator stop, restricted redirects and denied-resource stopping | No hidden networking, automatic website changes, credentials or unrestricted monitoring |
| WordPress Pro 1.3 installation preview | Eligible site administrator previews and approves the exact scoped change; local single-use approval expires after ten minutes; storage/public verification and guarded restoration | No blanket or unattended edits, new subscriptions and paid checks currently closed |

Source: [GEO terms](https://geo.agentbrennan.com/geo-terms), [WordPress preview](https://geo.agentbrennan.com/pro), and the [local operator documentation](./README.md). The live MCP tool list reports read-only annotations; that metadata alone is not a security audit. Task-specific scope limits and checks are not an OS sandbox, and no enterprise RBAC or certification is claimed.

## Operator sovereignty and costs

The public GEO tools are free subject to bounded shared capacity. The operator-owned companion can be run in an environment the operator chooses, can use supplied structured evidence without model requests, and retains its artefacts locally. The public [Pro preview](https://geo.agentbrennan.com/pro) discloses the planned £19.99/month subscription (20 checks) and separate £5.99 ten-check pack, with no automatic overages. **Paid access is not open.** Users do not need Pro to use the free research service. The hosted GEO service itself is not represented as self-hostable, or as giving customers inference routing, model selection or bring-your-own-key functionality.

## Supported interoperability

Current verified integration is MCP. The public catalogue and AI-readable index expose machine-readable discovery; the operator workflow exchanges structured JSON and CSV. Identity connections and data authorisations are different from action integrations: a login does not grant access to the user's other conversations, account data, or subscriptions. Supported Google and WordPress surfaces are documented separately. No A2A protocol implementation, third-party certification, or 50+ live action integration claim is made.

## Remaining work

- Build and conform-test genuine read-only Agent-to-Agent (A2A) interoperability, initially with supplied-only evidence and no paid fallback, before advertising it.
- Establish a longitudinal status history and measured service availability; publish the method and downtime, not a fabricated SLA.
- Expand granular permission and audit controls on the appropriate authenticated surfaces; validate authorization, denial and rollback with real integration tests before widening writes.
- Select additional integrations based on real GEO tasks and permissioned data access, not a directory badge count. Retain approval for consequential actions.

Agent Brennan GEO is purpose-built for evidence-driven GEO. Better planning, predictable recovery, auditability and data controls are the goals, not unrestricted autonomy.

## 29 December 2026, 15:36 UTC — new production release

The first checkpoint above is retained as a historical record. The A2A implementation and branded status page are now live, superseding the earlier statement that A2A was future work. [Live status](https://geo.agentbrennan.com/status) renders the [public sampled ledger](https://github.com/Akitalife/agent-brennan-geo-lab/tree/main/status), distinguishes stale/unmeasured data from failures and discloses the 180 planned four-hour windows. Browser inspection confirmed the actual ledger loaded and the initial checkpoint correctly displayed with zero completed scheduled windows. This is sampled availability, not a contractual SLA.

- [A2A v1.0 discovery card](https://geo.agentbrennan.com/.well-known/agent-card.json) and [JSON skill documentation](https://geo.agentbrennan.com/a2a) are live. Standard JSON-RPC `SendMessage` accepts bounded structured public evidence in supplied-only mode; the service returns an actual structured analysis, not merely a discovery card. No live provider calls, account access, writes, paid fallback, streaming, or persistent task access. The implementation was tested against the official A2A SDK 1.4.1 in an isolated fixture and 8 A2A integration tests passed. It is a narrow stateless skill, not a claim of full A2A protocol conformance or certification. See the [official specification](https://a2a-protocol.org/latest/specification/).
- A live supplied-only request with explicitly synthetic page evidence returned the measured website section and unmeasured web/AI-answer sections. A modified request attempting automatic mode was rejected with JSON-RPC invalid params (-32602). No requests were made to live research or AI providers. This smoke test is functional verification, not a search visibility result.
- Existing branded MCP v3 and the hosted legacy MCP were independently rechecked through initialize and tools/list: 12 and 21 tools respectively, all declaring read-only annotations. The resource catalogue, public AI-readable guide, status dashboard and its JavaScript/CSS assets returned HTTP 200. The browser displayed the correct initial status values from the public ledger.
- Combined A2A/status route test suite passed 12/12. The status data/rendering fixture suite passed 7/7 Node tests, including stale, missing/invalid, unmeasured and injection states. Existing selected backend regressions plus A2A were rechecked (78/78 across two executions). The production Docker build and deploy succeeded. All are maker-run technical checks; no externally adjudicated score or SLA.

The authenticated tracking consent and private activity improvements are under test/staging and not represented as live until Neon schema migration and authorization have been verified. Existing projects, reports and approved watches remain unchanged.

### Additional A2A wire-schema validation — 29 December 2026, 15:43 UTC

The [official A2A TCK repository](https://github.com/a2aproject/a2a-tck/tree/5e6f37c2d38eb3d7684686243c34d365c83df49b) vendored JSON schema validator, pinned to that commit and configured to reject additional fields, was run against actual responses and requests from a disposable local application. All seven tested objects validated: Agent Card, Agent Interface, Send Message Request, Send Message Response, Message, Part and List Tasks Response. No failures or skips in that narrow schema test. The full TCK functional suite was not run: it targets a scripted test agent with predetermined messages and task lifecycle behavior, and its current Python requirement exceeds the candidate runtime. The public GEO interface does not implement those unrelated synthetic tasks. This is wire-schema validation and separate official SDK functional interoperability evidence, not full TCK certification or an independent directory assessment.

### 29 December 2026, 15:45–15:46 UTC — authenticated workspace permissions live

A transactional Neon/PostgreSQL migration and matching account dashboard update were deployed. Before migration, an administrative aggregate count confirmed zero existing scheduled tracking opt-ins, projects or saved reports; all remained zero afterward. No actual customer records were read or changed, no monitoring opt-ins were paused, and no extra spend occurred. The transactional migration completed all 32 statements and committed successfully. Ten production catalogue/grant checks passed: pinned consent columns; existing forced owner RLS; new activity RLS and two owner-only policies; six enabled triggers; scoped consent grants; activity read/delete only with no client insert, update or owner-ID access; anonymous denial; inaccessible private worker and activity functions; and the pinned worker function. An unauthenticated live Data API request to the new activity resource returned HTTP 401, independently confirming the anonymous boundary.

- Weekly tracking is bound to the exact website, public buyer question and brand explicitly approved by the account owner. Scope changes require stopping tracking, then fresh approval. The worker checks the pinned scope and rejects a stale/cancelled lease.
- Saved evidence must match the project domain and supported bounded schema; recursively prohibited structured credential/private-data keys are rejected. A structured-field guard is not a guarantee that arbitrary input strings contain no sensitive data.
- The account dashboard exposes a private, owner-only recent activity view with clearing controls. At most 100 event timestamps, action types and opaque project/account references are retained per account; no copied report bodies, private search analytics, tokens, email or IP addresses. This is not tamper-proof forensic logging or enterprise RBAC.
- Ten PostgreSQL-engine fixture scenarios and four mocked interface checks passed twice, including cross-owner and anonymous denial, stale scope, cancellation, report preservation and activity clearing. Production database grants and schema were verified; the actual authenticated Neon JWT/Data API account journey was not simulated or tested with an account because it requires genuine authentication. No identity impersonation or bypass was attempted.
- The new dashboard JavaScript bundle, accounts configuration and updated [terms](https://geo.agentbrennan.com/geo-terms) were served successfully. The MCP v3 handshake and 12 read-only tool list were rechecked after deployment; A2A discovery and status remained available. No formal compliance or external score increase is claimed.
