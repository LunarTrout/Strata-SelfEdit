"""Prepare the Swift trunk for Strata's separate --ple-gguf option.

Three jobs, all of them about turning a downloaded checkpoint into the one file this engine opens:

  * the PLE table lives in shard 2 of the Swift GGUFs, so shard 1 becomes the `--native` trunk and stops
    claiming to be half of a split (split.count 2 -> 1, split.tensors.count -> what the file really holds);
  * the checkpoint counts its draft layer as a layer: `block_count = 41`, `nextn_predict_layers = 1`, and one
    `attention.compress_ratios` / `attention.recurrent_layers` entry per block.  The engine compiles the layer
    count into its kernels (`geometries/q4_lite.hpp`: 40) and derives full attention from
    `full_attention_interval` alone (`layer % interval == interval - 1`), so the 41st block is a contradiction
    it refuses before any weight is read - "compress_ratios[40] = 4, but full_attention_interval = 4 makes
    layer 40 linear attention".  The trunk therefore carries the 40 real layers only.  Nothing here drafts: the
    lease config runs with drafting off and no --mtp, exactly as the ordinary Qwen config does, and a draft
    layer for speculation is packed on its own (`tools/mtp_pack.py`, `models/qwen4/mtp/rt`).
  * llama.cpp's converter writes four tensors of every GDN layer MERGED - matmuls that read one input, stored
    as `[a | b]` so the runtime touches the weights once (qwen4exp.py's `_SHARED_INPUT_MERGES`).  This engine
    has no merged path: `src/core/layout.cpp` names the parts (`attn_qkv` + `attn_gate`, `ssm_beta` +
    `ssm_alpha`, `hc_*_down` + `hc_*_inject`) and `src/core/weights.cpp` refuses the row that says "this pack
    holds the tensor only in its GGUF form" when nothing serves that name.  So the prepared trunk splits them
    back into the pairs the kernels look up.

A split is a RE-LAYOUT, not a conversion: every part starts on a block boundary of its own rows (each merged
tensor's inner axis is n_embd or hc_dim, a whole number of ggml blocks), so both halves point at the SAME bytes
as the merged tensor.  Nothing is dequantized, duplicated or resized - Swift's IQ2_XXS gate/up experts and its
Q8_0 projections keep the size that is this checkpoint's advantage over the Q4_K/Q6_K Qwen4 file.

Everything is streamed: metadata KV pairs and tensor entries are copied byte for byte except the ones above,
and GGUF tensor offsets are relative to the data section - which moves with the header - so no weight offset has
to be recomputed.  The dropped MTP block's weights stay in the file as an unused tail (0.45 GiB of dead bytes:
removing their table entries is what removes them; compacting the data would move every offset for nothing).
Re-running on a trunk that already holds all of this is a no-op.
"""
from pathlib import Path
import struct
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "Strata/runtime/bin/tools"))
from gguf_reader import BLOCK_GEOMETRY, GGUFFile, GGUF_META

GGUF_MAGIC = 0x46554747

# The metadata keys that describe one layer each: their lists must shrink with block_count, or a reader that
# walks them by layer index reads past the trunk (read_geometry compares compress_ratios[l] against the
# full-attention pattern for every l < block_count and refuses the first disagreement).
PER_LAYER_KEYS = ("attention.compress_ratios", "attention.recurrent_layers")

INT_STRUCT = {"u8": "<B", "i8": "<b", "u16": "<H", "i16": "<h", "u32": "<I", "i32": "<i",
              "u64": "<Q", "i64": "<q", "f32": "<f", "f64": "<d"}


def layer_of(name):
    """The layer index of a tensor name, or None for the tensors that belong to no layer."""
    return int(name.split(".", 2)[1]) if name.startswith("blk.") else None


def suffix_of(name):
    """The part of a tensor name after its layer, or None for a tensor with no layer."""
    return name.split(".", 2)[2] if layer_of(name) is not None else None


