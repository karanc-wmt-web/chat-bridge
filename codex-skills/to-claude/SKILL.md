---
name: to-claude
description: Send this chat to Claude Code. Needs no AI, so it works even when your usage has run out.
---

The chat-bridge hook answers `to-claude` before you, the AI, see it. If you are reading this, the hook did not run.
Do not move or read any chat yourself and do not run commands. Tell the user, in these words:

The Chat Bridge hook did not answer. Try these in order:
1. Reload the window (VS Code: Ctrl+Shift+P, "Developer: Reload Window") or start a new chat, then send `to-claude` again. A chat that was open while the plugin was updated cannot run the hook.
2. Still nothing? Approve the hook: Settings > Hooks in VS Code, or `/hooks` in the terminal app.
