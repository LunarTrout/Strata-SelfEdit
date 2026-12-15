"""CPU simulation of COMMIT/ABORT register-log protocol (ce2efe2a P01-P04).

Confirms oracle (final saved value) and the wrong-snapshot distractor (draft value at close), showing
the failure structure is well-defined and format-free distinguishable. CPU only, no GPU.
"""
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def simulate(ops):
    saved = None
    draft = None
    in_tx = False
    for op in ops:
        if op[0] == "store":
            if in_tx:
                draft = op[1]
            else:
                saved = op[1]
        elif op[0] == "open":
            in_tx = True
            draft = saved
        elif op[0] == "commit":
            saved = draft
            in_tx = False
        elif op[0] == "abort":
            in_tx = False  # draft discarded, saved unchanged
        elif op[0] == "read":
            pass
    return saved, draft


cases = {
    "P01": ("LYNX", [("store", "BARK"), ("open",), ("store", "ZINC"), ("commit",), ("read",)], "ZINC"),
    "P02": ("LYNX", [("store", "BARK"), ("open",), ("store", "ZINC"), ("abort",), ("read",)], "BARK"),
    "P03": ("MINT", [("store", "ZINC"), ("open",), ("store", "BARK"), ("abort",), ("read",)], "ZINC"),
    "P04": ("MINT", [("store", "ZINC"), ("open",), ("store", "BARK"), ("commit",), ("read",)], "BARK"),
}

for name, (start, ops, want) in cases.items():
    # seed saved with start value
    seeded = [("store", start)] + ops
    saved, draft = simulate(seeded)
    distractor = draft if draft is not None else saved
    print(f"{name}: oracle(saved)={saved} want={want} {'OK' if saved == want else 'MISMATCH'} | wrong-snapshot(draft)={distractor} distinct={saved != distractor}")