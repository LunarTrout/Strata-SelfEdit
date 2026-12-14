"""Turn a bench case into the exact token ids the engine's chat path would see.

The engine's own tokenizer and chat template are used, so the ids fed to
`probe-paired.py --hot-server` are the ids a real `/v1/chat/completions` call
would produce for the same case. A forced answer opener can be appended so the
next predicted token is the answer token itself: that makes `--margin-tokens`
measure the model's commitment to each option at a single position, one
prefill, no generation.

    python tools/mk_tokens.py bbeh23 disambiguation_qa-0 --force "The answer is (" --out t.tokens
    python tools/mk_tokens.py --letters          # ids of "A".."H" in this tokenizer
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BIN = Path("C:/Users/epicc/Desktop/StrataPortable/Strata/runtime/bin")
TOKDIR = Path("C:/Users/epicc/Desktop/StrataPortable/models/qwen4/pack/tokenizer")
TEMPLATE = BIN / "serve" / "chat_template.jinja"

sys.path.insert(0, str(BIN))
sys.path.insert(0, str(BIN / "tools"))


def load_tokenizer(tokenizer_dir=TOKDIR):
    import strata_tokenizer as ST
    vocab = json.loads((tokenizer_dir / "vocab.json").read_text(encoding="utf-8"))
    tokens = [None] * len(vocab)
    for t, i in vocab.items():
        tokens[i] = t
    merges = (tokenizer_dir / "merges.txt").read_text(encoding="utf-8").split("\n")
    types = json.loads((tokenizer_dir / "token_type.json").read_text())
    try:
        cfg = json.loads((tokenizer_dir / "tokenizer.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        cfg = {}
    return ST.Tokenizer(tokens, merges, types, cfg.get("pre") or "qwen35", cfg.get("special_ids") or None)


def case_prompt(suite, case_id):
    path = ROOT / "bench" / f"{suite}.json"
    for case in json.loads(path.read_text(encoding="utf-8"))["cases"]:
        if case["id"] == case_id:
            return case
    raise SystemExit(f"{case_id} is not in {path}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("suite", nargs="?")
    ap.add_argument("case", nargs="?")
    ap.add_argument("--force", default="", help="text appended after the assistant header (a prefill)")
    ap.add_argument("--out", type=Path)
    ap.add_argument("--letters", action="store_true", help="print the ids of A..H and of their bracketed forms")
    args = ap.parse_args()
    tok = load_tokenizer()
    if args.letters:
        for letter in "ABCDEFGH":
            for form in (letter, " " + letter, "(" + letter):
                ids = tok.encode(form)
                print(f"{form!r:8s} ids={ids} back={[tok.decode([i]) for i in ids]}")
        return
    if not (args.suite and args.case and args.out):
        raise SystemExit("need SUITE CASE --out")
    from serve.frontend import ChatTemplate
    case = case_prompt(args.suite, args.case)
    rendered = ChatTemplate(TEMPLATE).render([{"role": "user", "content": case["input"]}], None, True)
    text = rendered + args.force
    ids = tok.encode(text, parse_special=True)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(" ".join(str(i) for i in ids), encoding="utf-8")
    print(f"case={args.case} prompt_chars={len(case['input'])} rendered_chars={len(rendered)} "
          f"force={args.force!r} tokens={len(ids)} out={args.out}")
    print("tail_decoded=" + repr(tok.decode(ids[-24:])))


if __name__ == "__main__":
    main()
