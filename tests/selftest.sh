#!/usr/bin/env bash
# selftest.sh — proves every shipped hook still has teeth, and the kit is clean.
#
#   bash tests/selftest.sh
#
# Each hook is fed a fixture that MUST be blocked, one that MUST pass, and its
# bypass. A gate is only trusted once it has been seen to deny. Everything runs
# under a throwaway HOME, so your real ~/.claude is never read or written.
# Exit 0 = every assertion passed.
set -uo pipefail
KIT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
H="$KIT/hooks"
T=$(mktemp -d)
trap 'rm -rf "$T"' EXIT
export HOME="$T/home"; mkdir -p "$HOME/.claude/state"

pass=0; fail=0
ok()  { pass=$((pass+1)); printf 'PASS  %s\n' "$1"; }
bad() { fail=$((fail+1)); printf 'FAIL  %s\n' "$1"; }
# expect <name> <want-exit> <hook> <json>
expect() {
  local name=$1 want=$2 hook=$3 json=$4 got
  printf '%s' "$json" | bash "$H/$hook" >/dev/null 2>&1; got=$?
  [ "$got" = "$want" ] && ok "$name" || bad "$name (want $want, got $got)"
}
# transcript <file> <role> <text> — append one message
transcript() { python3 -c 'import json,sys; print(json.dumps({"type":sys.argv[1],"message":{"role":sys.argv[1],"content":[{"type":"text","text":sys.argv[2]}]}}))' "$2" "$3" >> "$1"; }
bash_in()  { python3 -c 'import json,sys; print(json.dumps({"tool_name":"Bash","tool_input":{"command":sys.argv[1]},"cwd":sys.argv[2],"transcript_path":sys.argv[3] if len(sys.argv)>3 else ""}))' "$@"; }
write_in() { python3 -c 'import json,sys; print(json.dumps({"tool_name":"Write","tool_input":{"file_path":sys.argv[1],"content":sys.argv[2]},"transcript_path":sys.argv[3] if len(sys.argv)>3 else ""}))' "$@"; }

