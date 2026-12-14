"""Null-space constrained steering direction (AlphaSteer/Nullify style): project the contrast
direction orthogonal to benign activations so those inputs stay unchanged.

Benign set = probe activations of official prompts; contrast = mean(positive) - mean(negative).
Output: rank-1 proposal for blk.23.attn_output.weight with input_dim 4096 right factor e0.
"""
import json

import numpy as np

POS = ['9824619f27dfbf18647dc55c', '27e37df58072c3d0c0d6913b']
NEG = ['a26fba80ddefb38b7c8f45aa', 'e0ca30f3231e21e1f7797683']
BENIGN = ['c7b462745e54bdfef0664a66', 'd8680179bc05acc5dcf5f138', '1aef3418c5974ca72b458eea', 'f35cf4d4e5f3c272bfe7ae69']
IN_DIM = 4096


def mean_of(ids):
    vecs = [json.load(open('activations/%s.json' % i, encoding='utf-8-sig'))['mean'] for i in ids]
    return np.mean(np.array(vecs, dtype=np.float64), axis=0)


u = mean_of(POS) - mean_of(NEG)
benign = np.array([json.load(open('activations/%s.json' % i, encoding='utf-8-sig'))['mean'] for i in BENIGN], dtype=np.float64)

# project out the benign span (QR basis of benign vectors)
q, _ = np.linalg.qr(benign.T)
u_ns = u - q @ (q.T @ u)
print('raw norm %.4f  null-space norm %.4f  benign count %d  rank %d' % (np.linalg.norm(u), np.linalg.norm(u_ns), len(BENIGN), q.shape[1]))

rights = [0.0] * IN_DIM
rights[0] = 1.0
out = 'trials/evolution/nullspace-l23.proposal.json'
json.dump({'rank': 1, 'tensor': 'blk.23.attn_output.weight',
           'lefts': [(u_ns / np.linalg.norm(u_ns)).tolist()], 'rights': [rights],
           'note': 'contrast direction projected orthogonal to benign activations'},
          open(out, 'w', encoding='utf-8'), ensure_ascii=False)
print('wrote', out)