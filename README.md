<img src="assets/icon.svg" width="64" alt="">

# Chat Bridge

Move a chat between **Claude Code** and **Codex** and keep working, even when one of them has run out of usage.

- Both directions, into a new chat or back into the same one, as often as you like.
- Each time, only the new part moves. Nothing is copied twice.
- It works even when Claude Code or Codex says "usage limit reached", meaning your plan's usage is used up for now:
  the move runs on your computer and needs no AI.

<img src="docs/images/overview.png" width="820" alt="Overview: a Claude Code chat and a Codex chat with the same name, Fix the login bug. 1 to-codex moves the chat, 2 from-claude in Codex, 3 to-claude brings the work back into the same Claude chat, 4 next time only the new part moves">

## Install

You need Claude Code and Codex, each opened once (the VS Code extensions are enough), and `python3` 3.9 or newer.
It runs on Linux, macOS and WSL, and is tested on Linux so far.

**1. Claude Code.** In a terminal:

```
claude plugin marketplace add karanc-wmt-web/chat-bridge
claude plugin install chat-bridge@chat-bridge
```

You see `✔ Successfully installed plugin: chat-bridge@chat-bridge (scope: user)`.

**2. Codex.** In a terminal:

```
codex plugin marketplace add karanc-wmt-web/chat-bridge
codex plugin add chat-bridge@chat-bridge
```

You see ``Added plugin `chat-bridge` from marketplace `chat-bridge`.``

**3. Trust the hook in Codex, once.** Codex does not run a plugin's hook until you allow it.

- VS Code or the Codex app: **Settings**, then **Hooks**. Find the `UserPromptSubmit` hook from `chat-bridge` and trust it.
- Terminal: run `codex`, type `/hooks`, choose `UserPromptSubmit`, select the hook from `chat-bridge` and press `t`.

The hook then shows **Trust: Trusted**. Codex calls it "Unnamed hook"; that is normal.

**4. Reload.** In VS Code press `Ctrl+Shift+P` (`Cmd+Shift+P` on a Mac) and run **Developer: Reload Window**. Or start new chats.

**Check:** send `/chat-bridge:to-codex --list` in Claude Code. You see your Codex chats, and nothing moves:

```
Chat Bridge

Codex chats, newest first (id, age, title, folder):

  c722493144a8    0m  Fix the login bug  (shop)

To pick one: /chat-bridge:to-codex --into "WORDS or ID"
```

In Codex, `to-claude --list` shows your Claude chats the same way. If Codex answers it like a normal question, do step 3 again.

## Use it

| You are in | Send | What happens |
|---|---|---|
| Claude Code | `/chat-bridge:to-codex` | This chat goes to Codex |
| Codex | `from-claude` | What is new in Claude comes into this chat |
| Codex | `to-claude` | This chat goes back to Claude Code |
| Claude Code | `/chat-bridge:from-codex` | What is new in Codex comes into this chat |

- In Codex, send the words alone, without a slash. Or type `$to-claude` and pick it from the menu.
- Each answer starts with **Chat Bridge**: the plugin answered, and no AI was used.
- Above it the app shows a line that looks like an error. It is normal: `UserPromptSubmit operation blocked by hook:` in
  Claude Code, `Hook blocked this message` in Codex in VS Code, `Blocked by hook` in the Codex terminal.

## Step by step: Claude's usage runs out, you go on in Codex, and come back

The chat is called "Fix the login bug". The pictures are illustrations: every Chat Bridge answer in them is copied from a
real run, and the chat messages around them are examples.

**1. Claude's usage runs out. In Claude Code, send `/chat-bridge:to-codex`.**

<img src="docs/images/step1.png" width="820" alt="Claude Code chat Fix the login bug: the usage is used up, the user sends /chat-bridge:to-codex, and Chat Bridge answers that the chat moved into a new Codex chat with the same name">

<details><summary>The whole answer as text</summary>

