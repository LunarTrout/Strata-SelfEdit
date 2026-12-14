"""Report which model file each stored adapter was built against, so reuse after a swap is possible.

Usage:  python tools/show-adapter-identity.py ID [ID ...]
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    for adapter_id in sys.argv[1:]:
        path = ROOT / "adapters" / f"{adapter_id}.json"
        if not path.is_file():
            print(f"{adapter_id[:8]}  missing artifact")
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        print(f"{adapter_id[:8]}  model={data.get('model')} tensor={data.get('tensor')} "
              f"alpha={data.get('alpha')} bytes={path.stat().st_size}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
