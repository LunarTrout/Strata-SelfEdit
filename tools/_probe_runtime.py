import json, os, socket, sys, urllib.request

def get(url, timeout=5):
    try:
        with urllib.request.urlopen(url, timeout=timeout) as r:
            return r.status, r.read()[:4000].decode("utf-8", "replace")
    except Exception as e:
        return "ERR", f"{type(e).__name__}: {e}"

# listeners
try:
    import psutil
except Exception as e:
    psutil = None
    print("psutil missing:", e)

ports = {}
if psutil:
    for c in psutil.net_connections(kind="inet"):
        if c.status == psutil.CONN_LISTEN and c.laddr and c.laddr.port in (8082, 8083, 8090, 8000):
            ports[c.laddr.port] = c.pid
print("LISTEN:", ports)
for port, pid in ports.items():
    try:
        p = psutil.Process(pid)
        print(f"PID {pid}:", p.name(), "|", " ".join(p.cmdline())[:600])
        print("   cwd:", p.cwd())
        env = p.environ()
        print("   env:", {k: v for k, v in env.items() if k.startswith(("STRATA", "SELFEDIT", "QWEN"))})
    except Exception as e:
        print("PID", pid, "err", e)

print("SELFEDIT env:", {k: v for k, v in os.environ.items() if k.startswith(("STRATA", "SELFEDIT"))})

for path in ("/v1/status", "/v1/adapter-leases/capabilities", "/v1/adapter-leases", "/v1/models"):
    for base in ("http://127.0.0.1:8083",):
        st, body = get(base + path)
        print("\n==", base + path, st, "\n", body[:2500])
