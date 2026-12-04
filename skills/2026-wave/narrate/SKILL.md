---
name: narrate
description: >
  Sticky spoken progress while you work. Agent talks through findings as they
  land; speech never blocks the task. Use when the user says "/narrate",
  "talk me through this", "speak updates", "keep me updated out loud",
  "I'm AFK, speak", "voice mode", or "use sayit". Off only on explicit
  "stop narrating" / "text only" / "turn off voice".
---


# /narrate — live spoken progress

Stolen from [callebtc/sayit](https://github.com/callebtc/sayit) (MIT) — the non-blocking sticky narration loop, not the app.

Voice is a session mode. Once on, keep speaking until the user turns it off. A new thread does not inherit it.

## Launch (never block)

Pick the first binary that exists: `sayit`, else `say`. Check once per session.

```sh
( sayit "Short update." >/dev/null 2>&1 & )
# fallback:
( say "Short update." >/dev/null 2>&1 & )
```

The `>/dev/null 2>&1 &!` suffix is mandatory. Never foreground. Never wait for playback. Never treat TTS as task success.

If Codex sandbox prints `nice(5) failed`: `unsetopt BG_NICE 2>/dev/null || true` and retry the same line.

If neither binary exists: say so once in text, continue silent.

Shell-safe utterances only: double quotes around the sentence; no `!`, backticks, `$`, or nested quotes. Rewrite the sentence rather than escape it.

## Loop

1. **Orient** — one breath: what you understood, what you check first.
2. **Before a long tool** — what question it should answer.
3. **On evidence** — the finding and why it matters. Do not batch three discoveries.
4. **On pivot or error** — say the change, then recover.
5. **Finish** — spoken handoff (outcome, what changed, what you verified, leftover risk, next step). Then write the normal text response. Handoff closes the *task*, not voice mode.

Cadence while actively working: useful update every 15–30s; do not go >45s silent. If the queue lags, drop stale lines and speak one current-state sentence.

## Ear, not Markdown

Lead with the headline. Ordinary sentences. No bullets, tables, paths, or code aloud. Expand acronyms TTS will mangle. Keep exact commands, paths, and diffs in text only.

Do not speak secrets, PII, raw logs, or chain-of-thought.

## Off

Explicit only: "stop narrating", "text only", "turn off voice", "stop talking". Acknowledge once in text. Stop launching utterances.

## Anti-patterns

Silent research then one giant speech. Waiting for audio. Narrating every file open. Reading the written reply verbatim. "Still working" with no new evidence.
