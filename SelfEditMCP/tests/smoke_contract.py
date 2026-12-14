"""Short smoke for the measurement contract: must catch the three prior failures
before any long run, with no GPU and no network.

Prior failures, in order of cost:
  F1  the candidate leg ran with the adapter NOT applied (`adapter: off`) and still produced
      a graded verdict -- a base leg with a lease, or an engine that silently dropped the lease,
      must now yield an *invalid* pair;
  F2  the thinking budget was silently shortened (1100 instead of 4096), so the pair was judged
      at params nobody asked for -- the packet must fail validation up front when the server caps
      below the request, and a leg that hits the wall must stop the packet instead of grading;
  F3  no verdict until the packet ended, so 59 205 tokens were spent after the first pair had
      already closed the promotion criterion -- the first sensitive regression must stop the run
      and export a partial result.

Run:  python tests/smoke_contract.py
"""

import json
import sys
import tempfile
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))

import trials_runner as TR  # noqa: E402

FAILS = []
MAX_OUTPUT = 8192


def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + (("  " + detail) if detail and not ok else ""))
    if not ok:
        FAILS.append((name, detail))


class FakeEngine:
    """A minimal /v1 that can misbehave the way the real engine did."""

    def __init__(self, mode="honest"):
        self.mode = mode
        self.active = None          # adapter under lease
        self.leases = 0
        self.chats = []             # every generation the contract issued
        self.chat_under_lease = 0
        self.base_under_lease = 0
        self.last_request = {"adapter": "off"}
        self.capped = False         # F2 variant: reports 1100 max output

    # -- behaviours ------------------------------------------------------------------
    def applied(self, tokens):
        if self.mode == "ignore_lease":
            return "off"            # F1: engine accepts the lease and drops the adapter
        if self.mode == "drop_mid_episode" and self.chats:
            return "off"
        return self.active or "off"

    def answer(self, body):
        prompt = json.dumps(body.get("messages"))[:2000]
        applied = self.applied(body.get("max_tokens"))
        return applied, prompt

    def post_lease(self, payload):
        self.leases += 1
        if self.mode == "ignore_lease":
            self.active = None
        else:
            stack = payload.get("stack") or []
            self.active = stack[0]["id"] if stack else None
        return {"lease_token": "t%d" % self.leases, "applied": {"adapter": self.active or "off"}}


def serve(engine):
    class Handler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, *a):
            pass

        def _send(self, code, payload):
            blob = json.dumps(payload).encode()
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(blob)))
            self.end_headers()
            self.wfile.write(blob)

        def do_GET(self):
            if self.path.startswith("/health"):
                return self._send(200, {"ok": True})
            if self.path.startswith("/v1/status"):
                return self._send(200, {"engine": "fake-1.0", "started": 1, "context": {"native": 32768},
                                        "max_output_tokens": 1100 if engine.capped else MAX_OUTPUT,
                                        "reasoning_efforts": ["low", "medium", "high", "max"]})
            if self.path.startswith("/v1/adapter-leases"):
                return self._send(200, {"active": engine.active, "last_request": engine.last_request})
            return self._send(404, {"error": "not found"})

        def do_POST(self):
            body = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or b"{}")
            if self.path.startswith("/v1/adapter-leases/renew"):
                return self._send(200, {"ok": True})
            if self.path.startswith("/v1/adapter-leases"):
                return self._send(200, engine.post_lease(body))
            if self.path.startswith("/v1/chat/completions"):
                applied = engine.applied(body.get("max_tokens"))
                if engine.active and applied == "off":
                    engine.base_under_lease += 0
                if applied != "off":
                    engine.chat_under_lease += 1
                engine.chats.append({"max_tokens": body.get("max_tokens"),
                                     "reasoning_effort": body.get("reasoning_effort"),
                                     "reasoning_budget_tokens": body.get("reasoning_budget_tokens"),
                                     "applied": applied})
                engine.last_request = {"adapter": applied, "max_tokens": body.get("max_tokens")}
                text = (json.dumps(body.get("messages")) or "")
                fail_case = engine.mode == "loss_first" and "REGRESSION" in text and applied != "off"
                if engine.mode == "wall" and applied != "off":
                    think, content, finish = 1096, "", "length"
                elif fail_case:
                    think, content, finish = 20, "WRONG", "stop"
                else:
                    think, content, finish = 20, "OK", "stop"
                usage = {"prompt_tokens": 40, "completion_tokens": 60, "total_tokens": 100,
                         "completion_tokens_details": {"reasoning_tokens": think}}
                return self._send(200, {"choices": [{"message": {"content": content,
                                                                 "reasoning_content": ""},
                                                     "finish_reason": finish}], "usage": usage})
            return self._send(404, {"error": "not found"})

        def do_DELETE(self):
            applied = engine.active or "off"
            engine.active = None
            return self._send(200, {"released": True, "applied": {"adapter": applied}})

    srv = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def case(cid, prompt, regression=False, max_tokens=4096):
    return {"case": cid, "driver": {"id": "prompt"}, "input": {"prompt": prompt},
            "graders": [{"id": "exact_answer"}], "oracle": {"answer": "OK"},
            "regression": regression, "max_tokens": max_tokens}


