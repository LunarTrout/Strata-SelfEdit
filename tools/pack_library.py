"""Convert the flat hand_contrast proposals in trials/projection/library.json into the
`lefts`/`rights` + `tensor` shape that `pack_factored_adapter` requires.

The library entries were captured as rank-1 flat vectors (`left` = output_dim 2048,
`right` = input_dim 4096).  `pack_factored_adapter` reads `proposal["tensor"]` and expects
`lefts`/`rights` as one row per rank, so a rank-1 entry becomes `lefts: [left]`,
`rights: [right]`.  The layer comes from the tensor name via the diagnostic catalog, not from
the entry, which is why `pack_factored_adapter` rejects an `entries[].layer` field.

Usage: python tools/pack_library.py
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

LAYER_TENSOR = {3: "blk.3.attn_output.weight", 7: "blk.7.attn_output.weight",
                11: "blk.11.attn_output.weight", 15: "blk.15.attn_output.weight",
                19: "blk.19.attn_output.weight", 23: "blk.23.attn_output.weight",
                27: "blk.27.attn_output.weight", 31: "blk.31.attn_output.weight",
                35: "blk.35.attn_output.weight", 39: "blk.39.attn_output.weight"}


def main():
    library = json.loads((ROOT / "trials" / "projection" / "library.json").read_text(encoding="utf-8"))
    out_dir = ROOT / "trials" / "projection" / "pack-ready"
    out_dir.mkdir(parents=True, exist_ok=True)
    entries = []
    for item in library["entries"]:
        layer = item["layer"]
        tensor = LAYER_TENSOR.get(layer)
        if tensor is None:
            raise SystemExit(f"{item['name']}: layer {layer} is not a QSA output layer")
        src = Path(item["proposal"])
        proposal = json.loads(src.read_text(encoding="utf-8"))
        if "left" not in proposal or "right" not in proposal:
            raise SystemExit(f"{item['name']}: proposal has no flat left/right")
        rank = proposal.get("rank", 1)
        if rank != 1:
            raise SystemExit(f"{item['name']}: rank {rank} is not supported by this converter")
        dest = out_dir / (src.stem + ".pack.json")
        packed = {
            "kind": proposal.get("kind", "hand_contrast"),
            "rank": 1,
            "tensor": tensor,
            "lefts": [proposal["left"]],
            "rights": [proposal["right"]],
            "magnitude": proposal.get("magnitude"),
            "target_shift": proposal.get("target_shift"),
            "gain": proposal.get("gain"),
            "source": proposal.get("source"),
            "donor": proposal.get("donor"),
            "library_name": item["name"],
            "library_position": item.get("position"),
            "library_target": item.get("target"),
            "library_offset": item.get("offset"),
        }
        dest.write_text(json.dumps(packed, ensure_ascii=False) + "\n", encoding="utf-8")
        entries.append({"layer": layer, "tensor": tensor, "name": item["name"],
                        "proposal": dest.relative_to(ROOT).as_posix()})
        print(f"{item['name']:10s} layer {layer:2d} -> {tensor}")
        print(f"           {dest.relative_to(ROOT).as_posix()}")
    print("\nentries for pack_factored_adapter:")
    print(json.dumps([{"proposal": e["proposal"]} for e in entries], ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())