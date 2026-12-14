"""Equal-power random control for a CAA direction: shuffled class labels, same norms."""
import itertools
import json
import math

import sys

if len(sys.argv) > 2:
    POS = sys.argv[1:-1]
    NEG = sys.argv[-1].split(',')
else:
    POS = ['9824619f27dfbf18647dc55c', '27e37df58072c3d0c0d6913b']
    NEG = ['a26fba80ddefb38b7c8f45aa', 'e0ca30f3231e21e1f7797683']


def load(aid):
    d = json.load(open('activations/%s.json' % aid, encoding='utf-8-sig'))
    for key in ('mean', 'vector', 'values'):
        if key in d:
            return d[key], d
    raise SystemExit('no vector key; keys=%s' % sorted(d.keys()))


vec, meta = load(POS[0])
print('activation keys:', sorted(meta.keys()), 'dim', len(vec))
n = len(vec)


def norm(v):
    return math.sqrt(sum(x * x for x in v))


vecs = {aid: load(aid)[0] for aid in POS + NEG}
print('per-vector norms: ' + ' '.join('%.4f' % norm(vecs[k]) for k in POS + NEG))


def mean(vs):
    return [sum(v[k] for v in vs) / len(vs) for k in range(len(vs[0]))]


pm, nm = mean([vecs[k] for k in POS]), mean([vecs[k] for k in NEG])
print('mean_pos_norm=%.4f mean_neg_norm=%.4f between_class=%.4f' % (norm(pm), norm(nm), norm([pm[i] - nm[i] for i in range(n)])))
within_p = [norm([vecs[a][i] - vecs[b][i] for i in range(n)]) for a, b in itertools.combinations(POS, 2)]
within_n = [norm([vecs[a][i] - vecs[b][i] for i in range(n)]) for a, b in itertools.combinations(NEG, 2)]
print('within-class diff norms: pos median %.4f max %.4f | neg median %.4f max %.4f' % (
    sorted(within_p)[len(within_p) // 2], max(within_p), sorted(within_n)[len(within_n) // 2], max(within_n)))

# equal-power random control: permute which vector plays the 'positive' role
ids = POS + NEG
norms = []
for pair in itertools.permutations(range(len(ids)), 2):
    i, j = pair
    d = [vecs[ids[i]][k] - vecs[ids[j]][k] for k in range(n)]
    norms.append(norm(d))
norms.sort()
print('all-pairwise diff norms min/median/max: %.4f / %.4f / %.4f (n=%d)' % (norms[0], norms[len(norms)//2], norms[-1], len(norms)))