def merged_parts(metadata, arch):
    """merged tensor suffix -> ((split suffix, its out-count), ...), in file order.

    The counts come from the file's own geometry keys and never from arithmetic on a merged shape: a wrong split
    decodes to plausible weights, which is the one failure this loader cannot see.
    """
    def key(name):
        return metadata[f"{arch}.{name}"]

    ssm_value = key("ssm.inner_size")
    heads = key("ssm.time_step_rank")
    low_rank = key("hyper_connection.low_rank")
    hc = key("hyper_connection.count")
    return {
        "attn_qkv_gate.weight": (("attn_qkv.weight", 2 * key("ssm.state_size") * key("ssm.group_count") + ssm_value),
                                 ("attn_gate.weight", ssm_value)),
        "ssm_beta_alpha.weight": (("ssm_beta.weight", heads), ("ssm_alpha.weight", heads)),
        "hc_attn_down_inject.weight": (("hc_attn_down.weight", low_rank), ("hc_attn_inject.weight", hc)),
        "hc_ffn_down_inject.weight": (("hc_ffn_down.weight", low_rank), ("hc_ffn_inject.weight", hc)),
    }


def scan(source):
    """One shard as raw byte spans - (key, start, at, length, value) per metadata KV, (name, start, length) per
    tensor entry - plus what each span says.  `at` is where a value's type word sits inside its own span; the
    spans are what gets copied, the parsed values only answer the questions below.
    """
    gguf = GGUFFile(source)
    with source.open("rb") as stream:
        magic, version, n_tensors, n_kv = struct.unpack("<IIQQ", stream.read(24))
        if magic != GGUF_MAGIC or version != 3:
            raise ValueError(f"{source.name}: not a GGUF v3 file ({magic:#x}, v{version})")
        kvs = []
        for _ in range(n_kv):
            start = stream.tell()                 # the span includes the key: its length prefix comes first
            key = gguf._str(stream)
            at = stream.tell() - start            # and the value starts at the type word, relative to the span
            value = gguf._value(stream)
            kvs.append((key, start, at, stream.tell() - start, value))
        tensors = []
        for _ in range(n_tensors):
            start = stream.tell()
            name = gguf._str(stream)
            (n_dims,) = gguf._unpack(stream, "<I")
            gguf._unpack(stream, f"<{gguf._count(stream, n_dims, 8, 'dimensions')}Q")
            gguf._unpack(stream, "<IQ")
            tensors.append((name, start, stream.tell() - start))
    return gguf, kvs, tensors


def read_span(source, start, length):
    with source.open("rb") as stream:
        stream.seek(start)
        return stream.read(length)


def patched_integer(raw, at, value):
    """Re-pack one scalar KV's value at the width it already has (u32 stays u32); anything else is copied."""
    fmt = INT_STRUCT[GGUF_META[struct.unpack_from("<I", raw, at)[0]][0]]
    return raw[:at + 4] + struct.pack(fmt, value)


def truncated_array(raw, at, layers):
    """Re-count a per-layer array to `layers` elements; the elements stay exactly as the converter wrote them."""
    _kind, element, count = struct.unpack_from("<IIQ", raw, at)
    _, size = GGUF_META[element]
    if size is None:
        raise ValueError(f"a {GGUF_META[element][0]} array: truncation needs fixed-width elements")
    return raw[:at + 8] + struct.pack("<Q", layers) + raw[at + 16:at + 16 + layers * size]


def tensor_entry(name, shape, type_id, offset):
    """One tensor-info entry written the way GGUF v3 spells it: key length, key, rank, dimensions, type, offset."""
    encoded = name.encode("utf-8")
    return (struct.pack("<Q", len(encoded)) + encoded + struct.pack("<I", len(shape)) +
            struct.pack(f"<{len(shape)}Q", *shape) + struct.pack("<IQ", type_id, offset))