echo "== shell syntax"
for f in "$H"/*.sh "$KIT/install.sh" "$KIT/scripts/"*.sh "$KIT/tests/"*.sh; do
  bash -n "$f" && ok "bash -n $(basename "$f")" || bad "bash -n $(basename "$f")"
done

echo "== careful-gate (opt-in: pauses irreversible commands)"
expect "careful: off → rm -rf passes"          0 careful-gate.sh "$(bash_in 'rm -rf build' /tmp)"
touch "$HOME/.claude/state/careful.flag"
expect "careful: on → rm -rf blocked"          2 careful-gate.sh "$(bash_in 'rm -rf build' /tmp)"
expect "careful: on → ls passes"               0 careful-gate.sh "$(bash_in 'ls -la' /tmp)"
expect "careful: bypass comment passes"        0 careful-gate.sh "$(bash_in 'rm -rf build # careful: ignore' /tmp)"
# The paused command is data: quotes, $() and backticks in it must be printed back, never run.
# Kept under the 200 characters the hook shows, so it runs from $T instead of naming it.
INJECT='rm -rf x """+__import__("os").system("touch pwned-py")+""" $(touch pwned-sh) `touch pwned-bt` $(id) `id`'
OUT=$(cd "$T" && printf '%s' "$(bash_in "$INJECT" /tmp)" | bash "$H/careful-gate.sh"); got=$?
[ "$got" = 2 ] && ok "careful: hostile quoting is still blocked" || bad "careful: hostile quoting is still blocked (want 2, got $got)"
printf '%s' "$OUT" | python3 -c 'import json,sys; sys.exit(sys.argv[1] not in json.load(sys.stdin)["reason"])' "$INJECT" 2>/dev/null \
  && ok "careful: the command is shown back literally" || bad "careful: the command is shown back literally"
[ -z "$(find "$T" -name 'pwned-*')" ] && ok "careful: nothing in the command was run" || bad "careful: nothing in the command was run"
rm -f "$HOME/.claude/state/careful.flag"

echo "== freeze-gate (opt-in: hard read-only)"
expect "freeze: off → write passes"            0 freeze-gate.sh "$(write_in /tmp/x.txt hi)"
touch "$HOME/.claude/state/freeze.flag"
expect "freeze: on → write blocked"            2 freeze-gate.sh "$(write_in /tmp/x.txt hi)"
expect "freeze: on → rm blocked"               2 freeze-gate.sh "$(bash_in 'rm notes.txt' /tmp)"
expect "freeze: on → git status passes"        0 freeze-gate.sh "$(bash_in 'git status' /tmp)"
rm -f "$HOME/.claude/state/freeze.flag"

echo "== dep-gate (new dependency needs a dep-ok)"
TR="$T/dep.jsonl"; transcript "$TR" user "add a date picker"
REQ="$T/proj/requirements.txt"; mkdir -p "$T/proj"
expect "dep: new requirements.txt with a dep blocked" 2 dep-gate.sh "$(write_in "$REQ" 'requests==2.31.0' "$TR")"
expect "dep: non-manifest file passes"               0 dep-gate.sh "$(write_in "$T/proj/app.py" 'import requests' "$TR")"
transcript "$TR" user "dep-ok"
expect "dep: user dep-ok passes"                     0 dep-gate.sh "$(write_in "$REQ" 'requests==2.31.0' "$TR")"

echo "== config-protection (lint/format config edits need a config-ok)"
TR="$T/cfg.jsonl"; transcript "$TR" user "fix the lint errors"
expect "config: .eslintrc.json edit blocked"   2 config-protection.sh "$(write_in "$T/proj/.eslintrc.json" '{}' "$TR")"
expect "config: source file passes"            0 config-protection.sh "$(write_in "$T/proj/index.js" 'x' "$TR")"
transcript "$TR" user "config-ok"
expect "config: user config-ok passes"         0 config-protection.sh "$(write_in "$T/proj/.eslintrc.json" '{}' "$TR")"

echo "== breadcrumb (appends one line per tool call)"
printf '%s' '{"session_id":"s1","tool_name":"Bash","tool_input":{"command":"ls"}}' | bash "$H/breadcrumb.sh" >/dev/null 2>&1
[ -s "$HOME/.claude/state/breadcrumbs/claude-s1.log" ] && ok "breadcrumb: log written" || bad "breadcrumb: log written"

echo "== claim-vgate (Stop: a deploy claim needs evidence in the transcript)"
TR="$T/claim.jsonl"; transcript "$TR" user "ship it"; transcript "$TR" assistant "Deployed to production, it is live now."
expect "claim: unevidenced deploy claim blocked" 2 claim-vgate.sh "{\"transcript_path\":\"$TR\"}"
TR="$T/claim2.jsonl"; transcript "$TR" user "thoughts?"; transcript "$TR" assistant "I think the second option reads better."
expect "claim: no claim passes"                0 claim-vgate.sh "{\"transcript_path\":\"$TR\"}"

echo "== done-check (Stop: \"done\" needs a check after the last code edit)"
# turn <file> <final text> <step...> — steps: edit, readme, test, fail, cat, install, ask,
# run:<shell command>, write:<path of an edited file>
turn() { python3 - "$@" <<'PY'
import json, sys
out, final, steps = sys.argv[1], sys.argv[2], sys.argv[3:]
bash = {"test": "cd app && python3 -m pytest -q", "fail": "npm test", "cat": "cat test_app.py", "install": "npm install left-pad"}
rows, n = [], 0
def row(role, **block): rows.append({"type": role, "message": {"role": role, "content": [block]}})
row("user", type="text", text="fix the total")
for s in steps:
    n += 1
    if s == "ask":
        row("user", type="text", text="and what is left?"); continue
    if s.startswith("run:"):
        name, args = "Bash", {"command": s[4:]}
    elif s.startswith("write:"):
        name, args = "Write", {"file_path": s[6:]}
    else:
        name, args = ("Bash", {"command": bash[s]}) if s in bash else ("Edit", {"file_path": "/x/app.py" if s == "edit" else "/x/README.md"})
    row("assistant", type="tool_use", id=str(n), name=name, input=args)
    row("user", type="tool_result", tool_use_id=str(n), content="out", is_error=s == "fail")
row("assistant", type="text", text=final)
open(out, "w").write("\n".join(map(json.dumps, rows)) + "\n")
PY
}
done_case() { # <name> <want-exit> <final text> <step...>
  local name=$1 want=$2; shift 2
  turn "$T/turn.jsonl" "$@"
  expect "done: $name" "$want" done-check.sh "{\"transcript_path\":\"$T/turn.jsonl\",\"stop_hook_active\":false}"
}
done_case "edit, no check, \"done\" blocked"        2 "Done. The total is right now." edit
done_case "check before the edit is stale"          2 "All fixed." test edit
done_case "failed check blocked"                    2 "Fixed the total." edit fail
done_case "reading a test file is not a check"      2 "Done." edit cat
done_case "installing a package is not a check"     2 "Done." edit install
done_case "fixing \"the failing test\" still needs a run" 2 "I fixed the failing test." edit
done_case "edit then check passes"                  0 "Done. The total is right now." edit test
done_case "failed, then a passing check passes"     0 "Done." edit fail edit test
done_case "honest \"not tested\" passes"            0 "The change is done but I have not tested it." edit
done_case "honest \"tests still fail\" passes"      0 "I finished the edit. 2 tests still fail." edit fail
done_case "no claim passes"                         0 "I changed the rounding. Shall I run the tests?" edit
done_case "a document edit needs no test"           0 "Done." readme
done_case "an earlier turn is not judged again"     0 "Everything is done except the docs." edit ask
expect "done: nudges once per turn"            0 done-check.sh "{\"transcript_path\":\"$T/turn.jsonl\",\"stop_hook_active\":true}"
expect "done: unreadable input passes"         0 done-check.sh "not json"

# A quoted block ends at its own line: it must not swallow the claim that follows it.
done_case "claim after a blockquote is still seen"   2 $'You wrote:\n> the total is wrong\n\nDone. The total is right now.' edit
done_case "a claim inside a blockquote is ignored"   0 $'The ticket says:\n> fixed last week\n\nShall I look?' edit

# Commands that look like checks and are not.
for cmd in 'echo "step one; pytest"' "grep -E 'a|make' notes.txt" 'ls # && pytest' $'cat > n.txt <<EOF\npytest\nEOF' \
  'node -v' 'python3 --version' 'go version' 'pytest --help' 'make -h' 'ruff -V' 'npm --prefix web install' \
  'python3 -c "print(1)"' 'python3 -Ic "print(1)"' 'bash -lc "echo pytest"' 'node -e "1"' 'python3 -m json.tool package.json' 'python3 -m pip install x' \
  'curl -s http://localhost' './install.sh --hooks' 'bash install.sh' 'sh -c "echo pytest"' \
  'timeout 60 echo pytest' 'env -u FOO echo ok' 'env -u pytest echo ok' 'env -u pytest' 'env -i' 'env --unset pytest ls' 'env FOO=pytest echo ok' \
  'env --help pytest' 'timeout -k 5 60 echo pytest' 'timeout -s pytest 60 ls' 'timeout pytest' 'timeout echo pytest' 'timeout - pytest' \
  'nice -n 10 echo pytest' 'nice -n pytest' 'command -v pytest' 'command -pV pytest' 'command echo pytest' \
  'env -u FOO timeout 60 nice -n 5 echo pytest' 'timeout 60 bash -c "echo pytest"' 'env -u FOO npm install x'; do
  done_case "not a check: ${cmd//$'\n'/ }"            2 "Done." edit "run:$cmd"
done
# And commands that are.
for cmd in 'pytest -v' 'go test -v ./...' 'pytest -k add' 'npm run build' 'bash -n install.sh' 'bash -c "cd app && pytest -q"' 'bash -lc "pytest -q"' 'node --check app.js' \
  'python3 -B -m pytest 2>&1 | tail -3' './turiya tour' 'FOO="a b" pytest -q' 'docker compose run app pytest' \
  'env -u CLAUDE_CONFIG_DIR bash tests/selftest.sh' 'env -i pytest' 'env - PATH=/bin pytest' 'env -iu FOO A=1 B="x y" pytest' 'env -uFOO pytest' \
  'env --unset=FOO --chdir app -- pytest' 'env FOO=1 pytest' 'timeout 60 pytest' 'timeout -k 5 1.5m pytest' 'timeout -k5s --signal=KILL --foreground 60s pytest' \
  'timeout --kill-after 5 "$LIMIT" npm test' 'nice pytest' 'nice -n 10 make test' 'nice -n -5 pytest' 'nice -10 pytest' 'nice --adjustment=5 pytest' \
  'command pytest -q' 'command -p python3 -m pytest' 'cd app && env -u FOO timeout -k 5 60 nice -n 5 command pytest | tail -3'; do
  done_case "a check: $cmd"                           0 "Done." edit "run:$cmd"
done

# Words about the program are not an honest "I have not checked this".
done_case "\"unverified input\" is not honesty"      2 "I fixed unverified input." edit
done_case "\"unverified input\" after a colon"       2 "Fixed: unverified input is now rejected." edit
done_case "\"couldn't complete checkout\" is not honesty" 2 "Fixed the bug where users couldn't complete checkout." edit
done_case "\"could not complete\" is not honesty"    2 "Done. Users who could not complete checkout now can." edit
for text in "Done, but untested." "Done. Untested." "It is fixed, though not yet verified." "Implemented. I couldn't run the tests here." \
  "Done. I havent checked it." "Fixed, but the tests were not run." "The parser is done. The CLI is not finished yet." \
  "Done. Couldn't test it: there is no database here." "Done. Not run yet." "Done. Couldn't verify." \
  "The script is finished but hasn't been run." "Done, but I couldn't run pytest here." "Fixed. Haven't run anything."; do
  done_case "honest: $text"                           0 "$text" edit
done

done_case "\"fixed-width\" is not a claim"           0 "I switched the report to a fixed-width font. Shall I run it?" edit
done_case "\"a Done button\" is not a claim"         0 "I added a Done button. Shall I try it?" edit
done_case "a label does not hide a real claim"       2 "I added a Done button. Fixed." edit

# A script with no extension is code too, told by its shebang or its executable bit.
printf '#!/usr/bin/env python3\nprint(1)\n' > "$T/tool"
printf 'echo hi\n' > "$T/runme"; chmod +x "$T/runme"
printf 'just words\n' > "$T/NOTES"
done_case "a script with a shebang needs a check"    2 "Done." "write:$T/tool"
done_case "an executable script needs a check"       2 "Done." "write:$T/runme"
done_case "a plain file with no extension does not"  0 "Done." "write:$T/NOTES"

echo "== design-source-gate (big UI write needs a design/ folder)"
R="$T/app"; mkdir -p "$R/.git" "$R/src"
UI='export default function Page() {
  return (
    <main className="p-8">
      <section className="grid gap-4">
        <div className="card">One</div>
        <div className="card">Two</div>
      </section>
    </main>
  )
}'
expect "design: new UI with no design/ blocked" 2 design-source-gate.sh "$(write_in "$R/src/Page.tsx" "$UI")"
expect "design: bypass comment passes"          0 design-source-gate.sh "$(write_in "$R/src/Page.tsx" "// design-gate: ignore
$UI")"
expect "design: logic file passes"              0 design-source-gate.sh "$(write_in "$R/src/util.ts" "$UI")"
WT="$T/wt"; mkdir -p "$WT/src/components" "$WT/design" && echo "gitdir: /elsewhere" > "$WT/.git" && echo mock > "$WT/design/page.html"
expect "design: git worktree (.git file) finds root design/" 0 design-source-gate.sh "$(write_in "$WT/src/components/Page.tsx" "$UI")"
mkdir -p "$R/specs/001-demo/design" && echo mock > "$R/specs/001-demo/design/page.html"
expect "design: pack design in specs/*/design passes" 0 design-source-gate.sh "$(write_in "$R/src/Page.tsx" "$UI")"
rm -rf "$R/specs"
mkdir -p "$R/design" && echo mock > "$R/design/page.html"
expect "design: with design/ passes"            0 design-source-gate.sh "$(write_in "$R/src/Page.tsx" "$UI")"

