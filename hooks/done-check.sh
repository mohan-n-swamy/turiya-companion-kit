#!/usr/bin/env bash
# done-check.sh — Stop hook. "Done" needs a check that ran after the last edit.
#
# Blocks the end of a turn when all three are true:
#   1. the AI edited a code file in this turn,
#   2. its last message says the work is done, fixed or working,
#   3. no test, build or run came after the last edit — or the last one failed.
#
# It nudges once per turn (stop_hook_active), so it cannot loop. Saying "not
# tested yet" passes: that is the honest answer when nothing ran.
#
# Limits: it sees edits made with the edit tools, not files changed by a shell
# command or a subagent. It knows that a check ran, not that it was a good one.
#
# Payload: { "transcript_path", "stop_hook_active", "last_assistant_message" }
# Exit codes: 0 = allow, 2 = block. Fails open on anything it cannot read.
set -uo pipefail

exec 3<&0
python3 - 3<&3 <<'PYEOF'
import json, os, re, sys

CODE = set("""py ipynb js jsx mjs cjs ts tsx vue svelte go rs rb php java kt kts
swift c cc cpp h hpp cs scala sh bash zsh sql lua r dart ex exs pl""".split())
EDIT_TOOLS = {"Edit", "Write", "MultiEdit", "NotebookEdit"}

CLAIM = re.compile(
    r"\b(?:done|finished|completed?|fixed|implemented|resolved|all set"
    r"|ready to (?:use|go|ship|merge)|works? (?:now|correctly|as expected|fine)"
    r"|working (?:now|correctly)|tests? (?:all |now )?pass(?:es|ed|ing)?)\b", re.I)
HONEST = re.compile(
    r"\b(?:not|never|haven.?t|hasn.?t|didn.?t|couldn.?t|can.?t|cannot)\b[^.\n]{0,40}"
    r"\b(?:test|verif|check|run\b|ran\b|done|finish|complet|confirm)"
    r"|\bun(?:tested|verified|checked)\b"
    r"|\b(?:tests?|checks?|still) (?:still )?fail|\b[1-9]\d* fail(?:ed|ures?)\b", re.I)

# First word of a shell command that runs something, rather than reading or moving files.
RUNNERS = set("""pytest unittest tox nox jest vitest mocha playwright cypress rspec
phpunit ctest tsc mypy pyright ruff eslint shellcheck curl python python3 node deno bun
ruby php go cargo java javac dotnet swift bash sh make just cmake mvn gradle npm pnpm
yarn docker Rscript terraform bats""".split())
WRAPPERS = {"time", "env", "sudo", "npx", "uv", "poetry", "pipenv", "bundle", "exec", "run", "command"}
NOT_A_CHECK = {"install", "add", "i", "ci", "get", "init", "pip", "fmt", "--version", "-V"}


def is_check(name, args):
    if name != "Bash":
        return bool(re.match(r"mcp__.*(?:browser|chrome|playwright|preview)", name, re.I))
    for part in re.split(r"&&|\|\||[;|\n]", str(args.get("command", ""))):
        words = part.split()
        while words and (words[0] in WRAPPERS or re.match(r"\w+=", words[0])):
            words.pop(0)
        if not words or NOT_A_CHECK & set(words[1:3]):
            continue
        if words[0].startswith("./") or os.path.basename(words[0]).split(".")[0] in RUNNERS:
            return True
    return False


def main():
    data = json.load(os.fdopen(3, encoding="utf-8"))
    if data.get("stop_hook_active"):
        return 0
    turn = []
    with open(data["transcript_path"], encoding="utf-8") as f:
        for line in f:
            try:
                event = json.loads(line)
            except ValueError:
                continue
            if event.get("type") not in ("user", "assistant") or event.get("isSidechain"):
                continue
            content = (event.get("message") or {}).get("content") or []
            if isinstance(content, str):
                content = [{"type": "text", "text": content}]
            blocks = [b for b in content if isinstance(b, dict)]
            kinds = {b.get("type") for b in blocks}
            typed = (event["type"] == "user" and not event.get("isMeta")
                     and "text" in kinds and "tool_result" not in kinds)
            if typed:
                turn = []          # a new request from the person starts a new turn
            else:
                turn.append((event["type"], blocks))

    last_text, edited, check_id, failed = "", [], None, set()
    for role, blocks in turn:
        texts = [b.get("text", "") for b in blocks if b.get("type") == "text"]
        if role == "assistant" and texts:
            last_text = "\n".join(texts)
        for b in blocks:
            args = b.get("input") or {}
            if b.get("type") == "tool_use":
                path = str(args.get("file_path") or args.get("notebook_path") or "")
                if b.get("name") in EDIT_TOOLS and path.rsplit(".", 1)[-1].lower() in CODE:
                    edited.append(os.path.basename(path))
                    check_id = None        # an edit makes the earlier check stale
                elif is_check(str(b.get("name", "")), args):
                    check_id = b.get("id") or "?"
            elif b.get("type") == "tool_result" and b.get("is_error"):
                failed.add(b.get("tool_use_id"))

    text = data.get("last_assistant_message") or last_text
    text = re.sub(r"```.*?```|`[^`\n]*`|\"[^\"\n]*\"|(?m:^\s*>.*$)", "", text, flags=re.S)
    claim = CLAIM.search(text)
    if not edited or not claim or HONEST.search(text) or (check_id and check_id not in failed):
        return 0

    names = ", ".join(sorted(set(edited))[:4])
    why = "the last check failed" if check_id else "no check ran after the last edit"
    print(json.dumps({
        "decision": "block",
        "reason": (
            f"DONE-CHECK: you said \"{claim.group(0)}\", but {why}.\n"
            f"Edited in this turn: {names}\n\n"
            "Run a check that could fail (the project's tests, a build, or the program itself) "
            "and show its result. If you cannot run one, say plainly that it is not tested yet."),
        "systemMessage": f"[done-check] stopped: said \"{claim.group(0)}\", but {why}",
    }))
    return 2


try:
    code = main()
except Exception:
    code = 0
sys.exit(code)
PYEOF
