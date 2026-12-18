<img src="assets/icon.svg" width="64" alt="">

# Chat Bridge

Move a chat between **Claude Code** and **Codex**, and keep working where you left off.

- It works in both directions, into a **new** chat or an **existing** one, as often as you like.
- The second time, only what is new moves. Nothing is copied twice.
- **It works even when one app has hit its usage limit.** The move runs on your computer, before any AI is asked.
- Extra: Codex can review a plan that Claude wrote.

## What you need

- Linux, macOS or WSL. Native Windows is not supported. So far it is tested on Linux only.
- Claude Code and Codex, both installed and opened at least once. The VS Code extensions are enough.
- `python3`, version 3.9 or newer. Check with `python3 --version`. Nothing else to install.

## Install (once, about 2 minutes)

### Step 1. Add it to Claude Code

Run in a terminal, in any folder:

```
claude plugin marketplace add karanc-wmt-web/chat-bridge
claude plugin install chat-bridge@chat-bridge
```

You see:

```
✔ Successfully added marketplace: chat-bridge (declared in user settings)
✔ Successfully installed plugin: chat-bridge@chat-bridge (scope: user)
```

### Step 2. Add it to Codex

Run in a terminal, in any folder:

```
codex plugin marketplace add karanc-wmt-web/chat-bridge
codex plugin add chat-bridge@chat-bridge
```

You see, among a few other lines:

```
Added marketplace `chat-bridge` from https://github.com/karanc-wmt-web/chat-bridge.git.
Added plugin `chat-bridge` from marketplace `chat-bridge`.
```

### Step 3. Allow it in Codex

Codex does not run a plugin's hook until you trust it. Do this once:

- **VS Code or the Codex app:** open **Settings**, then **Hooks**. Find the `UserPromptSubmit` hook from `chat-bridge` and trust it.
- **Terminal:** run `codex`, type `/hooks` and press Enter, choose `UserPromptSubmit`, select the hook from `chat-bridge` and press `t`.

You see the hook listed with **Source: Plugin - chat-bridge@chat-bridge** and **Trust: Trusted**.
Codex calls it "Unnamed hook". That is normal.
The command you trust is `python3 -I ".../chat-bridge/.../hooks/on_prompt.py"`.

### Step 4. Reload

In VS Code press `Ctrl+Shift+P` (`Cmd+Shift+P` on a Mac), type **Developer: Reload Window** and press Enter.
Or start new chats. Chats that were already open do not know the plugin yet.

### Check that it works

In a Claude Code chat, send:

```
/chat-bridge:to-codex --list
```

You see your Codex chats. Nothing is moved:

```
Chat Bridge

Codex chats, newest first (id, age, title, folder):

  c722493144a8    0m  Fix the login bug  (shop)

To pick one: /chat-bridge:to-codex --into "WORDS or ID"
```

In a Codex chat, send:

```
to-claude --list
```

You see your Claude chats in the same way. If Codex answers it like a normal question instead, go back to Step 3.

## The four commands

| You are in | You send | What happens |
|---|---|---|
| Claude Code | `/chat-bridge:to-codex` | This chat goes to Codex |
| Codex | `from-claude` | What is new in Claude comes into this chat |
| Codex | `to-claude` | This chat goes to Claude Code |
| Claude Code | `/chat-bridge:from-codex` | What is new in Codex comes into this chat |

- In Claude Code, type `/chat-bridge` and pick a command from the menu. The short forms `/to-codex` and `/from-codex` work too.
- In Codex, type the words alone as the whole message, without a slash. You can also type `$to-claude` or `$from-claude` and pick it from the menu.

Each answer starts with the title **Chat Bridge**. That means the plugin answered and no AI was asked.
Above it, the app shows a line that looks like an error. It is normal:

| App | The line you see |
|---|---|
| Claude Code | `UserPromptSubmit operation blocked by hook:` |
| Codex in VS Code | `Hook blocked this message` |
| Codex in a terminal | `Blocked by hook` |

## Example: Claude hits its limit, you go on in Codex, then come back

The chat in this example is called "Fix the login bug", in the folder `/home/you/shop`.

