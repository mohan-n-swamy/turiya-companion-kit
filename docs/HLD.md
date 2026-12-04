# High-Level Design (HLD) — Turiya Companion Kit — Production AI Skills & Harness Gates

The official open-source skill and hook companion repository for *Same Starting Line*, updated with the late-2026 wave of cross-provider skills (`product-walk`, `five-step`, `harness-stripping`, `ponytail`, `caveman`, `rebase-to-latest`, `ship-verify`, `to-questionnaire`, `wizard`, `wayfinder`, `oss-publish`, `narrate`, `pdf-tools`, and `slack`).

## 1. System Topology

```mermaid
flowchart LR
    Discovery["product-walk · council"] --> Build["manufacture · ponytail"]
    Build --> Gates["hooks/ (careful · claim-vgate · dep-gate)"]
    Gates --> Ship["ship-verify · oss-publish"]
```

## 2. Architectural Decisions and Rejected Alternatives

| Decision | Why It Holds | Rejected Alternative |
|---|---|---|
| Bundle POSIX shell hooks alongside Markdown skills | Skills guide model behavior while hooks enforce hard boundaries deterministically. | Prompt-only instructions with zero runtime enforcement |
| Organize new skills in `skills/2026-wave/` | Preserves stable paths for book readers while exposing the newest Dec 2026 workflows. | Breaking book chapter URLs |

## 3. Data Flow and Failure Boundaries

1. **Configuration Boundary:** Startup validates `.env` variables and declarative config schemas before accepting traffic or running scheduled jobs.
2. **Adapter Boundary:** External services (databases, chat channels, HRMS, warehouses, or LLM providers) sit behind explicit adapter modules so failures stay isolated and testable with local mocks.
3. **Observability and Audit:** State transitions and job executions emit structured logs and deterministic status records rather than mutating state silently.

## 4. Scaling Notes

- **1x to 10x load:** Single-node Docker Compose or process supervisor handles standard team workloads with indexed database queries and bounded worker concurrency.
- **First bottleneck at 10x+:** High-frequency webhook or batch ingestion queues; mitigate by separating the stateless HTTP receiver from background worker processes sharing Redis or PostgreSQL locks.
