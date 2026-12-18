"""Round trips between Claude chats and Codex chats, in a throwaway home. Every message has a unique word.

Run: python3 tests/round_trip.py    Needs Codex on this computer. No AI call, no login, no real chat is touched.
Part 1 uses the terminal commands, part 2 the hook, the way each app calls it.
"""
import json,os,subprocess,glob,uuid,shutil,re,sys
H='/tmp/chat-bridge-test-home'; shutil.rmtree(H,ignore_errors=True)
for d in('.claude/projects/-tmp-demo','.claude/sessions','.codex','demo'): os.makedirs(f'{H}/{d}')
ROOT=os.path.dirname(os.path.dirname(os.path.realpath(__file__))); sys.dont_write_bytecode=True; sys.path.insert(0,ROOT+'/lib')
import chat_bridge
EXT=sorted(glob.glob(os.path.expanduser('~/.vscode/extensions/openai.chatgpt-*/bin/*/codex')),key=os.path.getmtime)  # a launcher script would look in the throwaway home
env=dict(HOME=H,CODEX_HOME=H+'/.codex',CODEX_BIN=os.environ.get('CODEX_BIN') or (EXT[-1:] or [chat_bridge.codex_bin()])[0],PATH=os.environ['PATH'],LANG='C.UTF-8')  # nothing else: CLAUDE_CONFIG_DIR would lead to real chats
def run(*a):
    r=subprocess.run([ROOT+'/bin/'+a[0],*a[1:]],env=env,stdin=subprocess.DEVNULL,capture_output=True,text=True,timeout=120)
    return r.stdout+r.stderr
def J(p): return [json.loads(l) for l in open(p) if l.strip()]
def claude(path,*msgs,tool=None,result=None):
    sid=os.path.basename(path)[:-6]; par=None
    if os.path.exists(path):
        for d in J(path): par=d.get('uuid') or par
    with open(path,'a') as f:
        def w(t,m):
            nonlocal par
            u=str(uuid.uuid4()); f.write(json.dumps({'parentUuid':par,'isSidechain':False,'type':t,'message':m,'uuid':u,'timestamp':'2026-12-16T01:00:00.000Z','cwd':H+'/demo','sessionId':sid,'version':'2.1.350','userType':'external'})+'\n'); par=u
        for q,a in msgs:
            w('user',{'role':'user','content':q})
            if tool: w('assistant',{'role':'assistant','id':'m','type':'message','model':'x','content':[{'type':'tool_use','id':'t1','name':'Bash','input':{'command':tool}}]}); w('user',{'role':'user','content':[{'type':'tool_result','tool_use_id':'t1','content':result or 'out-'+tool}]})
            w('assistant',{'role':'assistant','id':'m','type':'message','model':'x','content':[{'type':'text','text':a}]})
def codex(path,*msgs,reads=None):
    with open(path,'a') as f:
        w=lambda t,p:f.write(json.dumps({'timestamp':'2026-12-16T08:00:00.000Z','type':t,'payload':p})+'\n')
        for q,a in msgs:
            w('turn_context',{'cwd':H+'/demo','approval_policy':'on-request','sandbox_policy':{'type':'read-only'},'model':'m','summary':'auto'})
            w('event_msg',{'type':'user_message','message':q}); w('response_item',{'type':'message','role':'user','content':[{'type':'input_text','text':q}]})
            if reads: w('response_item',{'type':'custom_tool_call','call_id':'r','name':'exec','input':'cat '+reads}); w('response_item',{'type':'custom_tool_call_output','call_id':'r','output':[{'type':'input_text','text':open(reads).read()}]})
            w('response_item',{'type':'message','role':'assistant','content':[{'type':'output_text','text':a}]})
def threads(): return sorted(glob.glob(H+'/.codex/sessions/*/*/*/*.jsonl'),key=os.path.getmtime)
def words(t): t=t.replace('\\n',' '); return sorted(set(re.findall(r'\b[CX]\d+[qa]\b',t)))
def added(path,n): return words(' '.join(json.dumps(d) for d in J(path)[n:] if '[Moved from Codex]' not in json.dumps(d)))
def paste(out):
    m=re.search(r'in that Codex chat:\n\s+(.*)',out); return m and m.group(1).strip()
ok=True
def check(name,got,want):
    global ok; good=got==want; ok&=good; print('PASS' if good else 'FAIL',name,'' if good else f'\n     got  {got}\n     want {want}')
PK=lambda sid:f'{H}/.claude/codex-handoffs/{sid}.md'
def pack(sid):
    t=open(PK(sid)).read(); i=t.find('## New in Claude'); j=t.find("## Claude's last"); return words(t[i:j]) if i>=0 else []
