"""Build a rank-1 proposal at a zero-repeat-noise site from a measured output direction."""
import json

import numpy as np

SRC = 'trials/projection/bcccc240c5db454baff598be9681f7b6/output/base.L6.before.f32'
TENSOR = 'blk.6.ssm_out.weight'
OUT = 'trials/evolution/zero-noise-l6.proposal.json'

vec = np.fromfile(SRC, dtype=np.float32)
u = (vec / np.linalg.norm(vec)).tolist()
# rank-1 edit: outer(u, e_0) touches a single input column with the measured direction
IN_DIM = 4096  # declared input_dim for ssm_out per list_editable_tensors
rights = [0.0] * IN_DIM
rights[0] = 1.0
proposal = {'rank': 1, 'tensor': TENSOR, 'lefts': [u], 'rights': [rights],
            'note': 'measured output direction at zero repeat noise (L6 noise_l2 = 0.0000)'}
json.dump(proposal, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False)
print('wrote %s tensor=%s norm_u=%.6f right_dim=%d' % (OUT, TENSOR, float(np.linalg.norm(u)), len(rights)))