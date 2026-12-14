"""Prove evaluator FAILS CLOSED on runtime mismatch (CPU only, no GPU/weights).

Historical P1 trial bdb6f639a7d783aff41aad77 recorded identity.trial_runtime=80807457...;
live Fixed engine runs 4c932ecb.... research_gate.evidence must raise on the mismatch,
so the old baseline cannot be reused as evidence under the live runtime.
"""
import sys
from pathlib import Path

ROOT = Path(r"C:\Users\epicc\Desktop\StrataPortable\SelfEditMCP")
sys.path.insert(0, str(ROOT))
import research_gate as rg  # noqa: E402

LIVE = "4c932ecbc590ef85b05c5b53940f6cfff1bd4cb1c9fe29e4063be52c686159c8"
HIST = "8080745775ad2d80685eac8c58fb87c8ce6c021a501c3145e59f70e760cd30b1"

# 1) mismatched (live) runtime against historical trial -> must raise (fail closed)
try:
    rg.evidence(ROOT, "bdb6f639a7d783aff41aad77", "aded032707cd7219ccbdaf7c", "parent-x", LIVE)
    print("FAIL: no raise on runtime mismatch")
except ValueError as e:
    print("PASS fail-closed on runtime mismatch:", str(e)[:90])

# 2) control: matching historical runtime passes the runtime check (raises later only if other gates fail)
try:
    rg.evidence(ROOT, "bdb6f639a7d783aff41aad77", "aded032707cd7219ccbdaf7c", "parent-x", HIST)
    print("NOTE: historical runtime passed runtime gate (other gates may still apply)")
except ValueError as e:
    msg = str(e)
    print("historical-runtime call raised:", msg[:90], "(runtime gate OK)" if "runtime" not in msg.lower() else "(runtime mismatch?)")