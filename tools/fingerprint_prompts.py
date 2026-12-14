"""Recover the exact prompt text each suite case was run with, by matching the
cached prompt_tokens fingerprint.  Candidates: input alone, plus a few instruction
prefixes.  Prints which candidate reproduces the server's token count exactly."""
import glob
import json
import sys
import importlib.util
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

MC = ("Answer the multiple-choice question. Think step by step, then end with a line "
      "'Answer: X' where X is A, B, C, D or E.")
EXACT = ("Answer the question. Think step by step, then end with a line "
         "'Answer: X' where X is the answer.")
GEN = "Answer the following problem. Show your work, then put only the final answer on the last line."

suite = json.loads((server.BENCH_ROOT / "bbeh-hard-mt.json").read_text(encoding="utf-8"))
cache = {}
for path in glob.glob(str(server.BENCH_ROOT / "cache/*.json")):
    d = json.loads(Path(path).read_text(encoding="utf-8"))
    cache.setdefault(d["case"], []).append(d["result"]["usage"]["prompt_tokens"])

def ntok(prompt):
    return len(tok.encode(tpl.render([{"role": "user", "content": prompt}]), parse_special=True))

for c in suite["cases"]:
    want = cache.get(c["id"], [])
    cands = {"input": c["input"], "MC+input": MC + "\n\n" + c["input"],
             "GEN+input": GEN + "\n\n" + c["input"], "EXACT+input": EXACT + "\n\n" + c["input"]}
    hits = [name for name, p in cands.items() if ntok(p) in want]
    print(f"{c['id']:<24} cache={want} -> {hits or {n: ntok(p) for n, p in cands.items()}}")
