# Generalization Playbook — Adapter & Demo Patterns

Use these four structural patterns so every `-public` repository runs out of the box without losing architectural depth:

1. **Rails / Monolith Namespace Refactor (Chatwoot Pattern):**
   - Rename internal company modules (`Company::SlaPolicy`, `/api/v1/company/...`, `company_sla_policies`) to `Overlay::SlaPolicy`, `/api/v1/overlay/...`, and `overlay_sla_policies` across models, controllers, policies, Vue components, migrations, and specs.
   - Verify clean-room licensing: remove any upstream `enterprise/` folder and verify zero `Enterprise::` runtime references.

2. **Warehouse / Database Analytics Tools (DuckDB / SQLite Demo Pattern):**
   - Keep production Snowflake/BigQuery/Postgres drivers behind a `WarehouseAdapter` protocol, and ship a default `DuckDBDemoAdapter` pre-seeded with 500 synthetic rows so `make demo` answers real SQL questions in 2 seconds with zero cloud credentials.

3. **Omnichannel Bots & Browser Copilots (Declarative Selector & Webhook Pattern):**
   - Move helpdesk DOM selectors (Chatwoot, Freshchat, Zendesk) into `config/selectors.yaml` and include a standalone `demo/mock-helpdesk.html` page so contributors can test the Chrome sidepanel locally.
   - Keep `conv_lock` Redis TTL deduplication and persist-before-process webhook queues intact, backed by an optional in-memory fallback for unit tests.

4. **Obsidian Vaults & Executive Assistant Bots (Schema-Without-Notes Pattern):**
   - Export folder scaffolds (`-1.atlas`, `0.capture`, `1.field`, `2.journal`, `wiki/garden`, `4.reference`), CSS snippets, `.base` views, `VAULT-RULES.md`, linter scripts, and 3-5 synthetic example notes. Never copy real journal, people, meeting, or email thread files.
