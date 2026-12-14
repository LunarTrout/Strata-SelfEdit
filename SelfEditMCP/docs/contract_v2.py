# ---- measurement contract v2 ---------------------------------------------------
# One executor for submit_trial, quick_eval and pair_think. It answers four questions
# the old runner mixed together: what was asked (params), what actually ran (adapter echo
# on every response), how it was graded (separately, from the stored answer), and whether
# the packet can still reach its criterion (early verdict after every pair).
CONTRACT_VERSION = "2.0"
HTTP_LOG = []            # every response seen in the current leg; reset per leg
HTTP_LOG_LIMIT = 4000


def _sha256_file(path):
    try:
        return hashlib.sha256(Path(path).read_bytes()).hexdigest()[:16]
    except OSError:
        return None


def build_identity(server, model):
    """What produced the answers: model, engine build and the server code fingerprint.

    Every cache key and every packet record carries this, so a cached leg is never reused
    across a different build (the runbook forbids stitching KV/GDN between versions).
    """
    status, payload = http(server, "/v1/status", timeout=10)
    payload = payload if isinstance(payload, dict) else {}
    serve_py = Path(os.environ.get("STRATA_SERVE_PY")
                    or (ROOT.parent / "Strata" / "runtime" / "bin" / "serve" / "server.py"))
    return {"model": model, "server": server, "engine": payload.get("engine"),
            "engine_started": payload.get("started"),
            "context_native": (payload.get("context") or {}).get("native"),
            "serve_sha": _sha256_file(serve_py), "status_ok": status == 200}


_PROFILE = {}


def server_profile(server):
    """What the server says it can do; validated once per process."""
    if server in _PROFILE:
        return _PROFILE[server]
    status, payload = http(server, "/v1/status", timeout=10)
    payload = payload if isinstance(payload, dict) else {}
    profile = {"status_ok": status == 200,
               "max_output": payload.get("max_output_tokens")
               or (payload.get("limits") or {}).get("max_output_tokens"),
               "context": (payload.get("context") or {}).get("native"),
               "efforts": None}
    for key in ("reasoning_efforts", "efforts", "reasoning_effort_values"):
        value = payload.get(key)
        if isinstance(value, list) and value:
            profile["efforts"] = value
            break
    _PROFILE[server] = profile
    return profile


def effective_params(case, packet, profile=None):
    """Effective generation parameters, validated instead of assumed.

    Nothing is silently shortened: a packet that asks for Max Thinking sends
    reasoning_effort=max, and the reasoning budget is either the one the packet declares or
    the engine default (recorded as such, never invented here).
    """
    cid = case.get("case") or case.get("id")
    raw = case.get("max_tokens")
    if raw is None:
        raw = packet.get("max_tokens")
    if raw is None:
        raise ValueError(f"case {cid}: no max_tokens (case or packet)")
    mt = int(raw)
    if mt <= 0:
        raise ValueError(f"case {cid}: max_tokens must be positive, got {mt}")
    cap = (profile or {}).get("max_output")
    if cap and mt > int(cap):
        raise ValueError(f"case {cid}: max_tokens {mt} exceeds server max_output {cap}")
    effort = case.get("reasoning_effort") or packet.get("reasoning_effort") or "max"
    efforts = (profile or {}).get("efforts")
    if isinstance(efforts, list) and effort not in efforts:
        raise ValueError(f"case {cid}: server does not accept reasoning_effort={effort!r} (has {efforts})")
    budget = case.get("reasoning_budget_tokens")
    if budget is None:
        budget = packet.get("reasoning_budget_tokens")
    budget = None if budget is None else int(budget)
    if budget is not None and budget <= 0:
        raise ValueError(f"case {cid}: reasoning_budget_tokens must be positive, got {budget}")
    wall = budget if budget else int(round(mt * 0.5))
    return {"max_tokens": mt, "reasoning_effort": effort, "reasoning_budget_tokens": budget,
            "wall": wall, "wall_source": "declared" if budget else "inferred(0.5*max_tokens)",
            "temperature": 0, "top_p": 1.0, "top_k": 20}


