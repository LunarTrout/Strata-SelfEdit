from logic_fork import *
def scaffold(c):
    q=re.search(r'Does the person at the (.+?) tell the truth\?',c['input'])
    subject=q.group(1) if q else 'first queried person'
    return ('Use one short equation chain, no listing premises. Each speaker has the truth value of their claim. Follow dependencies until a known fact, then substitute back.\n'+subject+' =')
if __name__=='__main__':
    ids,c=task()
    cue=TOKENIZER.encode(scaffold(c),parse_special=False)
    for k in range(3):
        rec=sample(ids+cue,500-len(cue),LAB/f'equations-{k}.json')
        print(k,rec['text'][:92],rec['text'][-75:],flush=True)
