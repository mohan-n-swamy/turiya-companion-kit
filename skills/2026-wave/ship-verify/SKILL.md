---
name: ship-verify
description: Post-ship workflow for "/ship-verify", "ship verify", "deploy and verify", or "commit push deploy". Runs pre-ship verification, commits/pushes if requested, deploys only via an identified command, and verifies served health before claiming success.
metadata:
  short-description: Commit, deploy, verify
---

> **BOUND BY THE COMMUNICATION DOCTRINE — `~/.agents/communication-doctrine.md`. Read it before applying anything below.**
> **P** give this reader the answer first, then the depth · **C1** one idea, then a period · **C2** simple words when they are exact; do not decorate · **C3** literal first, parallel only if exact · **C4** pieces and order, do not build the picture · **C5** end on the last thing they need · **C6** write, then pass through the canons, then produce.
> The rules are stated ONCE, in the doctrine. This skill cites the IDs and must not restate them. Writing to the world only. Session replies stay caveman. Any rule below that cannot serve P is decoration — drop it for that case and say so.

# /ship-verify - Codex bridge

Use the Claude command source as the canonical workflow: `~/.claude/commands/ship-verify.md`.

## Workflow

1. Parse user args: commit, push, deploy, deploy-only, etc. Default to all only when clear.
2. Run repo-appropriate build/lint/tests before touching git.
3. Commit/push only if requested and only after reviewing the diff.
4. Discover deploy command from args, project docs, package scripts, Makefile, or compose files. Ask if none is found.
5. Deploy only when the command is explicit or discoverable.
6. Verify health with concrete probes: process/container status, logs, HTTP health, served artifact/hash when applicable.
7. Do not claim deployed/shipped/live unless this session has verification output.

---

Post-deploy verification: commit, push, deploy, and verify health.

Arguments: $ARGUMENTS (e.g., "commit push deploy", "deploy only", "push and deploy")

Parse arguments to determine which steps to run. Default: all steps.

## Step 1: Pre-ship Verification

Before touching git, verify the code is sound:
```bash
# Check for build/lint errors (adapt to project)
npm run build 2>&1
```
If build fails → STOP. Do not ship broken code.

## Step 2: Commit (if requested and there are changes)

```bash
git status
git diff --stat
```
- If working tree clean → skip, note "nothing to commit"
- If changes exist → stage relevant files, write commit message, commit
- Never `git add -A` blindly — review what's being staged

## Step 3: Push (if requested)

```bash
# Check which remotes exist
git remote -v
# Push to all relevant remotes
git push origin [branch]
git push [other-remotes] [branch]
```
- Verify push succeeded (check exit code)
- If push fails (rejected, auth) → STOP and report

## Step 4: Deploy (if requested)

Look for deploy command in these locations (in order):
1. `$ARGUMENTS` if a deploy command was provided
2. Project MEMORY.md (search for "DEPLOY COMMAND")
3. `package.json` scripts (`deploy`, `ship`)
4. `Makefile` or `docker-compose.yml`
5. Ask user if not found

Run the deploy command. Typical pattern:
```bash
ssh [host] "cd [path] && git pull origin [branch] && docker compose down && docker compose up -d --build"
```

## Step 5: Verify Health (always, after deploy)

Wait 10-15 seconds for containers to start, then:

```bash
# Check container health
ssh [host] "docker ps --format '{{.Names}}: {{.Status}}'"

# Check for startup errors
ssh [host] "docker logs [container] --tail 30 --since 60s 2>&1"

# Hit health endpoint if available
ssh [host] "curl -s -o /dev/null -w '%{http_code}' http://localhost:[port]/health" 2>/dev/null
```

## Step 6: Report

```
SHIP VERIFY — [project name]
================================
Commit:     [hash] [message] | SKIPPED
Push:       [remotes pushed] | SKIPPED
Deploy:     [command used] | SKIPPED
Health:     [HEALTHY | ISSUES FOUND]
Containers: [list with status]
Errors:     [none | list from logs]
================================
Verdict:    [SHIPPED AND HEALTHY | NEEDS ATTENTION]
```

If ANY step fails, stop and report. Do not continue to the next step.
