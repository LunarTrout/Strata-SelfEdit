import json, math
d = json.load(open('trials/projection/b7e73f6e-l23-bound.json', encoding='utf-8'))
L, R = d['left'], d['right']
nL = math.sqrt(sum(x*x for x in L)); nR = math.sqrt(sum(x*x for x in R))
e = sorted((x*x for x in L), reverse=True); tot = sum(e)
top10 = sum(e[:10])/tot; top50 = sum(e[:50])/tot
nz = sum(1 for x in L if abs(x) > 1e-9)
print(f"left_dim={len(L)} right_dim={len(R)} ||left||={nL:.4f} ||right||={nR:.4f}")
print(f"left top-10 energy frac={top10:.3f} top-50={top50:.3f} nonzero={nz}")
print(f"fit={d['fit_relative_error']:.5f} target_energy={d['relative_target_energy']}")