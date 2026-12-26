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
# Claims and honest answers are matched by wording, so unusual phrasing can slip by.
#
# Payload: { "transcript_path", "stop_hook_active", "last_assistant_message" }
# Exit codes: 0 = allow, 2 = block. Fails open on anything it cannot read.
set -uo pipefail

exec 3<&0
python3 - 3<&3 <<'PYEOF'
import json, os, re, shlex, sys

CODE = set("""py ipynb js jsx mjs cjs ts tsx vue svelte go rs rb php java kt kts
swift c cc cpp h hpp cs scala sh bash zsh sql lua r dart ex exs pl""".split())
EDIT_TOOLS = {"Edit", "Write", "MultiEdit", "NotebookEdit"}

# "fixed-width" is not a claim, and nor is a label such as "a Done button".
CLAIM = re.compile(
    r"(?<!\ba )(?<!\ban )(?<!\bthe )"
    r"\b(?:done|finished|completed?|fixed|implemented|resolved|all set"
    r"|ready to (?:use|go|ship|merge)|works? (?:now|correctly|as expected|fine)"
    r"|working (?:now|correctly)|tests? (?:all |now )?pass(?:es|ed|ing)?)\b(?!-)", re.I)

# An honest "I have not checked this". It has to be about the work: words such as
# "unverified input" or "users could not complete checkout" describe the program.
NT = r"\b(?:have|has|had|did|could|ca|is|was|are|were|do|does|wo|would|should)n['’]?t\b"   # didn't, can't, havent
NO = r"(?:\bnot|\bnever|\bcannot|\bunable to|" + NT + ")"
ADVERB = r"(?:(?:yet|been|actually|fully|manually|able to)\s+)*"
HONEST = re.compile("|".join((
    # I have not tested it / we couldn't run the tests
    r"\b(?:i|we)\b[^.\n]{0,25}?" + NO + r"\s+" + ADVERB
    + r"(?:test(?:ed)?|verif(?:y|ied)|check(?:ed)?|run|ran|confirm(?:ed)?|finish(?:ed)?)\b",
    # not tested yet / has not been verified
    NO + r"\s+" + ADVERB + r"(?:tested|verified|checked)\b",
    r"(?:\bnot|" + NT + r")\s+(?:yet\s+been|been|yet)\s+(?:run|confirmed)\b",
    r"\bnot\s+run\s+yet\b|(?:^|[.!?:;,(—]\s*|\bbut\s+)not\s+run\b",
    r"\btests?\b[^.\n]{0,20}?" + NO + r"\s+(?:be\s+)?" + ADVERB + r"run\b",
    # Couldn't run the tests / did not verify it
    r"(?:^|[.!?:;,(—]\s*|\s-\s+|\bbut\s+|\band\s+)(?:(?:could|did|have)\s+not|not able to|unable to|cannot|" + NT + r")\s+"
    + ADVERB + r"(?:run|test|verify|check|confirm)"
    + r"(?:\s+(?:it|this|that|them|these|anything|any tests?|the \w+|pytest)\b|(?=\s*(?:[.!,;:)]|$)))",
    # not done yet (but not "users could not complete checkout")
    r"(?<!could )(?<!can )(?<!did )(?<!does )\bnot\s+(?:yet\s+|fully\s+|quite\s+)?(?:done|finished)\b",
    NT + r"\s+(?:yet\s+|fully\s+|quite\s+)?(?:done|finished)\b",
    r"\bnot\s+(?:yet\s+complete|complete\s+yet)\b",
    # it is untested / "Untested." (but not "unverified input")
    r"\b(?:is|are|it['’]s|remains?|still|currently|but)\s+un(?:tested|verified|checked)\b",
    r"(?:^|[.!?]\s+)un(?:tested|verified|checked)\b(?=\s*(?:[.!,;:)]|$|so far\b|here\b|locally\b))",
    r"\b(?:tests?|checks?|still) (?:still )?fail|\b[1-9]\d* (?:tests? )?(?:still )?fail(?:s|ed|ing|ures?)?\b",
)), re.I | re.M)

# First word of a shell command that runs something, rather than reading or moving files.
RUNNERS = set("""pytest unittest tox nox jest vitest mocha playwright cypress rspec
phpunit ctest tsc mypy pyright ruff eslint shellcheck python python3 node deno bun
ruby php go cargo java javac dotnet swift bash sh make just cmake mvn gradle npm pnpm
yarn docker Rscript terraform bats""".split())
TESTERS = set("pytest unittest tox nox jest vitest mocha rspec phpunit ctest bats".split())
MANAGERS = set("npm pnpm yarn bun cargo go deno docker dotnet make just mvn gradle swift terraform".split())
WRAPPERS = {"time", "sudo", "npx", "uv", "poetry", "pipenv", "bundle", "exec", "run"}
# Wrappers with options of their own: (options that stand alone, options that take a value).
# Any other option, such as command -v or --help, means that nothing we can name is run.
WRAPPER_OPTIONS = {
    "env": (set("i v --ignore-environment --debug --block-signal --default-signal --ignore-signal".split()),
            set("u C P a --unset --chdir --argv0".split())),
    "timeout": (set("f p v --foreground --preserve-status --verbose".split()), set("k s --kill-after --signal".split())),
    "nice": (set(), {"n", "--adjustment"}),
    "command": ({"p"}, set()),
}
NOT_A_CHECK = {"install", "add", "i", "ci", "get", "init", "pip", "fmt"}
ASKS_ONLY = {"--version", "--help", "-version"}        # anywhere in the command
ASKS_IF_ALONE = {"-v", "-V", "-h", "help"}             # elsewhere -v usually means "verbose"
NOT_MODULES = {"pip", "venv", "json.tool", "ensurepip", "http.server"}
# Flags that take the program from the command line itself, also when bundled, as in -Ic.
INLINE = {"python": r"-[A-Za-z]*c.*", "python3": r"-[A-Za-z]*c.*", "node": r"-[ep]+|--(?:eval|print).*",
          "ruby": r"-[a-z]*e.*", "php": r"-r.*"}

