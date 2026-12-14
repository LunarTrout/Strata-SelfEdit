"""SelfEdit adapter lease for the Strata control server.

The coordinator (`adapter_lease.AdapterLease`, loaded from SelfEditMCP/engine-hook) owns
the lease token, the TTL and the idle-boundary activate/deactivate contract.  This module
adds the artifact side:

* an adapter artifact is written as the engine's `layer width alpha + direction` config;
* the identity sent with every request is the adapter hash (`adapter=<hash|off>`), so the
  engine can drop a cached conversation that was produced under another adapter;
* `selfedit_cfg=<file>` reloads the direction/alpha in place at the request boundary;
* `selfedit=off` keeps the node in the captured graphs but makes it inert for the base.

A change is accepted for the next request; `applied` is recorded only after a request
finished under that identity (the engine prints DONE).
"""
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import re
import struct
import threading
import uuid

PROTOCOL = "strata.output-projection.lease.v1"
ADAPTER_ID = re.compile(r"[0-9a-f]{24}")
TENSOR = re.compile(r"blk\.(\d+)\.attn_output\.weight")
# The engine attests qsa/gdn slots today; shexp/qsa_v/router are listed so the lease reports a precise
# "slot not attested" error instead of a format rejection when those kernels land.
# Canonical site names: legacy attestations use qsa/gdn, the new kernel uses the projection names.
CANONICAL_SITE = {"qsa": "attn_output", "attn_output": "attn_output", "gdn": "ssm_out",
                  "ssm_out": "ssm_out", "ffn_down_shexp": "ffn_down_shexp",
                  "qsa_value": "qsa_value", "moe_router_logits": "moe_router_logits"}

FACTORED_TENSOR = re.compile(r"blk\.(\d+)\.(?:attn_output|ssm_out|ffn_down_shexp|qsa_value|ffn_gate_inp)\.weight")
RANK1 = "strata.output-projection.rank1.v1"
FACTORED = "strata.output-projection.factored.v1"


class LeaseError(RuntimeError):
    """The request cannot be served safely; the previous state stays in force."""