def prepare(source, destination):
    gguf, kvs, tensors = scan(source)
    arch = gguf.metadata["general.architecture"]
    blocks = gguf.metadata[f"{arch}.block_count"]
    mtp = gguf.metadata.get(f"{arch}.nextn_predict_layers", 0)
    layers = blocks - mtp

    # The shard shape this trunk has always demanded: shard 1 of the two, holding everything but the PLE table.
    if (gguf.metadata.get("split.no"), gguf.metadata.get("split.count")) != (0, 2):
        raise ValueError("Expected shard 1 of 2")
    total = gguf.metadata.get("split.tensors.count")
    if total != len(tensors) + 1 or any(name == "per_layer_token_embd.weight" for name, _, _ in tensors):
        raise ValueError("Expected a trunk missing only the separate PLE tensor")

    merged = merged_parts(gguf.metadata, arch)
    infos = {t.name: t for t in gguf.tensors}

    def table():
        """The trunk's final tensor entries in the file's own order: (name, bytes | (start, length)).

        A merged tensor becomes two entries that point INSIDE its own data - the first at the merged offset, the
        second past the first part's rows.  Row sizes come from the ggml block geometry of the tensor's type, so
        a boundary that is not whole blocks is an error here and not a wrong offset in the engine.
        """
        for name, start, length in tensors:
            if layer_of(name) is not None and layer_of(name) >= layers:
                continue                                          # the draft block leaves with its metadata
            suffix = suffix_of(name)
            info = infos[name]
            if suffix not in merged:
                yield (name, (start, length))
                continue
            if len(info.shape) != 2:
                raise ValueError(f"{name}: a merged tensor must be 2-D, got {info.shape}")
            parts = merged[suffix]
            if sum(count for _, count in parts) != info.shape[1]:
                raise ValueError(f"{name}: its {sum(c for _, c in parts)} part rows do not fill the {info.shape[1]}"
                                 " merged rows - the geometry keys and the file disagree")
            block_elems, block_bytes = BLOCK_GEOMETRY[info.type_name]
            if info.shape[0] % block_elems:
                raise ValueError(f"{name}: {info.shape[0]} inner elements are not whole {block_elems}-element blocks")
            row = info.shape[0] // block_elems * block_bytes
            entries = []
            offset = info.offset
            for part_suffix, count in parts:
                plain = f"blk.{layer_of(name)}.{part_suffix}"
                entries.append((plain, tensor_entry(plain, [info.shape[0], count], info.type_id, offset)))
                offset += count * row
            yield from entries

    pairs = list(table())
    wanted = {name for name, _ in pairs}

    def header():
        """The final metadata KV pairs: verbatim except the MTP key, block_count and the split counts."""
        out = []
        for key, start, at, length, _value in kvs:
            raw = read_span(source, start, length)
            if key == f"{arch}.nextn_predict_layers" and mtp:
                continue                                          # the draft block leaves with its tensors
            elif key == f"{arch}.block_count":
                raw = patched_integer(raw, at, layers)
            elif key == "split.count":
                raw = patched_integer(raw, at, 1)
            elif key == "split.tensors.count":
                raw = patched_integer(raw, at, len(pairs))
            elif any(key.endswith("." + suffix) for suffix in PER_LAYER_KEYS):
                count = struct.unpack_from("<Q", raw, at + 8)[0]
                if count != layers:
                    raw = truncated_array(raw, at, layers)
            out.append(raw)
        return out

    def ready():
        """Is `destination` already this trunk?  Then the copy is skipped and the bat stays idempotent."""
        if not destination.exists():
            return False
        existing = GGUFFile(destination)
        metadata = existing.metadata
        if metadata.get("split.count") != 1 or metadata.get("split.tensors.count") != len(existing.tensors):
            return False
        if metadata.get(f"{arch}.block_count") != layers:
            return False
        if f"{arch}.nextn_predict_layers" in metadata:
            return False
        for key in PER_LAYER_KEYS:
            value = metadata.get(f"{arch}.{key}")
            if isinstance(value, list) and len(value) != layers:
                return False
        return {t.name for t in existing.tensors} == wanted

    if ready():
        return

    meta = header()
    with destination.with_suffix(".partial").open("wb") as out, source.open("rb") as src:
        out.write(struct.pack("<IIQQ", GGUF_MAGIC, 3, len(pairs), len(meta)))
        for raw in meta:
            out.write(raw)
        for name, payload in pairs:
            if isinstance(payload, bytes):
                out.write(payload)
                continue
            start, length = payload
            src.seek(start)
            remaining = length
            while remaining:
                chunk = src.read(min(remaining, 1 << 20))
                out.write(chunk)
                remaining -= len(chunk)
        out.write(bytes((-out.tell()) % gguf.alignment))           # the data section starts aligned, as GGUF says
        src.seek(gguf.data_start)
        while True:
            chunk = src.read(1 << 24)
            if not chunk:
                break
            out.write(chunk)

    destination.with_suffix(".partial").replace(destination)


if __name__ == "__main__":
    prepare(Path(sys.argv[1]), Path(sys.argv[2]))