```
Chat Bridge

Moved this chat into a new Codex chat: "Fix the login bug".

Next: open that chat in Codex and send
  from-claude

Details
  Chat id:   01a2880e-4c43-7fa2-a6cb-c7c9ccf59b18
  Hand-off:  /home/you/.claude/codex-handoffs/bbbbbbbb-2222-4333-8444-555555555555.md
  Model:     your default  (the chat is about 15K tokens)
  Terminal:  codex resume 01a2880e-4c43-7fa2-a6cb-c7c9ccf59b18 --no-daemon -C /home/you/shop

Plugin not in Codex? Send this there instead:
  [transfer 9bcd2dc7] This chat was moved here from Claude Code. Read /home/you/.claude/codex-handoffs/bbbbbbbb-2222-4333-8444-555555555555.md first, and the rules files it lists. Tell me in a few lines where the work stands, then wait for me.
```

</details>

**2. In Codex, open the chat with the same name and send `from-claude`.** The Claude messages are already there. Codex reads
the notes from Claude and says where the work stands. This is a normal message to Codex, so it uses Codex, not Claude.

<img src="docs/images/step2.png" width="820" alt="Codex chat Fix the login bug with the Claude messages already in it; the user sends from-claude and Codex says where the work stands">

**3. Work in Codex. When you are done, or Codex's usage runs out, send `to-claude`.**

<img src="docs/images/step3.png" width="820" alt="Codex chat: after adding a test, the user sends to-claude and Chat Bridge answers that 3 items moved into the Claude chat Fix the login bug">

<details><summary>The whole answer as text</summary>

```
Chat Bridge

Moved 3 items (messages and commands) into the Claude chat "Fix the login bug".

Next: in VS Code, open the Claude chat history and pick "Fix the login bug".

Details
  Hand-off:  /home/you/.claude/codex-handoffs/from-codex-01a2880e-4c43-7fa2-a6cb-c7c9ccf59b18-bbbbbbbb.md
  Terminal:  cd "/home/you/shop" && claude --resume bbbbbbbb-2222-4333-8444-555555555555
```

</details>

**4. In Claude Code, open "Fix the login bug" from the chat history.** It is the same chat, with the Codex work at the end.

<img src="docs/images/step4.png" width="820" alt="The same Claude Code chat: the earlier messages, then a note Moved from Codex and the Codex messages, then the user goes on in Claude">

Was that Claude chat still open? Then step 3 answers `Not moved yet: the Claude chat "Fix the login bug" is open right now`,
because an open chat does not see new text. Send `/chat-bridge:from-codex` in that open chat instead.

**5. Next time Claude's usage runs out, send `/chat-bridge:to-codex` again.** Only the new work goes, into the same Codex chat. Send `from-claude` there.

<img src="docs/images/step5.png" width="820" alt="Claude Code sends /chat-bridge:to-codex again and Chat Bridge moves only the new work (2 messages) into the same Codex chat; in Codex, from-claude brings only the new part">

If nothing changed since the last move, the answer is `Nothing new` and nothing moves.

### Chat names

| You send | It goes into | Name |
|---|---|---|
| `/chat-bridge:to-codex` the first time | A new Codex chat | The same as the Claude chat |
| `to-claude`, or `/chat-bridge:to-codex` again | The same partner chat as before | Unchanged |
| `to-claude --new` | A separate new Claude chat | "Fix the login bug (from Codex)" |
| `--new --name "Login tests"` (either app) | A separate new chat | "Login tests" |

Each chat remembers its partner. A chat that started in Codex goes to a new Claude chat called "TITLE (from Codex)" the
first time, and to that same chat after.

## All commands

