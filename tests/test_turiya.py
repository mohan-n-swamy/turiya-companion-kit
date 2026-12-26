#!/usr/bin/env python3
"""Tests for `turiya`. Run: python3 tests/test_turiya.py

Every test runs the real command in a throwaway HOME. The environment is built from
nothing, so CLAUDE_CONFIG_DIR and logins from your own shell cannot leak in, and your
own ~/.claude is never read or written.
"""
import contextlib
import hashlib
import importlib.machinery
import importlib.util
import io
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.dont_write_bytecode = True
KIT = Path(__file__).resolve().parent.parent
SETTINGS = ".claude/settings.json"
# Odd spacing, no final newline, non-ASCII text, unknown keys, a hook of the person's own.
ODD_SETTINGS = ('{"model":"opus",\n      "env": {"MY_TOKEN": "keep-me", "GREETING": "नमस्ते"},\n'
                '  "permissions": {"allow": ["Bash(ls:*)"], "deny": []},\n'
                '  "hooks": {"Stop": [{"matcher": "", "hooks": [{"type": "command", "command": "echo mine"}]}],\n'
                '            "Notification": []},\n  "somethingNew": [1, 2.50, null]}').encode("utf-8")


def snapshot(home, times=False):
    """Every path under HOME with its content, link target and mode."""
    seen = {}
    for p in sorted(home.rglob("*")):
        info = p.lstat()
        body = os.readlink(p) if p.is_symlink() else p.read_bytes() if p.is_file() else "dir"
        seen[str(p.relative_to(home))] = (body, stat.S_IMODE(info.st_mode)) + ((info.st_mtime_ns,) if times else ())
    return seen


