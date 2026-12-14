"""Verify hyperbaton-0 multi-GEN capture binding (CPU only): recompute segment SHA/length bindings."""
import hashlib
import json
import struct
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
F = r"C:\Users\epicc\AppData\Local\Temp\strata-astra-native-v2-0021db79ea224799b0916d33e3b4280f\hyperbaton0-multigen-max-a1491b05752c.response.json"


def ids_sha(ids):
    return hashlib.sha256(struct.pack("<%dI" % len(ids), *ids)).hexdigest()


d = json.load(open(F, encoding="utf-8"))
ch = d["choices"]
assert len(ch) == 1 and ch[0]["finish_reason"] == "stop", "not a single completed answer"
t = d["strata_dev_token_trace"]
print("schema", t["schema"], "runtime", t["runtime"][:12], "pid", t["engine_pid"])
HOT = 8192
for s in t["segments"]:
    p, e, dr = s["prompt_token_ids"], s["emitted_token_ids"], s["drain_token_ids"]
    done = s["native_done"]
    ok_p = ids_sha(p) == s["prompt_ids_sha256_le_u32"]
    ok_e = ids_sha(e) == s["emitted_ids_sha256_le_u32"]
    ok_len_p = len(p) == done.get("prompt_tokens")
    ok_len_e = len(e) + len(dr) == done.get("generated")
    cap = "OK" if len(p) <= HOT else "OVER_CAP"
    print("seg%d: prompt %d emitted %d drain %d | promptSHA %s emittedSHA %s lenP %s lenE %s | finish %s reused %s | max_new %d %s"
          % (s["segment_index"], len(p), len(e), len(dr), ok_p, ok_e, ok_len_p, ok_len_e,
             done.get("finish"), done.get("reused"), s["max_new"], cap))