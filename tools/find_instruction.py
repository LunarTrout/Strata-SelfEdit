"""Search plausible instruction phrasings for the one that reproduces every cached
prompt_tokens count (that is a 7-way fingerprint: a wrong word shifts it)."""
import glob
import json
import sys
import importlib.util
from itertools import product
from pathlib import Path

R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R))
sys.path.insert(0, str(R.parent / "Strata/runtime/bin"))
sys.path.insert(0, str(R.parent / "Strata/runtime/bin/tools"))
from strata_tokenizer import Tokenizer     # noqa: E402
import server                              # noqa: E402

spec = importlib.util.spec_from_file_location("fe", R.parent / "Strata/runtime/bin/serve/frontend.py")
fe = importlib.util.module_from_spec(spec)
sys.modules["fe"] = fe
spec.loader.exec_module(fe)
tok = Tokenizer.from_gguf(str(R.parent / "models/qwen4/Qwen4-35B-A3B-trunk40.gguf"))
tpl = fe.ChatTemplate(R.parent / "models/qwen4/pack/tokenizer/chat_template.jinja")

suite = json.loads((server.BENCH_ROOT / "bbeh-hard-mt.json").read_text(encoding="utf-8"))
cache = {}
for path in glob.glob(str(server.BENCH_ROOT / "cache/*.json")):
    d = json.loads(Path(path).read_text(encoding="utf-8"))
    cache.setdefault(d["case"], set()).add(d["result"]["usage"]["prompt_tokens"])

def ntok(prompt):
    return len(tok.encode(tpl.render([{"role": "user", "content": prompt}]), parse_special=True))

opens = ["Answer the multiple-choice question.", "Answer the following multiple-choice question.",
         "Answer the multiple choice question.", "You will answer a multiple-choice question."]
mids = ["Think step by step, then", "Reason step by step, then", "Think step by step and then",
        "Work through it step by step, then"]
ends = ["end with a line 'Answer: X' where X is A, B, C, D or E.",
        "end with a line 'Answer: X' where X is A, B, C, D, or E.",
        "end with a line 'Answer: X' where X is A/B/C/D/E.",
        "finish with a line 'Answer: X' where X is A, B, C, D or E.",
        "end with a line 'Answer: X'.",
        "end with 'Answer: X' where X is A, B, C, D or E."]

best = []
for o, m, e in product(opens, mids, ends):
    instr = f"{o} {m} {e}"
    ok = sum(1 for c in suite["cases"] if ntok(instr + "\n\n" + c["input"]) in cache.get(c["id"], ()) )
    if ok:
        best.append((ok, instr, [ntok(instr + "\n\n" + c["input"]) for c in suite["cases"]]))
best.sort(reverse=True)
for ok, instr, lens in best[:8]:
    print(ok, "/", len(suite["cases"]), lens, "|", instr)
print("want:", [sorted(cache.get(c["id"], [])) for c in suite["cases"]])
