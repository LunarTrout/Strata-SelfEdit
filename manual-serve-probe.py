import os, subprocess, sys, time, threading, queue, json
from pathlib import Path

# Env override with the same default, so the probe can run from another checkout.
ROOT = Path(os.environ.get("SELFEDIT_ROOT") or r"C:\Users\epicc\Desktop\StrataPortable\SelfEditMCP")
PORTABLE = ROOT.parent
engine = ROOT / "strata-test-build" / "strata.exe"
cfg = Path(sys.argv[1])
ids = (ROOT / "engine-hook" / "probe-prompt.tokens").read_text().strip()
log = open(ROOT / "trials" / "manual-probe.log", "wb")
env = dict(os.environ, STRATA_L3_PF="1", STRATA_SELFEDIT_ALLOW_SERVE="1", STRATA_SELFEDIT_FILE=str(cfg),
           STRATA_PREFILL_CPU_SHARE="0")
model = PORTABLE / "models/qwen4"
profile = PORTABLE / "Strata/data/qwen4/expert-profile.bin"
cmd = [str(engine), "--gpu", "0", "--pack", str(model / "pack"),
       "--native", str(model / "Qwen4-35B-A3B-trunk40.gguf"),
       "--ple-gguf", str(model / "Qwen4-35B-A3B-ple.gguf"), "--ple-io", "direct",
       "--kv", "int8", "--max-context", "8192", "--prefill", "1024", "--spec", "6", "--spec-min-p", "0.7",
       "--pcie-frac", "0.35", "--expert-cache", "128", "--adapt-every", "0", "--expert-profile", str(profile),
       "--suffix-draft", "0", "--lookup-max-t", "0", "--serve", "--prompt-cache", "0"]
p = subprocess.Popen(cmd, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=log)
q = queue.Queue()
def reader():
    for raw in iter(p.stdout.readline, b""):
        q.put((time.time(), raw.decode("utf-8", "replace").rstrip()))
    q.put((time.time(), "<EOF>"))
threading.Thread(target=reader, daemon=True).start()
t0 = time.time()
ready = False
while time.time() - t0 < 600:
    try:
        t, line = q.get(timeout=0.5)
    except queue.Empty:
        continue
    print(f"{t-t0:7.2f} {line}", flush=True)
    if line.startswith("READY"):
        ready = True
        break
if not ready:
    print("no READY", file=sys.stderr)
    p.kill(); sys.exit(2)
req = (f"GEN 8 selfedit=off seed=1 dump_first_logits={ROOT}/trials/manual.logits "
       f"proj_dump={ROOT}/trials/manual.proj {ids}")
print("SEND", req[:120], flush=True)
t1 = time.time()
p.stdin.write((req + "\n").encode()); p.stdin.flush()
deadline = t1 + 90
done = False
while time.time() < deadline:
    try:
        t, line = q.get(timeout=0.5)
    except queue.Empty:
        continue
    print(f"{time.time()-t1:7.2f} {line}", flush=True)
    if line.startswith("DONE") or line.startswith("ERR"):
        done = True
        break
print("DONE_SEEN", done, "after", time.time()-t1, flush=True)
try:
    p.stdin.write(b"QUIT\n"); p.stdin.flush()
except Exception:
    pass
try:
    p.wait(timeout=30)
except subprocess.TimeoutExpired:
    p.kill()
print("exit", p.returncode)