**1. In Claude Code, send:**

```
/chat-bridge:to-codex
```

You see:

```
Chat Bridge

Moved this chat into a new Codex chat: "Fix the login bug".

Next: open that chat in Codex and send
  from-claude

Details
  Chat id:   01a28802-21bb-7a73-8dff-c722493144a8
  Hand-off:  /home/you/.claude/codex-handoffs/aaaaaaaa-2222-4333-8444-555555555555.md
  Model:     your default  (the chat is about 15K tokens)
  Terminal:  codex resume 01a28802-21bb-7a73-8dff-c722493144a8 --no-daemon -C /home/you/shop

Plugin not in Codex? Send this there instead:
  [transfer 9bcd2dc7] This chat was moved here from Claude Code. Read /home/you/.claude/codex-handoffs/aaaaaaaa-2222-4333-8444-555555555555.md first, and the rules files it lists. Tell me in a few lines where the work stands, then wait for me.
```

**2. In Codex, open the chat "Fix the login bug" and send:**

```
from-claude
```

Codex reads the notes from Claude and tells you in a few lines where the work stands.
This step is a normal message to Codex, so it uses Codex, not Claude.

**3. Work in Codex** as usual.

**4. To go back, in Codex send:**

```
to-claude
```

You see:

```
Chat Bridge

Moved 3 items (messages and commands) into the Claude chat "Fix the login bug".

Next: in VS Code, open the Claude chat history and pick "Fix the login bug".

Details
  Hand-off:  /home/you/.claude/codex-handoffs/from-codex-01a28802-21bb-7a73-8dff-c722493144a8-aaaaaaaa.md
  Terminal:  cd "/home/you/shop" && claude --resume aaaaaaaa-2222-4333-8444-555555555555
```

Open the chat in Claude Code's chat history. The Codex work is in it.

**Is that Claude chat still open?** Then you see this instead, because an open chat does not see new text:

```
Chat Bridge

Not moved yet: the Claude chat "Fix the login bug" is open right now, and an open chat does not see new text.

Next: in that chat, send
  /chat-bridge:from-codex
```

Send `/chat-bridge:from-codex` in that open Claude chat. Claude reads what was done in Codex and tells you where the work stands.

**5. Sending a command again** when nothing has changed moves nothing:

```
Chat Bridge

Nothing new: the Claude chat "Fix the login bug" already has everything from the Codex chat "Fix the login bug".
```

## Every command, written out

In Claude Code:

| Command | What it does |
|---|---|
| `/chat-bridge:to-codex` | Sends this chat to its Codex chat, or to a new one if it has none |
| `/chat-bridge:to-codex --new` | Sends it to a separate new Codex chat |
| `/chat-bridge:to-codex --new --name "login bug"` | The same, and the new chat is called "login bug" |
| `/chat-bridge:to-codex --into "login bug"` | Sends it to the existing Codex chat with "login bug" in its title |
| `/chat-bridge:to-codex --list` | Shows the Codex chats, moves nothing |
| `/chat-bridge:from-codex` | Brings what is new in this chat's Codex chat |
| `/chat-bridge:from-codex login bug` | Brings it from the Codex chat with "login bug" in its title |
| `/chat-bridge:from-codex --last` | Brings it from the newest Codex chat |
| `/chat-bridge:from-codex --list` | Shows the Codex chats, moves nothing |

In Codex:

| Command | What it does |
|---|---|
| `to-claude` | Sends this chat to its Claude chat, or to a new one if it has none |
| `to-claude --new` | Sends it to a separate new Claude chat |
| `to-claude --new --name "login bug"` | The same, and the new chat is called "login bug" |
| `to-claude --into "login bug"` | Sends it to the existing Claude chat with "login bug" in its title |
| `to-claude --list` | Shows the Claude chats, moves nothing |
| `from-claude` | Brings what is new in this chat's Claude chat |
| `from-claude login bug` | Brings it from the Claude chat with "login bug" in its title |
| `from-claude --last` | Brings it from the newest Claude chat |
| `from-claude --list` | Shows the Claude chats, moves nothing |

