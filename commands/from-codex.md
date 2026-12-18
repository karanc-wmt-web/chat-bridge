---
description: Bring the newest work from Codex into this chat
argument-hint: '[WORDS | --last | --list]'
disable-model-invocation: true
allowed-tools: Read(~/.claude/codex-handoffs/**)
---

The chat-bridge hook adds a line to this message that starts with `[transfer`. Do what that line says.
If there is no such line, the hook did not run: do not look for Codex chats yourself. Tell the user that hooks may be
switched off or `python3` is missing (`/hooks` shows the list).

What the user typed after the command: $ARGUMENTS