def packet(server, cases, adapter="adapt-smoke", max_tokens=4096, mode="promotion"):
    return {"id": "smoke", "server": server, "model": "fake-model", "adapter": adapter,
            "cases": cases, "max_tokens": max_tokens, "reasoning_effort": "max",
            "reasoning_budget_tokens": None, "mode": mode, "cost_gain_tokens": 0,
            "regressions_first": True,
            "criterion": {"promotion": "capability", "wins": 2,
                          "require_held_out": any(c.get("held_out") for c in cases)},
            "budget": {"max_total_tokens": 40000}}


def scenario(mode, cases, capped=False, max_tokens=4096, adapter="adapt-smoke"):
    engine = FakeEngine(mode)
    engine.capped = capped
    srv = serve(engine)
    tmp = Path(tempfile.mkdtemp(prefix="smoke-contract-"))
    TR.ROOT = tmp
    TR.BASE_CACHE = tmp / "base-cache"
    (tmp / "adapters").mkdir(parents=True)
    if adapter:
        (tmp / "adapters" / (adapter + ".json")).write_text(json.dumps({"id": adapter, "delta": []}))
    url = "http://127.0.0.1:%d" % srv.server_address[1]
    out = TR.evaluate(packet(url, cases, adapter, max_tokens), work_dir=tmp / "work")
    srv.shutdown()
    return engine, out, tmp


