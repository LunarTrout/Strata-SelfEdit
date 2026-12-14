"""Convert Swift's unsupported expert pair to Q4_0 in the derived trunk."""
from pathlib import Path
import struct
import sys

import numpy as np

runtime = Path(__file__).resolve().parents[2] / "Strata/runtime/bin"
sys.path[:0] = [str(runtime / "tools"), str(runtime / "third_party/strata-gguf-py")]
from gguf_reader import GGUFFile
from gguf.constants import GGMLQuantizationType as Quant
from gguf.quants import dequantize, quantize


def convert(path, original):
    model = GGUFFile(path)
    original_model = GGUFFile(original)
    originals = {t.name: t for t in original_model.tensors}
    # The grouped CUDA down projection supports fewer formats than gate/up.
    targets = {t.name for t in original_model.tensors
               if (t.type_id == Quant.IQ1_M and t.name.endswith(("ffn_gate_exps.weight", "ffn_up_exps.weight")))
               or (t.type_id in {16, 17, 22} and t.name.endswith("ffn_down_exps.weight"))}
    if not targets:
        return
    positions = {}
    with path.open("r+b") as output, path.open("rb") as source, original.open("rb") as weights:
        _, _, tensor_count, metadata_count = struct.unpack("<IIQQ", source.read(24))
        model._pos = 24
        for _ in range(metadata_count):
            model._str(source)
            model._value(source)
        for _ in range(tensor_count):
            name = model._str(source)
            dims, = model._unpack(source, "<I")
            model._unpack(source, f"<{dims}Q")
            positions[name] = source.tell()
            model._unpack(source, "<IQ")
        edits = []
        output.seek(0, 2)
        for tensor in model.tensors:
            if tensor.name not in targets or tensor.type_id == Quant.Q4_0:
                continue
            original_tensor = originals[tensor.name]
            source_type = Quant(original_tensor.type_id)
            block_bytes = {Quant.IQ1_M: 56, Quant.IQ2_XXS: 66, Quant.IQ2_XS: 74, Quant.IQ2_S: 82}[source_type]
            offset = output.tell() - model.data_start
            padding = -offset % model.alignment
            output.write(bytes(padding))
            edits.append((positions[tensor.name], offset + padding))
            weights.seek(original_model.data_start + original_tensor.offset)
            remaining = original_tensor.expected_bytes()
            while remaining:
                raw = weights.read(min(remaining, block_bytes * 8192))
                if not raw:
                    raise ValueError(f"Truncated {tensor.name}")
                decoded = dequantize(np.frombuffer(raw, dtype=np.uint8), source_type)
                output.write(quantize(decoded, Quant.Q4_0).tobytes())
                remaining -= len(raw)
            print(f"{tensor.name}: {source_type.name} -> Q4_0", flush=True)
        for position, offset in edits:
            output.seek(position)
            output.write(struct.pack("<IQ", Quant.Q4_0, offset))


if __name__ == "__main__":
    convert(Path(sys.argv[1]), Path(sys.argv[2]))

