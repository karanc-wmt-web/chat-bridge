"""Runs before every message, in both apps. It acts only when the whole message is one of this plugin's commands, and then
does the work itself: no AI call, so it works even when the usage has run out.

to-codex, to-claude      moves this chat, stops the message and shows the result
from-codex, from-claude  writes what is new to a file, lets the message through and adds one line that names the file
"""
import json, sys

data = json.load(sys.stdin)
prompt = data.get('prompt') or ''
if not any(w in prompt for w in ('to-codex', 'from-codex', 'to-claude', 'from-claude')):
    sys.exit()

import contextlib, io, os, shlex
sys.dont_write_bytecode = True  # Codex trusts the exact files of this plugin: a new cache file would need a new approval
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.realpath(__file__))), 'lib'))
import chat_bridge as cb

CODEX = 'turn_id' in data  # only Codex sends this field
SLASH = '' if CODEX else '/chat-bridge:'
USAGE = {  # full commands only: what you see here is exactly what you type
    'to-codex': '''to-codex sends this chat to Codex. It needs no AI, so it works even when your usage has run out.

  /chat-bridge:to-codex                        to its Codex chat, or to a new one
  /chat-bridge:to-codex --new                  to a separate new Codex chat
  /chat-bridge:to-codex --new --name "TITLE"   the same, with your own title
  /chat-bridge:to-codex --into "WORDS"         to the existing Codex chat with WORDS in its title
  /chat-bridge:to-codex --list                 show the Codex chats''',
    'from-codex': '''from-codex brings what is new in Codex into this chat.

  /chat-bridge:from-codex          from this chat's own Codex chat
  /chat-bridge:from-codex WORDS    from the Codex chat with WORDS in its title, or with that id
  /chat-bridge:from-codex --last   from the newest Codex chat
  /chat-bridge:from-codex --list   show the Codex chats''',
    'to-claude': '''to-claude sends this chat to Claude Code. It needs no AI, so it works even when your usage has run out.

  to-claude                        to its Claude chat, or to a new one
  to-claude --new                  to a separate new Claude chat
  to-claude --new --name "TITLE"   the same, with your own title
  to-claude --into "WORDS"         to the existing Claude chat with WORDS in its title
  to-claude --list                 show the Claude chats''',
    'from-claude': '''from-claude brings what is new in Claude Code into this chat.

  from-claude          from this chat's own Claude chat
  from-claude WORDS    from the Claude chat with WORDS in its title, or with that id
  from-claude --last   from the newest Claude chat
  from-claude --list   show the Claude chats''',
}


def stop(text):
    out = {'decision': 'block', 'reason': 'Chat Bridge\n\n' + text.strip('\n').rstrip()}  # who answered: the apps only say "blocked by hook"
    if not CODEX:
        out['hookSpecificOutput'] = {'hookEventName': 'UserPromptSubmit', 'suppressOriginalPrompt': True}
    print(json.dumps(out))
    sys.exit()


def work(what, args):
    """(did it work, what it printed)"""
    out, err, ok = io.StringIO(), io.StringIO(), True
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            cb.check_system()
            what(args)
        except SystemExit as e:
            ok = not e.code
            if isinstance(e.code, str):
                print(e.code)
        except Exception as e:  # never let the command reach the AI as a normal message
            ok = False
            print(f'It did not work: {type(e).__name__}: {e}. Nothing is lost; the chats themselves are never changed by a failed move.')
    return ok, out.getvalue().strip('\n').rstrip()  # keep the indent of a first list line


found = cb.command(prompt)
if not found or found[0] not in (('to-claude', 'from-claude') if CODEX else ('to-codex', 'from-codex')):
    sys.exit()
name, rest = found
cb.IN_APP = True
cb.LIST_HINT = f'{SLASH}{name} --list'
how = USAGE[name]
try:
    args = shlex.split(rest)
except ValueError:
    stop('A quote is not closed.\n\n' + how)
if '--help' in args or '-h' in args:
    stop(how)
other, mine = (cb.to_codex, cb.to_claude) if CODEX else (cb.to_claude, cb.to_codex)  # other: reads the other app's chats
if '--list' in args:
    ok, text = work(other, [a for a in args if not a.startswith('-')] + ['--list'])
    app = 'Claude' if CODEX else 'Codex'
    use = f'{SLASH}{name} --into "WORDS or ID"' if name.startswith('to-') else f'{SLASH}{name} WORDS or ID'
    stop(f'{app} chats, newest first (id, age, title, folder):\n\n{text}\n\nTo pick one: {use}' if ok else text)

if name.startswith('to-'):
    values = {i + 1 for i, a in enumerate(args) if a in ('--into', '--name')}
    if any(a not in ('--new', '--into', '--name') and i not in values for i, a in enumerate(args)):
        stop(f'Nothing was moved: "{rest}" is not something {name} knows.\n\n{how}\n\nWas this a normal message? Start it with another word.')
    stop(work(mine, [data['session_id']] + args)[1])

if any(a.startswith('-') and a != '--last' for a in args):
    stop(how)
ok, text = work(other, args + ['--for', data['session_id']])
if not ok:
    stop(text + ('\n\nWas this a normal message? Start it with another word.' if args else ''))
message, info = (text.splitlines() + [''])[:2]
print(json.dumps({'systemMessage': 'Chat Bridge: ' + info[:1].lower() + info[1:], 'hookSpecificOutput': {'hookEventName': 'UserPromptSubmit', 'additionalContext': message}}))
