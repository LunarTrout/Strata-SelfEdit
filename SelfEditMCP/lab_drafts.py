from lab_author import *
from itertools import combinations
def drafts(l):
    for f in sorted(D.glob('draft-*.json'),key=lambda p:p.stat().st_mtime):
        r=g.load(f)
        if r['leader']==l:yield r
def aligned(r):
    return all(contrast(t)['mode']=='content' for t in r['plan']['captures'])
def propose():
    with (D/'writer.lock').open('a+b') as f:
        f.seek(0)
        msvcrt.locking(f.fileno(),msvcrt.LK_NBLCK,1)
        l=check()[0]
        used={r['adapter'] for r in e.history(l)}
        issued=list(drafts(l))
        pending=[r for r in issued if r['adapter'] not in used and aligned(r)]
        if len(pending)>=2:return
        tiles=sorted(ROOT.glob('trials/*/preaction-tile.json'),key=lambda p:p.stat().st_mtime,reverse=True)
        skipped={frozenset(v['skipped_pair']) for v in events() if v.get('reason')=='writer_schema' and v.get('parent')==l['adapter_id'] and v.get('runtime')==l['trial_runtime']}
        for a,b in combinations(tiles,2):
            pair=[a.parent.name,b.parent.name]
            if frozenset(pair) in skipped:continue
            try:bank=e.get_bank(pair,l)
            except (ValueError,KeyError,IndexError):continue
            if any(contrast(t)['mode']!='content' for t in pair):continue
            sources={d['source_id'] for d in bank}
            def same(ids):return {g.load(ROOT/'trials'/i/'preaction-tile.json')['source_id'] for i in ids}==sources
            if any(same(r['plan']['captures']) for r in pending):continue
            if sum(same(r['plan']['captures']) for r in issued)>=3:continue
            if sum(same(r['plan'].get('captures',[])) for r in e.history(l))>=8:continue
            emit(designing=pair)
            return author(None,pair)


def dispatch():
    l=check()[0]
    history=list(e.history(l))
    used={r['adapter'] for r in history}
    pool=[r for r in drafts(l) if r['adapter'] not in used and aligned(r)]
    if not pool:return
    cal=[]
    for p in ROOT.glob('trials/*/result.json'):
        if not g.load(p).get('baseline'):continue
        try:b,_=e.calibration(p.parent.name,l)
        except (ValueError,KeyError):continue
        cal.append((p.stat().st_mtime,p.parent.name,b))
    for r in pool:
        for _,t,b in sorted(cal,reverse=True):
            ids={g.source_key(x) for x in g.records(dict(bundle=b))}
            if any(g.load(ROOT/'trials'/i/'preaction-tile.json')['source_id'] in ids for i in r['plan']['captures']):continue
            plan=dict(r['plan'],calibration=t,frozen=r['adapter'])
            try:q.priority(l,history,plan,b)
            except ValueError as ex:
                if 'exhausted' in str(ex):continue
                raise
            e.spawn(plan)
            hit=next(v for v in e.history(l) if v['plan']==plan)
            emit(testing=hit['trial'],adapter=r['adapter'],calibration=t)
            return hit['trial']

def run():
    for _ in range(32):
        l=check()[0]
        history=list(e.history(l))
        pending=[r for r in history if r['outcome']=='pending']
        if pending:
            for r in pending:wait(r['trial'])
            continue
        with (e.STORE/'submission.lock').open('a+b') as f:
            f.seek(0)
            msvcrt.locking(f.fileno(),msvcrt.LK_NBLCK,1)
            x=q.advance(verify_owner=check,notify=lambda t:emit(transfer=t))
        if x['status']!='empty':
            t=x['transfer']
            state=wait(t)
            if state.get('published'):
                new=e.live()[0]
                e.require(new['submission_id']==t and new['adapter_id']==x['adapter'] and g.load(ROOT/'trials'/(t+'.json'))['target_parent']==l['adapter_id'],'unverified lineage')
                e.c.r.write_json(D/'anchor.json',new)
                emit(accepted=new['adapter_id'],trial=t)
            continue
        done={v['processed'] for v in events() if 'processed' in v}
        probes=[v['probe'] for v in events() if 'probe' in v and v['parent']==l['adapter_id'] and v['probe'] not in done]
        if probes:
            if any(g.load(ROOT/'trials'/t/'state.json')['status'] in ('queued','running') for t in probes):
                # Only overlap with bare discovery. An edited author owns a lease.
                if not l['adapter_id']:propose()
            scout(process_only=True)
        if dispatch():continue
        if not probes and propose() and dispatch():continue
        scout()
    emit(stop='campaign limit')

if __name__=='__main__':propose()
