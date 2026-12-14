"""Can we rebuild a .tokens file from scratch?  Reconstruct the first 1201 ids of
max_ex0.tokens from (chat template + prompt) with the pack tokenizer.  If the prefix
matches, building donor/source token files for new cases is automated."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT.parent / "Strata/runtime/bin"))
sys.path.insert(0, str(ROOT.parent / "Strata/runtime/bin/tools"))

from strata_tokenizer import Tokenizer          # noqa: E402
import server                                   # noqa: E402  (SelfEditMCP's own server)

import importlib.util                            # noqa: E402
_spec = importlib.util.spec_from_file_location(
    "strata_frontend", ROOT.parent / "Strata/runtime/bin/serve/frontend.py")
_frontend = importlib.util.module_from_spec(_spec)
sys.modules["strata_frontend"] = _frontend
_spec.loader.exec_module(_frontend)
ChatTemplate = _frontend.ChatTemplate

PACK = ROOT.parent / "models/qwen4/pack/tokenizer"
GGUF = ROOT.parent / "models/qwen4/Qwen4-35B-A3B-trunk40.gguf"

suite = json.loads((server.BENCH_ROOT / "bbeh-hard-mt.json").read_text(encoding="utf-8"))
case = [c for c in suite["cases"] if c["id"] == "boolean_expressions-0"][0]
prompt = ("Answer the following problem. Show your work, then put only the final answer on the last line,"
          " with no bold or extra words.\n\n" + case["input"] + "\n\nFinal answer:")

tok = Tokenizer.from_gguf(str(GGUF))
tpl = ChatTemplate(PACK / "chat_template.jinja")

want = [int(x) for x in (ROOT / "trials/projection/max_ex0.tokens").read_text().split(",")]
print("file ids:", len(want), "first:", want[:6])

for extra in ({}, {"enable_thinking": True}, {"reasoning_effort": "high"},
              {"enable_thinking": True, "reasoning_effort": "high"}):
    try:
        text = tpl.render([{"role": "user", "content": prompt}], **extra)
    except Exception as exc:                       # noqa: BLE001
        print(extra, "render failed:", str(exc)[:80])
        continue
    ids = tok.encode(text, parse_special=True)
    n = min(len(ids), len(want))
    same = 0
    while same < n and ids[same] == want[same]:
        same += 1
    print(f"{extra} -> {len(ids)} ids, match {same}/{n}")
    if same > 5:
        print("   tail ours:", ids[same - 3:same + 3], "file:", want[same - 3:same + 3])
        Path(ROOT / "trials/projection/_recon.tokens").write_text(",".join(map(str, ids)))
        break
