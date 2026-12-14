"""Generate harder variants of the state-transition family with computed oracles.

EVALUATION.md: "Если текущая модель ... уверенно решает весь пакет, усложняй испытания до
появления воспроизводимого затруднения."  At reasoning_budget_tokens 4000 the bare Qwen solves
all three published cases (trial 06aa62a6b62af6ab9545ca25), so the package no longer marks a
boundary.  These cases move one substantial factor at a time:

  hard-long-44      trace length 30 -> 44 swaps (does the trace still fit the budget?)
  hard-readback     a mid-sequence readback: the answer depends on a state 18 swaps back
  hard-uninvolved   the final swap names P0/P7 but the question asks about P3 and P5,
                    so the model must compute the whole final state, not just the pair
  hard-counterfactual  swap 17 is replaced; the answer depends on replaying 17..N, which a
                    running trace does not give
  hard-history      a count over every state, not the last one: the history must be kept

Each case carries its own oracle pattern built from the simulated state, so the grader never
depends on the model being right.  Seeded, so the package is reproducible.
"""
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PEOPLE = 8


def swap_sequence(n, seed):
    rnd = random.Random(seed)
    return [tuple(rnd.sample(range(PEOPLE), 2)) for _ in range(n)]


def states_after(swaps):
    """states_after[i] = ownership vector after the first i swaps (states_after[0] = initial).

    The index is the swap count, not the swap number minus one: "after swap 12" is states_after[12].
    Getting this off by one made the first readback case ungradeable — the model's trace matched the
    simulation at every swap and still failed the oracle (trial 42cbfb120dbc3606746d3065).
    """
    st = list(range(PEOPLE))
    out = [list(st)]
    for a, b in swaps:
        st[a], st[b] = st[b], st[a]
        out.append(list(st))
    return out


def fmt(swaps):
    return "\n".join(f"{i + 1}. P{a}<->P{b}" for i, (a, b) in enumerate(swaps))


def oracle_pattern(values):
    """Regex that accepts exactly these O-indices in order, any non-O text between them."""
    body = r"(?:(?!\bO\d+\b).)*".join(rf"\bO{v}\b" for v in values)
    return rf"(?is)^(?:(?!\bO\d+\b).)*{body}(?:(?!\bO\d+\b).)*$"


HEADER = ("Each person initially owns the same-index object (P0 owns O0, etc.). Every operation "
          "swaps the objects held by the two named people. Work through these swaps in order:\n")


def case_hard_long(seed=4401):
    """44 listed swaps plus a 45th "one more" swap, as in the published family.

    The first version of this case reused swaps[-1] as the "one more" swap, so the prompt listed
    P6<->P4 as swap 44 and then asked to process it again; the oracle was computed from st[-2]/st[-1]
    and graded the correct answer [7,5,5,7] as a fail (trial 42cbfb120dbc3606746d3065).  The final
    swap is now drawn separately and forced to differ from the last listed one.
    """
    swaps = swap_sequence(44, seed)
    rnd = random.Random(seed + 1)
    a, b = rnd.sample(range(PEOPLE), 2)
    while (a, b) == swaps[-1] or (b, a) == swaps[-1]:
        a, b = rnd.sample(range(PEOPLE), 2)
    st = states_after(swaps)              # st[-1] = state after the 44 listed swaps
    before = (st[-1][a], st[-1][b])
    after_vec = list(st[-1])
    after_vec[a], after_vec[b] = after_vec[b], after_vec[a]
    after = (after_vec[a], after_vec[b])
    prompt = (HEADER + fmt(swaps) +
              f"\nNow process one more swap: P{a}<->P{b}. Give four values precisely as "
              f"BEFORE P{a} (object) P{b} (object); AFTER P{a} (object) P{b} (object). "
              "No other text in the final answer.")
    return {"id": "hard-long-44", "input": {"prompt": prompt},
            "oracle": {"pattern": oracle_pattern(list(before) + list(after))},
            "graders": [{"id": "regex"}],
            "note": f"44 swaps, seed {seed}, one-more swap P{a}<->P{b} (differs from swap 44)"}


def case_hard_readback(seed=3002):
    swaps = swap_sequence(30, seed)
    st = states_after(swaps)
    # readback at swap 12 and swap 26 for two people neither of which is trivially last
    p1, p2 = 3, 6
    prompt = (HEADER + fmt(swaps) +
              f"\nGive four values precisely as: after swap 12, P{p1} owned (object) and "
              f"P{p2} owned (object); after swap 26, P{p1} owned (object) and P{p2} owned "
              "(object). No other text in the final answer.")
    return {"id": "hard-readback", "input": {"prompt": prompt},
            "oracle": {"pattern": oracle_pattern([st[12][p1], st[12][p2], st[26][p1], st[26][p2]])},
            "graders": [{"id": "regex"}],
            "note": f"30 swaps, seed {seed}, readback at swaps 12 and 26 for P{p1}/P{p2}"}


