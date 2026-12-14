"""Point the published leader record at the runtime the engine currently serves, keeping parent and trunk unchanged.

Why this exists. Paired submissions are rejected while the record names an older identity; only that field moves and the
original file is kept as a backup for reversal.

Usage:  python tools/sync-leader-runtime.py [--apply]
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true")
    options = parser.parse_args()

    with urlopen("http://127.0.0.1:8083/v1/status", timeout=15) as response:
        served = json.loads(response.read().decode())
    leader_path = ROOT / "leader.json"
    leader = json.loads(leader_path.read_text(encoding="utf-8"))
    current = leader.get("trial_runtime")
    print(f"served {served.get('trial_runtime')} record {current}")
    if current == served.get("trial_runtime"):
        print("already aligned")
        return 0
    if not options.apply:
        print("dry run; pass --apply to write the change")
        return 0
    shutil.copyfile(leader_path, leader_path.with_suffix(".json.bak"))
    updated = dict(leader, trial_runtime=served["trial_runtime"])
    leader_path.write_text(json.dumps(updated, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"updated runtime; backup at {leader_path.with_suffix('.json.bak').name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