def chat_body(model, messages, params):
    body = {"model": model, "messages": messages, "max_tokens": params["max_tokens"],
            "temperature": params["temperature"], "top_p": params["top_p"], "top_k": params["top_k"],
            "stream": False, "reasoning_effort": params["reasoning_effort"]}
    if params.get("reasoning_budget_tokens"):
        body["reasoning_budget_tokens"] = params["reasoning_budget_tokens"]
    return body


def normalize_case(case, packet, index=0):
    """Accept both manifest cases (driver+graders) and bench cases (input.prompt+oracle)."""
    c = dict(case)
    cid = c.get("case") or c.get("id") or f"case-{index}"
    c["case"] = cid
    driver = c.get("driver")
    if not isinstance(driver, dict) or not driver.get("id"):
        payload = c.get("input") if isinstance(c.get("input"), dict) else {}
        if isinstance(payload.get("messages"), list) and payload["messages"]:
            c["driver"] = {"id": "chat"}
        elif isinstance(payload.get("prompt"), str) and payload["prompt"].strip():
            c["driver"] = {"id": "prompt"}
        else:
            raise ValueError(f"case {cid}: no driver and no input.prompt")
    elif c["driver"]["id"] not in SUPPORTED_DRIVERS:
        raise ValueError(f"case {cid}: unsupported driver {c['driver']['id']!r}")
    else:
        payload = c.get("input") if isinstance(c.get("input"), dict) else {}
        if c["driver"]["id"] == "prompt" and not isinstance(payload.get("prompt"), str) and c.get("prompt"):
            c["input"] = {"prompt": c["prompt"]}
        elif c["driver"]["id"] == "chat" and not payload.get("messages") and c.get("messages"):
            c["input"] = {"messages": c["messages"]}
    graders = c.get("graders")
    if not isinstance(graders, list) or not graders:
        oracle = c.get("oracle") or {}
        if isinstance(oracle.get("pattern"), str):
            c["graders"] = [{"id": "regex"}]
        elif oracle.get("answer") is not None:
            c["graders"] = [{"id": "exact_answer"}]
        else:
            raise ValueError(f"case {cid}: no graders and no usable oracle")
    for grader in c["graders"]:
        if grader.get("id") not in SUPPORTED_GRADERS:
            raise ValueError(f"case {cid}: unsupported grader {grader.get('id')!r}")
    if not isinstance(c.get("input"), dict):
        raise ValueError(f"case {cid}: no input")
    return c


def validate_packet(packet, profile=None):
    """Expanded manifest, found ids, effective tokens/effort, server compatibility."""
    problems, plan = [], []
    if not packet.get("server"):
        problems.append("packet has no server")
    if not packet.get("model"):
        problems.append("packet has no model")
    cases = packet.get("cases") or []
    if not cases:
        problems.append("packet has no cases")
    seen = set()
    for index, case in enumerate(cases):
        try:
            norm = normalize_case(case, packet, index)
        except ValueError as exc:
            problems.append(str(exc))
            continue
        if norm["case"] in seen:
            problems.append(f"duplicate case id {norm['case']!r}")
        seen.add(norm["case"])
        try:
            params = effective_params(norm, packet, profile)
        except ValueError as exc:
            problems.append(str(exc))
            continue
        plan.append({"case": norm["case"], "max_tokens": params["max_tokens"],
                     "reasoning_effort": params["reasoning_effort"],
                     "reasoning_budget_tokens": params["reasoning_budget_tokens"],
                     "wall": params["wall"], "wall_source": params["wall_source"],
                     "driver": norm["driver"]["id"], "graders": [g["id"] for g in norm["graders"]],
                     "regression": bool(norm.get("regression")), "held_out": bool(norm.get("held_out"))})
    adapter_id = packet.get("adapter")
    if adapter_id and not (ROOT / "adapters" / (adapter_id + ".json")).is_file():
        problems.append(f"adapter artifact missing: adapters/{adapter_id}.json")
    return {"ok": not problems, "problems": problems, "plan": plan,
            "adapter": adapter_id, "adapter_sha": _sha256_file(ROOT / "adapters" / (adapter_id + ".json")) if adapter_id else None}