`login bug` stands for words from the title of your chat. The id that `--list` shows works too.
Add `--help` to any of the four commands to see this list in the app.

## Let Codex review a plan

In Claude Code, send:

```
/chat-bridge:review-plan path/to/plan.md
```

Or add what Codex should look at:

```
/chat-bridge:review-plan path/to/plan.md look at the database steps
```

Codex checks the plan against your code and lists the problems. It can read files but not change them.
This command does use AI: your Codex usage, and a little of Claude.

## Code review

This plugin has no code or pull-request review on purpose, because both apps already have one:

| Where | Command | What it reviews |
|---|---|---|
| Codex | `/review` | Your changes: against a base branch, the uncommitted ones, or one commit |
| Codex, in a terminal | `codex review --base main` | The same without opening Codex (`--uncommitted`, `--commit SHA`) |
| Claude Code | `/code-review` | The current changes, or a branch or path you name |
| Claude Code | `/security-review` | The current changes, for security problems |
| Claude Code | `/codex:review`, `/codex:adversarial-review` | Codex reviews from inside Claude, with OpenAI's own plugin |

These work on your local Git branch, so it does not matter where the code is hosted (GitHub, GitLab or elsewhere).
To review a pull or merge request, check out its branch and use `/review`, then "against a base branch".

OpenAI's plugin is installed separately:

```
claude plugin marketplace add openai/codex-plugin-cc
claude plugin install codex@openai-codex
```

## Good to know

- **Privacy.** A moved chat goes to the other company's AI as soon as you send a message there. Check that this is allowed
  for your client or project. The copies of chat text stay on your computer, in `~/.claude/codex-handoffs/`.
- **Left out of the copy in Codex:** pictures, long command output and the chats of helper agents. The notes file
  says where to find them.
- **Very long chats** may not fit in Codex. The answer then tells you to start a new Codex chat from the notes file.
- **After an app update,** try it on a small chat first. Both apps can change how they store chats.

## If something is wrong

| You see | Do this |
|---|---|
| Codex answers `to-claude` like a normal question | The hook is not trusted yet. Do Step 3, then Step 4 |
| It worked in Codex and stopped after a plugin update | Trust the hook again (Step 3), then reload the window (Step 4). Codex asks after every update |
| Claude says the hook did not run | Type `/hooks` in Claude Code and look for `chat-bridge`. Check that `python3 --version` works |
| "Codex was not found" | Set `CODEX_BIN` to the full path of the Codex program |
| "Several chats match" | Use more words of the title, or the id from `--list` |
| The moved chat is not in the chat list in VS Code | Close and open the chat list, or reload the window |

## Update

When a new version is out:

**Claude Code**, in a terminal:

```
claude plugin update chat-bridge@chat-bridge
```

Then restart Claude Code. To get updates without asking, turn on auto-update once: type `/plugin` in Claude Code,
open **Marketplaces**, choose `chat-bridge` and turn on auto-update.

**Codex**, in a terminal:

```
codex plugin marketplace upgrade chat-bridge
codex plugin add chat-bridge@chat-bridge
```

Then trust the hook again (Step 3) and reload the window (Step 4). Codex asks again after every update.

## Uninstall

```
claude plugin uninstall chat-bridge@chat-bridge
claude plugin marketplace remove chat-bridge
codex plugin remove chat-bridge@chat-bridge
codex plugin marketplace remove chat-bridge
```

## In a terminal, without opening either app

```
git clone https://github.com/karanc-wmt-web/chat-bridge.git
cd chat-bridge
bin/claude-to-codex          # pick a Claude chat, move it to Codex
bin/codex-to-claude          # pick a Codex chat, move it to Claude
bin/review-plan plan.md      # Codex reviews a plan
```

Each one has `--help`. To run them from any folder, link them once, from inside the `chat-bridge` folder:

```
for f in claude-to-codex codex-to-claude review-plan; do ln -s "$PWD/bin/$f" ~/.local/bin/$f; done
```

## Contributing

Ideas and fixes are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

MIT. See [LICENSE](LICENSE).
