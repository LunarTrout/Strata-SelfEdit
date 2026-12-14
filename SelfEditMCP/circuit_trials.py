"""Stage explicit multi-intervention causal comparisons for Strata's diagnostic engine."""
import json
import math
from pathlib import Path
import re
import struct

PROJECTIONS = {"qsa_output", "ssm_output", "qsa_query", "qsa_key", "qsa_value",
               "gdn_qkv", "gdn_gate", "moe_shared_output"}
OPS = PROJECTIONS | {"gdn_before", "gdn_after", "moe_router_logits", "moe_route"}


def name(value):
    if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,48}", value):
        raise ValueError("Expected a simple identifier (up to 48 characters).")
    return value


def stage(plan, directory, token_count, resolve):
    if not isinstance(plan, dict):
        raise ValueError("Expected a circuit plan object.")
    raw_targets = plan.get("targets")
    if not isinstance(raw_targets, dict) or not 1 <= len(raw_targets) <= 32:
        raise ValueError("Pass 1–32 named targets.")
    targets = {}
    locations = set()
    for label, item in raw_targets.items():
        name(label)
        operation = item["operation"]
        layer, position = item["layer"], item["position"]
        if (operation not in OPS or type(layer) is not int or layer < 0 or
                type(position) is not int or not 0 <= position < token_count - 1):
            raise ValueError(f"Invalid target: {label}.")
        location = (operation, layer, position)
        if location in locations:
            raise ValueError(f"Duplicate target location: {label}.")
        locations.add(location)
        targets[label] = location

    arms = {"base": {}}
    raw_arms = plan.get("arms")
    if not isinstance(raw_arms, dict) or not 1 <= len(raw_arms) <= 12:
        raise ValueError("Pass 1–12 named intervention arms.")
    for arm, edits in raw_arms.items():
        name(arm)
        if arm in {"base", "rollback"} or not isinstance(edits, dict) or not edits or edits.keys() - targets.keys():
            raise ValueError(f"Invalid intervention arm: {arm}.")
        arms[arm] = {}
        for label, edit in edits.items():
            operation = targets[label][0]
            if operation == "moe_route":
                raise ValueError("Routing selections are read-only; intervene on router logits.")
            kind = edit.get("kind")
            if kind == "self":
                arms[arm][label] = f"self:{label}"
            elif kind == "donor":
                original = resolve(edit["ref"])
                if not 0 < original.stat().st_size <= 16 * 1024 * 1024 or original.stat().st_size % 4:
                    raise ValueError("Invalid donor file length.")
                stored = directory / f"{arm}.{label}.donor"
                stored.write_bytes(original.read_bytes())
                arms[arm][label] = stored.as_posix()
            elif kind == "rank1":
                if operation not in PROJECTIONS:
                    raise ValueError("Rank-one proposals need a native output projection.")
                rank, left, right = stage_factors(resolve(edit["ref"]), directory, f"{arm}.{label}")
                if rank != 1:
                    raise ValueError("A local rank1 intervention requires a rank-one proposal.")
                arms[arm][label] = f"rank1 {left} {right}"
            else:
                raise ValueError("Expected self, donor or rank1.")
    arms["rollback"] = {}
    contrasts = plan.get("contrasts", {})
    if not isinstance(contrasts, dict) or len(contrasts) > 24:
        raise ValueError("Pass up to 24 named contrasts.")
    for label, coefficients in contrasts.items():
        name(label)
        if (not isinstance(coefficients, dict) or not coefficients or coefficients.keys() - arms.keys() or
                not all(isinstance(x, (int, float)) and math.isfinite(x) for x in coefficients.values())):
            raise ValueError(f"Invalid contrast: {label}.")
        if not math.isclose(sum(coefficients.values()), 0.0, abs_tol=1e-8):
            raise ValueError("A contrast must have coefficients summing to zero.")
    return targets, arms, contrasts


