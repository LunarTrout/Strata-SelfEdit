"""Measure the true causal effect of every library entry, one at a time.

For each entry: read the baseline next-token margin on the failing prefix, apply the
entry live, re-read the margin, disable it again.  Two prefixes are scored:

  fail  - the prompt the bare model got wrong (letters ordered target vs. its pick)
  donor - a correct reasoning trace for the same task (regression control: a real
          improvement must not destroy a trace the model already solves)

Everything goes through the MCP server, so the numbers are exactly the ones an agent
inside the loop would see.  Writes trials/harness/entry_sweep.json and prints a table.
"""
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
from episode_harness import MCPClient  # noqa: E402

LIB = HERE / "trials/projection/library.json"
FAIL = "trials/projection/max_ex0.tokens"
DONOR = "trials/projection/donor_correct0.tokens"
LETTERS = ["E", "D"]


def margin(client, tokens_file):
    res = client.call("answer_margin", {"tokens_file": tokens_file, "letters": LETTERS})
    data = res.get("result", res) if isinstance(res, dict) else {}
    scores = data.get("letter_logits") or {}
    return {k: float(v) for k, v in scores.items()}, data


def main():
    client = MCPClient(HERE / "server.py")
    client.initialize()
    entries = json.loads(LIB.read_text(encoding="utf-8"))["entries"]

    base_fail, raw = margin(client, FAIL)
    base_donor, _ = margin(client, DONOR)
    print(f"base fail={base_fail} donor={base_donor}", flush=True)
    print(f"  raw keys: {list(raw)[:8]}", flush=True)

    rows = []
    for entry in entries:
        applied = client.call("apply_factored_live", {"proposal": entry["proposal"],
                                                     "layer": entry["layer"], "enable": True})
        try:
            fail, _ = margin(client, FAIL)
            donor, _ = margin(client, DONOR)
        finally:
            client.call("apply_factored_live", {"proposal": entry["proposal"],
                                               "layer": entry["layer"], "enable": False})
        target = entry["target"]
        other = [l for l in LETTERS if l != target][0]
        row = {
            "name": entry["name"], "layer": entry["layer"], "target": target,
            "fail_target_delta": fail.get(target, 0.0) - base_fail.get(target, 0.0),
            "fail_gap_delta": (fail.get(target, 0.0) - fail.get(other, 0.0))
                              - (base_fail.get(target, 0.0) - base_fail.get(other, 0.0)),
            "donor_target_delta": donor.get(target, 0.0) - base_donor.get(target, 0.0),
            "fail_after": fail, "donor_after": donor,
            "applied": applied if isinstance(applied, dict) else None,
        }
        rows.append(row)
        print(f"{entry['name']:12s} L{entry['layer']:<3d} gap_delta={row['fail_gap_delta']:+.3f} "
              f"target_delta={row['fail_target_delta']:+.3f} donor_delta={row['donor_target_delta']:+.3f}", flush=True)

    rows.sort(key=lambda r: r["fail_gap_delta"], reverse=True)
    out = HERE / "trials/harness/entry_sweep.json"
    out.write_text(json.dumps({"letters": LETTERS, "base_fail": base_fail, "base_donor": base_donor,
                               "rows": rows, "ts": time.time()}, indent=1), encoding="utf-8")
    print("best:", rows[0]["name"] if rows else None, "->", out)


if __name__ == "__main__":
    main()
