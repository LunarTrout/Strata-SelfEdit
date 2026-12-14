"""Foreground lease holder. The Strata server owns expiry and slot invalidation."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, build_opener, ProxyHandler, HTTPRedirectHandler

ROOT = Path(__file__).resolve().parent
# Default stays 8080 so existing shortcuts keep working; STRATA_TRIAL_SERVER overrides it.
PORT = int(re.search(r"(\d+)$", os.environ.get("STRATA_TRIAL_SERVER") or "").group(1)) if os.environ.get("STRATA_TRIAL_SERVER") else 8080
SUPPORTED_FORMATS = {"strata.output-projection.rank1.v1", "strata.output-projection.factored.v1"}
PROTOCOL = "strata.output-projection.lease.v1"
TTL = 10
RENEW = 3


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def request(method, path, body=None, token=None):
    data = json.dumps(body, allow_nan=False).encode() if body is not None else None
    headers = {"Content-Type": "application/json"}
    if token is not None:
        headers["Authorization"] = "Bearer " + token
    req = Request(f"http://127.0.0.1:{PORT}{path}", data, headers, method=method)
    with build_opener(ProxyHandler({}), NoRedirect()).open(req, timeout=2) as response:
        raw = response.read(256 * 1024 + 1)
        if len(raw) > 256 * 1024:
            raise ValueError("Strata response exceeded the size limit.")
        return json.loads(raw) if raw else {}


def leader():
    path = ROOT / "leader.json"
    if not path.exists():
        raise ValueError("No approved adapter is selected (leader.json is missing).")
    choice = json.loads(path.read_text(encoding="utf-8"))
    item = choice.get("adapter_id")
    chain = []
    visited = set()
    while item is not None:
        if not isinstance(item, str) or not re.fullmatch(r"[a-f0-9]{24}", item) or item in visited:
            raise ValueError("Invalid adapter lineage.")
        visited.add(item)
        if len(visited) > 16:
            raise ValueError("Adapter lineage exceeds 16 entries.")
        raw = (ROOT / "adapters" / (item + ".json")).read_text(encoding="utf-8").rstrip("\n")
        if hashlib.sha256(raw.encode()).hexdigest()[:24] != item:
            raise ValueError("Adapter hash mismatch.")
        payload = json.loads(raw)
        if payload.get("format") not in SUPPORTED_FORMATS:
            raise ValueError("Unsupported adapter format: " + str(payload.get("format")))
        chain.append({"id": item, "artifact": payload})
        item = payload.get("parent")
    if not chain:
        raise ValueError("No approved adapter is selected.")
    trial_id = choice.get("trial_id")
    if not isinstance(trial_id, str) or not re.fullmatch(r"[a-f0-9]{24}", trial_id):
        raise ValueError("The leader must reference a passed trial.")
    trial_path = ROOT / "trials" / (trial_id + ".json")
    if not trial_path.is_file():
        raise ValueError("The leader's trial is missing.")
    trial_raw = trial_path.read_text(encoding="utf-8").rstrip("\n")
    if hashlib.sha256(trial_raw.encode()).hexdigest()[:24] != trial_id:
        raise ValueError("Trial hash mismatch.")
    trial = json.loads(trial_raw)
    candidate = chain[0]
    if (trial.get("status") != "passed" or trial.get("adapter_id") != candidate["id"]
            or trial.get("target_parent") != candidate["artifact"].get("parent")):
        raise ValueError("The recorded trial did not pass for this adapter and parent.")
    return list(reversed(chain))


def main():
    global PORT, ROOT
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=PORT)
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args()
    PORT, ROOT = args.port, args.root
    try:
        cap = request("GET", "/v1/adapter-leases/capabilities")
        if cap.get("protocol") != PROTOCOL or cap.get("expire_resets_state") is not True:
            raise ValueError("Strata does not advertise an expiry-safe adapter lease hook.")
        chain = leader()
        # selfedit_lease._activate applies exactly one artifact: factored.v1 already folds its ancestors,
        # so send a single-element stack and keep the lineage check local.
        stack = chain[-1:] if chain[-1]["artifact"].get("format") == "strata.output-projection.factored.v1" else chain
        lease = request("POST", "/v1/adapter-leases", {"ttl_seconds": TTL, "stack": stack})
        token = lease.get("lease_token")
        if not isinstance(token, str) or not re.fullmatch(r"[A-Za-z0-9_-]{20,128}", token):
            raise ValueError("Strata did not return a valid lease token.")
        try:
            if lease.get("status") != "active":
                raise ValueError("Strata did not confirm the adapter is active.")
            print(f"Adapter {chain[-1]['id']} active. Close this window to release it.", flush=True)
            while True:
                time.sleep(RENEW)
                renewed = request("POST", "/v1/adapter-leases/renew", {"ttl_seconds": TTL}, token)
                if renewed.get("status") != "active":
                    raise ValueError("Strata did not confirm renewal.")
        finally:
            try:
                request("DELETE", "/v1/adapter-leases", token=token)
                print("Adapter lease released.", flush=True)
            except (OSError, ValueError):
                print("Release not confirmed. The server lease expires automatically.", file=sys.stderr)
    except KeyboardInterrupt:
        return 0
    except (OSError, ValueError, AttributeError) as exc:
        print(f"Adapter inactive or lease lost: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())