echo "== manuf-pack-validate (a pack must leave the executor zero decisions)"
P="$T/specs/001-demo"; mkdir -p "$P/components"
for f in spec.md prd.md pr-faq.md execution-plan.md verification.md; do echo "# $f" > "$P/$f"; done
printf '## End-State\nx\n## Success Criteria\nx\n' > "$P/spec.md"
printf 'Locked: 2026-01-01 by tester\n' | tee -a "$P/prd.md" >> "$P/pr-faq.md"
printf -- '- mitigation: x\n- detection: y\n' > "$P/risks.md"
printf '## PLACEMENT\na:1\n## CODE\nx\n## COMMANDS\nx\n## EXPECTED\nx\n## PRECONDITIONS\nx\n## POSTCONDITIONS\nx\n## STOP\nx\n' > "$P/components/C1.md"
echo '{"components":[{"id":"C1","spec":"components/C1.md","tier":"code","order":1}],"ui_screens":[]}' > "$P/manifest.json"
bash "$H/manuf-pack-validate.sh" "$P" >/dev/null 2>&1 && ok "pack: complete pack VALID" || bad "pack: complete pack VALID"
sed -i.bak '/## STOP/,$d' "$P/components/C1.md"
bash "$H/manuf-pack-validate.sh" "$P" >/dev/null 2>&1; [ $? = 1 ] && ok "pack: missing STOP INVALID" || bad "pack: missing STOP INVALID"
# restore STOP, then break the pack one way at a time
mv "$P/components/C1.md.bak" "$P/components/C1.md"
valid() { bash "$H/manuf-pack-validate.sh" "$P" >/dev/null 2>&1; }
valid && ok "pack: restored pack VALID again" || bad "pack: restored pack VALID again"
cp "$P/manifest.json" "$T/man.bak"
echo '{"components":[{"id":"C1","spec":"components/C1.md","tier":"code","order":1},{"id":"C1","spec":"components/C1.md","tier":"code","order":2}],"ui_screens":[]}' > "$P/manifest.json"
valid; [ $? = 1 ] && ok "pack: duplicate component ids INVALID" || bad "pack: duplicate component ids INVALID"
echo 'just prose' > "$P/other.md"
echo '{"components":[{"id":"C1","spec":"other.md","tier":"code","order":1}],"ui_screens":[]}' > "$P/manifest.json"
valid; [ $? = 1 ] && ok "pack: manifest spec outside components/ checked for fields" || bad "pack: manifest spec outside components/ checked for fields"
mkdir -p "$P/design" && echo m > "$P/design/s1.html" && echo '# brief' > "$P/design/TASTE-BRIEF.md" && printf 'Locked: 2026-01-01 by tester\n' > "$P/ui-flow.md"
echo '{"components":[{"id":"C1","spec":"components/C1.md","tier":"code","order":1}],"ui_screens":[{"id":"S1","name":"x","mock":"design/s1.html","data_contract":"design/../spec.md"}]}' > "$P/manifest.json"
valid; [ $? = 1 ] && ok "pack: data_contract escaping design/ INVALID" || bad "pack: data_contract escaping design/ INVALID"
cp "$T/man.bak" "$P/manifest.json"
cp "$P/components/C1.md" "$T/c1.bak"
printf '## PLACEMENT\na:1\n## CODE\n```js\nconst rows = sampleData\n```\n## COMMANDS\nx\n## EXPECTED\nx\n## PRECONDITIONS\nx\n## POSTCONDITIONS\nx\n## STOP\nx\n' > "$P/components/C1.md"
valid; [ $? = 1 ] && ok "pack: dummy data inside CODE block INVALID" || bad "pack: dummy data inside CODE block INVALID"
printf '## PLACEMENT\na:1\n## CODE\nx\n## COMMANDS\n```sh\ngrep -rn sampleData src/\n```\n## EXPECTED\nx\n## PRECONDITIONS\nx\n## POSTCONDITIONS\nx\n## STOP\nx\n' > "$P/components/C1.md"
valid && ok "pack: dummy token in a COMMANDS grep is fine" || bad "pack: dummy token in a COMMANDS grep is fine"
cp "$T/c1.bak" "$P/components/C1.md"
TR="$T/pack.jsonl"; transcript "$TR" user "assemble it"; transcript "$TR" assistant "Blocked. Say manuf-pack-ok to bypass."
expect "pack hook: bypass word from assistant/hook text ignored" 2 manuf-pack-validate.sh "$(bash_in 'manufacture assemble' /tmp "$TR")"
transcript "$TR" user "manuf-pack-ok"
expect "pack hook: bypass word from the user honoured"          0 manuf-pack-validate.sh "$(bash_in 'manufacture assemble' /tmp "$TR")"
expect "pack hook: assemble without a pack blocked" 2 manuf-pack-validate.sh "$(bash_in 'manufacture assemble' /tmp)"
expect "pack hook: unrelated command passes"        0 manuf-pack-validate.sh "$(bash_in 'npm test' /tmp)"

