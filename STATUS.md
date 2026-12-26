# turiya-companion-kit — STATUS

**Updated:** 2026-12-26
**Release:** v0.4.1 (process tables: draw a process in its own shape) — 45 skills (32 core + 13 in `skills/2026-wave/`), 9 hooks, the manufacture workflow, `--update`, per-skill ZIPs for the Claude app. Homebrew: `mohan-n-swamy/tap/turiya-skills`.

**Not released yet:** the `turiya` front door (guided setup, tour, doctor, update, undo, cards) and a tenth hook, `done-check.sh`.

## Current goal

Release `turiya`, Start level: a stranger sets up rules, skills and safety checks with one guided command and can undo it.

## Latest verified evidence

```sh
bash tests/selftest.sh                         # every hook denies, passes and bypasses; install; turiya; leak/refs/counts sweeps
python3 tests/test_turiya.py                   # setup, merge, update, undo, tour, doctor and cards, each in a throwaway HOME
(cd workflows && node ./manufacture.test.mjs)  # runs the real workflow script with stubbed agents
brew test mohan-n-swamy/tap/turiya-skills      # the published formula
```

## Known limits

- `turiya` has been run on made-up home folders only. No outside person has tried it.
- `done-check.sh` does not see files changed by a shell command or a subagent.
- QA stamps are written by the QA pass itself: an audit record, not a proof (README, "What the gates can and cannot do").
- The pack validator's Bash-hook mode only sees shell-started assembles; the workflow runs the same check as its first step.

## Blocker

_none_

## Next actions

- [ ] Review the `turiya` pull request with another provider | owner: Gemini | due: 2026-12-31 | proof: review verdict on the PR
- [ ] Approve the release and the Homebrew formula named `turiya` | owner: Maintainer | due: 2027-01-12 | proof: `brew install` and `turiya tour` pass on a clean Mac and a clean Linux machine
