"""E1 pipeline integration: assemble_factored_intent -> l23_compile CLI (synthetic factors, CPU only)."""
import json, subprocess, sys, tempfile
from pathlib import Path

TOOLS = r"C:\Users\epicc\Desktop\StrataPortable\SelfEditMCP\tools"
COMPILER = r"C:\Users\epicc\Strata_L23_Factored_Compiler_extract"
sys.path.insert(0, TOOLS); sys.path.insert(0, COMPILER)
import assemble_factored_intent as afi
import l23_compile as c

def unit(w, slot, s):
    v = [0.0]*w; v[slot] = s; return v

root = Path(tempfile.mkdtemp(prefix="e1-chain-"))
src = root/"source.txt"; src.write_bytes(b"synthetic authorized source\n")
digest = c.sha(src.read_bytes())
lefts = [unit(c.DOUT, 0, 0.25)]      # 2048-dim
rights = [unit(c.DIN, 1, 2.0)]       # 4096-dim
intent = afi.assemble(lefts, rights, "E1 chain integration: synthetic exact left/right at L23 QSA",
                      [{"path": "source.txt", "sha256": digest}])
assert intent["schema"] == c.INTENT and intent["tensor"] == c.TENSOR
policy = {"schema": c.POLICY, "model": "synthetic-trunk.gguf", "runtime_sha256": "a"*64,
          "trunk_sha256": "b"*64, "live_rank": 4, "max_delta_frobenius": 2,
          "max_total_frobenius": 2, "parent": None}
p_raw, i_raw = c.json_bytes(policy), c.json_bytes(intent)
(root/"policy.json").write_bytes(p_raw); (root/"intent.json").write_bytes(i_raw)
out = root/"packed"
run = subprocess.run([sys.executable, "-B", str(Path(c.__file__)), "compile",
                      "--policy", str(root/"policy.json"), "--intent", str(root/"intent.json"),
                      "--sources", str(root), "--out", str(out),
                      "--policy-sha", c.sha(p_raw), "--intent-sha", c.sha(i_raw)],
                     capture_output=True, text=True, timeout=60)
res = json.loads(run.stdout) if run.stdout.strip() else {"status": "NO_OUTPUT", "stderr": run.stderr}
print("CHAIN_STATUS:", res.get("status"), "rc:", run.returncode)
if res.get("status") == "COMPILED_CPU_NOT_ADMITTED":
    man = json.loads((out/"factor-manifest.json").read_bytes())
    print("E1_CHAIN_ASSEMBLE_TO_COMPILE_OK child_frobenius:", man["child"]["frobenius"],
          "total_rank:", man["total_rank"], "manifest_sha256:", res["manifest_sha256"][:16])
else:
    print("CHAIN_FAILED:", res); sys.exit(1)