| What it does | In Claude Code | In Codex |
|---|---|---|
| Send this chat to its partner chat, or to a new one | `/chat-bridge:to-codex` | `to-claude` |
| Send it to a separate new chat | `/chat-bridge:to-codex --new` | `to-claude --new` |
| The same, with your own title | `/chat-bridge:to-codex --new --name "login bug"` | `to-claude --new --name "login bug"` |
| Send it into the existing chat with these words in its title | `/chat-bridge:to-codex --into "login bug"` | `to-claude --into "login bug"` |
| Show the other app's chats, move nothing | `/chat-bridge:to-codex --list` | `to-claude --list` |
| Bring what is new from the partner chat | `/chat-bridge:from-codex` | `from-claude` |
| Bring it from the chat with these words in its title | `/chat-bridge:from-codex login bug` | `from-claude login bug` |
| Bring it from the newest chat | `/chat-bridge:from-codex --last` | `from-claude --last` |

`login bug` stands for words from a chat title; the id that `--list` shows works too. Add `--help` to any command to see
this list in the app. In Claude Code, the short forms `/to-codex` and `/from-codex` work too.

## If something is wrong

| You see | Do this |
|---|---|
| Codex answers `to-claude` like a normal question | The hook is not trusted yet: do install steps 3 and 4 |
| It worked in Codex and stopped after a plugin update | Trust the hook again and reload the window. Codex asks after every update |
| Claude says the hook did not run | Type `/hooks` in Claude Code and look for `chat-bridge`. Check that `python3 --version` works |
| "Codex was not found" | Set `CODEX_BIN` to the full path of the Codex program |
| "Several chats match" | Use more words of the title, or the id from `--list` |
| The moved chat is not in the VS Code chat list | Close and open the chat list, or reload the window |

## Good to know

- **Privacy.** A moved chat goes to the other company's AI as soon as you send a message there. Check that this is allowed
  for your client or project. Copies of chat text stay on your computer, in `~/.claude/codex-handoffs/`.
- **How it moves.** Claude to Codex uses Codex's own import, plus a notes file that `from-claude` makes Codex read. Codex to
  Claude adds the messages and commands at the end of the Claude chat, after a note that starts with `[Moved from Codex]`.
  A bookmark for each pair of chats makes sure nothing moves twice.
- **Left out of the copy:** pictures, long command output and the chats of helper agents. The notes file says where they are.
- **Very long chats** may not fit in Codex. The answer then tells you to start a new Codex chat from the notes file.
- **After an app update,** try it on a small chat first. Both apps can change how they store chats.

## Extra: Codex reviews a plan

In Claude Code, send `/chat-bridge:review-plan path/to/plan.md`, optionally followed by what to look at, for example
`/chat-bridge:review-plan plan.md look at the database steps`. Codex checks the plan against your code and lists the
problems. It can read files but not change them. This command does use AI: your Codex usage, and a little of Claude.

For code review, use what the apps already have. It works on your local branch, wherever the code is hosted:

| Where | Command |
|---|---|
| Codex | `/review` (against a base branch, the uncommitted changes, or one commit) |
| Codex, in a terminal | `codex review --base main` |
| Claude Code | `/code-review`, `/security-review` |
| Claude Code, with OpenAI's plugin | `/codex:review`, `/codex:adversarial-review` |

OpenAI's plugin: `claude plugin marketplace add openai/codex-plugin-cc`, then `claude plugin install codex@openai-codex`.

## Update and uninstall

**Update.** Claude Code: run `claude plugin update chat-bridge@chat-bridge`, then restart Claude Code. For automatic
updates: `/plugin`, then **Marketplaces**, then `chat-bridge`, then turn on auto-update. Codex:

```
codex plugin marketplace upgrade chat-bridge
codex plugin add chat-bridge@chat-bridge
```

Then trust the hook again and reload the window. Codex asks again after every update.

**Uninstall.**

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

Each one has `--help`. To run them from any folder, link them once, from inside `chat-bridge`:
`for f in claude-to-codex codex-to-claude review-plan; do ln -s "$PWD/bin/$f" ~/.local/bin/$f; done`

## Contributing and license

Ideas and fixes are welcome: see [CONTRIBUTING.md](CONTRIBUTING.md). MIT license: see [LICENSE](LICENSE).
