"""Is the resident engine reachable and idle? Uses urllib, not PowerShell cmdlets."""
import json, urllib.request
for path in ('/health', '/v1/model'):
    try:
        with urllib.request.urlopen('http://127.0.0.1:8083' + path, timeout=5) as f:
            body = f.read()[:200]
            print(path, f.status, body[:160])
    except Exception as e:
        print(path, type(e).__name__, str(e)[:120])