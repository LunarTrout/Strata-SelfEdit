"""One readiness probe: exit 0 if URL answers, 1 otherwise. Keeps the .bat free of quoted one-liners."""
import sys
import urllib.request

url = sys.argv[1]
timeout = float(sys.argv[2]) if len(sys.argv) > 2 else 2.0
try:
    with urllib.request.urlopen(url, timeout=timeout) as r:
        r.read(1)
except Exception:
    sys.exit(1)
sys.exit(0)
