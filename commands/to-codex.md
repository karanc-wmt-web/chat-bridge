---
description: Move this chat to Codex (works even when your usage has run out)
argument-hint: '[--new | --into "WORDS" | --list]'
disable-model-invocation: true
---

This command is normally answered by the chat-bridge hook before you see it. You see it, so the hook did not run.
Do not move the chat yourself. Tell the user in two lines: the chat-bridge hook did not run (hooks may be switched off, or
`python3` is missing; `/hooks` shows the list), and the same works in a terminal with `claude-to-codex ${CLAUDE_SESSION_ID}`.

What the user typed after the command: $ARGUMENTS
