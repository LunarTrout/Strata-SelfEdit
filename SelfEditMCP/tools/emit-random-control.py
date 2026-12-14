"""Equal-power random-direction control proposal at the zero-noise site blk.6."""
import json

import numpy as np

rng = np.random.default_rng(12345)
IN_DIM = 4096
OUT_DIM = 2048
u = rng.standard_normal(OUT_DIM)
u = (u / np.linalg.norm(u)).tolist()
rights = [0.0] * IN_DIM
rights[0] = 1.0
out = 'trials/evolution/random-control-l6.proposal.json'
json.dump({'rank': 1, 'tensor': 'blk.6.ssm_out.weight', 'lefts': [u], 'rights': [rights],
           'note': 'equal-power random direction control (seed 12345), zero-noise site'},
          open(out, 'w', encoding='utf-8'), ensure_ascii=False)
print('wrote', out, 'dim_u', len(u))