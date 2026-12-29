# Agent Brennan GEO — public service status

**Initial checkpoint: 29 December 2026, around 15:20–15:22 UTC.** This report shows actual sampled observations of public entry points. It is not a continuous uptime guarantee or a contractual service-level agreement.

| Surface | Last observed state |
|---|---|
| [Free GEO dashboard](https://geo.agentbrennan.com/platform) | Available, HTTP 200 |
| [Machine-readable catalogue](https://geo.agentbrennan.com/api/v1/geo-catalogue) | Available, HTTP 200 and valid JSON |
| [Read-only MCP v3](https://geo.agentbrennan.com/mcp/v3) | Available, successful protocol handshake and tool list; 12 declared read-only tools |

**Scheduled availability history:** 0 of 180 planned observation windows recorded at initial publication. Four-hour cadence, 30 days. The initial manual checkpoint is reported separately from the scheduled sample. Sampling measures endpoint accessibility, not all research provider capacity or underlying cloud resources.

[Latest machine-readable status](./latest.json) · [Technical verification and permissions](../operator-workflow/VERIFICATION.md)

## Method

Every four hours, a bounded, public, read-only check will attempt the dashboard, parse the public catalogue, and check the MCP initialization and tool manifest. No live AI-answer calls, paid APIs, personal information, or website modifications. Service errors are distinguished from an unavailable measurement environment. Dates and denominators are retained, and missed measurements are not counted as successful or failed endpoints. A sampled percentage cannot establish uninterrupted uptime. Availability history is not a guarantee that every research feature or external provider is available. Contact info@agentbrennan.com to report an issue.

No formal SLA, independent status certification or regional redundancy is claimed.
