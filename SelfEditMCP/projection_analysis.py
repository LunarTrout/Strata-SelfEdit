"""CPU analysis for measured projection input/output pairs and low-rank proposals."""
import math
from pathlib import Path
import struct


def load_projection(prefix, input_format):
    """The runtime saves its 16-bit input verbatim. Name the verified GEMM encoding."""
    prefix = str(prefix)
    raw = Path(prefix + (".input.f32" if input_format == "f32" else ".input.u16")).read_bytes()
    if input_format == "fp16":
        x = tuple(value for value, in struct.iter_unpack("<e", raw))
    elif input_format == "bf16":
        x = tuple(struct.unpack("<f", struct.pack("<I", value << 16))[0]
                  for value, in struct.iter_unpack("<H", raw))
    elif input_format == "f32":
        x = tuple(value for value, in struct.iter_unpack("<f", raw))
    else:
        raise ValueError("input_format must be fp16, bf16 or f32.")
    y = tuple(value for value, in struct.iter_unpack("<f", Path(prefix + ".before.f32").read_bytes()))
    if not x or not y or not all(map(math.isfinite, (*x, *y))):
        raise ValueError("Expected finite, nonempty projection data.")
    return x, y


def logit_margin(logits, preferred_token, alternative_token):
    """One-token alternatives after a common prefix. Sequence scores need teacher forcing."""
    for token in (preferred_token, alternative_token):
        if type(token) is not int or not 0 <= token < len(logits):
            raise ValueError("Token outside the model vocabulary.")
    return float(logits[preferred_token] - logits[alternative_token])


def fit_rank_one(inputs, desired_deltas, protected_inputs, ridge=0.1, protection=10.0):
    """Fit a right factor to supplied target shifts and zero shift on protected inputs.

    The published artifact is a CPU proposal. It contains independent output/input factors
    and can be evaluated against held-out projection rows before native runtime integration.
    """
    import numpy as np

    x = np.asarray(inputs, dtype=np.float64)
    changes = np.asarray(desired_deltas, dtype=np.float64)
    if x.ndim != 2 or changes.ndim != 2 or not (0 < len(x) == len(changes)):
        raise ValueError("Each input row needs a target output-delta row.")
    protected = np.asarray(protected_inputs, dtype=np.float64)
    if not protected.size:
        protected = np.empty((0, x.shape[1]))
    if protected.ndim != 2 or protected.shape[1] != x.shape[1]:
        raise ValueError("Protected inputs must have the same input width.")
    if not all(np.isfinite(v).all() for v in (x, changes, protected)):
        raise ValueError("Sample values must be finite.")
    if not math.isfinite(ridge) or ridge <= 0 or not math.isfinite(protection) or protection < 0:
        raise ValueError("Expected a positive ridge and nonnegative protection.")
    _, singular, vh = np.linalg.svd(changes, full_matrices=False)
    if not singular.size or singular[0] == 0:
        raise ValueError("The target deltas have no nonzero direction.")
    left = vh[0]
    gain = changes @ left
    weight = math.sqrt(protection)
    design = np.vstack((x, protected * weight))
    observations = np.concatenate((gain, np.zeros(len(protected))))
    # Solve in sample space, small when the diagnostic package has few rows.
    gram = design @ design.T
    penalty = ridge * max(float(np.trace(gram)) / len(gram), 1.0e-12)
    gram.flat[::len(gram) + 1] += penalty
    right = design.T @ np.linalg.solve(gram, observations)
    return {
        "kind": "rank_one_cpu_proposal",
        "left": left.tolist(),
        "right": right.tolist(),
        "fit_relative_error": float(np.linalg.norm(np.outer(x @ right, left) - changes) / np.linalg.norm(changes)),
        "protected_shift_rms": (float(np.sqrt(np.mean((protected @ right) ** 2))) if len(protected) else None),
        "relative_target_energy": float(singular[0] ** 2 / (singular @ singular)),
    }