def case_key(case, model, server, params=None, identity=None, adapter=None):
    """Cache identity: model, build, adapter, input, params. Nothing looser is reusable."""
    payload = {"driver": case.get("driver"), "input": case.get("input"),
               "max_tokens": (params or {}).get("max_tokens", case.get("max_tokens")),
               "effort": (params or {}).get("reasoning_effort"),
               "budget": (params or {}).get("reasoning_budget_tokens"),
               "model": model, "server": server, "sampling": SAMPLING,
               "identity": identity, "adapter": adapter}
    blob = json.dumps(payload, sort_keys=True, ensure_ascii=False, separators=(",", ":"), default=str)
    return hashlib.sha256(blob.encode()).hexdigest()


def cache_get(key, identity=None, params=None):
    path = BASE_CACHE / (key + ".json")
    if not path.is_file():
        return None
    try:
        entry = json.loads(path.read_text(encoding="utf-8"))
    except ValueError:
        return None
    if identity is not None and entry.get("identity") != identity:
        return None
    if params is not None and entry.get("params") != params:
        return None
    result = entry.get("answer")
    if not isinstance(result, dict) or result.get("error"):
        return None
    result = dict(result)
    result.setdefault("params", entry.get("params"))
    result["cached"] = True
    return result


def cache_put(key, identity, params, answer, source):
    BASE_CACHE.mkdir(parents=True, exist_ok=True)
    stored = {k: answer.get(k) for k in ("content", "reasoning", "finish", "usage", "elapsed_s",
                                         "think_tokens", "budget_wall", "wall_source")}
    write_json(BASE_CACHE / (key + ".json"),
               {"identity": identity, "params": params, "sampling": SAMPLING, "case_key": key,
                "source": source, "created_at": time.time(), "answer": stored})


def _echo_ok(echo, adapter_id):
    if adapter_id is None:
        return echo in (None, "", "-")
    return echo == adapter_id


def run_leg(server, model, case, params, adapter_id=None):
    """One generation with the contract's bookkeeping: params sent, adapter actually applied."""
    del HTTP_LOG[:]
    started = time.time()
    if case["driver"]["id"] == "workspace":
        from workspace_driver import run_workspace
        result = run_workspace(server, model, case, budget_tokens=params["max_tokens"],
                               step_tokens=int((case.get("input") or {}).get("step_tokens") or 320),
                               http=http)
        result["elapsed_s"] = round(time.time() - started, 3)
    else:
        status, payload = http(server, "/v1/chat/completions", chat_body(model, messages_for(case), params))
        elapsed = round(time.time() - started, 3)
        if status != 200:
            result = {"error": f"HTTP {status}: {payload.get('error', payload)}", "elapsed_s": elapsed}
        else:
            choice = (payload.get("choices") or [{}])[0]
            message = choice.get("message") or {}
            result = {"content": message.get("content") or "",
                      "reasoning": message.get("reasoning_content") or "",
                      "finish": choice.get("finish_reason"), "usage": payload.get("usage") or {},
                      "elapsed_s": elapsed}
    echoes = [entry["applied"] for entry in HTTP_LOG if entry["path"].startswith("/v1/chat")]
    usage = result.get("usage") or {}
    think = int(usage.get("reasoning_tokens") or 0)
    result["params"] = params
    result["adapter_echo"] = echoes
    result["adapter_ok"] = (all(_echo_ok(e, adapter_id) for e in echoes) if echoes else adapter_id is None)
    result["think_tokens"] = think
    result["budget_wall"] = bool(think and think >= max(8, int(params["wall"]) - 4))
    result["wall_source"] = params["wall_source"]
    result["elapsed_s"] = result.get("elapsed_s") or round(time.time() - started, 3)
    return result


