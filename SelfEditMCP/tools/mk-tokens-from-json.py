"""Tokenize any JSON case file's prompt with the engine tokenizer and write comma-free ids.

Why this exists. The bench-only helper cannot reach regression cases, so directed-channel captures need tokens from
any verbatim case; reusing the engine tokenizer keeps the ids identical to a real chat request.

Usage:  python tools/mk-tokens-from-json.py CASE_FILE.json --out t.tokens [--force TEXT]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

from mk_tokens import TEMPLATE, load_tokenizer  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case_file")
    parser.add_argument("--out", required=True)
    parser.add_argument("--force", default="")
    options = parser.parse_args()

    data = json.loads((ROOT / options.case_file).read_text(encoding="utf-8"))
    case = data["cases"][0] if isinstance(data.get("cases"), list) else data
    prompt = case["input"]["prompt"] if isinstance(case.get("input"), dict) else case["input"]

    from serve.frontend import ChatTemplate

    rendered = ChatTemplate(TEMPLATE).render([{"role": "user", "content": prompt}], None, True) + options.force
    ids = load_tokenizer().encode(rendered, parse_special=True)
    out = ROOT / options.out
    out.write_text(" ".join(str(i) for i in ids), encoding="utf-8")
    print(f"case={case.get('id', '?')} tokens={len(ids)} out={out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
