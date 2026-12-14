"""CPU verification of the COMMIT/ABORT template oracle (docs/A1_COMMIT_ABORT_CASE_TEMPLATE.md).

Transition table: COMMIT -> tentative T; ABORT -> previous committed C. Confirms the 4 demo answers
and the mirror/selective property: a bias toward one version breaks exactly one branch.
"""
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def final_state(committed, tentative, op):
    return tentative if op == "COMMIT" else committed


# Pair 1: C=3 T=7 ; Pair 2: C=5 T=9
cases = [
    ("1a", 3, 7, "COMMIT", 7),
    ("1b", 3, 7, "ABORT", 3),
    ("2a", 5, 9, "COMMIT", 9),
    ("2b", 5, 9, "ABORT", 5),
]

print("oracle answers:")
ok = True
for name, c, t, op, want in cases:
    got = final_state(c, t, op)
    ok &= got == want
    print(f"  {name} {op}: got {got} want {want} {'OK' if got == want else 'MISMATCH'}")
print("all oracle answers correct:", ok)

# Mirror property: bias-tentative answers T for every case; bias-committed answers C.
bias_tent = [final_state(c, t, op) if False else t for _, c, t, op, _ in cases]
bias_comm = [c for _, c, t, op, _ in cases]
oracle = [w for *_, w in cases]
print("bias-tentative outputs:", bias_tent, "breaks ABORT cases (1b,2b):", bias_tent[1] != oracle[1] and bias_tent[3] != oracle[3])
print("bias-committed outputs:", bias_comm, "breaks COMMIT cases (1a,2a):", bias_comm[0] != oracle[0] and bias_comm[2] != oracle[2])
print("selective signature achievable (each bias breaks exactly one branch type):",
      (bias_tent[0] == oracle[0] and bias_tent[2] == oracle[2] and bias_tent[1] != oracle[1] and bias_tent[3] != oracle[3]) and
      (bias_comm[1] == oracle[1] and bias_comm[3] == oracle[3] and bias_comm[0] != oracle[0] and bias_comm[2] != oracle[2]))