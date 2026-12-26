# Complete AI Work Setup - Turiya version: press release and questions

**Status:** draft for the owner's review, 2026-12-26. Not locked. Written as if for release day. Anything that does not work today is marked **Later**.

## Press release

### Set up your AI tools in one guided step, and undo it in one command

People who use Claude Code can now add working rules, 12 skills and 4 safety checks without editing a settings file. They see every change first, say yes once, and can put their computer back as it was.

Today, good AI habits are passed around as tips to paste. A person copies a block into a settings file, is not sure what it did, and has no clear way back. The AI still says "done" when it has run nothing.

`turiya` replaces the pasting with a guide. It finds the AI tools on the computer, asks at most five questions, and lists every file it will touch. After a yes, it keeps a copy of the old files and adds its own entries next to the person's settings. Then it runs one of the new checks and shows the result.

`turiya tour` shows the point in five short exercises. In the first, an AI edits a price calculation and says "Done". The check stops it, because no test ran. In the second, the test runs and finds that the price was wrong.

It is free, MIT-licensed and open to read. From a clone of the repo, start with `./turiya tour`. **Later:** `brew install mohan-n-swamy/tap/turiya`.

## Questions from people who may use it

**1. Will it break my settings?**
No, not in any case we test: it adds to `settings.json`, keeps your other settings and keeps a copy of the old file. If the file is not valid JSON, it stops and changes nothing.

**2. Can I go back?**
Yes, `turiya undo` restores your old files byte for byte. If you changed a file after setup, it takes out only what it added and keeps your change.

**3. Does it send anything anywhere?**
No. `turiya` makes no network call and collects no usage data. Your AI tools still talk to their own companies, as they did before.

**4. Do I need to know how to code?**
No, but today you need a terminal and `git` to get it. **Later:** Homebrew makes that one line.

**5. Which AI tools does it work with?**
Claude Code gets everything. Codex and Gemini CLI get the working rules only. Grok is detected and left alone.

**6. Can the safety checks change my files?**
No, they read and can stop the AI, but they do not edit your files. They are scripts that Claude Code runs by itself, so setup asks before it turns them on.

**7. Does "done" now always mean done?**
No. The check knows that something ran after the last edit, not that it was a good test. It does not see files changed by a shell command or by a helper agent. It stops the most common case, once per turn.

**8. Can I install the model router, the assistant, the memory or the training tracker?**
Not through `turiya` yet. `turiya add <piece>` shows what each one is for and says that it is not released. The assistant is further along: it has no Homebrew formula yet, but you can run its demo and setup from a clone. `turiya add assistant` shows the commands.

**9. What do I not get?**
You do not get the author's results, only the same machinery and habits. These cannot be copied:

- his notes, mail, memory contents, contacts and family data
- his logins and paid plans; you bring your own, and each card says which you need
- any employer's systems and data
- tools made by other people; those are installed from their own source
- scheduled jobs that only make sense for his accounts or computers

Results grow as you add your own notes and rules.

**10. How many people use it?**
We do not know. We collect no usage data, and nobody outside the project has tried this version yet.

## Questions from the team

**1. What is the strongest reason not to release?**
No stranger has tried it. Every test so far uses made-up home folders, and the full run with Claude Code used a fake local model on Linux.

**2. What is the worst complaint we could get?**
"It lost my settings." That is why the backup is written before the first change, undo checks each file after restoring it, and a damaged backup stops undo.

**3. Should setup edit `settings.json`, or print the lines to paste?**
It should edit the file, after a preview and a yes. Printing is safer for the file, but the hooks then do nothing until the person pastes them. `turiya-skills --hooks` still prints, for people who prefer that. This can be reversed.

**4. Why a new check when `claim-vgate.sh` exists?**
`claim-vgate.sh` covers only claims about releases. It once covered every claim and sent the AI into loops. `done-check.sh` looks only at turns where code was edited, and nudges once.

**5. What is in the first release, and what is not?**
The Start level is in: rules, 12 skills, 4 checks, guided setup, tour, doctor, update, remove and undo. The Build and Full levels, other products, videos and website pages are not.

## Which test proves which promise

| Promise | When | Proof in `tests/test_turiya.py` |
|---|---|---|
| Every change is shown first | Now | `test_preview_names_every_file_that_changes` |
| Other settings are kept | Now | `test_merge_keeps_every_other_setting` |
| Undo restores the old files byte for byte | Now | `test_undo_restores_every_byte` |
| Your later edits are kept | Now | `test_undo_keeps_edits_made_after_setup` |
| At most five questions, then a yes | Now | `test_guided_setup_asks_few_questions_and_waits_for_a_yes` |
| "Done" without a test is stopped | Now | `test_tour_passes_all_five_and_leaves_no_trace` |
| One-line Homebrew install | Later | none yet |
| `turiya add` installs other products | Later | none yet |

## Next actions

- [ ] Review and lock this page | owner: Maintainer | due: 2027-01-05 | proof: `Locked:` line added here
- [ ] Try the Homebrew install on a clean Mac and a clean Linux machine | owner: Maintainer | due: 2027-01-12 | proof: commands and exit codes in the portfolio ledger
