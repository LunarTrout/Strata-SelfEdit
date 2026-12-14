"""Tokenize the 2048 workspace episode's task text into the ids the engine's chat path sees.

mk_tokens.py takes a bench suite and a case id, but the 2048 episode lives in a trial manifest
rather than in bench/, so this reads trials/manifests/2048-move-workspace-fresh.json instead and
renders the case's input.task through the same chat template.  The ids are what a circuit
diagnostic or a capture_decode needs at a position.

Uses the Strata runtime interpreter, not the one python.cmd resolves: strata_tokenizer imports
`regex`, which is present in Strata/runtime/bin/python and absent from the python.cmd
interpreter.  That mismatch cost one failed run before it was noticed.

    python tools/mk-2048-tokens.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BIN = Path("C:/Users/epicc/Desktop/StrataPortable/Strata/runtime/bin")
TOKDIR = Path("C:/Users/epicc/Desktop/StrataPortable/models/qwen4/pack/tokenizer")
TEMPLATE = BIN / "serve" / "chat_template.jinja"
MANIFEST = ROOT / "trials" / "manifests" / "2048-move-workspace-fresh.json"
OUT = ROOT / "trials" / "tokens" / "2048-move-ws.tokens"

sys.path.insert(0, str(BIN))
sys.path.insert(0, str(BIN / "tools"))


def load_tokenizer(tokenizer_dir: Path = TOKDIR):
    import strata_tokenizer as ST
    vocab = json.loads((tokenizer_dir / "vocab.json").read_text(encoding="utf-8"))
    tokens = [None] * len(vocab)
    for text, index in vocab.items():
        tokens[index] = text
    merges = (tokenizer_dir / "merges.txt").read_text(encoding="utf-8").split("\n")
    types = json.loads((tokenizer_dir / "token_type.json").read_text())
    try:
        cfg = json.loads((tokenizer_dir / "tokenizer.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        cfg = {}
    return ST.Tokenizer(tokens, merges, types, cfg.get("pre") or "qwen35",
                        cfg.get("special_ids") or None)


def main() -> None:
    tok = load_tokenizer()
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    case = manifest["groups"][0]["cases"][0]
    task = (case.get("input") or {}).get("task") or ""
    if not task:
        raise SystemExit("the manifest case has no input.task")

    from serve.frontend import ChatTemplate
    rendered = ChatTemplate(TEMPLATE).render([{"role": "user", "content": task}], None, True)
    ids = tok.encode(rendered, parse_special=True)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(" ".join(str(i) for i in ids), encoding="utf-8")
    # ascii() rather than repr(): the console is cp1251 and the task text carries characters
    # with no cp1251 mapping.
    print(f"case={case['id']} task_chars={len(task)} rendered_chars={len(rendered)} "
          f"tokens={len(ids)} out={OUT.name}")
    print("tail_decoded=" + ascii(tok.decode(ids[-24:])))


if __name__ == "__main__":
    main()