def fit_rank_r(inputs, desired_deltas, protected_inputs, rank=1, ridge=0.1, protection=10.0):
    """Fit r independent output directions and their input factors to the target shifts.

    This is the larger-adapter proposal: `changes ~= x @ rights.T @ lefts`.  Rank 1 matches
    fit_rank_one; higher ranks capture the part of the measured shift that one direction cannot."""
    import numpy as np

    x = np.asarray(inputs, dtype=np.float64)
    changes = np.asarray(desired_deltas, dtype=np.float64)
    if x.ndim != 2 or changes.ndim != 2 or not (0 < len(x) == len(changes)):
        raise ValueError("Each input row needs a target output-delta row.")
    if type(rank) is not int or rank < 1 or rank > 64:
        raise ValueError("rank must be an integer in [1, 64].")
    protected = np.asarray(protected_inputs, dtype=np.float64)
    if not protected.size:
        protected = np.empty((0, x.shape[1]))
    if protected.ndim != 2 or protected.shape[1] != x.shape[1]:
        raise ValueError("Protected inputs must have the same input width.")
    if not all(np.isfinite(v).all() for v in (x, changes, protected)):
        raise ValueError("Sample values must be finite.")
    if not math.isfinite(ridge) or ridge <= 0 or not math.isfinite(protection) or protection < 0:
        raise ValueError("Expected a positive ridge and nonnegative protection.")
    _, singular, vh = np.linalg.svd(changes, full_matrices=False)
    if not singular.size or singular[0] == 0:
        raise ValueError("The target deltas have no nonzero direction.")
    r = min(rank, int(np.count_nonzero(singular > singular[0] * 1e-9)))
    lefts = vh[:r]                      # r x output
    gains = changes @ lefts.T           # n x r
    weight = math.sqrt(protection)
    design = np.vstack((x, protected * weight))
    observations = np.vstack((gains, np.zeros((len(protected), r))))
    gram = design @ design.T
    penalty = ridge * max(float(np.trace(gram)) / len(gram), 1.0e-12)
    gram.flat[::len(gram) + 1] += penalty
    rights = design.T @ np.linalg.solve(gram, observations)   # input x r
    reconstructed = x @ rights @ lefts
    total = float(np.linalg.norm(changes))
    protected_shift = (float(np.sqrt(np.mean((protected @ rights) ** 2))) if len(protected) else None)
    energy = float((singular[:r] ** 2).sum() / (singular ** 2).sum())
    return {
        "kind": "rank_r_cpu_proposal",
        "rank": r,
        "lefts": lefts.tolist(),
        "rights": rights.T.tolist(),
        "fit_relative_error": float(np.linalg.norm(reconstructed - changes) / total),
        "protected_shift_rms": protected_shift,
        "relative_target_energy": energy,
    }


def decode_q4_k(data, input_width, output_width):
    """Decode GGML Q4_K rows for CPU diagnostics, following Strata's dequant_q4_K."""
    import numpy as np

    if input_width <= 0 or output_width <= 0 or input_width % 256:
        raise ValueError("Q4_K rows must consist of complete 256-element blocks.")
    blocks = np.frombuffer(data, dtype=np.uint8).reshape(output_width, input_width // 256, 144)
    scale = blocks[..., :2].copy().view("<f2").astype(np.float32)
    minimum = blocks[..., 2:4].copy().view("<f2").astype(np.float32)
    metadata = blocks[..., 4:16]
    packed = blocks[..., 16:]
    matrix = np.empty((output_width, input_width // 256, 256), dtype=np.float32)
    for group in range(8):
        if group < 4:
            multiplier = metadata[..., group] & 63
            offset = metadata[..., group + 4] & 63
        else:
            multiplier = (metadata[..., group + 4] & 15) | ((metadata[..., group - 4] >> 6) << 4)
            offset = (metadata[..., group + 4] >> 4) | ((metadata[..., group] >> 6) << 4)
        start = (group // 2) * 32
        payload = packed[..., start:start + 32]
        quant = payload >> 4 if group % 2 else payload & 15
        matrix[..., group * 32:(group + 1) * 32] = (
            (scale * multiplier[..., None]) * quant - minimum * offset[..., None]
        )
    return matrix.reshape(output_width, input_width)


def analyze_weight_transfer(matrix, inputs, outputs):
    """Check actual W x reconstruction and singular gains on the observed input span."""
    import numpy as np

    x = np.asarray(inputs, dtype=np.float32)
    y = np.asarray(outputs, dtype=np.float32)
    if x.ndim != 2 or y.ndim != 2 or not (0 < len(x) == len(y)):
        raise ValueError("Expected matched, nonempty projection rows.")
    if matrix.shape != (y.shape[1], x.shape[1]):
        raise ValueError("Snapshot and matrix dimensions differ.")
    predicted = x @ matrix.T
    errors = np.linalg.norm(predicted - y, axis=1)
    reference = np.maximum(np.linalg.norm(y, axis=1), np.finfo(np.float32).tiny)
    _, singular, vh = np.linalg.svd(x, full_matrices=False)
    threshold = singular[0] * max(x.shape) * np.finfo(x.dtype).eps
    basis = vh[singular > threshold].T
    gains = np.linalg.svd(matrix @ basis, compute_uv=False)
    return {
        "sample_count": len(x),
        "relative_reconstruction_error": (errors / reference).tolist(),
        "observed_input_rank": basis.shape[1],
        "observed_span_singular_gains": gains.tolist(),
    }
