# Executor Pack Template

Every dispatch to a weaker executor (a smaller or cheaper model) carries this pack. Frontier orchestrators get less structure; executors get more — this is the more.

```
TASK: <one sentence, imperative>
SPEC SLICE: <the exact requirement this task implements — copied, not referenced>
FILES: <explicit list the executor may touch; touching others = failure>
CONTRACTS: <function signatures / API shapes / data formats it must match, verbatim>
DIFF CAP: <max lines changed, default 300; over cap = stop and report back>
TESTS: <the test(s) that must pass, with the exact run command>
VERIFY: <one command/check proving the change works end-to-end>
DO NOT: <known traps for this task — dummy data, hand-rolled CSS, new deps, scope creep>
RETURN: <what to report back: diff summary + test output + verify output>
```

Rules: spec slice is self-contained (executor has no conversation context). FILES are paths — do not inline file bodies; the executor Reads them. Every pack has a verify command — a pack without one is not dispatchable. On executor failure twice, pull the task back to the orchestrator; never retry a third time blind.

Stolen: pass-paths-not-bodies spawn — gsd-build/get-shit-done (MIT) https://github.com/gsd-build/get-shit-done
