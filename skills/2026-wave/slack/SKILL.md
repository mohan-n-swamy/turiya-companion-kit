---
name: slack
description: >
  Slack workspace workflows across channels: multi-channel digest, single-channel summary, topic discussion search,
  daily standup generation, and announcement drafting. Consolidates the 5 slack-* commands across different agent providers.
  Triggers: "/slack", "slack digest", "summarize #channel", "find slack discussions", "slack standup", "draft slack announcement".
---


# Slack Workflows

Select the workflow matching the user's request and read its reference file:

| Workflow | Trigger | Reference |
|---|---|---|
| Multi-channel activity digest | `channel-digest`, "digest #ch1, #ch2" | `references/channel-digest.md` |
| Single-channel summary | `summarize-channel`, "summarize #channel" | `references/summarize-channel.md` |
| Find topic discussions | `find-discussions`, "search Slack for X" | `references/find-discussions.md` |
| Generate standup update | `standup`, "my Slack standup" | `references/standup.md` |
| Draft channel announcement | `draft-announcement`, "announce X on Slack" | `references/draft-announcement.md` |
