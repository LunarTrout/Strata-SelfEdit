"""Independent boolean enumeration of bbeh-hard/web_of_lies-1 (CPU only, no oracle).
Binary equivalences propagated via union-find-style forcing; count constraints forced/checked.
Given fact: Tamika tells the truth. Raymond is NOT assumed. Reports admissible Sherrie/Raymond/Leda.
"""
import sys
sys.setrecursionlimit(100000)

# binary equivalences (a, b, same)
BINARY = [
    ("Osborne","Meredith",True),("Inga","Sherrie",False),("Vina","Raymond",True),
    ("Odette","Mandy",False),("Leda","Jerry",False),("Melinda","Orin",True),
    ("Ocean","Mina",False),("Ophelia","Olivia",False),("Shenna","Jaymie",True),
    ("Ottoline","Mercedes",False),("Sima","Sal",False),("Orla","Millicent",True),
    ("Oswin","Mike",False),("Mickey","Oona",False),("Micah","Owen",True),
    ("Odysseus","Maxwell",True),("Olympia","Sanket",False),("Milo","Megan",False),
    ("Otis","Mia",True),("Otto","Olaf",False),("Oliver","Mandy",True),
    ("Milton","Mercedes",True),("Melvin","Melanie",True),("Octavia","Megan",True),
    ("Raymond","Kandi",True),
]
# count constraints: subj <-> sum(members) in allowed  (Shaunda "all lie or two" == sum in {0,2})
COUNTS = [
    ("Teressa",["Tamika","Osborne","Meredith"],{0,2}),
    ("Jamey",["Phoebe","Mina","Ocean"],{1}),
    ("Rashida",["Andree","Orla","Millicent"],{0,2}),
    ("Shaunda",["Ryan","Odysseus","Maxwell"],{0,2}),
    ("Kristian",["Shaunda","Micah","Owen"],{1,3}),
    ("Sal",["Inga","Mia","Otis"],{0,2}),
    ("Ryan",["Sima","Octavia","Milo"],{3}),
    ("Yoland",["Antwan","Oona","Mickey"],{1}),
    ("Andree",["Kristian","Melanie","Melvin"],{1,3}),
    ("Antwan",["Teressa","Oliver","Odette"],{1}),
    ("Sherrie",["Vina","Mike","Oswin"],{1}),
    ("Jaymie",["Jamey","Milton","Ottoline"],{3}),
    ("Willian",["Shenna","Olivia","Ophelia"],{1}),
    ("Kandi",["Willian","Orin","Melinda"],{1,3}),
    ("Jerry",["Rashida","Sanket","Olympia"],{1}),
    ("Phoebe",["Yoland","Olaf","Otto"],{2}),
]
ALL = sorted({n for a,b,_ in BINARY for n in (a,b)} | {s for s,_,_ in COUNTS} |
             {m for _,ms,_ in COUNTS for m in ms} | {"Tamika"})
FIXED = {"Tamika": True}

adj = {}
for a,b,s in BINARY:
    adj.setdefault(a,[]).append((b,s)); adj.setdefault(b,[]).append((a,s))

def propagate(v):
    """Force binary neighbors and count constraints; return False on conflict."""
    for n,val in v.items():
        if n in FIXED and val!=FIXED[n]: return False
    changed = True
    stack = [n for n in v]
    while changed:
        changed = False
        # binary
        while stack:
            n = stack.pop()
            for m,s in adj.get(n,[]):
                want = v[n] if s else (not v[n])
                if m in v:
                    if v[m]!=want: return False
                else:
                    v[m]=want; stack.append(m); changed=True
        # counts
        for subj, members, allowed in COUNTS:
            if all(m in v for m in members):
                exp = (sum(int(v[m]) for m in members) in allowed)
                if subj in v:
                    if v[subj]!=exp: return False
                else:
                    v[subj]=exp; stack.append(subj); changed=True
    return True

solutions=[]
def bt(remaining, v):
    if not remaining:
        solutions.append(dict(v)); return
    n = remaining[0]; rest = remaining[1:]
    vals = [FIXED[n]] if n in FIXED else [True,False]
    for val in vals:
        v2 = dict(v); v2[n]=val
        if propagate(v2):
            rem2 = [x for x in rest if x not in v2]
            bt(rem2, v2)

bt(sorted(ALL), {})
print("total consistent assignments:", len(solutions))
for t in ("Sherrie","Raymond","Leda"):
    vals = sorted({s[t] for s in solutions})
    print(f"{t}: admissible =", ["yes" if x else "no" for x in vals])
trip = sorted({(s["Sherrie"],s["Raymond"],s["Leda"]) for s in solutions})
print("joint (Sherrie,Raymond,Leda):", [("yes" if a else "no","yes" if b else "no","yes" if c else "no") for a,b,c in trip])