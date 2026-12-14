"""Causal replay at the fork. Temporarily replace projections only at aligned positions."""
from logic_slice import *
def sites(ids):
    return {f'L{l}p{offset}':dict(layer=l,operation='qsa_output',position=len(ids)-offset)
            for offset in range(2,5) for l in range(3,40,4)}
def probe(name,ids,arms,n):
    f=LAB/(name+'.job')
    plan=dict(targets=sites(ids),arms=arms)
    if not f.exists():
        j=pt.start_circuit_diagnostic('c3b76930ba8983be87fe46a0',ids,plan,max_new=n)
        f.write_text(json.dumps(dict(job=j,ids=ids,plan=plan,n=n)))
    rec=json.loads(f.read_text())
    assert rec['ids']==ids and rec['plan']==plan and rec['n']==n
    j=rec['job']
    dest=Path(j['result_path'])
    end=time.monotonic()+540
    while not dest.exists():
        if time.monotonic()>end or 'Traceback' in Path(j['log_path']).read_text(errors='replace'):
            raise RuntimeError(Path(j['log_path']).read_text(errors='replace')[-520:])
        time.sleep(1)
    r=json.loads(dest.read_text())
    for arm in r['cases']:
        txt=TOKENIZER.decode(arm['tokens']).split('<|im_end|>')[0]
        print(name,arm['case'],len(arm['tokens']),ascii(txt[-50:]),flush=True)
        (LAB/f"{name}-{arm['case']}.txt").write_text(txt,encoding='utf8')
    print('rollback',r['circuit']['rollback_logits_equal'],r['circuit']['baseline_logit_drift_max_abs'],flush=True)
    return dest.parent
def experiment():
    bare=ids_for(0)
    sham={k:dict(kind='self') for k in sites(bare)}
    cue=json.loads((LAB/'slice-0-order.json').read_text())['input'][len(bare):]
    arms=dict(sham=sham)
    for name,extra in [('source',cue),('neutral',TOKENIZER.encode(PLACEBO,parse_special=False))]:
        donor=bare[:-12]+extra+bare[-12:]
        folder=probe('teacher-'+name,donor,dict(sham=sham),1)
        arms[name]={k:dict(kind='donor',ref=str(folder/f'base.{k}.before.f32')) for k in sites(bare)}
    dest=probe('patch',bare,arms,500)
    for arm in ('source','neutral'):
        for k,item in arms[arm].items():
            assert Path(item['ref']).read_bytes()==(dest/f'{arm}.{k}.after.f32').read_bytes()
    print('verified 60 replacements')
if __name__=='__main__':experiment()