def grade_leg(case, leg):
    """Grading reads the stored answer; regenerating is never needed to change a parser."""
    if leg.get("error"):
        return {"verdict": "error", "graders": [], "reason": str(leg["error"])}
    verdicts = grade(case, leg.get("content") or "", leg)
    return {"verdict": "pass" if case_ok(verdicts) else "fail", "graders": verdicts, "reason": ""}


def pair_verdict(case, base, cand, packet):
    """invalid > budget_wall > error > graded comparison. Adapter proof gates every pair."""
    bg = grade_leg(case, base)
    cg = grade_leg(case, cand)
    if not base.get("adapter_ok"):
        return "invalid", "base leg carried an adapter: echo=%r" % (base.get("adapter_echo"),), bg, cg
    if not cand.get("adapter_ok"):
        seen = sorted({str(e) for e in (cand.get("adapter_echo") or []) if e})
        return "invalid", "adapter not confirmed on the candidate leg: echo=%s" % (seen or "none"), bg, cg
    if base.get("error") or cand.get("error"):
        return "error", base.get("error") or cand.get("error"), bg, cg
    if base.get("budget_wall") or cand.get("budget_wall"):
        who = "candidate" if cand.get("budget_wall") else "base"
        leg = cand if cand.get("budget_wall") else base
        return ("budget_wall",
                f"{who} spent {leg.get('think_tokens')} reasoning tokens (wall {leg['params']['wall']}, "
                f"{leg.get('wall_source')})", bg, cg)
    b, c = bg["verdict"] == "pass", cg["verdict"] == "pass"
    gain = 0 if case.get("regression") else int(packet.get("cost_gain_tokens") or 0)
    bt = (base.get("usage") or {}).get("completion_tokens")
    ct = (cand.get("usage") or {}).get("completion_tokens")
    if c and not b:
        return "win", "candidate passed, base failed", bg, cg
    if b and not c:
        return "loss", "base passed, candidate failed", bg, cg
    if b and c:
        if gain and isinstance(bt, int) and isinstance(ct, int) and bt - ct >= gain:
            return "win", f"both correct, {bt} -> {ct} completion tokens", bg, cg
        if gain and isinstance(bt, int) and isinstance(ct, int) and ct - bt >= gain:
            return "loss", f"both correct but {bt} -> {ct} completion tokens", bg, cg
        return "tie", "both passed", bg, cg
    return "both_failed", "neither passed", bg, cg


def early_stop(counters, packet, remaining):
    """Promotion-side verdict: stop the moment the accepted criterion is out of reach."""
    criterion = packet.get("criterion") or {}
    promotion = str(criterion.get("promotion") or "capability")
    if promotion == "baseline":
        return None
    if counters["invalid"]:
        return "invalid pair: the adapter was not confirmed on every leg"
    if counters["loss"]:
        return f"sensitive regression: {counters['loss']} loss(es)"
    if counters["budget_wall"]:
        return "thinking budget wall: the pair cannot be judged at these params"
    if counters["error"]:
        return f"generation error: {counters['error']} pair(s)"
    if counters["both_failed"]:
        return "both legs failed: the criterion is out of reach"
    need = int(criterion.get("wins") or 2)
    if counters["win"] + remaining < need:
        return f"criterion unreachable: {counters['win']} win(s), {remaining} case(s) left, need {need}"