# Quoted text and escapes are single units, so a ; or | inside them starts no new command.
SHELL = re.compile(r"""\\.|'[^']*'|"(?:\\.|[^"\\])*"|\d*[<>]&\d*-?|&>|(?P<note>(?<![^\s;|&()])\#[^\n]*)"""
                   r"""|(?P<end>&&|\|\||[;|&\n()])|.""", re.S)
HEREDOC = re.compile(r"""(<<-?[ \t]*(['"]?)([A-Za-z_]\w*)\2[^\n]*)\n.*?^[ \t]*\3[ \t]*$""", re.M | re.S)


def commands(line):
    """The words of each simple command in a shell line."""
    part = ""
    for match in SHELL.finditer(HEREDOC.sub(r"\1", line.replace("\\\n", " ")) + "\n"):
        if match.group("end"):
            try:
                words = shlex.split(part)
            except ValueError:
                words = part.split()          # unbalanced quotes: take the words as they are
            if words:
                yield words
            part = ""
        elif not match.group("note"):
            part += match.group()


def unwrap(words):
    """The words after the first one and its own options, or [] when it runs nothing we can name."""
    name, words = words[0], words[1:]
    if name not in WRAPPER_OPTIONS:
        return words
    alone, valued = WRAPPER_OPTIONS[name]
    while words and words[0].startswith("-"):
        word, words = words[0], words[1:]
        if word == "--":
            break
        if (name == "env" and word == "-") or (name == "nice" and re.fullmatch(r"-[-+]?\d+", word)):
            continue                           # env - is env -i; nice -5 is nice -n 5
        option, attached, _ = word.partition("=") if word.startswith("--") else (word[1:2], word[2:], "")
        while option in alone and attached and not word.startswith("--"):
            option, attached = attached[0], attached[1:]     # -iu NAME is -i -u NAME
        if option in valued:
            words = words if attached else words[1:]
        elif option not in alone:
            return []
    if name == "timeout":                      # its first plain word is the time limit
        return words[1:] if words and re.fullmatch(r"[\d.]+[smhd]?|\$.+", words[0]) else []
    return words


def runs_something(words):
    while words and (words[0] in WRAPPERS or words[0] in WRAPPER_OPTIONS or re.match(r"\w+=", words[0])):
        words = unwrap(words)
    if not words:
        return False
    first, args = words[0], words[1:]
    program = os.path.basename(first)
    name = program.split(".")[0]
    if not (first.startswith("./") or name in RUNNERS):
        return False
    if ASKS_ONLY & set(args) or (args[:1] == ["version"]):
        return False
    if len(args) == 1 and args[0] in ASKS_IF_ALONE and not (args[0] == "-v" and name in TESTERS):
        return False

    flags = []                                 # options that come before the script or subcommand
    for arg in args:
        if not arg.startswith("-") or arg == "-":
            break
        flags.append(arg)
        if arg == "-m":
            break
    if name in INLINE and any(re.fullmatch(INLINE[name], flag) for flag in flags):
        return False                           # a one-liner typed on the spot proves nothing about the files
    if flags[-1:] == ["-m"] and NOT_MODULES & set(args[len(flags):len(flags) + 1]):
        return False
    if name in ("bash", "sh"):
        if any(re.fullmatch(r"-[a-z]*c[a-z]*", flag) for flag in flags):      # -c, -lc, -ec
            return is_check_line((args[len(flags):] + [""])[0])
        if "-n" in flags:
            return True                        # syntax check
    script = args[len(flags):len(flags) + 1] if name in ("bash", "sh") else [first]
    if script and os.path.basename(script[0]) == "install.sh":
        return False

    if name in MANAGERS:
        for arg in args:
            if arg in ("test", "run", "exec", "--"):
                break
            if arg in NOT_A_CHECK:
                return False
        return True
    at = len(flags) + 1 if name in ("bash", "sh") else 0     # skip over the script name
    subcommand = args[at:at + 1]
    return not NOT_A_CHECK & set(subcommand)


def is_check_line(line):
    return any(runs_something(words) for words in commands(line))


def is_check(name, args):
    if name != "Bash":
        return bool(re.match(r"mcp__.*(?:browser|chrome|playwright|preview)", name, re.I))
    return is_check_line(str(args.get("command", "")))


def is_code(path, cwd):
    """By extension, or for a file with none, by being a script: executable or starting with #!."""
    extension = os.path.splitext(os.path.basename(path))[1]
    if extension:
        return extension[1:].lower() in CODE
    full = os.path.join(cwd, path)
    if not path or not os.path.isfile(full):
        return False
    if os.access(full, os.X_OK):
        return True
    try:
        with open(full, "rb") as f:
            return f.read(2) == b"#!"
    except OSError:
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
                if b.get("name") in EDIT_TOOLS and is_code(path, str(data.get("cwd") or "")):
                    edited.append(os.path.basename(path))
                    check_id = None        # an edit makes the earlier check stale
                elif is_check(str(b.get("name", "")), args):
                    check_id = b.get("id") or "?"
            elif b.get("type") == "tool_result" and b.get("is_error"):
                failed.add(b.get("tool_use_id"))

    text = data.get("last_assistant_message") or last_text
    text = re.sub(r"```.*?```|`[^`\n]*`|\"[^\"\n]*\"|(?m:^[ \t]*>[^\n]*)", "", text, flags=re.S)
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
