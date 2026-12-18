# Contributing to Chat Bridge

Thank you for helping. Fixes, ideas and bug reports are all welcome.

## Report a bug or suggest an idea

Open an issue. Say which app (Claude Code or Codex, VS Code or terminal), which command you sent, and what you saw.
Leave out real chat text, client names, tokens and private paths.

## How a change gets in

Nobody pushes to `main` directly. Every change comes in as a pull request:

1. Fork the repository and make a branch in your fork.
2. Make the change and run the test (see below).
3. Open a pull request against `main`. Say what it changes and how you checked it.
4. GitHub runs the test on your pull request. A maintainer reviews it and merges it when the test passes.

For a big change, open an issue first, so we can agree on the idea before you build it.

## Try your change in the apps

Install your own copy instead of the published one:

```
git clone https://github.com/YOUR-NAME/chat-bridge.git
claude plugin marketplace add ./chat-bridge
claude plugin install chat-bridge@chat-bridge
codex plugin marketplace add ./chat-bridge
codex plugin add chat-bridge@chat-bridge
```

- **Claude Code** reads a local folder in place: your changes apply to every new chat.
- **Codex** installs a copy. After each change run `codex plugin add chat-bridge@chat-bridge` again, trust the hook again
  (Settings, then Hooks, or `/hooks` in the terminal), and reload the VS Code window.

## Run the test

```
python3 tests/round_trip.py
```

The last line must be `ALL PASS`. The test works in a throwaway folder, makes no AI call and never touches your real chats.

When you fix a bug, add a check for it to `tests/round_trip.py`. Then undo your fix for a moment and confirm that the check fails.

## Rules for the code

- `hooks/on_prompt.py` runs before every message in both apps. It must stay fast, and it must never call an AI:
  that is what lets the plugin work even when the user's usage has run out.
- `lib/chat_bridge.py` does the moving. `commands/` is only for Claude Code, `codex-skills/` only for Codex.
- Use only the Python standard library, Python 3.9 or newer.
- Nothing may be written into the plugin folder while it runs, not even `__pycache__`: Codex trusts the exact files and would
  ask for approval again. Run Python with `-B` when you try things by hand.
- No links (symlinks) in the plugin folder: Codex leaves them out when it installs.
- Keep `$ARGUMENTS` in every file in `commands/`, or Codex turns that command into a skill of its own.
- Answers start with the title `Chat Bridge`, then one line that says what happened, then `Next:` with the exact command to send.

## Releases (maintainers)

Raise `version` in both `.claude-plugin/plugin.json` and `.codex-plugin/plugin.json`, to the same number.
Without a new version, Claude Code users do not receive the change.
