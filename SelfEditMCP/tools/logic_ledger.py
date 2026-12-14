"""Replay a dependency ledger. The model supplies every label and final answer."""
from logic_slice import *
def ledger(i):
    s=DATA[i]['input']
    qs=re.findall(r'Does the person at the (.+?) tell the truth\?',s)
    quotes=sources(s)
    rows=[]
    for quote in quotes:
        names=re.findall(r'person at the (.*?)(?= says | tells the truth\.| lies\.)',quote)
        rows.append(names[0]+' : '+quote.split(names[0]+' ',1)[1].replace('the person at the ',''))
    cue=('\nEvidence ledger. For each row write the subject and TRUE or FALSE. "says X lies" flips X. "says X tells the truth" copies X. Do not skip any row.\n'
         +'\n'.join(rows)+'\nFinally report yes/no in this order: '+', '.join(qs)+'.\n\nCalculation:\n'+rows[0].split(' : ')[0]+' =')
    ids=ids_for(i)
    extra=TOKENIZER.encode(cue,parse_special=False)
    r=sample(ids+extra,500-len(extra),LAB/f'ledger-{i}.json')
    print(i,len(r['tokens']),ascii(r['text'][-75:]),flush=True)
if __name__=='__main__':
    import sys
    for i in map(int,sys.argv[1:]):ledger(i)
