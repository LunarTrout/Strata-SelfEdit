import fs from 'node:fs/promises'
import os from 'node:os'
import assert from 'node:assert/strict'
const dir=await fs.mkdtemp(os.tmpdir()+'/goal-probe-')
const src=(await fs.readFile(os.homedir()+'/.pi/agent/extensions/persistent-goal.ts','utf8')).replace(/^import .*pi-ai";/m,'const Type=new Proxy({},{get:()=>()=>({})});').replace(/const dir = .*;/,'const dir='+JSON.stringify(dir)+';')
const init=(await import('data:text/javascript;base64,'+Buffer.from(src).toString('base64'))).default
let cmd,tool,aborts=0
const hooks={}
init({on:(k,f)=>(hooks[k]??=[]).push(f),registerCommand:(k,v)=>cmd=v,registerTool:v=>tool=v,events:{on(){}}})
const ctx={sessionManager:{getSessionId:()=>'probe'},ui:{setStatus(){},notify(){}},hasUI:true,abort(){aborts++}}
await cmd.handler('set Test recovery',ctx)
const report=()=>tool.execute('',{status:'progress',evidence:'same'},null,null,ctx)
await report()
const mask=()=>hooks.before_provider_request[0]({payload:{tools:[{function:{name:'pi_goal_report',parameters:{properties:{status:{}}}}}]}},ctx)
assert.deepEqual((await mask()).tools[0].function.parameters.properties.status.enum,['complete','blocked'])
await report();await report();assert.equal(aborts,1)
await hooks.tool_result[0]({toolName:'powershell',isError:true},ctx);assert.ok(await mask())
await hooks.tool_result[0]({toolName:'powershell'},ctx);assert.equal(await mask(),undefined)
console.log('PASS report mask, repeat abort, error, recovery')
