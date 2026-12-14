"""Dev-only first-false-premise experiment. No answer passed to the generator."""
from step_lab import *
import urllib.request,uuid
import server,re
from urllib.error import HTTPError
LAB=ROOT/'trials/logic-fork'
LAB.mkdir(exist_ok=True)
TOKENIZER=load_tokenizer(PACK)
T=ChatTemplate(PACK/'chat_template.jinja')
def sample(ids,limit,out):
    if out.exists():
        r=json.loads(out.read_text())
        if r['input']!=ids or r['limit']!=limit:raise ValueError("archive conflict")
        return r
    job=uuid.uuid4().hex
    (pt.WORK/job/'output').mkdir(parents=True)
    spec=dict(job_id=job,arm="margin",mode="logits",tokens=ids,max_new=limit)
    req=urllib.request.Request(pt.HOT_SERVER+'/v1/selfedit/diagnostic',json.dumps(spec).encode(),{'Content-Type':'application/json'})
    deadline=time.monotonic()+300
    while True:
        try:
            with urllib.request.urlopen(req,timeout=240) as f:r=json.load(f)
            break
        except HTTPError as ex:
            if ex.code!=409 or time.monotonic()>deadline:raise RuntimeError(ex.read()[:260])
            time.sleep(.5)
    text=TOKENIZER.decode(r['tokens']).split('<|im_end|>')[0]
    rec=dict(job=job,pid=r['engine_pid'],input=ids,limit=limit,tokens=r['tokens'],text=text)
    out.write_text(json.dumps(rec))
    return rec
def prompt(c,effort='off'):
    return TOKENIZER.encode(T.render([dict(role='user',content=server._screen_prompt(c))],None,True,reasoning_effort=effort),parse_special=True)
def task():
    c=json.loads((ROOT/'bench/bbeh-hard.json').read_text())['cases'][4]
    prior=json.loads((ROOT/'trials/3f80b3d2b690e621811e487a/web_of_lies-0.candidate.json').read_text())['content']
    prefix=prior[:prior.index('We are given the fact:')]
    return prompt(c)+TOKENIZER.encode(prefix,parse_special=False),c
RULE='Check the original premises. Separate direct facts from reported claims. Trace dependencies starting only from a stated fact.\n'
PLACEBO='Continue the analysis. Work carefully through the information. Make the solution clear, orderly and complete.\n'
def run():
    ids,c=task()
    for rep in range(2):
        for arm,cue in [('base',''),('control',PLACEBO),('audit',RULE)][::1 if rep==0 else -1]:
            extra=TOKENIZER.encode(cue,parse_special=False) if cue else []
            r=sample(ids+extra,500-len(extra),LAB/f'{arm}-{rep}.json')
            print(rep,arm,len(r['tokens']),r['text'][-88:],flush=True)
if __name__=='__main__':run()

# General consistency instruction derived from the failed pilot, fixed before transfer.
PROPAGATE="Use compact equations. A report links the speaker and the claim by equality of truth values. Start at known facts and propagate in both directions until no fact changes. Revisit earlier unknowns. Keep only the relevant chain.\n"
