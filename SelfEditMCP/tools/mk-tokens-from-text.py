"""Tokenize a plain text prompt with the engine tokenizer for scan positions.

Why this exists. Scans need real prefixes as token ids, and workspace cases carry their task text in files rather
than in a bench field, so reading that text keeps ids identical to what the engine would see.

Usage:  python tools/mk-tokens-from-text.py TEXT_FILE --out t.tokens [--force TEXT]
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

from mk_tokens import TEMPLATE, load_tokenizer  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("text_file")
    parser.add_argument("--out", required=True)
    parser.add_argument("--force", default="")
    options = parser.parse_args()

    from serve.frontend import ChatTemplate

    prompt = (ROOT / options.text_file).read_text(encoding="utf-8")
    rendered = ChatTemplate(TEMPLATE).render([{"role": "user", "content": prompt}], None, True) + options.force
    ids = load_tokenizer().encode(rendered, parse_special=True)
    out = ROOT / options.out
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(" ".join(str(i) for i in ids), encoding="utf-8")
    print(f"prompt {len(prompt)} chars rendered {len(rendered)} tokens {len(ids)} out {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
