"""Control for workspace_driver's live-root listing: can it ever return [] while files are present?

Why this exists. Trial ac250e0e8e8f3077f4df1311 produced an artifact whose `workspace_listing` key is
PRESENT and EMPTY (`[]`) while its own snapshot -- computed from the same directory moments earlier by
snapshot_files -- holds resources/test_molecules.json. Those two cannot both be right, so one of three
things is true: rglob raised OSError and the except swallowed it, the root differed between the two calls,
or `files` did not come from this episode at all. This test separates them by running the same expression
standalone against a directory known to hold a file.

Usage:  python tools/test-workspace-listing.py
"""

from __future__ import annotations

import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import workspace_driver as wd  # noqa: E402


def list_live(root) -> list:
    """The exact expression run_episode uses, kept identical so the control tests real code shape."""
    try:
        return sorted(str(p.relative_to(root)).replace("\\", "/")
                      for p in Path(root).rglob("*") if p.is_file())[:200]
    except OSError as exc:
        return [f"OSError: {exc}"]


def main() -> int:
    failures = []

    with tempfile.TemporaryDirectory() as handle:
        tmp = Path(handle)
        (tmp / "resources").mkdir()
        (tmp / "resources" / "test_molecules.json").write_text("{}", encoding="utf-8")
        got = list_live(tmp)
        ok = got == ["resources/test_molecules.json"]
        print(f"{'ok   ' if ok else 'FAIL '} plain directory lists its files -> {got}")
        if not ok:
            failures.append(f"listing was {got}")

        # snapshot_files on the same directory must agree with the listing. Disagreement here would mean
        # the two disagree inside run_episode, which is exactly what the trial's artifact showed.
        files, binary = wd.snapshot_files(tmp)
        agrees = sorted(files.keys()) == got and not binary
        print(f"{'ok   ' if agrees else 'FAIL '} snapshot_files agrees with the listing -> "
              f"{sorted(files.keys())} vs {got}")
        if not agrees:
            failures.append("snapshot and listing disagree")

    # An empty directory must yield [] rather than raising -- the shape ac250e actually produced.
    with tempfile.TemporaryDirectory() as handle:
        got = list_live(Path(handle))
        ok = got == []
        print(f"{'ok   ' if ok else 'FAIL '} empty directory yields [] rather than raising -> {got}")
        if not ok:
            failures.append(f"empty dir listing was {got}")

    # Probe the hypothesis that explains ac250e's []: does rglob raise on a tree holding a reparse
    # point? If it does, run_episode's `except OSError` turns a walkable tree into an empty listing,
    # which is indistinguishable from "no files" in the record -- and that is a silent loss.
    with tempfile.TemporaryDirectory() as handle:
        tmp = Path(handle)
        (tmp / "resources").mkdir()
        (tmp / "resources" / "a.json").write_text("{}", encoding="utf-8")
        made_symlink = True
        try:
            (tmp / "loop").symlink_to(tmp, target_is_directory=True)
        except OSError:
            made_symlink = False
        got = list_live(tmp)
        if made_symlink:
            raised = any(item.startswith("OSError") for item in got)
            print(f"{'ok   ' if not raised else 'NOTE '} tree with a self-symlink -> "
                  f"{'raises OSError' if raised else 'walks fine'} {got[:3]}")
            if raised:
                failures.append("rglob raises on a reparse point, so the listing silently empties")
        else:
            print("note  symlinks unsupported here; the reparse-point hypothesis is untested")

    for failure in failures:
        print(f"FAIL  {failure}")
    print(f"FAILURES: {len(failures)}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
