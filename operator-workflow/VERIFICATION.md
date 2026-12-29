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
