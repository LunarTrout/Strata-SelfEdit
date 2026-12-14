"""Control for workspace_driver.snapshot_files: binaries are counted, not decoded as text.

Why this exists. Trial 4c37bcc4637aae7c84950a51's base leg produced a 267 083 497-byte artifact
holding 7034 files. Lean had written .olean, .ir and .c build products into the episode workspace and
the snapshot decoded every one with errors=replace, giving roughly 195 000 characters of mojibake per
file where about forty characters of .lean source mattered. The old size guard (`<= 200 000` bytes)
missed them because those files sit just UNDER the cap -- which is the specific gap this test pins.

The rule under test: a NUL byte within the first 8192 bytes means binary, so it is recorded by name in
binary_files instead of being read. Grading does not depend on it, because hidden tests read the real
files from disk; only the report changes.

Usage:  python tools/test-workspace-snapshot.py
"""

from __future__ import annotations

import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import workspace_driver as wd  # noqa: E402


def build(tmp: Path) -> None:
    """Lay out a fake episode workspace: text sources plus Lean-style build products."""
    (tmp / "data").mkdir(parents=True)
    (tmp / "data" / "p1.lean").write_text("theorem p1 : True := trivial\n", encoding="utf-8")
    (tmp / ".lake").mkdir()
    # A NUL byte early is what makes a file binary by the rule above.
    (tmp / ".lake" / "P1.olean").write_bytes(b"\x01\x00\x02\x03" + b"x" * 5000)
    # Just under the size cap, exactly like the real .olean files that caused the bloat.
    (tmp / ".lake" / "P1.c").write_text("// generated\n" + "y" * 199_000, encoding="utf-8")


def main() -> int:
    failures: list[str] = []

    with tempfile.TemporaryDirectory() as handle:
        tmp = Path(handle)
        build(tmp)
        files, binary = wd.snapshot_files(tmp)

        if "data/p1.lean" not in files:
            failures.append("the .lean source was dropped from the snapshot")
        if ".lake/P1.olean" in files:
            failures.append("a NUL-bearing .olean was decoded as text anyway")
        if ".lake/P1.olean" not in binary:
            failures.append(".olean was not reported in the binary list")
        # The 199 KB .c file has no NUL, so it is text and must be kept despite its size.
        if ".lake/P1.c" not in files:
            failures.append("a large NUL-free text file was wrongly treated as binary")

    # Second control: an episode with no build products at all must still work, and must leave
    # `binary` empty rather than raising. That NameError was a first-draft defect here.
    with tempfile.TemporaryDirectory() as handle:
        tmp = Path(handle)
        (tmp / "only.txt").write_text("hello\n", encoding="utf-8")
        files, binary = wd.snapshot_files(tmp)
        if list(files) != ["only.txt"]:
            failures.append(f"text-only workspace snapshotted as {sorted(files)}")
        if binary:
            failures.append(f"binary list should be empty, got {binary}")

    for failure in failures:
        print(f"FAIL  {failure}")
    print(f"FAILURES: {len(failures)}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
