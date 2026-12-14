"""ARC discovery triage. No changes to the grading rule, no answer forwarding."""
import json,collections
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'trials/logic-fork'
def read(row):
    leg=json.loads((ROOT/'trials'/row['id']/(row['case']+'.base.json')).read_text())
    return json.loads(leg['files']['answer.json'])
def main():
    d=json.loads((OUT/'siblings.json').read_text())
    seen=set()
    stats=collections.defaultdict(collections.Counter)
    examples={}
    for group in d['contrasts']:
        row=group['yes'][0]
        source=row.get('source') or {}
        if source.get('dataset')!='ARC-AGI-2':continue
        gold=read(row)
        for x in group['no']:
            if not x['session'] or x['session'] in seen:continue
            seen.add(x['session'])
            try:
                ans=read(x)
                if [ans]==gold:kind='missing_list'
                elif ans==[gold]:kind='extra_list'
                elif ans==gold:kind='grade_conflict'
                elif len(gold)==1 and isinstance(ans,list) and ans and isinstance(ans[0],list) and ans[0] and isinstance(ans[0][0],int):kind='content_and_shape'
                else:kind='content_or_shape'
            except (ValueError,TypeError,KeyError):kind='unreadable'
            stats[source['id']][kind]+=1
            if row.get('input_sha') and row['input_sha']==x['input_sha'] and row['session']!=x['session']:
                examples.setdefault(kind,dict(good=row,bad=x))
    print(dict(stats))
    (OUT/'sibling-errors.json').write_text(json.dumps(dict(stats=stats,examples=examples),indent=2))
if __name__=='__main__':main()
