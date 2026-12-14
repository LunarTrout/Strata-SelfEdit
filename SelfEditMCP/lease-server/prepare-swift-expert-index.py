from pathlib import Path
import runpy
import sys
import re

tools = runpy.run_path(str(Path(__file__).with_name("prepare-swift-trunk.py")))
trunk = tools["GGUFFile"](Path(sys.argv[1]))
index = Path(sys.argv[2]) / "native_experts.txt"
arch = trunk.metadata["general.architecture"]
blocks = trunk.metadata[f"{arch}.block_count"]
layers = blocks - trunk.metadata.get(f"{arch}.nextn_predict_layers", 0)
header, *rows = index.read_text(encoding="utf-8").splitlines()
parsed = [row.split() for row in rows if row.strip()]
if [int(row[0]) for row in parsed] not in (list(range(layers)), list(range(blocks))):
    raise ValueError("Unexpected expert layers in Swift pack")
kept = parsed[:layers]
total = int(kept[-1][3]) + int(kept[-1][4]) * trunk.metadata[f"{arch}.expert_count"]
header, replacements = re.subn(r"(?<=, total )\d+", str(total), header)
if replacements != 1:
    raise ValueError("Missing expert total in pack header")
content = header + "\n" + "\n".join(" ".join(row) for row in kept) + "\n"
if index.read_text(encoding="utf-8") != content:
    temporary = index.with_suffix(".tmp")
    temporary.write_text(content, encoding="utf-8")
    temporary.replace(index)
print(f"Swift SelfEdit expert index: {layers} trunk layers; optional MTP layers excluded")
