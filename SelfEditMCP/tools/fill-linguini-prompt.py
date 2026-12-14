"""Fill the linguini-0 prompt into trials/manifests/bbeh-linguini-alone.json.

The manifest was hand-written with PLACEHOLDER_PROMPT so its note and promotion could be
reviewed on their own; the prompt itself is long and belongs to the published case, so it is
copied from bench/bbeh23.json rather than retyped.  Running this twice is harmless.
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BENCH = ROOT / "bench" / "bbeh23.json"
MANIFEST = ROOT / "trials" / "manifests" / "bbeh-linguini-alone.json"


def main() -> None:
    data = json.loads(BENCH.read_text(encoding="utf-8"))
    case = next((c for c in data["cases"] if c["id"] == "linguini-0"), None)
    if case is None:
        raise SystemExit("linguini-0 is not in bbeh23.json")

    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    target = manifest["groups"][0]["cases"][0]
    if target["id"] != "linguini-0":
        raise SystemExit(f"unexpected case {target['id']!r}")

    target["input"]["prompt"] = case["input"]
    # Keep the oracle in step with the published target rather than trusting the hand-written
    # one, so a change upstream propagates.
    target["oracle"]["answer"] = case["target"]
    target["max_tokens"] = case.get("max_tokens") or target["max_tokens"]

    MANIFEST.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
                        encoding="utf-8")
    print(f"filled {MANIFEST.name}: prompt {len(case['input'])} chars, "
          f"oracle {ascii(case['target'])}, max_tokens {target['max_tokens']}")


if __name__ == "__main__":
    main()