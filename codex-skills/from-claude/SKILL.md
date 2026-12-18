---
name: from-claude
description: Bring the newest work from Claude Code into this chat.
---

If the context has a line that starts with `[transfer`, do what that line says and ignore the rest of this file.

If there is no such line, the chat-bridge hook did not run. Do not look for Claude chats yourself and do not run commands.
Tell the user, in these words:

The Chat Bridge hook did not answer. Try these in order:
1. Reload the window (VS Code: Ctrl+Shift+P, "Developer: Reload Window") or start a new chat, then send `from-claude` again. A chat that was open while the plugin was updated cannot run the hook.
2. Still nothing? Approve the hook: Settings > Hooks in VS Code, or `/hooks` in the terminal app.
