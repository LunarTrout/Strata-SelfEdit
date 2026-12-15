"""Synthetic DEV counterexample: same WOL-1 logic, anchor removed -> genuine unknown.
Sherrie' <-> count(Vina',Mike',Oswin')==1; Mike'/Oswin' opposite; Vina'<->Raymond'; Raymond' UNANCHORED.
Two consistent models must give OPPOSITE Sherrie'. CPU only, no oracle, no official bench touched.
"""
import sys
sys.setrecursionlimit(10000)
BINARY=[("Mike","Oswin",False),("Vina","Raymond",True)]
COUNTS=[("Sherrie",["Vina","Mike","Oswin"],{1})]
ALL=["Mike","Oswin","Vina","Raymond","Sherrie"]
adj={}
for a,b,s in BINARY:
    adj.setdefault(a,[]).append((b,s)); adj.setdefault(b,[]).append((a,s))
def propagate(v):
    changed=True; stack=list(v)
    while changed:
        changed=False
        while stack:
            n=stack.pop()
            for m,s in adj.get(n,[]):
                want=v[n] if s else (not v[n])
                if m in v:
                    if v[m]!=want: return False
                else: v[m]=want; stack.append(m); changed=True
        for subj,members,allowed in COUNTS:
            if all(m in v for m in members):
                exp=(sum(int(v[m]) for m in members) in allowed)
                if subj in v:
                    if v[subj]!=exp: return False
                else: v[subj]=exp; stack.append(subj); changed=True
    return True
sols=[]
def bt(rem,v):
    if not rem: sols.append(dict(v)); return
    n=rem[0]
    for val in (True,False):
        v2=dict(v); v2[n]=val
        if propagate(v2): bt([x for x in rem[1:] if x not in v2],v2)
bt(sorted(ALL),{})
print("total consistent assignments:",len(sols))
vals=sorted({s["Sherrie"] for s in sols})
print("Sherrie' admissible =",["yes" if x else "no" for x in vals],"-> unknown" if len(vals)>1 else "-> determined")
# exhibit two models with opposite Sherrie
seen=set()
for s in sols:
    key=s["Sherrie"]
    if key not in seen:
        seen.add(key)
        print(f"model Sherrie'={'yes' if s['Sherrie'] else 'no'}: "+", ".join(f"{k}={'T' if v else 'L'}" for k,v in sorted(s.items())))
    if len(seen)==2: break