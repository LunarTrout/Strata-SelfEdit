"""P0.3 deterministic seed derivation for ABBA trials (additive; does not touch live inference).

Per SELFEDIT_TZ_v3.md P0.3: one A/B pair gets the same seed s1, the reversed B/A pair gets a
different seed s2; seeds are derived deterministically from hash(manifest, task_id, replicate),
never chosen after viewing the result. If the engine does not support seed fields, this is
explicit unsupported — do not count the test as seeded.
"""
from __future__ import annotations

import hashlib


def derive_seed(manifest_sha: str, task_id: str, replicate: int) -> int:
    """Deterministic 48-bit seed from (manifest_sha, task_id, replicate). Stable across runs."""
    if not isinstance(replicate, int) or replicate < 0:
        raise ValueError("replicate must be a non-negative int")
    digest = hashlib.sha256(f"{manifest_sha}|{task_id}|{replicate}".encode("utf-8")).digest()
    return int.from_bytes(digest[:6], "big")


def abba_seeds(manifest_sha: str, task_id: str, replicate: int) -> tuple[int, int]:
    """Return (s1, s2): s1 for the A/B leg order, s2 for the reversed B/A leg order.

    s1 != s2 always (different replicate slot), and each is stable for its order.
    """
    s1 = derive_seed(manifest_sha, task_id, replicate * 2)
    s2 = derive_seed(manifest_sha, task_id, replicate * 2 + 1)
    if s1 == s2:
        raise AssertionError("ABBA seeds collided")
    return s1, s2


_SEED_MAX = 2**31 - 1  # trials_runner validates seed in [1, 2^31-1]


def derive_sampling_seed(manifest_sha: str, task_id: str, replicate: int) -> int:
    """Deterministic seed within trials_runner's valid sampling range [1, 2^31-1]."""
    seed = derive_seed(manifest_sha, task_id, replicate) % _SEED_MAX
    return seed if seed >= 1 else seed + 1


def abba_sampling_seeds(manifest_sha: str, task_id: str, replicate: int) -> tuple[int, int]:
    """(s1, s2) for A/B and B/A leg orders, both within the valid sampling range."""
    s1 = derive_sampling_seed(manifest_sha, task_id, replicate * 2)
    s2 = derive_sampling_seed(manifest_sha, task_id, replicate * 2 + 1)
    if s1 == s2:
        raise AssertionError("ABBA sampling seeds collided")
    return s1, s2


def supports_seed(engine_status: dict) -> bool:
    """Explicit unsupported when the engine cannot accept a seed field; never assume seeded."""
    sampling = engine_status.get("sampling") if isinstance(engine_status, dict) else None
    return bool(isinstance(sampling, dict) and "seed" in sampling)