# --- A: chat born in Claude
sid='11111111-2222-4333-8444-555555555555'; S=f'{H}/.claude/projects/-tmp-demo/{sid}.jsonl'
claude(S,('C1q','C1a')); out=run('claude-to-codex',sid); T=(threads() or sys.exit('could not start: '+out))[0]; tid=T[-42:-6]
codex(T,(paste(out) or 'x','X0a'),reads=PK(sid)); codex(T,('X1q','X1a'))
claude(S,('C2q','C2a'),tool='C2cmd')                       # Claude ALSO worked meanwhile
n=len(J(S)); run('codex-to-claude',tid,'--back'); check('1 Codex work comes back once',added(S,n),['X0a','X1a','X1q'])
n=len(J(S)); run('codex-to-claude',tid,'--back'); check('2 second run adds nothing',added(S,n),[])
claude(S,('C3q','C3a')); out=run('claude-to-codex',sid)
check('3 Codex gets all new Claude work, not its own back',pack(sid),['C2a','C2q','C3a','C3q'])
check('3b command run by Claude is included','C2cmd' in open(PK(sid)).read(),True)
out=run('claude-to-codex',sid); check('4 not sent yet: still offered, nothing lost',pack(sid),['C2a','C2q','C3a','C3q'])
codex(T,(paste(out) or 'x','X2a'),reads=PK(sid)); claude(S,('C4q','C4a')); run('claude-to-codex',sid)
check('5 after it was sent: only newer work',pack(sid),['C4a','C4q'])
n=len(J(S)); run('codex-to-claude',tid,'--back'); check('6 Claude work does not echo back from Codex',added(S,n),['X2a'])
check('7 still one Codex chat',len(threads()),1)
# --- B: chat born in Codex
B=f'{H}/.codex/sessions/2026/12/16'; nid='01a27fff-0000-7000-8000-000000000001'; N=f'{B}/rollout-2026-12-16T13-00-00-{nid}.jsonl'
os.makedirs(B,exist_ok=True); head=J(T)[0]; head['payload'].update(id=nid,session_id=nid); open(N,'w').write(json.dumps(head)+'\n'); codex(N,('X5q','X5a'))
out=run('codex-to-claude',nid,'--new'); m=re.search(r'--resume ([0-9a-f-]{36})',out)
if not m: print('FAIL B could not start:',out[:300]); sys.exit(1)
s2=m.group(1); S2=glob.glob(f'{H}/.claude/projects/*/{s2}.jsonl')[0]
claude(S2,('C6q','C6a')); out=run('claude-to-codex',s2)
check('8 goes back to the Codex chat it came from',nid in out and len(threads())==2,True); check('9 with only the Claude work',pack(s2),['C6a','C6q'])
codex(N,(paste(out) or 'x','X6a'),('X7q','X7a'),reads=PK(s2)); n=len(J(S2)); run('codex-to-claude',nid,'--back'); check('10 and back again, only new Codex work',added(S2,n),['X6a','X7a','X7q'])
# --- C: target Claude chat is open
p=subprocess.Popen(['sleep','60']); json.dump({'pid':p.pid,'sessionId':s2},open(f'{H}/.claude/sessions/{p.pid}.json','w'))
codex(N,('X8q','X8a')); n=len(J(S2)); out=run('codex-to-claude',nid,'--back'); check('11 open chat is not touched',added(S2,n),[])
msg=re.search(r'send this message in it:\s+(.*)',out); p.kill(); p.wait()
claude(S2,(msg.group(1).strip() if msg else 'x','C9a')); n=len(J(S2)); run('codex-to-claude',nid,'--back'); check('12 pasted message counts as delivered',added(S2,n),[])
codex(N,('X10q','X10a')); n=len(J(S2)); run('codex-to-claude',nid,'--back'); check('13 later work still arrives',added(S2,n),['X10a','X10q'])
# --- D: other cases
o='99999999-2222-4333-8444-555555555555'; O=f'{H}/.claude/projects/-tmp-demo/{o}.jsonl'; claude(O,('C20q','C20a')); n=len(J(O)); run('codex-to-claude',nid,'--into',o)
w=added(O,n); check('15 into another chat: whole Codex chat',[x in w for x in('X5q','X5a','X7q','X10a')],[True]*4)
n=len(J(O)); codex(N,('X21q','X21a')); run('codex-to-claude',nid,'--into',o); check('16 same again: only new work',added(O,n),['X21a','X21q'])
out=run('claude-to-codex',sid,'--new'); check('17 separate copy on request',len(threads()),3); t3=re.search(r'Chat id:\s+(\S+)',out).group(1); T3=[x for x in threads() if t3 in x][0]
codex(T3,('X22q','X22a')); n=len(J(S)); run('codex-to-claude',t3,'--back'); check('18 separate copy returns to its Claude chat',added(S,n),['X22a','X22q'])
open(S,'a').write(json.dumps({'type':'attachment','uuid':str(uuid.uuid4()),'parentUuid':None,'attachment':{'type':'queued_command','prompt':[{'type':'text','text':'C23q'}],'origin':{'kind':'human'}}})+'\n'); run('claude-to-codex',sid)
check('19 message sent mid-work is included','C23q' in open(PK(sid)).read(),True)
codex(N,('<image name=1></image> X24q','X24a')); n=len(J(O)); run('codex-to-claude',nid,'--into',o); check('20 message with a picture kept',added(O,n),['X24a','X24q'])
with open(N,'a') as f:  # the VS Code panel stores open tabs as a tool result with no call: context, not Codex's work
    for p_ in ({'type':'function_call_output','id':'fco_1','name':'ide_context','namespace':'agent','output':'# Context from my IDE setup:\n\n## Open tabs:\n- X26q.md'},
               {'type':'message','role':'user','content':[{'type':'input_text','text':'X25q'}]},{'type':'function_call','call_id':'c25','name':'exec_command','arguments':'{"cmd":"ls"}'},
               {'type':'function_call_output','call_id':'c25','output':'X27a'},{'type':'message','role':'assistant','content':[{'type':'output_text','text':'X25a'}]}):
        f.write(json.dumps({'timestamp':'2026-12-16T08:00:00.000Z','type':'response_item','payload':p_})+'\n')
