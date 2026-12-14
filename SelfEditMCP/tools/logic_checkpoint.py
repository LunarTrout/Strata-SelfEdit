"""First broken dependency only. Never supply an expected value to the model."""
from logic_slice import *
def inspect_chain(s,text):
    known={}
    lines=text.splitlines(keepends=True)
    pos=0
    for j,quote in enumerate(sources(s)):
        m=re.fullmatch(r'The person at the (.+?) (?:says the person at the (.+?) )?(tells the truth|lies)\.',quote)
        speaker,ref,pol=m.groups()
        if ref and ref not in known:return 'unsupported',pos,quote
        if not lines:return 'missing',pos,quote
        line=lines.pop(0)
        clean=line.strip().lower().replace('*','')
        if j and not re.match(re.escape(speaker)+r'\s*[:=]',clean):return 'format',pos,quote
        verdict=re.search(r'\b(true|false)\.?$',clean)
        if not verdict:return 'format',pos,quote
        value=verdict[1]=='true'
        if (value==known.get(ref,True))!=(pol=='tells the truth'):return 'inconsistent',pos,quote
        known[speaker]=value
        pos+=len(line)
    return 'complete',pos,None
def repair(i):
    rec=json.loads((LAB/f'ledger-{i}.json').read_text())
    status,pos,quote=inspect_chain(DATA[i]['input'],rec['text'])
    if status!='inconsistent':return
    prefix=rec['text'][:pos]
    subject=quote[18:].split(' says ')[0]
    if ' says ' not in quote:return
    cue=prefix+'Check this source again: '+quote+'\n'+subject+' ='
    extra=TOKENIZER.encode(cue,parse_special=False)
    left=rec['limit']-len(rec['tokens'])-len(extra)+len(TOKENIZER.encode(prefix,parse_special=False))
    if left<16:return
    r=sample(rec['input']+extra,left,LAB/f'repair-{i}.json')
    print(i,status,ascii(r['text'][:180]),flush=True)
if __name__=='__main__':
    for p in (LAB.glob('ledger-*.json')):
        i=int(p.stem.split('-')[1])
        print(i,inspect_chain(DATA[i]['input'],json.loads(p.read_text())['text']))
        if '--repair' in sys.argv:repair(i)
