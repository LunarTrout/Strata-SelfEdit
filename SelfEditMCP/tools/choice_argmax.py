"""For each arm of one paired folder: does the forced choice (argmax over Yes/No) flip?"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
import sys
sys.path.insert(0, str(ROOT / 'tools'))
import numpy as np
from mk_tokens import load_tokenizer

PACK = ROOT.parent / 'models/qwen4/pack-swift-gsq-rco-iq3xxs/tokenizer'


def main(folder_name):
    tok = load_tokenizer(PACK)
    y_ids = [tok.encode(t)[0] for t in ('Yes', ' No')]
    rows = {}
    folder = ROOT / 'trials/step-lab' / folder_name
    for job_file in sorted(folder.glob('*.job')):
        job = json.loads(job_file.read_text())
        out = Path(job['result_path']).parent
        for f in sorted(out.glob('*.logits')):
            z = np.fromfile(f, '<f4').astype(float)
            order = np.argsort(z)[::-1][:5]
            rows[job_file.stem + '/' + f.stem.split('-', 1)[1]] = dict(
                top_ids=[int(i) for i in order], yes_rank=int(np.where(order == y_ids[0])[0][0]) if y_ids[0] in order else None,
                gap=float(z[y_ids[0]] - z[y_ids[1]]))
    print(json.dumps(rows, indent=1))


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'paired-60-L31')