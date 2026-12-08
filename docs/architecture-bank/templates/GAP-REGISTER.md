# Architecture gap analysis register

| ID | Baseline/current | Target requirement | Gap | Severity and blast radius | Options/alternative | Decision | Owner | Test/evidence | Due | Status |
|---|---|---|---|---|---|---|---|---|---|---|
| G-01 | Model calls with defaults | Deadline, budgets and error policy | Quota and retry behavior untested | High: cascading failure | Gateway breaker / bounded retries / fallback | TBD | Platform | Inject 429 and timeout | TBD | Open |
| G-02 | Shared cache | Tenant-isolated cache and revocation | Missing policy version in key | Critical: other-tenant disclosure | Partition / bypass / exact scoped key | TBD | Security | Negative ACL test with warmed cache | TBD | Open |
| G-03 | Vector/graph copies | Fresh entitlement and deletes | No reconciliation | High: stale unauthorized content | Outbox/CDC / generation rebuild | TBD | Data | Delete/revoke and verify all derived state | TBD | Open |
| G-04 | Graph without edge evidence | Provenance and bounded traversal | Unsupported inferred paths | High: wrong decisions | Validate edge / relational query / abstain | TBD | Knowledge owner | Path-and-source evaluation | TBD | Open |
| G-05 | No regional exercise | Approved RTO/RPO | Backup restore unknown | High: continuity | Active/passive / backup recovery | TBD | SRE | Timed failover | TBD | Open |
| G-06 | Model can invoke arbitrary tools | Allowlist / typed contracts / approval | Excessive agency | Critical: effects/exfiltration | Registered adapter / read-only | TBD | Appsec | Unregistered tool denial | TBD | Open |
| G-07 | Broad raw telemetry | Minimized evidence | Retention and access undefined | High: exposure | Redacted business record / restricted audit | TBD | Privacy | Retention and retrieval test | TBD | Open |

Rows are illustrative gaps, not findings from a deployed system. Severity must reflect your real use case. Add architecture, integration, cloud quota, data, financial, operational and regulatory gaps. Close only when evidence is linked and owner approves residual risk.
