"""Local SelfEdit request bridge for an already resident serial engine."""
import os
from pathlib import Path
import re
import threading

request = threading.local()


def job_paths(root, job_id, arm):
    if not isinstance(job_id, str) or not re.fullmatch(r"[a-f0-9]{32}", job_id):
        raise ValueError("Invalid diagnostic job ID.")
    if not isinstance(arm, str) or not re.fullmatch(r"[a-zA-Z0-9_-]{1,48}", arm):
        raise ValueError("Invalid diagnostic arm.")
    work = (root / "trials" / "projection" / job_id / "output").resolve(strict=True)
    if not work.is_relative_to(root) or any(c.isspace() for c in str(work)):
        raise ValueError("Invalid diagnostic workspace.")
    return work, work / (arm + ".manifest"), work / (arm + ".logits")


def prepare(root, body):
    work, manifest, logits = job_paths(root, body.get("job_id"), body.get("arm"))
    operation = body.get("mode")
    tokens = body.get("tokens")
    if (not isinstance(tokens, list) or not 2 <= len(tokens) <= 8192 or
            any(type(token) is not int or not 0 <= token <= 10_000_000 for token in tokens)):
        raise ValueError("Invalid diagnostic token IDs.")
    limit = body.get("max_new", 1)
    if type(limit) is not int or not 1 <= limit <= 8192:
        raise ValueError("Invalid diagnostic completion limit.")

    def inside(field, exists=True):
        file = Path(field).resolve(strict=exists)
        if not file.is_relative_to(work) or any(c.isspace() for c in str(file)):
            raise ValueError("Diagnostic files must stay inside the job.")
        return file.as_posix()

    if logits.exists():
        raise ValueError("This diagnostic arm already ran.")
    keys = " dump_first_logits=" + inside(str(logits), exists=False)
    if operation in {"capture", "decode_capture", "logits"}:
        keys += " diagnostic_scratch=1"
    if operation in {"factored", "factored_multi"} and body.get("scoped") is True:
        keys += " diagnostic_factor=1"
    if operation == "capture":
        inside(str(manifest))
        if manifest.stat().st_size > 65536:
            raise ValueError("Diagnostic manifest is too large.")
        for row in manifest.read_text(encoding="utf-8").splitlines():
            fields = row.split()
            if len(fields) not in (5, 7):
                raise ValueError("Invalid diagnostic manifest row.")
            inside(fields[3], exists=False)
            edit = fields[4]
            if edit == "rank1" and len(fields) == 7:
                inside(fields[5])
                inside(fields[6])
            elif len(fields) == 5:
                if edit != "-":
                    inside(edit)
            else:
                raise ValueError("Invalid diagnostic operator.")
        keys += " projection_diagnostic=" + manifest.as_posix()
    elif operation == "factored":
        descriptor = work / "factored.cfg"
        inside(str(descriptor))
        if descriptor.stat().st_size > 4096:
            raise ValueError("Factored descriptor is too large.")
        fields = descriptor.read_text(encoding="utf-8").split()
        if len(fields) == 3:
            layer, left, right = fields
            rank = 1
        elif len(fields) == 4:
            layer, rank_text, left, right = fields
            rank = int(rank_text)
        else:
            raise ValueError("Invalid factored descriptor.")
        int(layer)
        if not 1 <= rank <= 64:
            raise ValueError("Invalid factored rank.")
        inside(left)
        inside(right)
        keys += " factored=on factored_cfg=" + descriptor.as_posix()
    elif operation == "factored_multi":
        descriptor = work / "factored_multi.cfg"
        inside(str(descriptor))
        if descriptor.stat().st_size > 65536:
            raise ValueError("Factored multi descriptor is too large.")
        rows = [row for row in descriptor.read_text(encoding="utf-8").splitlines() if row.strip()]
        if not rows:
            raise ValueError("Empty factored multi descriptor.")
        for row in rows:
            fields = row.split()
            if len(fields) == 3:
                layer, left, right = fields
                rank = 1
            elif len(fields) == 4:
                layer, rank_text, left, right = fields
                rank = int(rank_text)
            else:
                raise ValueError("Invalid factored multi descriptor line.")
            int(layer)
            if not 1 <= rank <= 64:
                raise ValueError("Invalid factored rank.")
            inside(left)
            inside(right)
        keys += " factored=multi factored_cfg=" + descriptor.as_posix()
    elif operation == "decode_capture":
        layer = body.get("layer")
        position = body.get("position")
        prefix = body.get("prefix")
        if type(layer) is not int or layer < 0 or type(position) is not int or position < 0:
            raise ValueError("Invalid decode capture target.")
        if not isinstance(prefix, str) or not prefix:
            raise ValueError("Decode capture needs a prefix.")
        inside(prefix, exists=False)
        keys += f" decode_layer={layer} decode_position={position} decode_prefix={prefix}"
    elif operation == "logits":
        pass   # only dump_first_logits: the next-token distribution after the given tokens
    elif operation == "base":
        keys += " factored=off"
    else:
        raise ValueError("Unsupported diagnostic mode.")
    return tokens, limit, keys, logits


def check_parent(root, body, runtime):
    import json, re
    parent = body["capture_parent"]
    if body.get("mode") != "capture" or not runtime or not isinstance(parent,str) or not re.fullmatch("[0-9a-f]{24}", parent):
        raise ValueError("Invalid parent capture")
    def read(path):
        return json.loads(path.read_text(encoding="utf-8"))
    leader = read(root / "leader.json")
    tid = leader.get("submission_id")
    if parent != leader.get("adapter_id") or runtime != leader.get("trial_runtime") or not re.fullmatch("[0-9a-f]{24}",tid or ""):
        raise ValueError("Stale capture parent")
    state = read(root / "trials" / tid / "state.json")
    if state.get("published") is not True or state.get("status") != "passed" or state.get("adapter_id") != parent:
        raise ValueError("No matching publication")