class Turiya(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="turiya-test-"))
        self.addCleanup(shutil.rmtree, self.tmp)
        self.home = self.tmp / "home"
        (self.home / ".claude").mkdir(parents=True)
        # A PATH with only what the kit needs, so AI tools on this machine do not change the result.
        self.bin = self.tmp / "bin"
        self.bin.mkdir()
        for tool in ("bash", "env", "cat", "grep", "ls", "sh"):
            (self.bin / tool).symlink_to(shutil.which(tool))
        (self.bin / "python3").symlink_to(sys.executable)
        self.env = {"HOME": str(self.home), "PATH": str(self.bin), "LANG": "C.UTF-8", "PYTHONDONTWRITEBYTECODE": "1"}

    def run_it(self, *args, code=0, kit=KIT, **env):
        done = subprocess.run([sys.executable, str(kit / "turiya"), *args], env=dict(self.env, **env), stdin=subprocess.DEVNULL,
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT, universal_newlines=True, encoding="utf-8")
        self.assertEqual(done.returncode, code, done.stdout)
        return done.stdout

    def put(self, rel, data, mode=0o644):
        path = self.home / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data if isinstance(data, bytes) else data.encode("utf-8"))
        path.chmod(mode)
        return path

    def settings(self):
        return json.loads((self.home / SETTINGS).read_text(encoding="utf-8"))

    def commands(self, event):
        return [h["command"] for g in self.settings()["hooks"].get(event, []) for h in g["hooks"]]

    def lived_in_home(self):
        self.put(SETTINGS, ODD_SETTINGS, 0o600)
        self.put(".claude/CLAUDE.md", "Call me Sam.\r\nNo final newline")
        self.put(".codex/AGENTS.md", "Codex notes\n")
        self.put(".claude/skills/council/SKILL.md", "my own council")
        self.put(".claude/skills/mine/SKILL.md", "mine")
        self.put("notes.txt", "unrelated")

    # ── PLAN §10 check 4 ──

    def test_dry_run_writes_nothing(self):
        self.lived_in_home()
        before = snapshot(self.home, times=True)
        out = self.run_it("--dry-run")
        self.assertIn("Nothing was written", out)
        self.assertEqual(snapshot(self.home, times=True), before)

    def test_preview_names_every_file_that_changes(self):
        self.lived_in_home()
        before = snapshot(self.home)
        preview = self.run_it("--dry-run")
        self.run_it("--yes")
        after = snapshot(self.home)
        changed = {rel for rel in after if after[rel] != before.get(rel) and after[rel][0] != "dir" and not rel.startswith(".turiya/")}
        self.assertEqual(changed, set(re.findall(r"(?:create|change)  ~/(\S+)", preview)))

    def test_yes_sets_everything_up_and_runs_a_real_check(self):
        out = self.run_it("--yes")
        self.assertIn('"Done" with no test was stopped', out)
        self.assertEqual(len(list((self.home / ".claude/skills").iterdir())), 12)
        self.assertEqual(len(self.commands("Stop") + self.commands("PreToolUse")), 4)
        self.assertIn("Working rules", (self.home / ".claude/CLAUDE.md").read_text(encoding="utf-8"))

    def test_second_run_changes_nothing(self):
        self.lived_in_home()
        self.run_it("--yes")
        before = snapshot(self.home, times=True)
        self.assertIn("Nothing to change", self.run_it("--yes"))
        self.assertEqual(snapshot(self.home, times=True), before)

    def test_undo_restores_every_byte(self):
        self.lived_in_home()
        before = snapshot(self.home)
        self.run_it("--yes")
        self.assertNotEqual(snapshot(self.home), before)
        self.run_it("undo", "--yes")
        self.assertEqual(snapshot(self.home), before)

    def test_undo_restores_an_empty_home(self):
        before = snapshot(self.home)
        self.run_it("--yes")
        self.run_it("undo", "--yes")
        self.assertEqual(snapshot(self.home), before)

    def test_merge_keeps_every_other_setting(self):
        self.lived_in_home()
        old = json.loads(ODD_SETTINGS.decode("utf-8"))
        self.run_it("--yes")
        new = self.settings()
        self.assertEqual({k: v for k, v in new.items() if k != "hooks"}, {k: v for k, v in old.items() if k != "hooks"})
        self.assertEqual(list(new), list(old))
        self.assertEqual(new["hooks"]["Stop"][0], old["hooks"]["Stop"][0])
        self.assertEqual(new["hooks"]["Notification"], [])
        self.assertIn("नमस्ते", (self.home / SETTINGS).read_text(encoding="utf-8"))
        self.assertEqual(stat.S_IMODE((self.home / SETTINGS).stat().st_mode), 0o600)

    def test_tour_passes_all_five_and_leaves_no_trace(self):
        self.lived_in_home()
        before = snapshot(self.home, times=True)
        out = self.run_it("tour")
        self.assertEqual(out.count("   PASS"), 5, out)
        self.assertIn("5 of 5", out)
        self.assertEqual(snapshot(self.home, times=True), before)

    def test_doctor_is_clean_before_and_after_setup(self):
        self.assertIn("not set anything up", self.run_it("doctor"))
        self.run_it("--yes")
        before = snapshot(self.home, times=True)
        self.assertIn("All good", self.run_it("doctor"))
        self.assertEqual(snapshot(self.home, times=True), before)

    # ── the person's own files ──

    def test_own_files_are_never_replaced(self):
        self.lived_in_home()
        self.put(".claude/hooks/done-check.sh", "echo my own hook")
        out = self.run_it("--yes")
        self.assertIn("kept your own skill council", out)
        self.assertEqual((self.home / ".claude/skills/council/SKILL.md").read_text(), "my own council")
        self.assertFalse((self.home / ".claude/skills/council/advisors").exists())
        self.assertEqual((self.home / ".claude/hooks/done-check.sh").read_text(), "echo my own hook")
        self.assertFalse([c for c in self.commands("Stop") if "done-check" in c], "an unknown script must not be switched on")

    def test_undo_keeps_edits_made_after_setup(self):
        self.lived_in_home()
        self.run_it("--yes")
        settings = self.settings()
        settings["model"] = "sonnet"
        self.put(SETTINGS, json.dumps(settings))
        rules = self.home / ".claude/CLAUDE.md"
        rules.write_bytes(rules.read_bytes() + b"Added later\n")
        self.put(".claude/skills/bluf/SKILL.md", "I improved this")
        out = self.run_it("undo", "--yes")
        self.assertIn("because you changed it", out)
        want = json.loads(ODD_SETTINGS.decode("utf-8"))
        want["model"] = "sonnet"
        self.assertEqual(self.settings(), want)
        self.assertEqual(rules.read_bytes(), b"Call me Sam.\r\nNo final newline\nAdded later\n")
        self.assertEqual((self.home / ".claude/skills/bluf/SKILL.md").read_text(), "I improved this")
        self.assertFalse((self.home / ".turiya").exists())

    def test_edit_between_two_setups_survives_undo(self):
        self.put(SETTINGS, '{"model": "opus"}')
        self.run_it("--yes")
        settings = self.settings()
        settings["model"] = "sonnet"
        settings["hooks"]["Stop"] = []
        self.put(SETTINGS, json.dumps(settings))
        self.run_it("--yes")     # wires the Stop hooks again
        self.assertEqual(len(self.commands("Stop")), 2)
        self.run_it("undo", "--yes")
        self.assertEqual(self.settings(), {"model": "sonnet"})

    def test_hand_wired_hooks_are_not_added_twice_or_removed(self):
        self.put(".claude/hooks/claim-vgate.sh", (KIT / "hooks/claim-vgate.sh").read_bytes())
        mine = {"hooks": {"Stop": [{"matcher": "", "hooks": [{"type": "command", "command": "bash ~/.claude/hooks/claim-vgate.sh"}]}]}}
        self.put(SETTINGS, json.dumps(mine))
        self.run_it("--yes")
        self.assertEqual(sum("claim-vgate" in c for c in self.commands("Stop")), 1)
        self.put(SETTINGS, json.dumps(dict(self.settings(), model="opus")))
        self.run_it("undo", "--yes")
        self.assertEqual(self.settings(), dict(mine, model="opus"))
        self.assertTrue((self.home / ".claude/hooks/claim-vgate.sh").exists())

    def test_linked_settings_stay_linked(self):
        real = self.put("dotfiles/settings.json", ODD_SETTINGS)
        (self.home / SETTINGS).symlink_to(real)
        before = snapshot(self.home)
        self.run_it("--yes")
        self.assertTrue((self.home / SETTINGS).is_symlink())
        self.assertEqual(len(self.commands("Stop")), 3)
        self.run_it("undo", "--yes")
        self.assertEqual(snapshot(self.home), before)

    # ── stopping safely ──

    def test_bad_settings_stop_setup_before_any_write(self):
        for bad in (b'{"a": 1,}', b'[]', b'{"hooks": []}', b'{"hooks": {"Stop": "x"}}', b"\xff\xfe"):
            with self.subTest(bad=bad):
                self.put(SETTINGS, bad)
                before = snapshot(self.home, times=True)
                self.assertIn("turiya stopped", self.run_it("--yes", code=1))
                self.assertEqual(snapshot(self.home, times=True), before)

    def test_broken_link_stops_setup_before_any_write(self):
        (self.home / ".claude/CLAUDE.md").symlink_to(self.home / "gone.md")
        before = snapshot(self.home, times=True)
        self.run_it("--yes", code=1)
        self.assertEqual(snapshot(self.home, times=True), before)

    def test_no_terminal_and_no_yes_writes_nothing(self):
        before = snapshot(self.home, times=True)
        self.assertIn("--yes", self.run_it(code=1))
        self.assertEqual(snapshot(self.home, times=True), before)
        self.run_it("--yes")
        before = snapshot(self.home, times=True)
        self.run_it("undo", code=1)
        self.run_it("undo", "--dry-run")
        self.assertEqual(snapshot(self.home, times=True), before)

    def test_undo_after_setup_was_cut_short(self):
        self.lived_in_home()
        before = snapshot(self.home)
        hooks = self.home / ".claude/hooks"
        hooks.mkdir(mode=0o555)     # cannot be written to, so setup fails half way
        blocked = snapshot(self.home)
        self.assertIn("turiya undo", self.run_it("--yes", code=1))
        self.assertTrue((self.home / ".claude/skills/bluf/SKILL.md").exists(), "it should have started writing")
        self.run_it("undo", "--yes")
        self.assertEqual(snapshot(self.home), blocked)
        hooks.rmdir()
        self.assertEqual(snapshot(self.home), before)

    def test_damaged_backup_stops_undo(self):
        self.lived_in_home()
        self.run_it("--yes")
        self.put(".turiya/backup/" + SETTINGS, "damaged")
        before = snapshot(self.home, times=True)
        self.assertIn("damaged", self.run_it("undo", "--yes", code=1))
        self.assertEqual(snapshot(self.home, times=True), before)

    def test_no_ai_tool_changes_nothing(self):
        (self.home / ".claude").rmdir()
        self.assertIn("Install Claude Code", self.run_it("--yes"))
        self.assertEqual(snapshot(self.home), {})

    def test_other_config_folder_is_reported_and_left_alone(self):
        other = self.tmp / "other"
        other.mkdir()
        self.assertIn("CLAUDE_CONFIG_DIR", self.run_it("--yes", CLAUDE_CONFIG_DIR=str(other)))
        self.run_it("tour", CLAUDE_CONFIG_DIR=str(other))
        self.assertEqual(list(other.iterdir()), [])

    def answer(self, *replies):
        """Run the guided setup in a real terminal and type these replies."""
        import pty
        master, slave = pty.openpty()
        os.write(master, "".join(r + "\n" for r in replies).encode())
        done = subprocess.run([sys.executable, str(KIT / "turiya")], env=self.env, stdin=slave, stdout=subprocess.PIPE,
                              stderr=subprocess.STDOUT, universal_newlines=True, encoding="utf-8", timeout=60)
        os.close(slave)
        os.close(master)
        self.assertEqual(done.returncode, 0, done.stdout)
        return done.stdout

    def test_guided_setup_asks_few_questions_and_waits_for_a_yes(self):
        (self.home / ".codex").mkdir()
        (self.home / ".gemini").mkdir()
        before = snapshot(self.home, times=True)
        out = self.answer("", "", "", "", "", "")      # Enter to everything: the last question defaults to no
        self.assertLessEqual(len(re.findall(r"\[Y/n\]|\[y/N\]", out)), 7)
        self.assertIn("Nothing was written", out)
        self.assertEqual(snapshot(self.home, times=True), before)
        out = self.answer("y", "n", "n", "maybe", "y", "n", "y")     # rules for Claude only, no skills, no pause
        self.assertTrue((self.home / ".claude/CLAUDE.md").exists())
        self.assertFalse((self.home / ".codex/AGENTS.md").exists())
        self.assertFalse((self.home / ".claude/skills").exists())
        self.assertFalse((self.home / ".claude/state/careful.flag").exists())
        self.assertEqual(self.commands("PreToolUse"), ["bash ~/.claude/hooks/config-protection.sh"])

    # ── one piece at a time ──

    def test_remove_one_piece(self):
        self.lived_in_home()
        self.run_it("--yes")
        self.run_it("remove", "safety-checks", "--yes")
        self.assertEqual((self.home / SETTINGS).read_bytes(), ODD_SETTINGS)
        self.assertFalse((self.home / ".claude/hooks").exists())
        self.assertTrue((self.home / ".claude/skills/bluf/SKILL.md").exists())
        self.assertIn("All good", self.run_it("doctor"))
        self.run_it("remove", "skills", "--yes")
        self.run_it("remove", "rules", "--yes")
        self.assertFalse((self.home / ".turiya").exists())
        self.assertEqual((self.home / ".claude/CLAUDE.md").read_bytes(), b"Call me Sam.\r\nNo final newline")

    def test_doctor_finds_what_broke(self):
        self.run_it("--yes")
        (self.home / ".claude/skills/bluf/SKILL.md").unlink()
        self.assertIn("bluf", self.run_it("doctor", code=1))
        self.run_it("--yes")
        self.run_it("doctor")
        self.put(SETTINGS, json.dumps(dict(self.settings(), disableAllHooks=True)))
        self.assertIn("disableAllHooks", self.run_it("doctor", code=1))
        self.put(SETTINGS, "{}")
        self.assertIn("switched on", self.run_it("doctor", code=1))

    def test_pause_switched_off_by_the_person_stays_off(self):
        self.run_it("--yes")
        flag = self.home / ".claude/state/careful.flag"
        flag.unlink()
        self.run_it("doctor")
        self.run_it("--yes")
        self.assertFalse(flag.exists())

    def test_new_kit_version_updates_only_untouched_files(self):
        kit = self.tmp / "kit"
        shutil.copytree(KIT, kit, ignore=shutil.ignore_patterns(".git", "dist"))
        before = snapshot(self.home)
        self.run_it("--yes", kit=kit)
        self.put(".claude/skills/spec/SKILL.md", "my edit")
        for skill in ("bluf", "spec"):
            (kit / f"skills/core/{skill}/SKILL.md").write_text("new version")
        (kit / "rules/start.md").write_text("New rules")
        self.assertIn("newer bluf", self.run_it("doctor", kit=kit))
        self.assertIn("kept your own ~/.claude/skills/spec/SKILL.md", self.run_it("--yes", kit=kit))
        self.assertEqual((self.home / ".claude/skills/bluf/SKILL.md").read_text(), "new version")
        self.assertEqual((self.home / ".claude/CLAUDE.md").read_text().count("turiya:start"), 1)
        (self.home / ".claude/skills/spec/SKILL.md").write_bytes((KIT / "skills/core/spec/SKILL.md").read_bytes())
        self.run_it("undo", "--yes", kit=kit)
        self.assertEqual(snapshot(self.home), before)

    # ── update ──

    def new_kit(self):
        """A copy of this kit, set up here, and then given a newer skill, hook and rules text."""
        kit = self.tmp / "kit"
        shutil.copytree(KIT, kit, ignore=shutil.ignore_patterns(".git", "dist"))
        self.run_it("--yes", kit=kit)
        (kit / "skills/core/bluf/SKILL.md").write_text("new bluf")
        (kit / "skills/core/bluf/extra.md").write_text("new file")
        (kit / "skills/core/spec/SKILL.md").write_text("new spec")
        with open(kit / "hooks/claim-vgate.sh", "a") as f:
            f.write("# a later release\n")
        (kit / "rules/start.md").write_text("New rules")
        return kit

    def text(self, rel):
        return (self.home / rel).read_text(encoding="utf-8")

    def test_update_takes_the_new_version_and_undo_still_restores(self):
        self.lived_in_home()
        before = snapshot(self.home)
        kit = self.new_kit()
        old, settings = self.text(".claude/skills/bluf/SKILL.md"), (self.home / SETTINGS).read_bytes()
        preview = self.run_it("update", "--dry-run", kit=kit)
        was = snapshot(self.home)
        out = self.run_it("update", "--yes", kit=kit)
        self.assertIn('"Done" with no test was stopped', out)
        now = snapshot(self.home)
        changed = {rel for rel in now if now[rel] != was.get(rel) and now[rel][0] != "dir" and not rel.startswith(".turiya/")}
        self.assertEqual(changed, set(re.findall(r"(?:create|change)  ~/(\S+)", preview)))
        self.assertEqual(changed, {".claude/skills/bluf/SKILL.md", ".claude/skills/bluf/extra.md", ".claude/skills/spec/SKILL.md",
                                   ".claude/hooks/claim-vgate.sh", ".claude/CLAUDE.md", ".codex/AGENTS.md"})
        self.assertEqual((self.home / SETTINGS).read_bytes(), settings)
        self.assertEqual(self.text(".turiya/previous/.claude/skills/bluf/SKILL.md"), old)
        self.assertTrue(os.access(self.home / ".claude/hooks/claim-vgate.sh", os.X_OK))
        doctor = self.run_it("doctor", kit=kit)
        self.assertIn("All good", doctor)
        self.assertNotRegex(doctor, "newer|differ|changed after")
        self.run_it("undo", "--yes", kit=kit)
        self.assertEqual(snapshot(self.home), before)

    def test_update_writes_nothing_when_there_is_nothing_to_do_or_no_yes(self):
        self.assertIn("nothing to update", self.run_it("update"))
        self.assertFalse((self.home / ".turiya").exists())
        kit = self.new_kit()
        before = snapshot(self.home, times=True)
        self.assertIn("Nothing was written", self.run_it("update", "--dry-run", kit=kit))
        self.assertIn("no terminal", self.run_it("update", code=1, kit=kit))
        self.assertEqual(snapshot(self.home, times=True), before)
        self.run_it("update", "--yes", kit=kit)
        before = snapshot(self.home, times=True)
        self.assertIn("Nothing to update", self.run_it("update", "--yes", kit=kit))
        self.assertEqual(snapshot(self.home, times=True), before)

    def test_update_keeps_edits_deletions_and_other_settings(self):
        kit = self.new_kit()
        self.put(SETTINGS, json.dumps(dict(self.settings(), model="opus")))
        self.put(".claude/skills/spec/SKILL.md", "my edit")
        self.put(".claude/skills/bluf/extra.md", "my own file")
        self.put(".claude/hooks/claim-vgate.sh", "echo mine")
        shutil.rmtree(self.home / ".claude/skills/council")
        rules = self.home / ".claude/CLAUDE.md"
        rules.write_text("Above\n" + rules.read_text(encoding="utf-8") + "Below\n", encoding="utf-8")
        settings = (self.home / SETTINGS).read_bytes()
        out = self.run_it("update", "--yes", kit=kit)
        for kept in ("skills/spec/SKILL.md", "skills/bluf/extra.md", "hooks/claim-vgate.sh"):
            self.assertIn(f"kept your own ~/.claude/{kept}", out)
        self.assertEqual(self.text(".claude/skills/spec/SKILL.md"), "my edit")
        self.assertEqual(self.text(".claude/skills/bluf/extra.md"), "my own file")
        self.assertEqual(self.text(".claude/hooks/claim-vgate.sh"), "echo mine")
        self.assertEqual(self.text(".claude/skills/bluf/SKILL.md"), "new bluf")
        self.assertRegex(self.text(".claude/CLAUDE.md"), r"\AAbove\n<!-- turiya:start.*\nNew rules\n<!-- turiya:end -->\nBelow\n\Z")
        self.assertFalse((self.home / ".claude/skills/council").exists())
        self.assertEqual((self.home / SETTINGS).read_bytes(), settings)
        self.run_it("undo", "--yes", kit=kit)
        self.assertEqual(self.text(".claude/CLAUDE.md"), "Above\nBelow\n")
        self.assertEqual(self.settings(), {"model": "opus"})
        self.assertEqual(self.text(".claude/skills/spec/SKILL.md"), "my edit")

    def test_update_keeps_rules_that_were_reworded_or_taken_out(self):
        kit = self.new_kit()
        whole = self.text(".claude/CLAUDE.md")
        for mine in (whole.replace("Answer first", "Answer last"), "No block here\n"):
            with self.subTest(mine=mine[:20]):
                self.put(".claude/CLAUDE.md", mine)
                self.assertIn("run turiya", self.run_it("update", "--yes", kit=kit))
                self.assertEqual(self.text(".claude/CLAUDE.md"), mine)

    def test_update_adds_no_piece_and_leaves_dropped_files(self):
        kit = self.new_kit()
        self.run_it("remove", "safety-checks", "--yes", kit=kit)
        (kit / "skills/core/spec/SKILL.md").unlink()
        out = self.run_it("update", "--yes", kit=kit)
        self.assertIn("spec/SKILL.md is no longer in the kit", out)
        self.assertTrue((self.home / ".claude/skills/spec/SKILL.md").exists())
        self.assertFalse((self.home / ".claude/hooks").exists())
        self.assertFalse((self.home / SETTINGS).exists())

    def test_update_that_was_cut_short_can_be_finished_or_undone(self):
        for finish in (True, False):
            with self.subTest(finish=finish):
                shutil.rmtree(self.tmp / "kit", ignore_errors=True)
                before = snapshot(self.home)
                kit = self.new_kit()
                module = self.module()
                module.KIT, module.YES, module.shown = kit, True, 0
                real = module.write
                def write(path, data, mode=None):      # the disk fills up at the second file of the person's
                    if ".turiya" not in Path(path).parts:
                        module.shown += 1
                        if module.shown == 2:
                            raise OSError("no space left")
                    real(path, data, mode)
                module.write = write
                with contextlib.redirect_stdout(io.StringIO()), self.assertRaises(OSError):
                    module.update()
                if finish:
                    self.assertNotIn("Left alone", self.run_it("update", "--yes", kit=kit))
                    self.assertEqual(self.text(".claude/skills/spec/SKILL.md"), "new spec")
                    self.assertEqual(self.text(".claude/skills/bluf/extra.md"), "new file")
                    self.assertIn("All good", self.run_it("doctor", kit=kit))
                self.run_it("undo", "--yes", kit=kit)
                self.assertEqual(snapshot(self.home), before)

    # ── links made while turiya waits, files that change mid-write ──

    def refused_update(self, kit, during):
        """Run update in this process, call `during` while it asks, and return its refusal."""
        module = self.module()
        module.KIT = kit
        def consent(question):
            during()
            return True
        module.consent = consent
        with contextlib.redirect_stdout(io.StringIO()), self.assertRaises(module.Stop) as stopped:
            module.update()
        return str(stopped.exception)

    def test_update_refuses_a_linked_previous_folder(self):
        kit = self.new_kit()
        outside = self.tmp / "outside"
        outside.mkdir()
        previous = self.home / ".turiya/previous"
        before = snapshot(self.home, times=True)
        self.assertIn("is a link", self.refused_update(kit, lambda: previous.symlink_to(outside)))     # made while asking
        self.assertEqual(list(outside.iterdir()), [])
        previous.unlink()
        self.assertEqual({k: v[:2] for k, v in snapshot(self.home).items()},
                         {k: v[:2] for k, v in before.items()}, "nothing may be written")
        previous.symlink_to(outside)                                                                    # there before
        self.assertIn("is a link", self.run_it("update", "--yes", code=1, kit=kit))
        self.assertEqual(list(outside.iterdir()), [])

    def test_a_state_folder_swapped_for_a_link_is_not_followed(self):
        kit = self.new_kit()
        state, moved = self.home / ".turiya", self.tmp / "moved"
        def swap():
            state.rename(moved)
            moved.chmod(0o755)
            state.symlink_to(moved)
        files = snapshot(self.home / ".claude")
        self.assertIn("is a link", self.refused_update(kit, swap))
        self.assertEqual(stat.S_IMODE(moved.stat().st_mode), 0o755, "not even the mode is changed through a link")
        self.assertFalse((moved / "previous").exists())
        self.assertEqual(snapshot(self.home / ".claude"), files)

    def test_nothing_is_saved_through_a_link_inside_the_state_folder(self):
        outside = self.tmp / "outside"
        outside.mkdir()
        self.run_it("--yes")
        module = self.module()
        (self.home / ".turiya/previous").symlink_to(outside)
        with self.assertRaisesRegex(module.Stop, "is a link"):
            module.save_copy("previous", ".claude/CLAUDE.md", b"private")
        (self.home / ".turiya/previous").unlink()
        (self.home / ".turiya/state.json").unlink()
        (self.home / ".turiya/state.json").symlink_to(outside / "leaf")
        with self.assertRaisesRegex(module.Stop, "is a link"):
            module.save_state({"version": 1, "files": {}, "dirs": [], "hooks": []})
        self.assertEqual(list(outside.iterdir()), [])

    def test_remove_refuses_a_link_made_while_it_asks(self):
        self.lived_in_home()
        self.run_it("--yes")
        module = self.module()
        outside = self.tmp / "outside"
        def consent(question):
            (self.home / ".turiya/backup").rename(outside)
            (self.home / ".turiya/backup").symlink_to(outside)
            return True
        module.consent = consent
        with contextlib.redirect_stdout(io.StringIO()), self.assertRaisesRegex(module.Stop, "is a link"):
            module.take_out(module.load_cards(), ("safety-checks",), False)
        self.assertEqual((outside / SETTINGS).read_bytes(), ODD_SETTINGS)

    def test_update_writes_nothing_if_a_file_changes_after_the_preview(self):
        kit = self.new_kit()
        late = self.home / ".claude/skills/spec/SKILL.md"
        before = snapshot(self.home)
        out = self.refused_update(kit, lambda: late.write_text("typed while update was asking"))
        self.assertIn("Nothing was written", out)
        self.assertEqual(late.read_text(), "typed while update was asking")
        after = snapshot(self.home)
        del before[".claude/skills/spec/SKILL.md"], after[".claude/skills/spec/SKILL.md"]
        self.assertEqual(after, before)

    def test_update_keeps_an_edit_made_between_two_writes(self):
        kit = self.new_kit()
        late = self.home / ".claude/skills/spec/SKILL.md"
        module = self.module()
        module.KIT, module.YES = kit, True
        real = module.save_state
        def save_state(state):          # runs after the first check and before the first write
            real(state)
            late.write_text("typed while update was writing")
        module.save_state = save_state
        with contextlib.redirect_stdout(io.StringIO()), self.assertRaisesRegex(module.Stop, "while turiya was writing"):
            module.update()
        self.assertEqual(late.read_text(), "typed while update was writing")
        self.assertIn("kept your own ~/.claude/skills/spec/SKILL.md", self.run_it("update", "--yes", kit=kit))
        self.assertEqual(late.read_text(), "typed while update was writing")

    # ── the done-check after an update ──

    def test_update_works_after_the_done_check_was_deleted(self):
        kit = self.new_kit()
        (self.home / ".claude/hooks/done-check.sh").unlink()
        out = self.run_it("update", "--yes", kit=kit)
        self.assertIn("done-check.sh is missing", out)
        self.assertIn("Did not run the done-check", out)
        self.assertNotIn("NOT STOPPED", out)
        self.assertEqual(self.text(".claude/skills/bluf/SKILL.md"), "new bluf")
        self.assertFalse((self.home / ".claude/hooks/done-check.sh").exists())
        self.assertIn("done-check.sh", self.run_it("doctor", code=1, kit=kit))

    def test_update_works_with_settings_it_cannot_read(self):
        kit = self.new_kit()
        settings = self.home / SETTINGS
        for number, bad in enumerate((b'{"a": 1,}', b"[]", b"\xff\xfe", None)):
            with self.subTest(bad=bad):
                settings.unlink() if settings.is_file() else None
                settings.mkdir() if bad is None else settings.write_bytes(bad)
                (kit / "skills/core/bluf/SKILL.md").write_text(f"release {number}")
                out = self.run_it("update", "--yes", kit=kit)
                self.assertIn("Did not run the done-check", out)
                self.assertEqual(self.text(".claude/skills/bluf/SKILL.md"), f"release {number}")
                if bad is not None:
                    self.assertEqual(settings.read_bytes(), bad)

    # ── doctor and update agree ──

    def test_doctor_finds_a_deleted_done_check_that_setup_did_not_write(self):
        self.put(".claude/hooks/done-check.sh", (KIT / "hooks/done-check.sh").read_bytes(), 0o755)
        self.run_it("--yes")
        (self.home / ".claude/hooks/done-check.sh").unlink()
        self.assertIn("FIX  ~/.claude/hooks/done-check.sh is there", self.run_it("doctor", code=1))
        self.run_it("--yes")
        self.run_it("doctor")

    def test_doctor_names_each_newer_skill_once(self):
        kit = self.tmp / "kit"
        shutil.copytree(KIT, kit, ignore=shutil.ignore_patterns(".git", "dist"))
        self.run_it("--yes", kit=kit)
        (kit / "skills/core/council/SKILL.md").write_text("new")
        (kit / "skills/core/council/advisors/outsider.md").write_text("new")
        (kit / "skills/core/bluf/helper.py").write_text("print()")      # added by the kit, not Markdown
        out = self.run_it("doctor", kit=kit)
        self.assertEqual((out.count("newer council"), out.count("newer bluf")), (1, 1), out)
        self.run_it("update", "--yes", kit=kit)
        self.assertNotIn("newer", self.run_it("doctor", kit=kit))
        (kit / "skills/core/bluf/helper.py").write_text("print(1)")     # changed, not Markdown
        self.assertIn("newer bluf", self.run_it("doctor", kit=kit))

    def test_doctor_points_to_update_only_for_rules_update_would_take(self):
        kit = self.new_kit()
        self.assertIn("Run turiya update to take the kit's", self.run_it("doctor", kit=kit))
        rules = self.home / ".claude/CLAUDE.md"
        rules.write_text(rules.read_text(encoding="utf-8").replace("Answer first", "Answer last"), encoding="utf-8")
        self.assertIn("turiya update keeps them", self.run_it("doctor", kit=kit))

    def test_setup_that_was_cut_short_is_not_called_up_to_date(self):
        self.lived_in_home()
        (self.home / ".claude/skills/council/SKILL.md").unlink()
        (self.home / ".claude/skills/council").rmdir()
        start = snapshot(self.home)
        for stop_at in ("first", "middle", "last"):
            with self.subTest(stop_at=stop_at):
                module = self.module()
                module.YES, module.count = True, 0
                real = module.write
                def write(path, data, mode=None):
                    if ".turiya" not in Path(path).parts:
                        module.count += 1
                        if (stop_at == "first" and module.count == 1 or stop_at == "middle" and module.count == 8
                                or stop_at == "last" and Path(path).name == "settings.json"):
                            raise OSError("no space left")
                    real(path, data, mode)
                module.write = write
                with mock.patch.dict(os.environ, self.env, clear=True), contextlib.redirect_stdout(io.StringIO()), \
                        self.assertRaises(OSError):
                    module.setup(module.load_cards())
                for _ in range(2):      # still said the second time, after update has finished what it can
                    out = self.run_it("update", "--yes")
                    self.assertIn("To finish, run turiya", out)
                    self.assertNotIn("Nothing to update", out)
                    self.assertNotIn("any more", out)
                self.run_it("--yes")
                self.assertTrue((self.home / ".claude/state/careful.flag").exists())
                self.assertIn("All good", self.run_it("doctor"))
                self.assertIn("Nothing to update", self.run_it("update", "--yes"))
                self.run_it("undo", "--yes")
                self.assertEqual(snapshot(self.home), start)

    # ── the docs agents read ──

    def test_agent_docs_match_their_sources(self):
        corpus = KIT / "llms-full.txt"
        if not corpus.exists() or not (KIT / "AGENTS.md").exists():
            self.skipTest("no agent docs here (not a clone of the repo)")
        parts = re.split(r"^## File: `([^`]+)`.*$", corpus.read_text(encoding="utf-8"), flags=re.M)
        self.assertIn("AGENTS.md", parts[1::2])
        for name, body in zip(parts[1::2], parts[2::2]):
            with self.subTest(file=name):
                body = re.sub(r"\n---\Z", "", body.strip()).strip()
                if name == ".env.example":      # quoted inside a code fence
                    body = re.sub(r"\A```\w*\n|\n```\Z", "", body)
                self.assertEqual(body.strip(), (KIT / name).read_text(encoding="utf-8").strip())
        line = re.search(r"^  - `turiya`: .*$", (KIT / "AGENTS.md").read_text(encoding="utf-8"), re.M).group(0)
        self.assertIn(line, (KIT / "AI-README.md").read_text(encoding="utf-8").splitlines())
        for name in ("ai-manifest.json", ".well-known/agent.json"):
            self.assertIn("`update`", " ".join(json.loads((KIT / name).read_text(encoding="utf-8"))["capabilities"]), name)

    # ── running hooks ──

    def module(self):
        """turiya loaded into this process, pointed at the throwaway HOME."""
        loader = importlib.machinery.SourceFileLoader("turiya_under_test", str(KIT / "turiya"))
        module = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
        loader.exec_module(module)
        module.HOME, module.STATE = self.home, self.home / ".turiya"
        return module

    def test_kit_path_is_never_read_as_shell_text(self):
        kit = self.tmp / 'kit "$(touch pwned)" `touch pwned2`'
        shutil.copytree(KIT, kit, ignore=shutil.ignore_patterns(".git", "dist"))
        self.assertIn("5 of 5", self.run_it("tour", kit=kit))
        self.assertEqual(list(self.tmp.rglob("pwned*")) + list(Path.cwd().glob("pwned*")), [])

    def test_someone_elses_done_check_is_never_run(self):
        marker = self.tmp / "ran"
        theirs = f"touch {marker}; bash /opt/theirs/done-check.sh"
        self.put(SETTINGS, json.dumps({"hooks": {"Stop": [{"hooks": [{"type": "command", "command": theirs}]}]}}))
        for args in (("--yes",), ("doctor",)):
            self.assertNotIn("Ran your installed done-check", self.run_it(*args))
        self.assertFalse(marker.exists())

    def test_a_backup_copy_of_a_hook_does_not_count_as_switched_on(self):
        old = [{"type": "command", "command": f"bash ~/.claude/hooks/done-check.sh{end}"} for end in (".bak", ".disabled")]
        self.put(SETTINGS, json.dumps({"hooks": {"Stop": [{"hooks": old}]}}))
        self.run_it("--yes")
        self.assertIn("bash ~/.claude/hooks/done-check.sh", self.commands("Stop"))

    def test_a_broken_done_check_is_reported_not_crashed_on(self):
        self.run_it("--yes")
        for body in ("echo not json; exit 2", "echo '{}'; exit 2", "echo '[1]'"):
            self.put(".claude/hooks/done-check.sh", body)
            out = self.run_it("doctor", code=1)
            self.assertIn("could not be read", out)
            self.assertNotIn("Traceback", out)

    def test_a_done_check_that_hangs_is_reported(self):
        self.run_it("--yes")
        module = self.module()
        def hang(*args, **kwargs):
            raise subprocess.TimeoutExpired("bash", 30)
        module.run_hook = hang
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertIs(module.prove_done_check(module.load_state()), False)
        self.assertIn("too long", out.getvalue())

    def test_hooks_do_not_see_the_other_config_folder(self):
        script = self.put("probe.sh", 'echo "{\\"reason\\": \\"${CLAUDE_CONFIG_DIR:-unset}\\"}"')
        with mock.patch.dict(os.environ, {"CLAUDE_CONFIG_DIR": "/elsewhere"}):
            self.assertEqual(self.module().run_hook(script, {}, self.home), (False, "unset"))

    # ── nothing outside the list, nothing lost ──

    def test_undo_stops_if_a_file_changes_after_the_preview(self):
        self.put(SETTINGS, '{"model": "opus"}')
        self.run_it("--yes")
        module = self.module()
        late = b'{"model": "typed while undo was asking"}'
        def consent(question):
            self.put(SETTINGS, late)
            return True
        module.consent = consent
        before = snapshot(self.home / ".claude/skills")
        with contextlib.redirect_stdout(io.StringIO()), self.assertRaisesRegex(module.Stop, "changed after"):
            module.take_out(module.load_cards(), ("rules", "skills", "safety-checks"), True)
        self.assertEqual((self.home / SETTINGS).read_bytes(), late)
        self.assertEqual(snapshot(self.home / ".claude/skills"), before)

    def test_emptied_settings_that_were_there_before_stay_valid_json(self):
        for original in (b"{}", b""):
            with self.subTest(original=original):
                self.put(SETTINGS, original)
                self.run_it("--yes")
                self.put(SETTINGS, json.dumps(self.settings()))      # any change since setup
                self.run_it("undo", "--yes")
                self.assertEqual((self.home / SETTINGS).read_bytes(), b"{}\n")

    def test_links_inside_the_state_folder_are_refused(self):
        outside = self.tmp / "outside"
        outside.mkdir()
        (self.home / ".turiya").symlink_to(outside)
        self.assertIn("is a link", self.run_it("--yes", code=1))
        self.assertEqual(list(outside.iterdir()), [])
        (self.home / ".turiya").unlink()
        self.put(SETTINGS, "{}")
        self.run_it("--yes")
        shutil.rmtree(self.home / ".turiya/backup")
        (self.home / ".turiya/backup").symlink_to(outside)
        for args in (("undo", "--yes"), ("--yes",), ("doctor",)):
            self.assertIn("is a link", self.run_it(*args, code=1))
        self.assertEqual(list(outside.iterdir()), [])

    def test_state_folder_is_private_even_if_it_was_there_already(self):
        (self.home / ".turiya").mkdir()
        (self.home / ".turiya").chmod(0o777)
        self.run_it("--yes")
        self.assertEqual(stat.S_IMODE((self.home / ".turiya").stat().st_mode), 0o700)

    def test_a_tampered_list_cannot_reach_outside_home(self):
        victim = self.tmp / "victim"
        victim.write_text("keep me")
        record = {"piece": "skills", "kind": "file", "orig": None, "edited": False,
                  "sha": hashlib.sha256(b"keep me").hexdigest()}
        for files, dirs in (({str(victim): record}, []), ({"../victim": record}, []), ({}, ["../outside"]), ({"a": 1}, [])):
            with self.subTest(files=files, dirs=dirs):
                self.put(".turiya/state.json", json.dumps({"version": 1, "files": files, "dirs": dirs, "hooks": []}))
                self.assertIn("not a list turiya wrote", self.run_it("undo", "--yes", code=1))
                self.assertEqual(victim.read_text(), "keep me")
        for hooks in ([["Stop"]], ["Stop"]):
            with self.subTest(hooks=hooks):
                self.put(".turiya/state.json", json.dumps({"version": 1, "files": {}, "dirs": [], "hooks": hooks}))
                self.assertIn("not a list turiya wrote", self.run_it("undo", "--yes", code=1))
                self.assertEqual(victim.read_text(), "keep me")

    def test_removing_a_piece_removes_its_backups(self):
        self.lived_in_home()
        self.run_it("--yes")
        self.assertTrue((self.home / ".turiya/backup" / SETTINGS).is_file())
        self.run_it("remove", "safety-checks", "--yes")
        self.assertFalse((self.home / ".turiya/backup" / SETTINGS).exists())
        self.assertFalse((self.home / ".turiya/previous" / SETTINGS).exists())
        self.assertTrue((self.home / ".turiya/backup/.claude/CLAUDE.md").is_file(), "the rules are still set up")

    def test_odd_claude_json_is_not_a_crash(self):
        for odd in (b"[1]", b"3", b'"oauthAccount"', b"null", b"\xff\xfe", b"{"):
            with self.subTest(odd=odd):
                self.put(".claude.json", odd)
                self.assertIn("no login found", self.run_it("doctor"))
        (self.home / ".claude.json").unlink()
        (self.home / ".claude.json").mkdir()
        self.assertIn("no login found", self.run_it("doctor"))

    def test_doctor_notices_older_hooks_and_rules(self):
        kit = self.tmp / "kit"
        shutil.copytree(KIT, kit, ignore=shutil.ignore_patterns(".git", "dist"))
        self.run_it("--yes", kit=kit)
        self.assertNotIn("newer", self.run_it("doctor", kit=kit))
        with open(kit / "hooks/claim-vgate.sh", "a") as f:
            f.write("# a later release\n")
        (kit / "rules/start.md").write_text("New rules")
        out = self.run_it("doctor", kit=kit)
        self.assertIn("newer claim-vgate.sh", out)
        self.assertIn("differ from the kit's", out)
        self.run_it("--yes", kit=kit)
        self.assertNotRegex(self.run_it("doctor", kit=kit), "newer|differ")

    def test_hint_for_an_own_hook_names_the_installer_here(self):
        self.put(".claude/hooks/done-check.sh", "echo my own hook")
        self.assertIn(f"{KIT / 'install.sh'} --hooks-only --update", self.run_it("--yes"))

    # ── cards ──

    def test_list_is_built_from_the_cards(self):
        kit = self.tmp / "kit"
        shutil.copytree(KIT, kit, ignore=shutil.ignore_patterns(".git", "dist"))
        card = (kit / "catalog/router.yaml").read_text(encoding="utf-8")
        (kit / "catalog/extra.yaml").write_text(card.replace("AI Model Router", "Brand New Thing"), encoding="utf-8")
        (kit / "catalog/training.yaml").unlink()
        out = self.run_it("list", kit=kit)
        self.assertIn("Brand New Thing - Turiya version", out)
        self.assertNotIn("Corporate Training Tracker", out)

    def test_cards_are_complete_and_honest(self):
        names = {"setup": "Complete AI Work Setup", "skills": "AI Skills Pack", "safety-checks": "AI Safety Checks",
                 "rigor": "Plan and Proof Checker", "router": "AI Model Router", "assistant": "Executive Assistant",
                 "manuf": "Idea-to-Product Workflow", "memory": "Personal AI Memory",
                 "training": "Corporate Training Tracker and Dashboard", "rules": "AI Working Rules"}
        ids = {p.stem for p in (KIT / "catalog").glob("*.yaml")}
        self.assertEqual(ids, set(names))
        for piece in ids:
            text = (KIT / f"catalog/{piece}.yaml").read_text(encoding="utf-8")
            card = {k: json.loads(v) for k, _, v in (l.partition(": ") for l in text.splitlines() if not l.startswith("#"))}
            self.assertEqual(card["name"], names[piece] + " - Turiya version")
            for field in ("one_line", "for_who", "not_for", "before", "after", "needs", "changes", "level", "source", "licence"):
                self.assertTrue(card[field], f"{piece}.{field}")
            self.assertNotRegex(text, r"pip install|promptlab")
            out = self.run_it("add", piece)
            self.assertIn(card["name"], out)
            if piece in ("router", "memory", "training", "manuf"):
                self.assertEqual(card["status"], "coming via turiya add")
                self.assertEqual(card["install"], [])
                self.assertIn("Not yet released", out)
        for name in json.loads(re.search(r"^includes: (.*)$", (KIT / "catalog/skills.yaml").read_text(), re.M).group(1)):
            self.assertEqual(len(list(KIT.glob(f"skills/*/{name}/SKILL.md"))), 1, name)

    def test_every_card_is_listed(self):
        out = self.run_it("list")
        for path in (KIT / "catalog").glob("*.yaml"):
            self.assertRegex(out, rf"(?m)^  {path.stem} ", "a status that `list` does not know hides the card")

    def test_assistant_runs_from_a_clone_and_claims_no_formula(self):
        out = self.run_it("add", "assistant")
        self.assertIn("run this yourself:\n  git clone https://github.com/mohan-n-swamy/grok-ea-bot-public.git && "
                      "cd grok-ea-bot-public && bin/turiya-assistant demo\n", out)
        self.assertIn("nothing was changed", out)
        self.assertIn("bin/turiya-assistant setup --dry-run", out)
        self.assertNotIn("Not yet released", out)
        self.assertNotRegex(out, r"brew install|mohan-n-swamy/tap")
        self.assertIn("Its own command is: bin/turiya-assistant undo", self.run_it("remove", "assistant"))

    def test_card_mistake_names_the_line(self):
        kit = self.tmp / "kit"
        shutil.copytree(KIT, kit, ignore=shutil.ignore_patterns(".git", "dist"))
        with open(kit / "catalog/router.yaml", "a") as f:
            f.write("extra: not json\n")
        self.assertRegex(self.run_it("list", kit=kit, code=1), r"router\.yaml line \d+")

    def test_readme_table_matches_the_cards(self):
        readme = KIT / "README.md"
        if not readme.exists():
            self.skipTest("no README here (Homebrew keeps it elsewhere)")
        self.assertIn(self.run_it("list", "--markdown").strip(), readme.read_text(encoding="utf-8"))

    def test_unknown_words_change_nothing(self):
        self.run_it("instal", code=2)
        self.run_it("add", code=2)
        self.assertIn("Did you mean router", self.run_it("add", "ruter", code=1))
        self.assertIn("rigor uninstall", self.run_it("remove", "rigor"))
        self.assertEqual(snapshot(self.home), {".claude": snapshot(self.home)[".claude"]})

    def test_old_command_still_works(self):
        env = dict(self.env, PATH=os.environ["PATH"])
        done = subprocess.run([str(KIT / "install.sh"), "--harness"], env=env, stdout=subprocess.PIPE, universal_newlines=True)
        self.assertEqual(done.returncode, 0)
        self.assertIn("done-check.sh", done.stdout)
        self.assertFalse((self.home / SETTINGS).exists(), "install.sh prints the wiring and never writes it")
        self.run_it("--yes")     # and turiya sits on top of it
        self.run_it("doctor")


if __name__ == "__main__":
    unittest.main()