def evaluate(packet, work_dir=None, state=None, save=None, on_pair=None):
    """The single executor. Validates, generates, verdicts per pair, stops early, exports."""
    started = time.time()
    server, model = packet["server"], packet["model"]
    adapter_id = packet.get("adapter")
    mode = str(packet.get("mode") or ("promotion" if adapter_id else "baseline"))
    identity = build_identity(server, model)
    profile = server_profile(server)
    validation = validate_packet(packet, profile)
    state = state if state is not None else {}
    state.setdefault("cases", [])
    save = save or (lambda: None)

    def pairs_write(path_name):
        if work_dir is not None:
            write_json(Path(work_dir) / path_name, {"pairs": pairing, "summary": summary,
                                                    "stop_reason": stop_reason, "identity": identity,
                                                    "params": {"max_tokens": packet.get("max_tokens"),
                                                               "reasoning_effort": packet.get("reasoning_effort")},
                                                    "contract": CONTRACT_VERSION})

    summary = {"contract": CONTRACT_VERSION, "mode": mode, "adapter": adapter_id,
               "identity": identity, "validation": validation, "pairs": 0, "wins": 0, "losses": 0,
               "ties": 0, "both_failed": 0, "invalid": 0, "budget_wall": 0, "error": 0,
               "unknown": 0, "tokens_spent": 0, "token_budget": int((packet.get("budget") or {}).get("max_total_tokens") or 0),
               "base_generated": 0, "base_reused": 0, "base_regenerated": 0,
               "first_verdict_s": None, "first_valid_verdict_s": None,
               "stop_reason": None, "partial": False, "passed": False}
    if not validation["ok"]:
        summary.update({"stop_reason": "invalid packet: " + "; ".join(validation["problems"]),
                        "partial": True, "status": "invalid"})
        if work_dir is not None:
            write_json(Path(work_dir) / "result.json", {"summary": summary, "pairs": [],
                                                        "contract": CONTRACT_VERSION})
        return {"summary": summary, "pairs": [], "stop_reason": summary["stop_reason"],
                "identity": identity, "validation": validation}

    cases = [normalize_case(case, packet, i) for i, case in enumerate(packet.get("cases") or [])]
    if mode == "promotion" and packet.get("regressions_first", True):
        cases.sort(key=lambda c: (not c.get("regression"), bool(c.get("held_out"))))

    counters = {"win": 0, "loss": 0, "tie": 0, "both_failed": 0, "invalid": 0,
                "budget_wall": 0, "error": 0, "unknown": 0}
    pairing = []
    stop_reason = None
    max_total = summary["token_budget"]
    spent = 0
    seen_bases = set()

    lease_token = None
    keeper = None
    applied = None
    if adapter_id:
        status, payload = http(server, "/v1/adapter-leases",
                               {"ttl_seconds": 10, "stack": [{"id": adapter_id,
                                                             "artifact": load_json(ROOT / "adapters" / (adapter_id + ".json"))}]})
        if status != 200:
            summary.update({"stop_reason": f"lease failed: HTTP {status} {payload.get('error', payload)}",
                            "partial": True, "status": "failed"})
            return {"summary": summary, "pairs": [], "stop_reason": summary["stop_reason"], "identity": identity}
        lease_token = payload.get("lease_token")
        keeper = LeaseKeeper(server, lease_token)
        keeper.start()
        state.update({"lease": "acquired", "adapter_id": adapter_id})

    try:
        for index, case in enumerate(cases):
            remaining_after = len(cases) - index - 1
            name = case["case"]
            params = effective_params(case, packet, profile)
            legacy = int(packet.get("max_tokens") or params["max_tokens"])

            # base leg: reuse only an identical (model, build, input, params) answer
            key = case_key(case, model, server, params, identity, None)
            if mode == "baseline" or adapter_id is None:
                base = cache_get(key, identity, params)
                if base is not None:
                    # cached legs were proven adapter-free when they were generated
                    base.update(adapter_ok=True, adapter_echo=["cached:" + str(base.get("created_by", "base"))])
                    summary["base_reused"] += 1
                else:
                    base = run_leg(server, model, case, params, None)
                    summary["base_generated"] += 1
                    if key in seen_bases:
                        summary["base_regenerated"] += 1
                    seen_bases.add(key)
                    if not base.get("error"):
                        cache_put(key, identity, params, base, packet.get("source") or "evaluate")
                spent += int((base.get("usage") or {}).get("total_tokens") or 0)
                if work_dir is not None:
                    write_json(Path(work_dir) / (re.sub(r"[^A-Za-z0-9_.-]+", "_", name) + ".base.json"), base)
                if mode == "baseline":
                    graded = grade_leg(case, base)
                    pairing.append({"case": name, "verdict": graded["verdict"], "reason": graded["reason"],
                                    "graders": graded["graders"], "held_out": bool(case.get("held_out")),
                                    "base": {"content": base.get("content"), "error": base.get("error"),
                                             "usage": base.get("usage"), "adapter_echo": base.get("adapter_echo")}})
                    summary["pairs"] += 1
                    state["cases"].append({"case": name, "phase": "base", "verdict": graded["verdict"],
                                           "usage": base.get("usage"), "elapsed_s": base.get("elapsed_s"),
                                           "cached": bool(base.get("cached"))})
                    save()
                    continue
                if work_dir is not None:
                    write_json(Path(work_dir) / (re.sub(r"[^A-Za-z0-9_.-]+", "_", name) + ".base.json"), base)
                if max_total and spent >= max_total:
                    stop_reason = f"token budget exhausted: {spent}/{max_total}"
                    break
                cand = run_leg(server, model, case, params, adapter_id)
                spent += int((cand.get("usage") or {}).get("total_tokens") or 0)
                if work_dir is not None:
                    write_json(Path(work_dir) / (re.sub(r"[^A-Za-z0-9_.-]+", "_", name) + ".candidate.json"), cand)
            else:
                cand = run_leg(server, model, case, params, adapter_id)
                spent += int((cand.get("usage") or {}).get("total_tokens") or 0)

            verdict, reason, bg, cg = pair_verdict(case, base, cand, packet)
            if verdict == "budget_wall" and packet.get("escalate_max_tokens"):
                raised = int(packet["escalate_max_tokens"])
                if raised > params["max_tokens"]:
                    params2 = effective_params(dict(case, max_tokens=raised), packet, profile)
                    base2 = cache_get(case_key(case, model, server, params2, identity, None), identity, params2)
                    if base2 is None:
                        base2 = run_leg(server, model, case, params2, None)
                        summary["base_generated"] += 1
                        summary["base_regenerated"] += 1
                        if not base2.get("error"):
                            cache_put(case_key(case, model, server, params2, identity, None), identity, params2,
                                      base2, "escalation")
                    cand2 = run_leg(server, model, case, params2, adapter_id)
                    spent += int((cand2.get("usage") or {}).get("total_tokens") or 0) \
                        + int((base2.get("usage") or {}).get("total_tokens") or 0)
                    verdict, reason, bg, cg = pair_verdict(case, base2, cand2, packet)
                    reason = f"escalated {params['max_tokens']}->{raised}: " + reason
                    base, cand, params = base2, cand2, params2

            if verdict in counters:
                counters[verdict] += 1
            summary["pairs"] += 1
            now = round(time.time() - started, 3)
            if summary["first_verdict_s"] is None:
                summary["first_verdict_s"] = now
            if verdict in ("win", "tie", "loss") and summary["first_valid_verdict_s"] is None:
                summary["first_valid_verdict_s"] = now
            pair = {"case": name, "verdict": verdict, "reason": reason,
                    "params": params, "adapter_echo": {"base": base.get("adapter_echo"),
                                                       "candidate": cand.get("adapter_echo")},
                    "base": {"content": base.get("content"), "error": base.get("error"),
                             "usage": base.get("usage"), "think": base.get("think_tokens"),
                             "budget_wall": base.get("budget_wall"), "cached": bool(base.get("cached"))},
                    "candidate": {"content": cand.get("content"), "error": cand.get("error"),
                                  "usage": cand.get("usage"), "think": cand.get("think_tokens"),
                                  "budget_wall": cand.get("budget_wall")},
                    "base_graders": bg["graders"], "candidate_graders": cg["graders"]}
            pairing.append(pair)
            state["cases"].append({"case": name, "phase": "verdict", "verdict": verdict, "reason": reason})
            save()
            if on_pair is not None:
                on_pair(pair)
            if work_dir is not None:
                write_json(Path(work_dir) / "pairs.partial.json",
                           {"pairs": pairing, "summary": summary, "stop_reason": stop_reason,
                            "identity": identity, "contract": CONTRACT_VERSION})
            if mode == "promotion" and not stop_reason:
                stop_reason = early_stop(counters, packet, remaining_after)
    finally:
        if keeper is not None:
            keeper.stop()
            if keeper.error:
                stop_reason = stop_reason or f"lease renewal failed: {keeper.error}"
            try:
                ast, apl = http(server, "/v1/adapter-leases", token=lease_token)
                applied = (apl or {}).get("applied") if ast == 200 else None
                if isinstance(applied, dict):
                    applied = applied.get("adapter")
            except Exception:
                applied = None
            try:
                request = Request(server.rstrip("/") + "/v1/adapter-leases",
                                  headers={"Authorization": "Bearer " + lease_token}, method="DELETE")
                build_opener(ProxyHandler({})).open(request, timeout=10).read()
            except (HTTPError, URLError, OSError):
                pass

    comparable = counters["win"] + counters["loss"] + counters["tie"]
    criterion = packet.get("criterion") or {}
    promotion = str(criterion.get("promotion") or "capability")
    held_out = [p for p in pairing if any(c.get("case") == p["case"] and c.get("held_out") for c in cases)]
    passed = False
    if promotion != "baseline" and not stop_reason:
        need = int(criterion.get("wins") or 2)
        passed = (counters["win"] >= need and not counters["loss"] and not counters["invalid"]
                  and not counters["budget_wall"] and not counters["error"] and not counters["both_failed"]
                  and counters["win"] + counters["tie"] == len(cases)
                  and (not criterion.get("require_held_out") or any(p["verdict"] == "win" for p in held_out)))
    applied = None
    if adapter_id:
        status, payload = http(server, "/v1/adapter-leases", token=None)
    summary.update({"wins": counters["win"], "losses": counters["loss"], "ties": counters["tie"],
                    "invalid": counters["invalid"], "budget_wall": counters["budget_wall"],
                    "both_failed": counters["both_failed"], "error": counters["error"],
                    "unknown": counters["unknown"], "comparable": comparable,
                    "tokens_spent": spent, "stop_reason": stop_reason,
                    "partial": bool(stop_reason) and not passed, "passed": passed,
                    "applied_adapter": applied,
                    "adapter_mismatch": bool(applied and applied != adapter_id),
                    "promotion": promotion, "elapsed_s": round(time.time() - started, 3),
                    "status": "passed" if passed else ("partial" if stop_reason else "failed")})
    if work_dir is not None:
        write_json(Path(work_dir) / "result.json",
                   {"summary": summary, "pairs": pairing, "stop_reason": stop_reason,
                    "identity": identity, "params": {"max_tokens": packet.get("max_tokens"),
                                                     "reasoning_effort": packet.get("reasoning_effort")},
                    "validation": validation, "contract": CONTRACT_VERSION})
    return {"summary": summary, "pairs": pairing, "stop_reason": stop_reason,
            "identity": identity, "validation": validation, "baseline": pairing if mode == "baseline" else None}


def packet_from_manifest(submission, cases, bundle, server, model, max_total, default_max_tokens):
    return {"id": submission.get("trial_id") or submission.get("id"),
            "server": server, "model": model, "adapter": submission.get("adapter_id"),
            "cases": cases, "max_tokens": default_max_tokens,
            "reasoning_effort": bundle.get("reasoning_effort") or "max",
            "reasoning_budget_tokens": bundle.get("reasoning_budget_tokens"),
            "escalate_max_tokens": bundle.get("escalate_max_tokens"),
            "cost_gain_tokens": int(bundle.get("cost_gain_tokens") or 0),
            "mode": bundle.get("mode") or ("promotion" if submission.get("adapter_id") else "baseline"),
            "criterion": {"promotion": bundle.get("promotion") or "capability",
                          "wins": int(bundle.get("min_wins") or 2),
                          "require_held_out": any(c.get("held_out") for c in cases)},
            "budget": {"max_total_tokens": max_total}}

