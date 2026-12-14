"""Independent check by exhaustion of truth assignments; never imported by the generator."""
import re,json,itertools
from pathlib import Path
lab=Path(__file__).resolve().parents[1]/'trials/logic-fork'
data=json.loads((lab/'official.json').read_text())['examples']
def truth(s):
    eq=re.findall(r'The person at the ([a-z ]+?) (?:says the person at the ([a-z ]+?) )?(tells the truth|lies)\.',s)
    queries=re.findall(r'Does the person at the (.+?) tell the truth\?',s)
    nodes=sorted({n for a,b,_ in eq for n in (a,b) if n})
    assert len(nodes)<20 and len(queries)==3 and len(eq)==s.count('The person at the ')-s.count(' thinks their friend is lying.')-s.count(' saw a firetruck.')-s.count(' thinks their neighbor is telling the truth.')
    answers=set()
    for bits in itertools.product((False,True),repeat=len(nodes)):
        v=dict(zip(nodes,bits));v['']=True
        if all((v[a]==v[b])==(pol=='tells the truth') for a,b,pol in eq):
            answers.add(', '.join('yes' if v[x] else 'no' for x in queries))
    assert len(answers)==1
    return answers.pop()
def score(r,target):
    line=r['text'].strip().splitlines()[-1].strip().lower()
    return dict(correct=line==target, normalized=line.removeprefix("final answer: ").rstrip(".")==target,last=line[-60:],generated=len(r['tokens']),budget_hit=len(r['tokens'])>=r['limit'],pid=r['pid'])
def main():
    report={}
    for i in [0,7,17,19,23,50,83,120,144,182,6,16,18,20,22,34]:
        target=truth(data[i]['input'])
        assert target==data[i]['target'],(target,data[i]['target'])
        arms={}
        for p in lab.glob(f'slice-{i}-*.json'):
            arms[p.stem.split('-')[-1]]=score(json.loads(p.read_text()),target)
        for kind in ('ledger','repair'):
            p=lab/f'{kind}-{i}.json'
            if p.exists():arms[kind]=score(json.loads(p.read_text()),target)
        if i==0:
            for a in ('audit','base','control','propagate','equations'):
                for p in lab.glob(a+'-*.json'):arms[p.stem]=score(json.loads(p.read_text()),target)
        report[i]=dict(target=target,arms=arms)
        print(i,target,*[k+('+' if v['correct'] else '-' if not v['budget_hit'] else 'T') for k,v in arms.items()])
    (lab/'report.json').write_text(json.dumps(report,indent=2))
if __name__=='__main__':main()