n=len(J(O)); run('codex-to-claude',nid,'--into',o); check('20b panel context left out, real tool result kept',added(O,n),['X25a','X25q','X27a'])
check('21 no temp files left',len(glob.glob(f'{H}/.claude/projects/-tmp-demo/*')),2)
# --- E: copied before bookmarks existed; same long VS Code text before several messages; a repeated short line
TAG='<ide_opened_file>The user opened the file /home/someone/a/very/long/path/that/is/longer/than/one/hundred/characters/in/total/manifest.json in the IDE.</ide_opened_file>'
e='77777777-2222-4333-8444-555555555555'; E_=f'{H}/.claude/projects/-tmp-demo/{e}.jsonl'
claude(E_,(TAG+' C30q','C30a'),('[Request interrupted by user]','C31a')); run('claude-to-codex',e); T4=threads()[-1]; codex(T4,('X30q','X30a')); os.unlink(f'{H}/.claude/codex-handoffs/returned.json')
claude(E_,(TAG+' C32q','C32a'),('[Request interrupted by user]','C33a'),(TAG+' C34q','C34a')); run('claude-to-codex',e)
check('22 old copy: no message skipped',pack(e),['C32a','C32q','C33a','C34a','C34q'])
ids=set(); bad=0
for d in J(S)+J(S2)+J(O):
    if d.get('uuid') and d.get('type')!='attachment': bad+=bool(d['parentUuid'] and d['parentUuid'] not in ids); ids.add(d['uuid'])
check('14 chat history chain intact',bad,0)

# ================ part 2: the hook
def hook(app,chat,prompt,raw=False):
    """What the hook answers when this is typed in this chat. app: 'claude' or 'codex'."""
    d={'session_id':chat,'transcript_path':'x','cwd':H+'/demo','hook_event_name':'UserPromptSubmit','prompt':prompt}
    if app=='codex': d['turn_id']='t'
    p=subprocess.run(['python3','-I',ROOT+'/hooks/on_prompt.py'],input=json.dumps(d),env=env,capture_output=True,text=True,timeout=120)
    if raw: return p.stdout
    assert not p.stderr,p.stderr
    return json.loads(p.stdout) if p.stdout else {}
def context(o): return (o.get('hookSpecificOutput') or {}).get('additionalContext','')
def claude_gets(path,typed,o,reply):
    """Claude Code stores a typed command and the hook's extra line like this (seen in 2.1.348)."""
    name,_,args=typed.partition(' '); claude(path,(f'<command-message>{name[1:]}</command-message>\n<command-name>{name}</command-name>\n<command-args>{args}</command-args>',reply),tool='cat '+file_in(context(o)),result=open(file_in(context(o))).read())
    with open(path,'a') as f: f.write(json.dumps({'type':'attachment','uuid':str(uuid.uuid4()),'parentUuid':None,'attachment':{'type':'hook_additional_context','content':[context(o)],'hookName':'UserPromptSubmit','hookEvent':'UserPromptSubmit'}})+'\n')