def load_coordinator(root):
    """Load SelfEditMCP/engine-hook/adapter_lease.py (the verified coordinator)."""
    path = Path(root) / "engine-hook" / "adapter_lease.py"
    spec = importlib.util.spec_from_file_location("strata_adapter_lease", str(path))
    if spec is None or spec.loader is None:
        raise LeaseError(f"cannot load the lease coordinator from {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class SelfEditLease:
    def __init__(self, root, run_dir, coordinator_module, engine_info, model_name):
        self.root = Path(root)
        self.adapters = self.root / "adapters"
        self.run_dir = Path(run_dir)
        self.run_dir.mkdir(parents=True, exist_ok=True)
        self.engine_info = engine_info            # () -> the engine's INFO dict
        self.model_name = model_name              # () -> the served model file name
        self.lock = threading.RLock()
        self.pending = {"adapter": "off", "cfg": None, "alpha": None}
        self.applied = None
        self.last_request = None
        self.materialized = {}
        self.conflict_cls = coordinator_module.LeaseConflict
        self.coordinator = coordinator_module.AdapterLease(self._activate, self._deactivate, max_ttl=10)

    # ---- artifact side -------------------------------------------------------------
    def geometry(self):
        info = self.engine_info() or {}
        layer = info.get("selfedit_layer")
        width = info.get("selfedit_width")
        if not isinstance(layer, int) or not isinstance(width, int) or layer < 0 or width <= 0:
            return None
        return layer, width

    def supported(self):
        info = self.engine_info() or {}
        return int(info.get("selfedit") or 0) == 1 and self.geometry() is not None

    def factored_slots(self):
        raw = (self.engine_info() or {}).get("selfedit_factored_slots")
        if not isinstance(raw, str) or raw == "-":
            return {}
        # The engine now names the projection site; attn_output/ssm_out are the old qsa/gdn under new names,
        # so both spellings resolve and existing adapters keep validating against the same geometry.
        ALIAS = {"attn_output": "qsa", "ssm_out": "gdn"}

        KNOWN = {"qsa", "gdn", "attn_output", "ssm_out", "ffn_down_shexp", "qsa_value", "moe_router_logits"}
        slots = {}
        for token in raw.split(","):
            fields = token.split(":")
            if len(fields) != 5 or any(not item.isdecimal() for item in fields[:4]) or fields[4] not in KNOWN:
                return {}
            layer, rank, input_dim, output_dim = map(int, fields[:4])
            kind = ALIAS.get(fields[4], fields[4])
            entry = {"rank": rank, "input_dim": input_dim, "output_dim": output_dim, "kind": kind,
                     "site": CANONICAL_SITE[fields[4]]}
            slots[layer] = entry
            slots[(layer, fields[4])] = entry
        return slots

    def _read_adapter(self, adapter_id):
        path = self.adapters / (adapter_id + ".json")
        raw = path.read_text(encoding="utf-8").rstrip("\n")
        if hashlib.sha256(raw.encode()).hexdigest()[:24] != adapter_id:
            raise LeaseError("adapter hash mismatch")
        artifact = json.loads(raw)
        if artifact.get("format") not in {RANK1, FACTORED}:
            raise LeaseError("unsupported adapter format")
        if artifact.get("model") != self.model_name():
            raise LeaseError("adapter was built for another model file")
        return artifact

    def _write_cfg(self, adapter_id, artifact):
        geometry = self.geometry()
        if geometry is None:
            raise LeaseError("the engine does not report a SelfEdit geometry")
        layer, width = geometry
        match = TENSOR.fullmatch(str(artifact.get("tensor", "")))
        if match is None:
            raise LeaseError("unsupported tensor")
        if int(match.group(1)) != layer:
            raise LeaseError(f"adapter targets layer {match.group(1)}; the engine captured layer {layer} "
                             "(restart required)")
        if int(artifact.get("output_dim", -1)) != width:
            raise LeaseError(f"adapter output width {artifact.get('output_dim')} does not match the captured "
                             f"width {width}")
        alpha = artifact.get("alpha")
        if isinstance(alpha, bool) or not isinstance(alpha, (int, float)) or not math.isfinite(alpha):
            raise LeaseError("adapter alpha is not finite")
        direction = [0.0] * width
        for pair in artifact.get("unit_direction") or []:
            if (not isinstance(pair, list) or len(pair) != 2 or type(pair[0]) is not int
                    or not 0 <= pair[0] < width):
                raise LeaseError("malformed unit_direction")
            direction[pair[0]] = float(pair[1])
        path = self.run_dir / (adapter_id + ".cfg")
        temp = path.with_suffix(".cfg.tmp")
        temp.write_text(f"{layer} {width} {float(alpha)!r}\n" + " ".join(map(repr, direction)) + "\n",
                        encoding="ascii")
        temp.replace(path)
        return path

    def _factor_plan(self, artifact):
        slots = self.factored_slots()
        if not slots:
            raise LeaseError("the resident engine did not attest any factored projection slots")
        components = artifact.get("components")
        # Only the layer-keyed entries are distinct slots; the (layer, site) aliases are lookups, not slots.
        distinct = sum(1 for key in slots if isinstance(key, int))
        if not isinstance(components, list) or not 1 <= len(components) <= distinct:
            raise LeaseError("invalid number of factored components")
        used = set()
        for item in components:
            match = FACTORED_TENSOR.fullmatch(item.get("tensor", ""))
            layer, rank = item.get("layer"), item.get("rank")
            if (not match or type(layer) is not int or int(match.group(1)) != layer or type(rank) is not int or rank < 1):
                raise LeaseError("invalid or duplicate factored tensor")
            tensor = item["tensor"]
            site = ("ssm_out" if ".ssm_out." in tensor else "attn_output" if ".attn_output." in tensor
                    else "ffn_down_shexp" if ".ffn_down_shexp." in tensor
                    else "qsa_value" if ".qsa_value." in tensor
                    else "moe_router_logits" if ".ffn_gate_inp." in tensor else None)
            if site is None:
                raise LeaseError(f"unsupported factored tensor: {tensor}")
            # A site-specific attestation wins; otherwise fall back to the layer's projection slot.
            slot = slots.get((layer, site)) or slots.get(layer)
            if (not slot or rank > slot["rank"] or CANONICAL_SITE[site] != slot["site"] or
                    item.get("input_dim") != slot["input_dim"] or item.get("output_dim") != slot["output_dim"]):
                raise LeaseError(f"{item['tensor']} does not fit the active engine slot: {slot}")
            used.add((layer, site))
        return components

    def _freeze_factor(self, digest, count):
        if not isinstance(digest, str) or re.fullmatch(r"[a-f0-9]{64}", digest) is None:
            raise LeaseError("invalid factor digest")
        source = self.adapters / "factors" / (digest + ".f32")
        if source.stat().st_size != count * 4:
            raise LeaseError("factor byte count does not match the live geometry")
        data = source.read_bytes()
        if (len(data) != count * 4 or hashlib.sha256(data).hexdigest() != digest or
                any(not math.isfinite(value) for value, in struct.iter_unpack("<f", data))):
            raise LeaseError("factor failed integrity or finiteness validation")
        path = self.run_dir / (digest + ".f32")
        self._atomic(path, data)
        return self._native_path(path)

    @staticmethod
    def _atomic(path, data):
        temp = path.with_suffix("." + uuid.uuid4().hex + ".tmp")
        temp.write_bytes(data)
        temp.replace(path)

    @staticmethod
    def _native_path(path):
        native = path.resolve().as_posix()
        if any(char.isspace() for char in native):
            raise LeaseError("native adapter paths must be space-free")
        return native

    def _snapshot(self, adapter_id, artifact):
        if artifact["format"] == RANK1:
            cfg = self._write_cfg(adapter_id, artifact)
            return {"adapter": adapter_id, "cfg": self._native_path(cfg), "alpha": float(artifact["alpha"])}
        components = self._factor_plan(artifact)
        if adapter_id in self.materialized:
            return dict(self.materialized[adapter_id])
        rows = []
        for item in components:
            rank = item["rank"]
            left = self._freeze_factor(item.get("left_sha256"), rank * item["output_dim"])
            right = self._freeze_factor(item.get("right_sha256"), rank * item["input_dim"])
            # Optional gate columns: a detector factor, one threshold per rank and the mode. Absent means
            # the unconditional behaviour the engine already had, so existing adapters are untouched.
            if item.get("gate_sha256"):
                mode = item.get("gate_mode", 1)
                limits = item.get("thresholds")
                if type(mode) is not int or not 0 <= mode <= 2 or not isinstance(limits, list) or len(limits) != rank:
                    raise LeaseError("gated component needs a mode in 0..2 and one threshold per rank")
                gate = self._freeze_factor(item["gate_sha256"], rank * item["input_dim"])
                limit_path = self.run_dir / (adapter_id + f".{item['layer']}.thresh.f32")
                payload = struct.pack(f"<{rank}f", *[float(value) for value in limits])
                if any(not math.isfinite(float(value)) for value in limits):
                    raise LeaseError("thresholds must be finite")
                self._atomic(limit_path, payload)
                rows.append(f"{item['layer']} {rank} {left} {right} {gate} "
                            f"{self._native_path(limit_path)} {mode}\n")
            else:
                # Name the projection site explicitly so an edit cannot land on another projection of the layer.
                site = "ssm_out" if ".ssm_out." in item["tensor"] else "attn_output"
                rows.append(f"{item['layer']} {rank} {left} {right} site={site}\n")
        descriptor = self.run_dir / (adapter_id + ".factors.cfg")
        self._atomic(descriptor, "".join(rows).encode("utf-8"))
        inherited = artifact.get("rank1_base")
        cfg = None
        if inherited is not None:
            if not isinstance(inherited, str) or not ADAPTER_ID.fullmatch(inherited):
                raise LeaseError("invalid inherited rank-one identity")
            previous = self._read_adapter(inherited)
            if previous["format"] != RANK1:
                raise LeaseError("the inherited legacy adapter must be rank-one")
            cfg = self._native_path(self._write_cfg(inherited, previous))
        value = {"adapter": adapter_id, "cfg": cfg, "factored_cfg": self._native_path(descriptor), "alpha": None}
        self.materialized[adapter_id] = value
        return dict(value)

    # ---- coordinator callbacks -----------------------------------------------------
    def _activate(self, stack):
        with self.lock:
            if not self.supported():
                raise LeaseError("the engine does not advertise SelfEdit (restart with the experimental build)")
            if not isinstance(stack, list) or not stack:
                raise LeaseError("the lease needs a non-empty adapter stack")
            if len(stack) != 1:
                raise LeaseError("this runtime applies one adapter; a longer stack needs a restart")
            item = stack[-1]
            adapter_id = item.get("id") if isinstance(item, dict) else None
            if not isinstance(adapter_id, str) or not ADAPTER_ID.fullmatch(adapter_id):
                raise LeaseError("invalid adapter id")
            artifact = self._read_adapter(adapter_id)
            if item.get("artifact") != artifact:
                raise LeaseError("the stack's artifact does not match the stored adapter")
            self.pending = self._snapshot(adapter_id, artifact)

    def _deactivate(self):
        with self.lock:
            self.pending = {"adapter": "off", "cfg": None, "alpha": None}

    def snapshot_adapter(self, adapter_id):
        """Validate an adapter named by an X-Strata-Adapter header and write its cfg.

        This is the editor's per-request binding: it does not touch the lease, so a chat can
        try a candidate while the published leader lease is held by another window."""
        if not self.supported():
            raise LeaseError("the engine does not advertise SelfEdit (restart with the experimental build)")
        if not isinstance(adapter_id, str) or not ADAPTER_ID.fullmatch(adapter_id):
            raise LeaseError("invalid adapter id")
        with self.lock:
            artifact = self._read_adapter(adapter_id)
            return self._snapshot(adapter_id, artifact)

    def inspect(self, adapter_id):
        """Describe an adapter without changing any state (the editor's validation call)."""
        if not isinstance(adapter_id, str) or not ADAPTER_ID.fullmatch(adapter_id):
            raise LeaseError("invalid adapter id")
        artifact = self._read_adapter(adapter_id)
        if artifact["format"] == FACTORED:
            with self.lock:
                self._snapshot(adapter_id, artifact)
            return {"adapter_id": adapter_id, "format": FACTORED,
                    "layers": [item["layer"] for item in artifact["components"]],
                    "parent": artifact.get("parent"), "supported": True}
        geometry = self.geometry()
        if geometry is None:
            raise LeaseError("the engine does not report a SelfEdit geometry")
        match = TENSOR.fullmatch(str(artifact.get("tensor", "")))
        if match is None:
            raise LeaseError("unsupported tensor")
        layer, width = geometry
        return {"adapter_id": adapter_id, "layer": int(match.group(1)), "width": int(artifact["output_dim"]),
                "alpha": float(artifact["alpha"]), "parent": artifact.get("parent"),
                "hypothesis": artifact.get("hypothesis"),
                "supported": int(match.group(1)) == layer and int(artifact["output_dim"]) == width}

    # ---- request path --------------------------------------------------------------
    def begin_request(self):
        """Expire a due lease and freeze the identity this request runs under."""
        with self.lock:
            self.coordinator.before_inference()
            snapshot = dict(self.pending)
            self.last_request = snapshot
            return snapshot

    def note_applied(self, snapshot, native_identity=None):
        """A request finished under `snapshot`: that identity is now the fact."""
        with self.lock:
            if snapshot.get("factored_cfg") and native_identity != snapshot.get("adapter"):
                self.applied = None
            elif snapshot.get("adapter") == "off":
                self.applied = {"adapter": "off", "alpha": None}
            else:
                self.applied = {"adapter": snapshot["adapter"], "alpha": snapshot.get("alpha")}

    def keys(self, snapshot):
        if not snapshot or snapshot.get("adapter") in (None, "off"):
            return " adapter=off selfedit=off"
        if snapshot.get("factored_cfg"):
            sig = snapshot["adapter"]
            legacy = f"selfedit_cfg={snapshot['cfg']}" if snapshot.get("cfg") else "selfedit=off"
            return f" adapter={sig} {legacy} factored=multi factored_id={sig} factored_cfg={snapshot['factored_cfg']}"
        return f" adapter={snapshot['adapter']} selfedit_cfg={snapshot['cfg']}"

    # ---- HTTP views ----------------------------------------------------------------
    def capabilities(self):
        geometry = self.geometry()
        with self.lock:
            return {"protocol": PROTOCOL, "expire_resets_state": True, "stack_max": 1,
                    "supported": self.supported(),
                    "engine_selfedit": 1 if self.supported() else 0,
                    "engine_layer": geometry[0] if geometry else None,
                    "engine_width": geometry[1] if geometry else None,
                    "factored_slots": self.factored_slots(),
                    "diagnostic_scratch": (self.engine_info() or {}).get("selfedit_diagnostic_scratch") == 1,
                    "lease_active": self.coordinator.active(),
                    "pending": dict(self.pending), "applied": self.applied}

    def status(self):
        with self.lock:
            return {"protocol": PROTOCOL, "lease_active": self.coordinator.active(),
                    "pending": dict(self.pending), "applied": self.applied,
                    "last_request": self.last_request}


class NullLease:
    """The feature is off: the endpoints answer 404 and no request keys are added."""

    def keys(self, snapshot):
        return ""
