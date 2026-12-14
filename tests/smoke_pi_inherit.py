"""Exercise real publication routing and Pi header code using only a temporary profile."""
import hashlib,os,shutil,sys,tempfile,json,subprocess
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from research_gate import bind_active_editor
def write(p,x):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(x))
with tempfile.TemporaryDirectory() as tmp:
    home=Path(tmp)
    agent=home/'.pi/agent'
    trial='a'*24
    leader=dict(submission_id=trial,trial_runtime='b'*64,adapter_id='c'*24)
    def key(name):return hashlib.sha256(name.encode()).hexdigest()
    for name in ['mine','other','paused','ordinary']:
        write(agent/'goals'/(key(name)+'.json'),dict(status='paused' if name=='paused' else 'active',selfEditCycle=name!='ordinary',trials=[trial] if name!='other' else []))
    url='http://127.0.0.1:8083'
    assert bind_active_editor(agent,leader,'http://other','qwen',write)==[]
    assert bind_active_editor(agent,leader,url,'qwen',write)==[key('mine')]
    write(home/'Desktop/StrataPortable/SelfEditMCP/leader.json',leader)
    source=(Path.home()/'.pi/agent/extensions/selfedit-binding.ts').read_text(encoding="utf-8-sig")
    source=source.replace('homedir()',json.dumps(str(home)))
    (home/'binding.mjs').write_text(source)
    (home/'test.mjs').write_text("""
import binding from './binding.mjs'
import assert from 'node:assert/strict'
const hooks={}
binding({on:(k,f)=>hooks[k]=f})
const ctx={hasUI:true,model:{baseUrl:'http://127.0.0.1:8083/v1',id:'qwen'},sessionManager:{getSessionId:()=> 'mine'},ui:{setStatus(){}}}
let runtime='b'.repeat(64)
globalThis.fetch=async()=>({ok:true,json:async()=>({trial_runtime:runtime})})
const call=async()=>{const event={headers:{}}; await hooks.before_provider_headers(event,ctx);return event.headers['X-Strata-Adapter']}
assert.equal(await call(),'c'.repeat(24))
runtime='other'
assert.equal(await call(),'off')
ctx.sessionManager.getSessionId=()=> 'other'
assert.equal(await call(),undefined)
""")
    # node is not on PATH here: it ships inside the Hermes app, so resolve it like bin/node.cmd does.
    node = os.environ.get("STRATA_NODE") or shutil.which("node.exe") \
        or next((str(p) for p in sorted((Path(os.environ.get("LOCALAPPDATA",""))/"hermes/tools").glob("node-*/node.exe"))), None)
    if not node:
        raise SystemExit("No node executable found; set STRATA_NODE.")
    subprocess.run([node,str(home/'test.mjs')],check=True)
    print("PASS matching accepted trial -> only subscribed Pi session -> next request; mismatch falls back to bare")