def case_hard_uninvolved(seed=2403):
    swaps = swap_sequence(24, seed)
    a, b = 0, 7
    # make sure the final swap really is P0<->P7 by appending it
    swaps = swaps + [(a, b)]
    st = states_after(swaps)
    p1, p2 = 3, 5
    prompt = (HEADER + fmt(swaps) +
              f"\nGive two values precisely as: after the final swap P{a}<->P{b}, P{p1} owned "
              f"(object) and P{p2} owned (object). No other text in the final answer.")
    return {"id": "hard-uninvolved", "input": {"prompt": prompt},
            "oracle": {"pattern": oracle_pattern([st[-1][p1], st[-1][p2]])},
            "graders": [{"id": "regex"}],
            "note": f"24 swaps + final P{a}<->P{b}, seed {seed}, question asks about P{p1}/P{p2} "
                    "which the final swap does not name"}


def case_hard_counterfactual(seed=3004):
    """Replay a modified middle swap: the state must be held as something replayable.

    The observed failure mode of the bare model is a running trace — it writes the full ownership
    vector after every swap and never revisits one.  A counterfactual at swap 17 forces it to either
    replay swaps 17..N from a held state or re-derive them, which the running trace does not give.
    """
    swaps = swap_sequence(30, seed)
    rnd = random.Random(seed + 2)
    a, b = rnd.sample(range(PEOPLE), 2)
    while (a, b) == swaps[16] or (b, a) == swaps[16]:
        a, b = rnd.sample(range(PEOPLE), 2)
    modified = list(swaps)
    modified[16] = (a, b)
    st_mod = states_after(modified)
    p = 6
    prompt = (HEADER + fmt(swaps) +
              f"\nNow suppose swap 17 had been P{a}<->P{b} instead of "
              f"P{swaps[16][0]}<->P{swaps[16][1]}. Give the object P{p} owned at the very end. "
              "No other text in the final answer.")
    return {"id": "hard-counterfactual", "input": {"prompt": prompt},
            "oracle": {"pattern": oracle_pattern([st_mod[-1][p]])},
            "graders": [{"id": "regex"}],
            "note": f"30 swaps, seed {seed}, swap 17 replaced by P{a}<->P{b}, asks P{p} at the end"}


def case_hard_history(seed=2405):
    """A question about the whole trace, not its end: count states where P3 held O7.

    The final-state questions in this family are answered by the last line of the trace.  A count
    over all states forces the model to keep the history, which a running trace discards.
    """
    swaps = swap_sequence(24, seed)
    st = states_after(swaps)          # st[0] = initial, st[i] = after i swaps
    p, target = 3, 7
    count = sum(1 for s in st if s[p] == target)
    prompt = (HEADER + fmt(swaps) +
              f"\nCounting the initial ownership and the state after every one of the {len(swaps)} "
              f"swaps, how many of those {len(st)} states had P{p} holding O{target}? "
              "Give one number. No other text in the final answer.")
    return {"id": "hard-history", "input": {"prompt": prompt},
            # strict: the answer must contain this number as its only standalone digit token
            "oracle": {"pattern": rf"(?is)^(?:(?!\b\d+\b).)*\b{count}\b(?:(?!\b\d+\b).)*$"},
            "graders": [{"id": "regex"}],
            "note": f"24 swaps, seed {seed}, count states where P{p} held O{target} (truth {count})"}


def main():
    cases = [case_hard_long(), case_hard_readback(), case_hard_uninvolved(),
             case_hard_counterfactual(), case_hard_history()]
    bundle = {
        "name": "state-transition-hard",
        "promotion": "diagnostic",
        "max_tokens": 5000,
        "reasoning_effort": "max",
        "reasoning_budget_tokens": 4000,
        "budget": {"max_total_tokens": 40000},
        "groups": [{"id": "hard", "defaults": {"driver": {"id": "pi_prompt", "version": "1"},
                                               "graders": [{"id": "regex"}]},
                    "cases": cases}],
    }
    out = ROOT / "trials" / "manifests" / "state-transition-hard.json"
    out.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for c in cases:
        print(f"{c['id']}: {c['oracle']['pattern'][:90]}...")
        print(f"   {c['note']}")
    print(f"\nwrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())