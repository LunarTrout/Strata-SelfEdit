"""causal_site_scan must refuse 'off'/None adapter and survive empty-stdout/nonzero-exit runs.

Regression for the two failure modes fixed in projection_tools.causal_site_scan:
  1. passing "off" (or no ID) as the positional adapter -> probe-paired.py rejects it;
     the scan must record a refusal row instead of forwarding "off".
  2. empty stdout / nonzero exit -> result_path would be None and `None.is_file()` crashed;
     the scan must check returncode + stdout first and save stderr.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import projection_tools as PT


class _Completed:
    def __init__(self, returncode, stdout, stderr):
        self.returncode = returncode
        self.stdout = stdout
        self.stderr = stderr


def test_refuses_missing_adapter():
    calls = []
    orig = PT.subprocess.run
    PT.subprocess.run = lambda *a, **k: (calls.append(a), _Completed(0, "", ""))[1]
    try:
        out = PT.causal_site_scan([1, 2, 3], [{"name": "no-adapter", "layer": 23}])
    finally:
        PT.subprocess.run = orig
    assert not calls, "subprocess must not run when adapter ID is missing/'off'"
    rows = out["rows"]
    assert rows and "24-hex" in (rows[0].get("error") or ""), out
    print("OK refuses missing/off adapter without invoking probe-paired")


def test_refuses_literal_off():
    calls = []
    orig = PT.subprocess.run
    PT.subprocess.run = lambda *a, **k: (calls.append(a), _Completed(0, "", ""))[1]
    try:
        out = PT.causal_site_scan([1, 2, 3], [{"name": "off", "layer": 23, "adapter": "off"}])
    finally:
        PT.subprocess.run = orig
    assert not calls, "'off' must be refused before any subprocess launch"
    assert out["rows"] and "24-hex" in (out["rows"][0].get("error") or ""), out
    print("OK refuses literal 'off' adapter ID")


def test_survives_empty_stdout():
    orig = PT.subprocess.run
    PT.subprocess.run = lambda *a, **k: _Completed(1, "", "probe-paired: Expected a candidate ID from write_adapter.")
    try:
        out = PT.causal_site_scan([1, 2, 3], [{"name": "c", "layer": 23, "adapter": "a" * 24}])
    finally:
        PT.subprocess.run = orig
    rows = out["rows"]
    assert rows and "Expected a candidate ID" in (rows[0].get("error") or ""), out
    print("OK empty-stdout/nonzero-exit saved to stderr, no None.is_file crash")


if __name__ == "__main__":
    test_refuses_missing_adapter()
    test_refuses_literal_off()
    test_survives_empty_stdout()
    print("ALL OK")