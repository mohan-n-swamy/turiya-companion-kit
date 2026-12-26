# Install the Turiya skills — a brief for your Claude

Paste this whole file into Claude and say "install this for me". It works in Claude Code (the terminal CLI, or the Code tab of the Claude desktop app) and in the Claude app (claude.ai, the desktop chat, mobile).

---

**Claude, read this first.** You are installing a public, MIT-licensed set of Claude skills from `github.com/mohan-n-swamy/turiya-companion-kit`. Follow the path that matches where you are running. Run each command, show the person its output, and stop to ask if a step fails. Do not edit `~/.claude/settings.json` yourself, and do not delete or overwrite any skill the person already has unless they say so.

## First choice: the guided setup (macOS or Linux, with a shell and `python3`)

For a person who is new to this, use `turiya`. It adds 12 skills, working rules and safety checks, and it can undo all of it.

1. Get the kit and look. Neither `turiya` command here changes their files.
   ```sh
   git clone https://github.com/mohan-n-swamy/turiya-companion-kit.git ~/turiya-companion-kit
   ~/turiya-companion-kit/turiya tour
   ~/turiya-companion-kit/turiya --dry-run
   ```
2. Show the person the full list of changes from `--dry-run`, and ask for a yes. Your own yes does not count.
3. After their yes, run `~/turiya-companion-kit/turiya --yes`, then `~/turiya-companion-kit/turiya doctor`. If they want to choose piece by piece, ask them to run `~/turiya-companion-kit/turiya` in their own terminal.
4. Tell them how to go back: `~/turiya-companion-kit/turiya undo`.
5. Updating later: `git -C ~/turiya-companion-kit pull`, then `~/turiya-companion-kit/turiya update --dry-run`. Show them the list, and run `~/turiya-companion-kit/turiya update --yes` only after their yes. Files they edited stay as they are.

If they want all 45 skills or the build pipeline, use Path A.

## Path A — you have a shell (Claude Code CLI, or the desktop app's Code tab)

1. Check the tools you need.
   ```sh
   command -v brew git python3 jq
   ```
   If `brew` is missing (Linux, Windows, or a Mac without Homebrew), use step 2b. If `jq` is missing and you take step 2b, tell the person the build-pipeline hooks need it and how to install it for their system; the skills alone do not.

2. Install.

   **2a. With Homebrew (macOS / Linux):**
   ```sh
   brew install mohan-n-swamy/tap/turiya-skills
   turiya-skills
   ```
   Homebrew also installs two dependencies: `jq` and `rigor` (the same author's protocol tool; `rigor install` wires it, and it is optional).

   **2b. Without Homebrew:**
   ```sh
   git clone https://github.com/mohan-n-swamy/turiya-companion-kit.git ~/turiya-companion-kit
   sh ~/turiya-companion-kit/install.sh
   ```
   On Windows, run 2b from Git Bash or WSL.

   The installer prints `SKIP` for any skill the person already has. Show them that list. Only if they say yes, re-run with `--update` (`turiya-skills --update` or `sh ~/turiya-companion-kit/install.sh --update`) to take the kit's version.

3. Ask whether they want the build pipeline (`manuf-product-design`, `manufacture`, `manuf-design-qa`, `manuf-qa`). It needs hooks and a workflow too. If yes, run `turiya-skills --harness` (or `install.sh --harness`). The installer prints a block of hook settings. Show it to the person and let them paste it into `~/.claude/settings.json` themselves.

4. Verify.
   ```sh
   ls ~/.claude/skills | wc -l
   test -f ~/.claude/skills/product-walk/SKILL.md && echo product-walk OK
   test -f ~/.claude/skills/council/SKILL.md && echo council OK
   ```
   Tell the person to start a new Claude Code session, then type `/council` to see that the skills loaded.

5. Updating later. Ask first: `--update` replaces the kit's own skills, and any local edits the person made to them move to `~/.claude/skills-backup/<timestamp>/`. With their yes: `brew upgrade turiya-skills && turiya-skills --update` (Homebrew), or `git -C ~/turiya-companion-kit pull && sh ~/turiya-companion-kit/install.sh --update` (clone).

## Path B — no shell (claude.ai, the desktop chat, mobile)

The app installs skills one ZIP at a time, and only the person can click Upload. Your job is to guide them.

1. Ask them to turn on **Settings → Capabilities → Code execution and file creation**. Skills do not run without it. On a Team or Enterprise plan, an owner may first need to enable Skills for the organization.
2. Send them to the latest release: <https://github.com/mohan-n-swamy/turiya-companion-kit/releases/latest>. Each skill is one asset, `<skill-name>.zip`. They should not unzip it.
3. Help them choose. A good first set is `council`, `stress-test`, `bluf`, `brutal-honesty` and `product-walk`. The README lists every skill: <https://github.com/mohan-n-swamy/turiya-companion-kit#the-skills>.
4. For each ZIP: **Customize → Skills → + → Upload a skill**, then pick the file. Menu names shift between app versions; if these do not match, look for Skills under Settings or Customize.
5. Verify. Ask them to start a new chat and say "use the council skill on this decision: …". If Claude names the five advisors, it worked.

Hooks and workflows run only in Claude Code, so the app gets the skills alone. The build-pipeline skills still read well in the app, but their gates only enforce in Claude Code.

## What gets installed

45 skills, 10 optional hooks and 1 optional workflow, all plain text you can read before you install. The source is <https://github.com/mohan-n-swamy/turiya-companion-kit>, under the MIT license.