def main():
    # F1a: engine drops the lease -> candidate leg proves "off" -> invalid pair, hard stop.
    engine, out, tmp = scenario("ignore_lease", [case("c1", "q1"), case("c2", "q2")])
    s = out["summary"]
    check("F1 adapter off is invalid, not graded",
          s["invalid"] == 1 and s["wins"] == 0 and s["stop_reason"] and "invalid" in s["stop_reason"],
          json.dumps({k: s[k] for k in ("invalid", "wins", "stop_reason")}))
    check("F1 no second base or candidate leg after an invalid pair", len(engine.chats) == 2,
          "%d chats" % len(engine.chats))
    check("F1 partial result exported", (tmp / "work" / "result.json").is_file()
          and (tmp / "work" / "pairs.partial.json").is_file())

    # F1b: a base leg must never be generated under an active lease.
    eng = FakeEngine("honest")
    eng.active = "adapt-smoke"            # someone left a lease on: base legs would be contaminated
    srv = serve(eng)
    tmp = Path(tempfile.mkdtemp(prefix="smoke-base-"))
    TR.ROOT = tmp
    TR.BASE_CACHE = tmp / "base-cache"
    (tmp / "adapters").mkdir(parents=True)
    (tmp / "adapters" / "adapt-smoke.json").write_text("{}")
    out = TR.evaluate(packet("http://127.0.0.1:%d" % srv.server_address[1], [case("c1", "q1")]),
                      work_dir=tmp / "work")
    srv.shutdown()
    check("F1 base leg under a foreign lease is rejected",
          out["summary"]["invalid"] == 1 and out["summary"]["pairs"] == 1,
          json.dumps({k: out["summary"][k] for k in ("invalid", "pairs", "stop_reason")}))

    # F2a: the server caps below the requested Max Thinking budget -> refuse before generating.
    engine, out, tmp = scenario("honest", [case("c1", "q1")], capped=True)
    s = out["summary"]
    check("F2 capped server fails validation with zero generations",
          s["status"] == "invalid" and "exceeds server max_output" in (s["stop_reason"] or "")
          and not engine.chats,
          (s["stop_reason"] or "") + " chats=%d" % len(engine.chats))
    check("F2 problem names the requested budget",
          "4096" in (s["stop_reason"] or "") and "1100" in (s["stop_reason"] or ""), s["stop_reason"] or "")

    # F2b: the server advertises enough but shortens at runtime (1100-token wall).
    engine, out, tmp = scenario("wall", [case("c1", "q1"), case("c2", "q2")])
    s = out["summary"]
    check("F2 runtime budget wall stops the packet ungraded",
          s["budget_wall"] == 1 and s["wins"] == 0 and "budget wall" in (s["stop_reason"] or ""),
          json.dumps({k: s[k] for k in ("budget_wall", "wins", "stop_reason")}))
    check("F2 wall names the truncation, not a guessed token count",
          "finish_reason=length" in json.dumps(out["pairs"][0]["reason"]), out["pairs"][0]["reason"])
    check("F2 requested Max Thinking params reached the engine",
          all(c["max_tokens"] == 4096 and c["reasoning_effort"] == "max" for c in engine.chats)
          and sum(1 for c in engine.chats if c["applied"] != "off") == 1,
          json.dumps(engine.chats[:3]))

    # F3: sensitive regression first; a loss closes the criterion -> stop, do not spend the budget.
    cases = [case("r1", "REGRESSION prompt", regression=True), case("c2", "q2"),
             case("c3", "q3"), case("c4", "q4")]
    engine, out, tmp = scenario("loss_first", cases)
    s = out["summary"]
    check("F3 loss on the first pair stops the packet",
          s["pairs"] == 1 and s["losses"] == 1 and "sensitive regression" in (s["stop_reason"] or ""),
          json.dumps({k: s[k] for k in ("pairs", "losses", "stop_reason")}))
    check("F3 no candidate generation after the losing pair",
          s["candidate_legs"] == 1 and len(engine.chats) == 2 and s["tokens_spent"] <= 500,
          "candidates=%s spent=%s chats=%d" % (s["candidate_legs"], s["tokens_spent"], len(engine.chats)))
    check("F3 first verdict is early and recorded",
          s["first_verdict_s"] is not None and s["first_verdict_s"] < 5, str(s["first_verdict_s"]))
    check("F3 partial export keeps the verdict", "r1" in (tmp / "work" / "pairs.partial.json").read_text(encoding="utf-8"))
    check("F3 stop reasons and build identity saved",
          (tmp / "work" / "result.json").is_file()
          and json.loads((tmp / "work" / "result.json").read_text(encoding="utf-8"))["summary"]["stop_reason"]
          and json.loads((tmp / "work" / "result.json").read_text(encoding="utf-8"))["identity"]["model"] == "fake-model")

    # F4: workspace steps verify the adapter on every generation.
    from workspace_driver import run_workspace
    replies = iter([{"tool": "read_file", "args": {"path": "a.txt"}},
                    {"tool": "read_file", "args": {"path": "a.txt"}},
                    {"final": "done"}])
    seen = {"n": 0}

    def fake_http(server, path, body=None, token=None, timeout=300):
        seen["n"] += 1
        return 200, {"choices": [{"message": {"content": json.dumps(next(replies))}}],
                     "usage": {"prompt_tokens": 10, "completion_tokens": 5, "total_tokens": 15}}

    calls = {"n": 0}

    def verify_then_drop():
        calls["n"] += 1
        return calls["n"] < 2           # adapter confirmed on step 1, gone on step 2

    got = run_workspace("http://fake", "m", {"input": {"task": "t", "files": {"a.txt": "x"}}},
                        budget_tokens=4096, http=fake_http, verify=verify_then_drop)
    check("F4 workspace aborts when a step loses the adapter",
          got["error"] == "adapter proof mismatch on a workspace step" and got["steps"] == 2,
          json.dumps({k: got[k] for k in ("error", "steps")}))
    check("F4 workspace verify ran on every generation", calls["n"] == 2 and seen["n"] == 2,
          "verify=%d http=%d" % (calls["n"], seen["n"]))

    # F5: a cached base is reused, not regenerated (the 1100/4096 pair must not re-do the base).
    cases = [case("c1", "q1"), case("c2", "q2")]
    engine, out, tmp = scenario("honest", cases, adapter=None)
    first = out["summary"]
    check("F5 first packet generates its bases", first["base_generated"] == 2, str(first["base_generated"]))
    check("F5 no silent base regeneration", first["base_regenerated"] == 0, str(first["base_regenerated"]))

    # F6: a recursive trial must compare the declared overlay, with a different cache key from bare.
    parent = "a" * 24
    (tmp / "adapters" / (parent + ".json")).write_text("{}")
    (tmp / "adapters" / "adapt-smoke.json").write_text("{}")
    engine = FakeEngine()
    srv = serve(engine)
    try:
        url = "http://127.0.0.1:%d" % srv.server_address[1]
        TR.evaluate(packet(url, cases[:1], adapter=None))
        target = dict(packet(url, cases[:1]), parent=parent)
        first = TR.evaluate(target)
        repeat = TR.evaluate(target)
        check("F6 bare, parent and candidate are really different generations",
              [chat["applied"] for chat in engine.chats] == ["off", parent, "adapt-smoke", "adapt-smoke"])
        check("F6 only the verified parent cache is reused",
              first["summary"]["base_generated"] == 1 and repeat["summary"]["base_reused"] == 1 and
              repeat["pairs"][0]["adapter_proof"]["base"] == [f"cached:{parent}"])
    finally:
        srv.shutdown()

    # F7: fork an observed workspace state, without sending role labels or grading data to the model.
    from trajectory_tools import make_bundle
    replies = iter([{"tool": "write_file", "args": {"path": "a.txt", "content": "observed"}},
                    {"final": "done"}])
    source = run_workspace("http://fake", "m", {"input": {"task": "t", "files": {"a.txt": "original"},
                                                          "capture_checkpoints": True}},
                           budget_tokens=4096, http=fake_http)
    grader = {"id": "workspace_action", "expected": {"tool": "read_file", "args": {"path": "a.txt"}}}
    bundle = make_bundle(source, {"trial_id": "original"}, 1, "read the recorded state", [
        {"id": "a", "role": "observed", "graders": [grader]},
        {"id": "b", "role": "intervention", "graders": [grader], "files": {"a.txt": "changed"}},
        {"id": "c", "role": "control", "graders": [grader], "observation": "Same number of bytes."},
    ], 320, "max", 1)
    observed, intervention, control = bundle["groups"][0]["cases"]
    check("F7 clone the observed prefix and file snapshot before the chosen action",
          observed["input"]["files"] == {"a.txt": "observed"} and
          observed["input"]["resume_messages"] == intervention["input"]["resume_messages"] and
          intervention["input"]["files"] == {"a.txt": "changed"} and
          control["input"]["resume_messages"][:-1] == observed["input"]["resume_messages"][:-1])
    replies = iter([{"tool": "read_file", "args": {"path": "a.txt"}}])
    branch = run_workspace("http://fake", "m", intervention, budget_tokens=320, http=fake_http)
    check("F7 check the first action and use the isolated intervention file",
          TR.grade_leg(intervention, branch)["verdict"] == "pass" and
          branch["events"][0]["observation"] == "changed")
    check("F7 a diagnostic result cannot publish a leader",
          TR.publication_checks(bundle, [], {"pairs": []}) == ["diagnostic packet"])
    params = TR.effective_params(cases[0], packet("http://fake", cases), {})
    capped = {"adapter_ok": True, "budget_wall": True, "params": params, "think_tokens": params["wall"]}
    solved = {"adapter_ok": True, "content": "OK"}
    check("F8 verified full-budget failure is evidence for a capability win",
          TR.pair_verdict(cases[0], dict(capped, contract_budget_exhausted=True), solved, {})[0] == "win")
    check("F8 unverified truncation cannot be counted as a capability win",
          TR.pair_verdict(cases[0], capped, solved, {})[0] == "budget_wall")

    print()
    if FAILS:
        print("%d FAILURE(S)" % len(FAILS))
        return 1
    print("SMOKE OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