def stage_factors(source, directory, prefix):
    if source.stat().st_size > 4 * 1024 * 1024:
        raise ValueError("Factored proposal exceeds the size limit.")
    proposal = json.loads(source.read_text(encoding="utf-8"))
    rank = proposal.get("rank", 1)
    if type(rank) is not int or not 1 <= rank <= 64:
        raise ValueError("Factored proposal rank must be an integer in [1, 64].")
    if rank == 1 and "left" in proposal and "right" in proposal:
        lefts, rights = [proposal["left"]], [proposal["right"]]
    else:
        lefts, rights = proposal.get("lefts"), proposal.get("rights")
    if not isinstance(lefts, list) or not isinstance(rights, list) or len(lefts) != rank or len(rights) != rank:
        raise ValueError("Factored proposal must contain one left/right row per rank.")
    files = []
    for key, rows in (("left", lefts), ("right", rights)):
        values = [value for row in rows for value in row]
        if not 0 < len(values) <= 65536 * 64 or not all(math.isfinite(value) for value in values):
            raise ValueError("Factored factors must contain finite values.")
        output = directory / f"{prefix}.{key}"
        output.write_bytes(struct.pack(f"<{len(values)}f", *values))
        files.append(output.as_posix())
    return rank, files[0], files[1]

def write_manifest(path, directory, targets, edits, arm):
    rows = []
    for label, (operation, layer, position) in targets.items():
        # Read-only targets remain useful when comparing downstream behavior.
        intervention = edits.get(label, "-")
        if intervention.startswith("self:"):
            intervention = (directory / f"base.{label}.before.f32").as_posix()
        prefix = (directory / f"{arm}.{label}").as_posix()
        rows.append(f"{operation} {layer} {position} {prefix} {intervention}\n")
    path.write_text("".join(rows), encoding="utf-8")


def evaluate_contrasts(contrasts, margins):
    return {label: sum(weight * margins[arm] for arm, weight in weights.items())
            for label, weights in contrasts.items()}


def describe_measurements(directory, targets, arms, contrasts=None):
    """Compare every captured site with its same-position baseline."""
    import numpy as np

    def vector(arm, site, suffix, dtype):
        path = directory / f"{arm}.{site}.{suffix}"
        if not path.is_file() or path.stat().st_size == 0:
            raise ValueError(f"Missing observation: {path.name}")
        return np.memmap(path, dtype=dtype, mode="r"), path.name

    def distance(base, value):
        if base.shape != value.shape or not np.isfinite(value).all() or not np.isfinite(base).all():
            raise ValueError("Capture shape or finiteness differs from the baseline.")
        return float(np.linalg.norm(base.astype(np.float64) - value))

    measurements = {}
    for label, (operation, layer, position) in targets.items():
        records = {}
        site_contrasts = {}
        if operation == "moe_route":
            base_ids, _ = vector("base", label, "experts.i32", "<i4")
            base_weights, _ = vector("base", label, "weights.f32", "<f4")
            for arm in arms:
                ids, ids_path = vector(arm, label, "experts.i32", "<i4")
                weights, weights_path = vector(arm, label, "weights.f32", "<f4")
                if ids.shape != base_ids.shape or ids.shape != weights.shape:
                    raise ValueError("Captured MoE routing shapes differ between arms.")
                records[arm] = {"ids_file": ids_path, "weights_file": weights_path,
                                "same_order": bool(np.array_equal(ids, base_ids)),
                                "shared_experts": len(set(ids.tolist()) & set(base_ids.tolist())),
                                "changed_weights_l2": distance(base_weights, weights)
                                if np.array_equal(ids, base_ids) else None}
        else:
            base, _ = vector("base", label, "before.f32", "<f4")
            for arm in arms:
                before, path = vector(arm, label, "before.f32", "<f4")
                record = {"values_file": path, "elements": len(before), "before_delta_l2": distance(base, before)}
                after = directory / f"{arm}.{label}.after.f32"
                if after.is_file():
                    patched, patched_path = vector(arm, label, "after.f32", "<f4")
                    record.update(patched_file=patched_path, intervention_l2=distance(before, patched),
                                  after_delta_l2=distance(base, patched))
                records[arm] = record
            control_drift = records["rollback"]["before_delta_l2"]
            for name, weights in (contrasts or {}).items():
                signal = np.zeros(base.shape, dtype=np.float64)
                for arm, coefficient in weights.items():
                    suffix = "after.f32" if "patched_file" in records[arm] else "before.f32"
                    values, _ = vector(arm, label, suffix, "<f4")
                    signal += coefficient * values
                site_contrasts[name] = {
                    "l2": float(np.linalg.norm(signal)),
                    "observed_drift_scale_l2": control_drift * sum(abs(weight) for weight in weights.values()),
                }
        measurements[label] = {"operation": operation, "layer": layer, "position": position,
                               "arms": records, "contrasts": site_contrasts}
    return measurements
