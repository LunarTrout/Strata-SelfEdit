"""web_of_lies-0 (location-based) determinability check, same CSP method, no oracle.
Given facts: aquarium/restaurant/zoo/museum/school tell the truth. Question: botanical garden, airport, observatory.
"""
import sys
sys.setrecursionlimit(10000)
BINARY=[("hotel","airport",False),("barbershop","botanical_garden",True),("zoo","art_gallery",True),
        ("airport","skate_park",False),("observatory","zoo",False),("botanical_garden","airport",True),
        ("airport","observatory",True),("campground","zoo",True)]
FIXED={"aquarium":True,"restaurant":True,"zoo":True,"museum":True,"school":True}
ALL=sorted({n for a,b,_ in BINARY for n in (a,b)}|set(FIXED)|{"botanical_garden","airport","observatory"})
adj={}
for a,b,s in BINARY:
    adj.setdefault(a,[]).append((b,s)); adj.setdefault(b,[]).append((a,s))
def propagate(v):
    for n,val in v.items():
        if n in FIXED and val!=FIXED[n]: return False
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
    return True
sols=[]
def bt(rem,v):
    if not rem: sols.append(dict(v)); return
    n=rem[0]
    vals=[FIXED[n]] if n in FIXED else [True,False]
    for val in vals:
        v2=dict(v); v2[n]=val
        if propagate(v2): bt([x for x in rem[1:] if x not in v2],v2)
bt(sorted(ALL),{})
print("total consistent assignments:",len(sols))
for t in ("botanical_garden","airport","observatory"):
    vals=sorted({s[t] for s in sols})
    print(f"{t}: admissible =",["yes" if x else "no" for x in vals])
trip=sorted({(s["botanical_garden"],s["airport"],s["observatory"]) for s in sols})
print("joint:",[("yes" if a else "no","yes" if b else "no","yes" if c else "no") for a,b,c in trip])