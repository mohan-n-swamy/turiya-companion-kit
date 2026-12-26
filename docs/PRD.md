# Complete AI Work Setup - Turiya version: product requirements

**In one sentence:** a person with one computer and Claude Code can get working rules, 12 skills and 4 safety checks from one guided command, see every change before it is made, and put everything back with `turiya undo`.

**Status:** draft for the owner's review, 2026-12-26. Not locked. Covers the Start level only.

## 1. The problem

Good AI habits are hard to copy, because they live in settings files. This is what the kit offered before this change, read from its own code:

| What a new person met | Why it stopped them |
|---|---|
| `turiya-skills --hooks` copied the hooks and printed JSON to paste | The hooks did nothing until the person edited `settings.json` by hand |
| No undo command | Trying the kit had no clear way back |
| 45 skills at once | No starting point |
| The README said a hook stops unproven "it works" claims | The hook had been narrowed to release claims, so "done" without a test got through |

How many people gave up at each point is unknown. The kit collects no usage data.

## 2. Who it is for

- **For:** someone who uses Claude Code on one computer and does not want to edit settings by hand. They may or may not write code.
- **Not for:** people who only chat in a browser, or who already keep their own hooks and rules.

## 3. What it must do

| # | Requirement | Proof |
|---|---|---|
| 1 | Show which AI tools are present, and whether a login file exists, without opening the login file | `tools()` in `turiya` |
| 2 | Ask at most seven questions, each with a recommended answer | `test_guided_setup_asks_few_questions_and_waits_for_a_yes` |
| 3 | List every file before changing it | `test_preview_names_every_file_that_changes` |
| 4 | Write nothing without a yes, and nothing on `--dry-run` | `test_dry_run_writes_nothing`, `test_no_terminal_and_no_yes_writes_nothing` |
| 5 | Add to `settings.json` and keep every other key | `test_merge_keeps_every_other_setting` |
| 6 | Change nothing on a second run | `test_second_run_changes_nothing` |
| 7 | Restore the old files byte for byte | `test_undo_restores_every_byte` |
| 8 | Keep edits the person made after setup | `test_undo_keeps_edits_made_after_setup` |
| 9 | Never replace a skill or hook the person already has | `test_own_files_are_never_replaced` |
| 10 | Prove itself with one real run | `test_yes_sets_everything_up_and_runs_a_real_check` |
| 11 | Build the list and the README table from the cards | `test_list_is_built_from_the_cards`, `test_readme_table_matches_the_cards` |
| 12 | Say "not yet released" when a piece is not released | `test_cards_are_complete_and_honest` |

All of these are in `tests/test_turiya.py`.

## 4. Today and later

| Works today, from a clone | Not released yet |
|---|---|
| `turiya`, `list`, `tour`, `doctor`, `update`, `add`, `remove`, `undo` | The Homebrew formula named `turiya` |
| Rules for Claude Code, Codex and Gemini CLI | Skills and safety checks for tools other than Claude Code |
| 12 Start skills and 4 safety checks | `turiya add` for the router, workflow, memory and training tracker. Today it shows the card and says so. The assistant runs from its own clone, and `turiya add assistant` shows the commands |
| Cards for 10 pieces | A clip for each card, and the website pages |
| `turiya-skills`, unchanged, for all 45 skills | |

## 5. When things are not tidy

| Situation | What happens |
|---|---|
| `settings.json` is not valid JSON | Setup stops before any write and names the error |
| `settings.json` is a link into a dotfiles folder | The linked file is changed and the link stays |
| The person has a skill or hook with the same name | Theirs stays. An unknown hook is not switched on |
| Setup is cut short | The backup and the record are written first, so `turiya undo` works |
| A file changes while the person reads the preview | Setup stops and writes nothing |
| A backup is damaged | Undo stops and changes nothing |
| `CLAUDE_CONFIG_DIR` points to another folder | Setup says so, and still uses only `~/.claude` |

## 6. Not included

- No account, server, usage data or network call.
- No installing of other products. `turiya add` shows the command and the person runs it.
- No Windows support outside WSL. It has not been tested there.
- No PyPI package.

## 7. Decisions

| Decision | Reason | Can it be reversed? |
|---|---|---|
| One Python file, standard library only | macOS and Linux users with Claude Code hooks already need `python3` | Yes |
| Cards are `key: <JSON value>` lines | Valid YAML that needs no YAML library | Yes |
| Every file belongs to one piece | `remove` and `undo` share the same code | Yes |
| `done-check.sh` nudges once per turn | An earlier, wider version of the claim check caused loops and was narrowed | Yes |
| The public names end in "- Turiya version" | Owner's decision, 2026-12-26 | Yes, before release |

"AI Working Rules - Turiya version" follows the naming rule, but it is not on the owner's list of names. It needs a yes.

## 8. How we will know it worked

- **Main measure:** three people who are not the author each go from the website to a first useful result without help: one who does not code, one developer, and one on Linux. **Not measured yet.** The people have not been named.
- **Guard:** no one loses a setting or a file. The tests in section 3 check this for the cases we know.

## Next actions

- [ ] Review and lock this PRD, including the name "AI Working Rules" | owner: Maintainer | due: 2027-01-05 | proof: `Locked:` line added here
- [ ] Name the three trial users | owner: Maintainer | due: 2027-01-12 | proof: names in the private plan, and trial notes
