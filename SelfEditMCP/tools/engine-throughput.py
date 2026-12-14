"""Summarise decode and prefill throughput from the engine lease log, with cache-hit context.

Why this exists. Wall-clock outliers traced to generation speed; the log records tokens per second per request, so its
distribution says how much variance the engine itself contributes.

Usage:  python tools/engine-throughput.py
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DECODE = re.compile(r"(\d+) generated in (\d+) ms \(([\d.]+) tok/s\)")
PREFILL = re.compile(r"prompt (\d+) tokens .*?\(([\d.]+) tok/s\)")
HITS = re.compile(r"hit rate: ([\d.]+)%")


def main() -> int:
    log = ROOT / "lease-server" / "engine-lease.log"
    if not log.is_file():
        print("no lease log")
        return 1
    text = log.read_text(encoding="utf-8", errors="replace")
    decode = [(int(tokens), float(rate)) for tokens, _, rate in DECODE.findall(text)]
    prefill = [float(rate) for _, rate in PREFILL.findall(text)]
    hits = [float(value) for value in HITS.findall(text)]

    def describe(name, values):
        if not values:
            print(f"{name}: none recorded")
            return
        rates = sorted(v for _, v in values) if name.startswith("decode") else sorted(values)
        print(f"{name}: n={len(rates)} min={rates[0]:.1f} median={rates[len(rates)//2]:.1f} max={rates[-1]:.1f} tok/s")

    describe("decode", decode)
    describe("prefill", prefill)
    if hits:
        ordered = sorted(hits)
        print(f"expert-cache hit rate: min={ordered[0]:.1f}% median={ordered[len(ordered)//2]:.1f}% "
              f"max={ordered[-1]:.1f}% over {len(ordered)} requests")
    slowest = sorted(decode, key=lambda item: item[1])[:3]
    for tokens, rate in slowest:
        print(f"  slow decode: {rate:.1f} tok/s for {tokens} tokens -> {tokens / rate:.0f} s of generation")
    return 0


if __name__ == "__main__":
    sys.exit(main())
