"""Compare what each workspace case's oracle EXPECTS against what its legs actually produced.

Why this exists. Two of five frontier cases failed for one reason: the agent committed the script that
would produce the deliverable but not the deliverable -- tb-dna-assembly left repro.py and six dump files
while its test asserts WindowsPath('primers.fasta').exists, and tb-relu-extraction left steal.py while its
test asserts WindowsPath('stolen_A1.npy').exists. Two cases is an observation; this tool asks whether it
is a pattern by checking every workspace leg on disk against the filenames its own oracle names.

Three-way classification, which the first version got wrong. A name counts as WRITTEN only when the agent
produced it; a name that merely matches a SHIPPED fixture is reported separately, and one that appears in
neither is NEVER WRITTEN. Without that split tb-relu-extraction read 1-of-2 because forward.py was shipped,
and tb-lean4-proof read 3-of-4 on shipped .lean files -- both hiding the fact that no deliverable existed.

Usage:  python tools/inventory-deliverables.py [--limit N]
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TRIALS = ROOT / "trials"
MANIFESTS = ROOT / "trials" / "manifests"

# A filename literal: quoted, containing a dot.
FILENAME = re.compile(r"""['"]([A-Za-z0-9_./\\-]+\.[A-Za-z0-9]{1,6})['"]""")


def expected_names(tests_code: str) -> list[str]:
    """Quoted filenames the oracle mentions, de-duplicated."""
    seen: list[str] = []
    for match in FILENAME.finditer(tests_code or ""):
        name = match.group(1).replace("\\", "/").split("/")[-1]
        if name and "." in name and name not in seen:
            seen.append(name)
    return seen


def legs_for(case_id: str):
    found = []
    for path in sorted(TRIALS.glob(f"*/{case_id}*.json")):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if isinstance(data, dict) and "files" in data:
            found.append((path, data))
    return found


def main() -> int:
    limit = int(sys.argv[sys.argv.index("--limit") + 1]) if "--limit" in sys.argv else 2

    rows = []
    for manifest_path in sorted(MANIFESTS.glob("*.json")):
        try:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        cases = list(manifest.get("cases") or [])
        for group in manifest.get("groups") or []:
            cases.extend(group.get("cases") or [])
        for case in cases:
            tests = ((case.get("oracle") or {}).get("tests_code")) or ""
            names = expected_names(tests)
            if not names:
                continue
            shipped = {str(key).replace("\\", "/").split("/")[-1]
                       for key in ((case.get("input") or {}).get("files") or {})}
            for leg_path, leg in legs_for(case["id"])[:limit]:
                all_produced = set((leg.get("files") or {}).keys())
                # Subtract the shipped fixtures. Two earlier versions of this tool counted them as
                # production: tb-dna-assembly appeared to leave a .fasta because sequences.fasta was
                # handed to it, and tb-organization-json a .json because schema.json was. Only what the
                # AGENT created can evidence where it stopped.
                produced = {p for p in all_produced
                            if str(p).replace("\\", "/").split("/")[-1] not in shipped}
                written, absent = [], []
                for name in names:
                    matched = any(p.endswith("/" + name) or p == name for p in produced)
                    if matched and name not in shipped:
                        written.append(name)
                    elif not matched:
                        absent.append(name)
                # Did the leg produce ANY file of the requested TYPE? A non-writer that left a .fasta or
                # a .json behind stopped one step short of committing; one that left only dumps and .py
                # files stopped before synthesis even began. That distinction is what the hypothesis needs,
                # and it costs one column to measure instead of an argument.
                requested_ext = {name.rsplit(".", 1)[-1].lower() for name in names if "." in name}
                produced_ext = {p.rsplit(".", 1)[-1].lower() for p in produced}
                same_type = sorted(requested_ext & produced_ext)
                # Tally HOW the leg tried to produce. A zero-write leg that used run_shell with a redirect
                # may have written a file outside the snapshot's view, which is a different failure from
                # never attempting one -- and only the events say which happened.
                kinds: dict[str, int] = {}
                for event in (leg.get("events") or []):
                    action = event.get("action") if isinstance(event, dict) else None
                    tool = (action or {}).get("tool") if isinstance(action, dict) else None
                    if not tool and isinstance(action, str):
                        continue
                    kinds[str(tool)] = kinds.get(str(tool), 0) + 1
                redirects = sum(1 for event in (leg.get("events") or [])
                                if ">" in str((event.get("action") or {}).get("args", {}) if isinstance(event, dict) else {}))
                rows.append((case["id"], len(names), written, absent, sorted(produced)[:5],
                             leg.get("steps"), same_type, kinds, redirects))

    print(f"{'case':<24} {'written/names':>13}  {'agent wrote':<26} never written")
    print("-" * 104)
    none_written = 0
    for case_id, n_names, written, absent, produced, steps, same_type, kinds, redirects in rows:
        if not written:
            none_written += 1
        flag = "   <- NOTHING NAMED WAS WRITTEN" if not written else ""
        print(f"{case_id:<24} {str(len(written)) + '/' + str(n_names):>13}  steps={str(steps):>4}  "
              f"{(written or '-')!s:<26} {(absent or '-')!s}{flag}")
        kind = f"left a file of the requested type {same_type}" if same_type else "NO FILE OF THE REQUESTED TYPE"
        tally = ", ".join(f"{k}:{v}" for k, v in sorted(kinds.items())) or "(no events recorded)"
        print(f"{'':<24} {'':>13}  {'':>10}  {kind}; actions[{tally}] redirects={redirects}; "
              f"produced: {produced}")

    print("-" * 104)
    print(f"legs inspected: {len(rows)}   legs that wrote NONE of their oracle's names: {none_written}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
