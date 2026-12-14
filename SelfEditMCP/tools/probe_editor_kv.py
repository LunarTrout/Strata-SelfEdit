"""Verify editor prefix reuse across an isolated candidate request on live Strata."""
import argparse
import json
from pathlib import Path
import sys
import time
from urllib.request import Request, urlopen
import uuid

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CONFIG = ROOT / "lease-server/config-b-8083-fast-512k-kv.json"


def verify(measurements, adapter, min_tokens, max_reread, parent="off"):
    base = measurements["base"]
    candidate = measurements["candidate"]
    resumed = measurements["resumed"]
    failures = []
    if (base["adapter"], candidate["adapter"], resumed["adapter"]) != (parent, adapter, parent):
        failures.append(f"Expected effective adapter sequence {parent} → {adapter} → {parent}.")
    if base["text"].strip() != "P11" or resumed["text"] != base["text"]:
        failures.append("The restored editor did not reproduce the correct control answer.")
    if candidate["text"].strip() != "43":
        failures.append("The isolated candidate did not complete its control request correctly.")
    total = resumed["usage"]["prompt_tokens"]
    if total < min_tokens or total != base["usage"]["prompt_tokens"]:
        failures.append(f"Expected matching editor prompts of at least {min_tokens} tokens, got {total}.")
    cold_cached = base["usage"].get("prompt_tokens_details", {}).get("cached_tokens")
    if cold_cached != 0:
        failures.append(f"Expected a cold nonce-specific editor control, got cached_tokens={cold_cached}.")
    cached = resumed["usage"].get("prompt_tokens_details", {}).get("cached_tokens")
    if cached is None or not 0 < cached <= total or total - cached > max_reread:
        failures.append(f"Expected at most {max_reread} editor tokens reread, got {cached}/{total} reused.")
    return failures


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rows", type=int, default=1550)
    parser.add_argument("--adapter", required=True)
    parser.add_argument("--parent", default="off")
    parser.add_argument("--submit-trial", action="store_true", help="Exercise the real paired MCP runner")
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    parser.add_argument("--server", help="Override the local URL from the chosen profile")
    parser.add_argument("--min-tokens", type=int, default=20000)
    parser.add_argument("--max-reread", type=int, default=128)
    parser.add_argument("--verify-report", type=Path, help="Check an existing report without contacting Strata")
    args = parser.parse_args()
    if args.min_tokens < 1 or args.max_reread < 0 or args.max_reread >= args.min_tokens:
        parser.error("Require 0 <= --max-reread < --min-tokens.")
    if args.verify_report:
        report = json.loads(args.verify_report.read_text(encoding="utf-8"))
        failures = verify(report, args.adapter, args.min_tokens, args.max_reread, args.parent)
        if failures:
            raise SystemExit("\n".join(failures))
        print(f"Cached-prefix gate passed for {args.verify_report} (archived evidence).")
        return
    config = json.loads(args.config.read_text(encoding="utf-8"))
    flags = config["args"]
    if "--prompt-cache" in flags and int(flags[flags.index("--prompt-cache") + 1]) == 0:
        raise SystemExit(f"Profile disables prompt cache: {args.config}")
    log = Path(config["log"])
    expected_context = int(flags[flags.index("--max-context") + 1])
    server = args.server or f"http://127.0.0.1:{config['port']}"
    adapter = json.loads((ROOT / "adapters" / (args.adapter + ".json")).read_text(encoding="utf-8"))

    def request(path, body=None, method=None, token=None, timeout=30, headers=None):
        headers = {"Content-Type": "application/json", **(headers or {})}
        if token:
            headers["Authorization"] = "Bearer " + token
        data = None if body is None else json.dumps(body).encode()
        with urlopen(Request(server + path, data=data, headers=headers, method=method), timeout=timeout) as response:
            return json.load(response)

    deadline = time.monotonic() + 150
    while True:
        try:
            health = request("/health", timeout=1)
            if health.get("loaded"):
                break
        except (OSError, TimeoutError):
            pass
        if time.monotonic() >= deadline:
            raise SystemExit("Strata did not become ready.")
        time.sleep(2)
    if health.get("model") != config["model_name"] or health.get("max_context") != expected_context:
        raise SystemExit(f"Serving model or context does not match {args.config}.")
    capabilities = request("/v1/adapter-leases/capabilities")
    if not capabilities.get("supported") or capabilities.get("lease_active"):
        raise SystemExit("Run the live probe in an idle window with no adapter lease held.")

    factored = adapter.get("format") == "strata.output-projection.factored.v1"
    scoped = args.parent != "off" or factored
    if scoped and not capabilities.get("diagnostic_scratch"):
        raise SystemExit("Serving build has not attested a cache-isolated trial path.")
    if factored and not capabilities.get("factored_slots"):
        raise SystemExit("Serving build has not attested its factored slots.")

    def answer(prompt, adapter_id=None, trial=False):
        headers = {"X-Strata-Adapter": adapter_id} if adapter_id is not None else {}
        if trial:
            headers["X-Strata-SelfEdit-Trial"] = "1"
        started = time.monotonic()
        result = request("/v1/chat/completions", {
            "model": config["model_name"], "messages": [{"role": "user", "content": prompt}],
            "temperature": 0, "max_tokens": 20, "reasoning_effort": "off",
        }, timeout=300, headers=headers)
        proof = request("/v1/adapter-leases").get("applied") or {}
        return {"text": result["choices"][0]["message"]["content"], "usage": result["usage"],
                "elapsed_s": round(time.monotonic() - started, 3), "adapter": proof.get("adapter")}

    nonce = uuid.uuid4().hex[:8]
    rows = [f"Item {i:04d} owner P{i % 17:02d} zone Z{i % 11:02d} state active." for i in range(args.rows)]
    prompt = f"Read inventory {nonce}.\n" + "\n".join(rows) + "\nWhat is the owner of item 0011? Reply only with the owner code."
    initial_log = log.stat().st_size
    short_prompt = "What is 19 plus 24? Reply only with the number."
    trial_id = None
    if args.submit_trial:
        sys.path.insert(0, str(ROOT))
        import server as mcp
        if mcp.TRIAL_SERVER.rstrip("/") != server.rstrip("/"):
            raise SystemExit("The MCP runner and probe must target the same engine.")
        if (adapter.get("parent") or "off") != args.parent:
            raise SystemExit("The candidate must declare the selected parent.")
        base = answer(prompt, args.parent)
        bundle = {"promotion": "diagnostic", "reasoning_effort": "off", "max_tokens": 20,
                  "groups": [{"id": "kv", "cases": [{"id": "short", "driver": {"id": "prompt"},
                      "input": {"prompt": short_prompt}, "graders": [{"id": "exact_answer"}],
                      "oracle": {"answer": "43"}}]}]}
        trial_id = mcp.submit_trial(adapter_id=args.adapter, trial_bundle=bundle, run_id=nonce)["trial_id"]
        deadline = time.monotonic() + 150
        while time.monotonic() < deadline:
            state = mcp.trial_result(trial_id)
            if state["status"] in {"passed", "failed", "invalid", "cancelled"}:
                break
            time.sleep(1)
        else:
            raise SystemExit(f"Trial still pending: {trial_id}")
        candidate_path = ROOT / "trials" / trial_id / "short.candidate.json"
        leg = json.loads(candidate_path.read_text(encoding="utf-8"))
        if not leg.get("adapter_ok"):
            raise SystemExit(f"Candidate identity not confirmed: {trial_id}")
        candidate = {"adapter": args.adapter, "text": leg["content"], "usage": leg["usage"],
                     "elapsed_s": leg["elapsed_s"]}
        resumed = answer(prompt, args.parent)
    elif scoped:
        base = answer(prompt, args.parent)
        candidate = answer(short_prompt, args.adapter, trial=True)
        resumed = answer(prompt, args.parent)
    else:
        base = answer(prompt)
        lease = request("/v1/adapter-leases", {
            "ttl_seconds": 10, "stack": [{"id": args.adapter, "artifact": adapter}],
        })
        try:
            candidate = answer(short_prompt)
        finally:
            request("/v1/adapter-leases", method="DELETE", token=lease["lease_token"])
        resumed = answer(prompt)
    with log.open("rb") as stream:
        stream.seek(initial_log)
        trace = stream.read().decode("utf-8", "replace")
    measurements = {"parent": args.parent, "trial_id": trial_id, "base": base, "candidate": candidate, "resumed": resumed,
                    "requested_profile": str(args.config.resolve()), "health": health,
                    "engine": [line for line in trace.splitlines()
                               if " tokens = " in line or "retained " in line or "conversation cache:" in line]}
    failures = verify(measurements, args.adapter, args.min_tokens, args.max_reread, args.parent)
    if not any("strata selfedit: retained " in line for line in measurements["engine"]):
        failures.append(f"No base-cache retention event in the selected profile's log: {log}")
    measurements["failures"] = failures
    output = ROOT / "runs" / f"kv-pair-{args.rows}-{nonce}.json"
    output.write_text(json.dumps(measurements, indent=2), encoding="utf-8")
    print(output)
    print(json.dumps(measurements))
    if failures:
        raise SystemExit("\n".join(failures))


if __name__ == "__main__":
    main()
