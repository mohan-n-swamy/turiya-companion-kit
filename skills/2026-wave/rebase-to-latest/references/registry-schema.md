# Global registry schema — `$engineering_hub/wiki/capability-registry.md`

Cross-project index, merged (upsert) by every rebase run. Create if absent. Three sections, all dedup-keyed,
all with a **Used in** column listing every project that has the row.

## Merge rules
- Upsert THIS project's rows; prune this project's rows for capabilities/services/keys no longer in code.
- NEVER touch other projects' rows.
- Same key already present from another project → append this project to *Used in*.
- Stamp page `Last updated` + this project's snapshot HEAD.

## Section 1 — Capabilities (key = capability slug)
`| Slug | What it does | Used in | Canonical impl (project + file:line) | Status |`

Same slug, different implementations → mark ONE canonical (ask if unclear). Duplicated capability across
projects = reuse/consolidation signal — say so explicitly in the receipt.

## Section 2 — External services (key = service name)
`| Service | Endpoint/base URL | Auth method | Key held? | Used in |`

*Key held?* = yes/no. The durable fact is "I use this service and I HAVE credentials for it" — proven by
finding the key NAME referenced in code/config this run. Never proven by reading the value.

## Section 3 — Keys / env vars (key = env var NAME)
**Names only. NEVER values. No exceptions.**

`| Key name | Stored at (.env path / ~/secret keys / launchd plist / VPS) | Service it unlocks | Personal or ORG | Used in |`

- personal-vs-work per the `_org` naming rule; a personal key wired into an ORG project → FLAG it.
- One key name used by many projects = shared-secret blast radius → FLAG it.