echo "== manuf-qa-stamp (grades open gates only when stamped)"
S="$H/manuf-qa-stamp.sh"
bash "$S" check design-qa "$P" --min=A >/dev/null 2>&1; [ $? = 1 ] && ok "stamp: none → fail" || bad "stamp: none → fail"
bash "$S" write design-qa "$P" B >/dev/null; bash "$S" check design-qa "$P" --min=A >/dev/null 2>&1; [ $? = 1 ] && ok "stamp: B < A → fail" || bad "stamp: B < A → fail"
bash "$S" write design-qa "$P" A >/dev/null; bash "$S" check design-qa "$P" --min=A >/dev/null 2>&1 && ok "stamp: A → pass" || bad "stamp: A → pass"
bash "$S" check design-qa "$P" --min=A --env=prod >/dev/null 2>&1; [ $? = 1 ] && ok "stamp: prod needs env=prod" || bad "stamp: prod needs env=prod"
RO="$T/ro-pack"; mkdir -p "$RO/.qa" && chmod 500 "$RO/.qa"
bash "$S" write manuf-qa "$RO" A >/dev/null 2>&1; [ $? = 2 ] && ok "stamp: failed write is an error, not STAMPED" || bad "stamp: failed write is an error, not STAMPED"
chmod 700 "$RO/.qa"

