"""Reconstruct matched pre-action probes, never include the action or grade. CLI collect TRIAL SETUP TOKENIZER."""
import json,sys,time,hashlib
from pathlib import Path
import numpy as np
import contrast_cycle as c,layer_scan as ls
from tools.mk_tokens import load_tokenizer
g=c.g
def branch(folder,row,tok,target_path=None):
    leg=g.load(folder/(row['case']+'.base.json'))
    session=Path(leg['pi_session']).resolve()
    if not session.is_relative_to((g.ROOT/'pi-trials/runs').resolve()):raise ValueError('Outside trial sessions')
    context=[row['input']['task']]
    for msg in row['input'].get('resume_messages',[]):
        if msg['role']=='toolResult':context.extend(x['text'] for x in msg['content'] if x['type']=='text')
    for line in session.read_text(encoding='utf8').splitlines():
        m=json.loads(line).get('message',{})
        if m.get('role')=='toolResult':
            context.extend(x['text'] for x in m['content'] if x['type']=='text')
        if m.get('role')!='assistant':continue
        if target_path:
            calls=[b.get('arguments',{}) for b in m['content'] if b['type']=='toolCall']
            if not any(a.get('op')=='write' and a.get('path')==target_path for a in calls):
                context.extend(b['arguments']['content'] for b in m['content'] if b['type']=='toolCall' and isinstance(b.get('arguments',{}).get('content'),str))
                continue
        if any(b.get('arguments',{}).get('op') in ('read','list') for b in m['content'] if b['type']=='toolCall'):continue
        reason=''
        for block in m['content']:
            if block['type']=='thinking':reason+=block['thinking']
            if block['type'] in ('toolCall','text'):
                if block.get('arguments',{}).get('op')=='read':break
                if not reason.strip():break
                # Special tokens must be tokenized as specials: encoding <|im_start|>/<think> as plain text
                # produces a sequence the model never saw, so the reconstructed state is not its own.
                prefix='\n'.join(context)+'\n'+reason.strip()
                tokens=tok.encode(prefix,parse_special=True)
                # Keep the inspected position fixed. Causal suffix fills the GPU
                # prefill tile, avoiding short-tail kernels. No label in suffix.
                n=len(tokens)
                end=((n+4095)//4096)*4096
                if end>=8192:
                    # Truncating silently would compare a different prefix; say so instead.
                    raise ValueError('Pre-action state beyond the 8192-token diagnostic window')
                if n>end:raise ValueError('Pre-action state beyond diagnostic window')
                return tokens+[tok.encode('\n')[0]]*(end+1-n),n-1
    raise ValueError('No supported action')
def collect(tid,setup,tokenizer):
    import msvcrt
    folder,_=c.iteration.trial(tid)
    with (folder/'preaction.lock').open('a+b') as lock:
        lock.seek(0)
        try:msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
        except OSError:raise ValueError('This trial is already being collected. Check discover.')
        return _collect(tid,setup,tokenizer)

def _collect(tid,setup,tokenizer):
    parent=g.load(g.ROOT/'leader.json')
    folder,s=c.iteration.trial(tid)
    if s.get('target_parent')!=parent['adapter_id'] or g.load(folder/'result.json')['summary']['identity']['trial_runtime']!=parent['trial_runtime']:raise ValueError('Require current parent baseline')
    mined=c.mine(tid)
    if not mined['fit_ready']:raise ValueError('No clean contrast')
    from decision_audit import inspect
    diagnostic=inspect(tid)
    pair=mined['matched'][0]
    rows={r['case']:r for r in g.records(s)}
    tok=load_tokenizer(Path(tokenizer))
    record=dict(parent=parent['adapter_id'],trial_id=tid,runtime=parent['trial_runtime'],source_id=g.source_key(rows[pair['source']]),branches={})
    path=folder/'preaction-tile.json'
    for role,case in [('source',pair['source']),('donor',pair['donor']),('protected',mined['controls'][0])]:
        target=diagnostic.get('path') if role!='protected' and diagnostic.get('step') else None
        ids,pos=branch(folder,rows[case],tok,target)
        digest=hashlib.sha256(','.join(map(str,ids)).encode()).hexdigest()
        print(role,case,pos,flush=True)
        if path.exists() and not parent["adapter_id"]:
            old=g.load(path)['branches'].get(role)
            if old and old.get('target_path')==target and old['files'] and old['digest']==digest and old['position']==pos and all(Path(f).exists() for f in old['files'].values()):
                record['branches'][role]=old
                continue
        jobs=ls.scan(parent['adapter_id'] or setup,ids,pos,parent=parent['adapter_id'])['runs']
        files={}
        for job in jobs:
            out=Path(job['result_path'])
            deadline=time.monotonic()+3*float(__import__('os').environ.get('STRATA_HOT_DIAGNOSTIC_WAIT','900'))+60
            while time.monotonic()<deadline:
                if out.exists():break
                log=Path(job['log_path'])
                if log.exists() and 'Traceback (most recent call last)' in log.read_text(encoding='utf8',errors='replace'):
                    raise RuntimeError(str(log))
                time.sleep(1)
            if not out.exists():raise RuntimeError(job['log_path'])
            report=g.load(out)
            if parent['adapter_id'] and report.get('capture_proofs')!=[[parent['adapter_id'],parent['trial_runtime']]]*3:
                raise ValueError('Missing parent proof for each arm')
            if report['circuit']['arms']!=['base','sham','rollback']:raise ValueError('Bad controls')
            for label in report['circuit']['targets']:
                f=out.parent/f'base.{label}.before.f32'
                if any(f.read_bytes()!=(out.parent/f'{arm}.{label}.before.f32').read_bytes() for arm in ('sham','rollback')):continue
                inputs=list(out.parent.glob(f'base.{label}.input.*'))
                if len(inputs)!=1 or any(inputs[0].read_bytes()!=(out.parent/inputs[0].name.replace('base.',arm+'.')).read_bytes() for arm in ('sham','rollback')):continue
                files[label]=str(f)
        record['branches'][role]=dict(case=case,target_path=target,digest=digest,position=pos,files=files)
        c.r.write_json(folder/'preaction.partial.json',record)
        print(len(files),'reproducible sites',flush=True)
    if parent!=g.load(g.ROOT/'leader.json'):raise ValueError('Leader changed during capture')
    c.r.write_json(path,record)
    return path
def discover():
    from decision_audit import inspect
    leader=g.load(g.ROOT/'leader.json')
    result=[]
    for f in g.ROOT.glob('trials/*/result.json'):
        d=g.load(f)
        if not d.get('baseline') or d['summary'].get('identity',{}).get('trial_runtime')!=leader['trial_runtime']:continue
        tid=f.parent.name
        m=c.mine(tid)
        if not m['fit_ready']:continue
        folder,s=c.iteration.trial(tid)
        rows={r['case']:r for r in g.records(s)}
        pair=m['matched'][0]
        def outputs(case):
            leg=g.load(folder/(case+'.base.json'))
            files=leg.get('files',{})
            inputs=rows[case]['input'].get('files',{})
            return sorted(k for k in files if files[k]!=inputs.get(k))
        path=folder/'preaction-tile.json'
        result.append(dict(trial=tid,diagnosis=inspect(tid),task=rows[pair['source']]['source'].get('url'),bad_files=outputs(pair['source']),good_files=outputs(pair['donor']),captured=sorted(g.load(path)['branches']) if path.exists() else []))
    return result

if __name__=='__main__':
    if sys.argv[1:]==['discover']:print(json.dumps(discover(),indent=2))
    else:print(collect(*sys.argv[1:]))