def codex_gets(path,typed,o,reply):
    """Codex stores the hook's extra line as a developer message (seen in 0.178)."""
    codex(path,(typed,reply))
    with open(path,'a') as f: f.write(json.dumps({'timestamp':'2026-12-16T08:00:00.000Z','type':'response_item','payload':{'type':'message','role':'developer','content':[{'type':'input_text','text':context(o)}]}})+'\n')
def file_in(text): return re.search(r'Read (\S+\.md)',text).group(1)
def part_in(text):
    t=open(file_in(text)).read(); i=t.find('## New in Claude'); return words(t[i:t.find("## Claude's last")] if i>=0 else t[t.find('\n**'):])  # the title line can hold a word too
IDE='<ide_opened_file>The user opened the file /a/b.md in the IDE. This may or may not be related to the current task.</ide_opened_file>\n'
# --- F: from Claude to Codex and back, only with in-app commands
f='aaaaaaaa-2222-4333-8444-555555555555'; F=f'{H}/.claude/projects/-tmp-demo/{f}.jsonl'; claude(F,('C40q','C40a'))
before={os.path.basename(x) for x in threads()}; o=hook('claude',f,IDE+'/chat-bridge:to-codex'); NT=[x for x in threads() if os.path.basename(x) not in before]
check('30 to-codex makes a new Codex chat, message stopped',(o.get('decision'),len(NT)),('block',1)); T=NT[0]; t=T[-42:-6]
check('31 the answer names the next step','from-claude' in o['reason'] and t in o['reason'],True)
o=hook('codex',t,'from-claude'); check('32 first from-claude: go on, read the hand-off file',('decision' in o,'moved here from Claude Code' in context(o),os.path.exists(file_in(context(o)))),(False,True,True))
codex_gets(T,'from-claude',o,'X40a'); o=hook('codex',t,'from-claude'); check('33 second one: nothing new',(o.get('decision'),'othing new' in o.get('reason','')),('block',True))
codex(T,('X41q','X41a')); n=len(J(F)); o=hook('codex',t,'to-claude'); check('34 to-claude writes into the Claude chat it came from',(o['decision'],added(F,n)),('block',['X40a','X41a','X41q']))
claude(F,('C42q','C42a')); hook('claude',f,'/chat-bridge:to-codex'); o=hook('codex',t,'from-claude'); check('35 existing Codex chat gets only the new part',part_in(context(o)),['C42a','C42q']); codex_gets(T,'from-claude',o,'X42a')
check('36 still the same Codex chat',len([x for x in threads() if os.path.basename(x) not in before]),1)
p=subprocess.Popen(['sleep','60']); json.dump({'pid':p.pid,'sessionId':f},open(f'{H}/.claude/sessions/{p.pid}.json','w'))
codex(T,('X43q','X43a')); n=len(J(F)); o=hook('codex',t,'to-claude'); check('37 open Claude chat: not touched, says what to type',(added(F,n),'/chat-bridge:from-codex' in o['reason']),([],True))
o=hook('claude',f,'/chat-bridge:from-codex'); check('38 from-codex in the open chat brings it',part_in(context(o)),['X42a','X43a','X43q']); 
claude(F,('C45q','C45a'),tool='some command',result=context(o)); o=hook('claude',f,'/chat-bridge:from-codex'); check('38b a code seen only in a tool result is not a delivery',part_in(context(o)),['X42a','X43a','X43q']); claude_gets(F,'/chat-bridge:from-codex',o,'C43a')
o=hook('claude',f,'/chat-bridge:from-codex'); check('39 again: nothing new',(o.get('decision'),'othing new' in o.get('reason','')),('block',True)); p.kill(); p.wait()
claude(F,('C44q','C44a')); o=hook('codex',t,'from-claude'); check('40 typed commands and Codex text do not travel back',part_in(context(o)),['C43a','C44a','C44q','C45a','C45q'])
check('41 neither does the command itself','chat-bridge:from-codex' in open(file_in(context(o))).read(),False)
# --- G: chats that never met
g='bbbbbbbb-2222-4333-8444-555555555555'; G=f'{H}/.claude/projects/-tmp-demo/{g}.jsonl'; claude(G,('C50q yes','C50a'),('continue','C51a')); gid='01a27fff-0000-7000-8000-000000000002'; GX=f'{B}/rollout-2026-12-16T14-00-00-{gid}.jsonl'
head['payload'].update(id=gid,session_id=gid); open(GX,'w').write(json.dumps(head)+'\n'); codex(GX,('continue','X50a'),('X51q','X51a')); n=len(threads())
o=hook('claude',g,f'/chat-bridge:to-codex --into {gid}'); check('42 into another existing Codex chat',(len(threads()),gid in o['reason']),(n,True))
o=hook('codex',gid,'from-claude'); check('43 it gets the whole Claude chat',part_in(context(o)),['C50a','C50q','C51a'])
o=hook('claude',g,'/chat-bridge:from-codex'); check('44 and the Claude chat the whole Codex chat',part_in(context(o)),['X50a','X51a','X51q'])
h='cccccccc-2222-4333-8444-555555555555'; o=hook('claude',h,f'/chat-bridge:from-codex {gid[-12:]}'); check('45 first message of a brand-new Claude chat',part_in(context(o)),['X50a','X51a','X51q'])
k='01a27fff-0000-7000-8000-000000000003'; o=hook('codex',k,f'from-claude {g[:8]}'); check('46 first message of a brand-new Codex chat',part_in(context(o)),['C50a','C50q','C51a'])
n=len(glob.glob(H+'/.claude/projects/*/*.jsonl')); o=hook('codex',gid,'to-claude --new --name "My title"'); check('47 new Claude chat with a name',(len(glob.glob(H+'/.claude/projects/*/*.jsonl')),'"My title"' in o['reason']),(n+1,True))
o=hook('claude',h.replace('c','d'),'/chat-bridge:from-codex'); check('48 no partner yet: asks, lists, moves nothing',(o['decision'],'no Codex chat yet' in o['reason']),('block',True))
# --- H: everything that is not a command passes untouched
for n_,(app,txt) in enumerate([('claude','how does /chat-bridge:to-codex work?'),('claude','to-codex\nand then something else'),('codex','please run to-claude now'),('claude','to-claude'),('codex','/to-codex'),('codex','hello')]):
    check(f'49.{n_} normal message passes: {txt[:30]!r}',hook(app,f if app=='claude' else t,txt,raw=True),'')
