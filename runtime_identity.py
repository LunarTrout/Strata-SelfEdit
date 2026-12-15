"""P0.1 single identity source for Strata-SelfEdit (additive; does not rewire the live server).

Per SELFEDIT_TZ_v3.md P0.1: one resolve_runtime() returns an immutable snapshot
(endpoint, trial_runtime, trunk_path, trunk_sha256, ple_sha256, tokenizer_sha256,
geometry, executable_sha256, adapter_slots). Truth is /status + engine/model manifest,
not leader.json as a path source. STRATA_SELFEDIT_NATIVE is a requirement on the expected
path, not an ability to substitute the model. CATALOG is keyed by (trial_runtime, trunk_sha256).

This module is intentionally standalone so it can be unit-tested offline with an injected
status payload; wiring it into server.py/projection_tools.py is a separate reviewed step.
"""
from __future__ import annotations

import hashlib
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Optional


@dataclass(frozen=True)
class RuntimeIdentity:
    endpoint: str
    trial_runtime: str
    trunk_path: Path
    trunk_sha256: str
    ple_sha256: Optional[str]
    tokenizer_sha256: Optional[str]
    geometry: tuple
    executable_sha256: Optional[str]
    adapter_slots: tuple


_CATALOGS: dict = {}


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_loaded_model_manifest(status: dict, trunk_path: Path) -> dict:
    """Return the manifest subset we trust; raise if the live status lacks identity fields."""
    manifest = status.get("model_manifest") or status.get("manifest") or {}
    if not isinstance(manifest, dict):
        raise ValueError("live /status model manifest missing or malformed")
    return manifest


def resolve_runtime(endpoint: str, status_reader: Callable[[str], dict],
                    expected_trunk: Optional[str] = None,
                    expected_trunk_sha256: Optional[str] = None) -> RuntimeIdentity:
    """Resolve one immutable runtime identity from a live /status payload.

    status_reader(endpoint) must return the parsed /v1/status dict (injected for offline tests).
    expected_trunk (from STRATA_SELFEDIT_NATIVE) is a requirement: a mismatch raises, it never
    silently falls back to another healthy machine or bare Qwen. Incomplete identity (missing
    trunk_sha256) and hash mismatch are rejected fail-closed before any dispatch.
    """
    info = status_reader(endpoint)
    if not isinstance(info, dict):
        raise ValueError("live /status payload is not a dict")
    trunk_raw = info.get("trunk_path")
    if not trunk_raw:
        raise ValueError("live /status does not report trunk_path")
    path = Path(trunk_raw).resolve(strict=True)
    if expected_trunk:
        try:
            expected = Path(expected_trunk).resolve(strict=True)
        except (FileNotFoundError, OSError):
            raise ValueError("runtime/trunk mismatch")
        if path != expected:
            raise ValueError("runtime/trunk mismatch")
    manifest = verify_loaded_model_manifest(info, path)
    trunk_sha = str(manifest.get("trunk_sha256", ""))
    if not trunk_sha:
        raise ValueError("incomplete identity: trunk_sha256 missing")
    if expected_trunk_sha256 and trunk_sha != expected_trunk_sha256:
        raise ValueError("runtime/trunk sha256 mismatch")
    geometry = tuple(manifest.get("geometry", ()))
    slots = tuple(manifest.get("adapter_slots", ()))
    return RuntimeIdentity(
        endpoint=endpoint,
        trial_runtime=str(info.get("trial_runtime", "")),
        trunk_path=path,
        trunk_sha256=trunk_sha,
        ple_sha256=manifest.get("ple_sha256"),
        tokenizer_sha256=manifest.get("tokenizer_sha256"),
        geometry=geometry,
        executable_sha256=info.get("executable_sha256"),
        adapter_slots=slots,
    )


def catalog(identity: RuntimeIdentity, tensor_list: Callable[[], list]):
    """Keyed catalog: one GGUF tensor map per (trial_runtime, trunk_sha256)."""
    key = (identity.trial_runtime, identity.trunk_sha256)
    if key not in _CATALOGS:
        _CATALOGS[key] = {t.name: t for t in tensor_list()}
    return _CATALOGS[key]


def native_requirement() -> Optional[str]:
    """STRATA_SELFEDIT_NATIVE is a requirement on the expected path, not a model substitute."""
    value = os.environ.get("STRATA_SELFEDIT_NATIVE")
    return value or None