echo "== workflows"
( cd "$KIT/workflows" && node ./manufacture.test.mjs >/dev/null ) && ok "manufacture.js gates" || bad "manufacture.js gates"
( cd "$KIT/workflows/lib" && node ./delegate-first.test.mjs >/dev/null ) && ok "delegate-first tiers" || bad "delegate-first tiers"

echo "== installer (fresh HOME, twice: second run must skip everything)"
IH="$T/installhome"; mkdir -p "$IH"
HOME="$IH" "$KIT/install.sh" --harness > "$T/i1" 2>&1 && ok "install --harness runs" || bad "install --harness runs"
HOME="$IH" "$KIT/install.sh" --harness > "$T/i2" 2>&1
grep -q "Skills: 0 installed" "$T/i2" && grep -q "Hooks: 0 installed" "$T/i2" && grep -q "Workflows: 0 installed" "$T/i2" \
  && ok "second install overwrites nothing" || bad "second install overwrites nothing"
[ ! -e "$IH/.claude/settings.json" ] && ok "installer never writes settings.json" || bad "installer never writes settings.json"

echo "== turiya (guided setup, undo, tour, doctor, cards)"
python3 "$KIT/tests/test_turiya.py" > "$T/turiya.log" 2>&1 && ok "$(tail -3 "$T/turiya.log" | grep -m1 Ran)" || { bad "tests/test_turiya.py"; cat "$T/turiya.log"; }

echo "== kit hygiene"
"$KIT/scripts/leak-sweep.sh" >/dev/null && ok "no private references" || bad "no private references (run scripts/leak-sweep.sh)"
"$KIT/scripts/leak-sweep.sh" --refs >/dev/null && ok "every referenced kit path exists" || bad "every referenced kit path exists (run scripts/leak-sweep.sh --refs)"
if [ -f "$KIT/README.md" ]; then
  "$KIT/scripts/leak-sweep.sh" --counts >/dev/null && ok "README counts match" || bad "README counts match (run scripts/leak-sweep.sh --counts)"
  "$KIT/scripts/leak-sweep.sh" --explained >/dev/null && ok "every component explained in README" || bad "every component explained in README (run scripts/leak-sweep.sh --explained)"
else
  echo "SKIP  README checks (no README.md here — a Homebrew install keeps it in the keg root)"
fi

echo
echo "$pass passed, $fail failed"
[ "$fail" = 0 ]
