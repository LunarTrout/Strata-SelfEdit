from logic_checkpoint import *
from logic_score import truth,score
def summarize():
    results={}
    for i in [0,7,17,19,23,50,83,120,144,182,6,16,18,20,22,34]:
        target=truth(DATA[i]['input'])
        assert target==DATA[i]['target']
        row={}
        for arm,filename in [('bare',f'slice-{i}-bare'),('ledger',f'ledger-{i}'),('repair',f'repair-{i}')]:
            p=LAB/(filename+'.json')
            if not p.exists():continue
            r=json.loads(p.read_text())
            v=score(r,target)
            if arm=='ledger':v['chain']=inspect_chain(DATA[i]['input'],r['text'])[0]
            row[arm]=v
        results[i]=row
        print(i,*(k+str(int(v['normalized']))+v.get('chain','') for k,v in row.items()))
    (LAB/'summary.json').write_text(json.dumps(results,indent=2))
if __name__=='__main__':summarize()
