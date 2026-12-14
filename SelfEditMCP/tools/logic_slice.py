"""Local diagnostic only. Retrieve source text by entity dependency. No polarity or labels in retrieval."""
from collections import defaultdict,deque
from logic_fork import *
DATA=json.loads((LAB/'official.json').read_text())['examples']
def retrieve(queries, rows):
    index=defaultdict(list)
    for mentions,quote in rows:
        for name in mentions:index[name].append((mentions,quote))
    selected={}
    for q in queries:
        seen={q}
        pending=deque([(q,[])])
        while pending:
            cur,path=pending.popleft()
            anchor=next((quote for entities,quote in index[cur] if len(entities)==1),None)
            if anchor:
                for quote in [anchor]+path[::-1]:selected[quote]=None
                break
            for entities,quote in index[cur]:
                for ent in entities:
                    if ent not in seen:
                        seen.add(ent)
                        pending.append((ent,path+[quote]))
        else: raise ValueError('no source')
    return list(selected)
def sources(s):
    queries=re.findall(r'Does the person at the (.+?) tell the truth\?',s)
    if len(queries)!=3:raise ValueError('unsupported')
    rows=[]
    for quote in re.findall(r'The person at the [^.]+\.',s):
        if quote.endswith((' thinks their neighbor is telling the truth.', ' thinks their friend is lying.', ' saw a firetruck.')):continue
        names=re.findall(r'person at the (.*?)(?= says | tells the truth\.| lies\.)',quote)
        if not names or len(names)!=quote.count('person at the '):raise ValueError(quote)
        rows.append((names,quote))
    return retrieve(queries,rows)
def ids_for(i):
    return task()[0] if not i else prompt(dict(input=DATA[i]['input']))
def run_slice(i,arm):
    s=DATA[i]['input']
    ids=ids_for(i)
    quotes=sources(s)
    if arm=='order':quotes.sort(key=s.index)
    cue='Source check. Use only these original statements:\n'+'\n'.join(quotes)+'\nDerive one truth value per line from the direct fact. A report is true exactly when its speaker is truthful. Then answer in question order.\n' if arm!='bare' else ''
    extra=TOKENIZER.encode(cue,parse_special=False) if cue else []
    assert len(extra)<400
    r=sample(ids+extra,500-len(extra),LAB/f'slice-{i}-{arm}.json')
    print(i,arm,len(r['tokens']),ascii(r['text'][-58:]),flush=True)
if __name__=='__main__':
    import sys
    for j,k in enumerate(map(int,sys.argv[1:])):
        for arm in ['bare','order','slice'][::1 if j%2==0 else -1]:
            run_slice(k,arm)