n=len(threads()); o=hook('claude',f,'to-codex is broken, why?'); check('50 looks like a command but is not: nothing moved',(o['decision'],'Nothing was moved' in o['reason'],len(threads())),('block',True,n))
check('51 --list and --help answer without moving',[hook('claude',f,'/chat-bridge:to-codex '+x)['decision'] for x in('--list','--help')]+[len(threads())],['block','block',n])
o=hook('claude','eeeeeeee-2222-4333-8444-555555555555','/chat-bridge:to-codex'); check('54 a chat with no messages yet: says so, moves nothing',(o['reason'].startswith('Chat Bridge\n'),'no messages yet' in o['reason'],len(threads())),(True,True,n))
o=hook('codex',t,'to-claude --list'); rows=o['reason'].split('\n\n')[2].split('\n')
check('55 chat list: header, every row indented the same, the command to pick one',('Claude chats, newest first' in o['reason'],{r[:2] for r in rows},'to-claude --into' in o['reason']),(True,{'  '},True))
o=hook('codex',t,'$chat-bridge:to-claude --list'); check('57 a skill picked from the Codex menu is answered too',(o.get('decision'),'Claude chats, newest first' in o.get('reason','')),('block',True))
check('58 Codex menu skills exist, with a description',[bool(re.search(r'(?m)^description: \S',open(f'{ROOT}/codex-skills/{x}/SKILL.md').read())) for x in('to-claude','from-claude')],[True,True])
o=hook('codex',t,'from-claude nosuchwords'); check('56 no match names the full list command','from-claude --list shows them' in o['reason'],True)
import threading
ts=[threading.Thread(target=lambda i=i:subprocess.run([sys.executable,'-c',f"import sys;sys.dont_write_bytecode=True;sys.path.insert(0,{ROOT+'/lib'!r});import chat_bridge as c\nfor j in range(20): c.remember('t:{i}:'+str(j),1)"],env=env)) for i in range(6)]; [x.start() for x in ts]; [x.join() for x in ts]
check('52 many writers at once lose no bookmark',sum(x.startswith('t:') for x in json.load(open(H+'/.claude/codex-handoffs/returned.json'))),120)
check('53 no cache files in the plugin (Codex would ask for approval again)',glob.glob(ROOT+'/**/__pycache__',recursive=True),[])
print('ALL PASS' if ok else 'SOME FAILED'); sys.exit(not ok)
