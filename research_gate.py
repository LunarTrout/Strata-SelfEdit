"""SelfEdit evidence checks. No network or generation, also usable on historical records."""
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PROTOCOL = "paired-evidence-3"  # Isolated plain workspace grader + explicit tool exhaustion.


def read(path):
    return path and Path(path).read_text(encoding="utf-8-sig")


def load(path):
    return json.loads(read(path))


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False,
                                     separators=(",", ":")).encode()).hexdigest()


def key(case):
    inp = case["input"]
    value = inp.get("resume_messages") or inp.get("prompt") or inp.get("task") or inp.get("messages")
    if not value:
        raise ValueError("A research case needs input.prompt, task or messages")
    if isinstance(value, str):
        value = " ".join(value.split())
    return digest(value)


def source_key(case):
    source = case.get("source") or {}
    if isinstance(source, dict) and source.get("dataset") and source.get("id"):
        return digest([str(source["dataset"]).strip().casefold(), str(source["id"]).strip()])
    return None


def records(sub):
    for group in sub["bundle"]["groups"]:
        cases = list(group.get("cases") or [])
        ref = group.get("cases_ref")
        if ref:
            snap = sub.get("case_files", {}).get(ref)
            if not snap:
                path = (ROOT / ref.removeprefix("artifact:")).resolve()
                if ROOT not in path.parents or path.suffix != ".jsonl":
                    raise ValueError("Unsupported historical cases_ref")
                snap = {"content":read(path)}
            cases.extend(json.loads(line) for line in snap["content"].splitlines() if line.strip())
        for i, c in enumerate(cases):
            yield {**(group.get("defaults") or {}), **c, "case": c.get("id") or f"{group['id']}-{i}"}


def exposures(root, current):
    seen = set()
    for path in (root / "activations").glob("*.json"):
        prompt = load(path).get("prompt")
        if prompt:
            seen.add(key({"input": {"prompt": prompt}}))
    for path in (root / "trials").glob("*.json"):
        if path.stem == current or not re.fullmatch("[a-f0-9]{24}",path.stem):
            continue
        sub = load(path)
        if not sub.get("bundle"):
            continue
        for c in records(sub):
            if c.get("input") and any(c["input"].get(k) for k in ("task", "messages", "prompt")):
                seen.add(key(c))
            if source_key(c):
                seen.add(source_key(c))
    return seen


def branch(artifact):
    u = artifact.get("unit_direction")
    if u:
        # A sign flip is the same projector. Ignore dose and hypothesis text.
        sign = next((1 if v > 0 else -1 for i, v in u if v), 1)
        return digest([artifact["model"], artifact.get("parent"), artifact["tensor"],
                       [[i, sign*v if v else 0] for i,v in u]])
    # A gate/threshold/norm-preservation change is a different mechanism: omitting those fields collapsed
    # distinct gated components onto one branch id and produced false "Diagnostic branch exhausted".
    return digest([artifact["model"], artifact.get("parent"), artifact.get("rank1_base"),
                   [(c["tensor"], c["left_sha256"], c["right_sha256"],
                     c.get("gate_sha256"), c.get("gate_mode"), c.get("thresholds"), c.get("preserve_norm"))
                    for c in artifact["components"]]])


def strict_answer(output, expected):
    # Legacy contains is a conservative screening check. Never credit an embedded option.
    if expected is None or not str(expected).strip():
        return False
    def clean(x):
        return " ".join(str(x).strip().strip("*_" + chr(96)).split()).casefold()
    rows = [clean(line) for line in str(output or "").splitlines() if line.strip()]
    if not rows:
        return False
    pat = r"^(?:final\s+)?answer\s*[:：]\s*"
    marked = [clean(re.sub(pat, "", line)) for line in rows if re.match(pat, line)]
    target = clean(expected)
    return bool(target and all(x == target for x in marked)
                and clean(re.sub(pat, "", rows[-1])) == target)


def validate_grader(c):
    inp = c.get("input") or {}
    if c["driver"]["id"]=="pi_workspace":
        task = inp.get("task","")
        if re.search(r"(?m)^instruction: [|>]",task) and re.search(r"(?m)^parser_name:",task):
            raise ValueError("Use the parsed instruction, not task.yaml. Stage all Dockerfile COPY inputs.")
        if not inp.get("environment") and "/app/" in task:
            raise ValueError("A task using /app paths requires a verified environment or faithful path mapping")
    oracle = c.get("oracle") or {}
    for grader in c.get("graders",[]):
        name = grader["id"]
        if name in {"exact_answer","contains","final_line"} and not str(oracle.get("answer","")).strip():
            raise ValueError("Missing oracle.answer")
        if name == "workspace_action" and not grader.get("expected"):
            raise ValueError("workspace_action needs expected")
        if name in {"python_tests","workspace_tests"}:
            if name=="python_tests" and c["driver"]["id"] in {"workspace","pi_workspace"}:
                raise ValueError("Use workspace_tests for files or workspace_action for the next action")
            if not str(oracle.get("tests_code") or "").strip() and not (
                    name=="workspace_tests" and c["input"].get("environment") and oracle.get("command")):
                raise ValueError("Missing oracle.tests_code or container oracle.command")


def source_ok(c):
    s = c.get("source")
    return bool(source_key(c) and s.get("revision") and str(s.get("url","")).startswith("https://")
                and s.get("grader"))


def evidence(root, trial, candidate, parent, runtime):
    if not re.fullmatch("[a-f0-9]{24}", str(trial)):
        raise ValueError("experiment.local_trial must name the diagnostic trial")
    sub = load(root / "trials" / (trial + ".json"))
    result = load(root / "trials" / trial / "result.json")
    sm = result["summary"]
    if (sub.get("adapter_id") != candidate or sub.get("target_parent") != parent
            or sub["bundle"].get("promotion") != "diagnostic" or not runtime
            or sm["identity"].get("trial_runtime") != runtime or sm.get("research_protocol") != PROTOCOL):
        raise ValueError("Local evidence must use the same parent, candidate, runtime and current grading")
    validate_design(list(records(sub)))
    by_name = {c["case"]: c for c in records(sub)}
    wins = Counter()
    controls = set()
    for row in result["pairs"]:
        c = by_name[row["case"]]
        if row["verdict"] == "win" and not row.get("confirmation", {}).get("confirmed"):
            raise ValueError("Local win lacks fresh reverse-order confirmation")
        if row["verdict"] not in ("win","tie") or row["base"].get("cached"):
            raise ValueError("Local replay must be fresh, clean and loss-free")
        if any(g["id"] in ("contains","nonempty","regex","numeric") for g in c["graders"]):
            raise ValueError("Local evidence requires a strict verifier")
        if row.get("regression") and row["verdict"] == "tie":
            controls.add(key(c))
        if (row["verdict"] == "win" and row["reason"] == "candidate passed, base failed"
                and not row["base"].get("contract_budget_exhausted") and not row.get("regression")):
            wins[(key(c),digest([row["params"],c.get("oracle"),c["graders"],c["driver"],c["input"]]))] += 1
    if not any(n >= 2 and controls - {k} for (k,_),n in wins.items()):
        raise ValueError("Need two fresh wins on identical local replay and a distinct passing regression")


def validate_design(cases):
    cases = list(cases)
    held, other = set(), set()
    for c in cases:
        ids = {key(c)}
        if source_key(c):
            ids.add(source_key(c))
        if c.get("held_out"):
            if ids & (held | other):
                raise ValueError("Duplicate holdout input/source. Use an unseen task or mark both as development repeats.")
            held.update(ids)
        else:
            if ids & held:
                raise ValueError("Holdout overlaps development/control input or source")
            other.update(ids)
    targets={key(c) for c in cases if not c.get("regression")}
    sources={source_key(c) for c in cases if not c.get("regression") and source_key(c)}
    for c in cases:
        validate_grader(c)
        if c.get("regression") and (key(c) in targets or source_key(c) in sources):
            raise ValueError("A repeat is not a regression control. Select an independently passed different task.")
        if c.get("held_out") and c.get("regression"):
            raise ValueError("A control is not a holdout.")


def preflight(root, trial, submission, cases, artifact, runtime):
    if not artifact:
        return
    bundle = submission["bundle"]
    pointer = root / "leader.json"
    if pointer.exists():
        active = load(pointer)
        if active.get("trial_runtime") != runtime or active.get("trunk") != artifact.get("model"):
            raise ValueError("Runtime/trunk mismatch. Check engine_info and the model-specific leader.")
        if active.get("adapter_id") != submission.get("target_parent"):
            raise ValueError("Derive the next candidate from the active model leader")
    if artifact.get("parent") != submission.get("target_parent"):
        raise ValueError("Adapter lineage differs from submission")
    if bundle.get("promotion","capability") == "diagnostic":
        if artifact.get("unit_direction"):
            if abs(1-float(artifact["alpha"])) > 1:
                raise ValueError("Expansive projector. Use a localized factored intervention instead of a dose sweep.")
        b = branch(artifact)
        count = 0
        for path in (root / "trials").glob("*.json"):
            if not re.fullmatch("[a-f0-9]{24}",path.stem):
                continue
            old = load(path)
            aid = old.get("adapter_id")
            result = root / "trials" / path.stem / "result.json"
            if not aid or path.stem == trial or not result.exists() or not old.get("bundle"):
                continue
            ap = root / "adapters" / (aid + ".json")
            if not ap.exists() or branch(load(ap)) != b:
                continue
            report = load(result)
            if report["summary"].get("identity",{}).get("trial_runtime") != runtime:
                continue
            rows = report.get("pairs",[])
            if any(r["verdict"]=="loss" for r in rows):
                raise ValueError("This intervention already caused harm. Change mechanism, not dose.")
            count += bool(rows)
        if count >= 2:
            raise ValueError("Diagnostic branch exhausted. Use verified local evidence for transfer or change intervention.")
        return
    exp = bundle.get("experiment") or {}
    if not exp.get("source_family"):
        raise ValueError("Provide experiment.source_family")
    evidence(root, exp.get("local_trial"), submission["adapter_id"], submission.get("target_parent"), runtime)
    seen = exposures(root, trial)
    keys = set()
    for c in cases:
        k, src = key(c), source_key(c)
        if k in keys or (src and src in keys):
            raise ValueError("Repeated input or source in capability packet")
        keys.add(k)
        if src:
            keys.add(src)
        if any(g["id"] not in {"exact_answer","python_tests","workspace_tests"} for g in c["graders"]):
            raise ValueError("Use exact_answer or executable checks for promotion")
        if c["driver"]["id"]=="pi_workspace" and "workspace_tests" not in {g["id"] for g in c["graders"]}:
            raise ValueError("Pi workspace requires executable workspace tests")
        if c.get("regression"):
            if c.get("held_out"):
                raise ValueError("Regression controls cannot be fresh evidence")
            continue
        if not c.get("held_out") or not source_ok(c) or not c.get("family"):
            raise ValueError("Fresh trials require family, held_out and source {dataset,id,revision,url,grader}")
        if k in seen or src in seen:
            raise ValueError("Exposed holdout: " + c["case"] + ". Use an unseen official example.")


def bind_active_editor(agent, leader, server, model, write):
    """Only subscribed UI chats awaiting this exact accepted trial can inherit it."""
    if server.rstrip("/") not in {"http://127.0.0.1:8083","http://localhost:8083"}:
        return []
    bound = []
    for path in (agent / "goals").glob("*.json"):
        if not re.fullmatch(r"[a-f0-9]{64}",path.stem):
            continue
        goal = load(path)
        if (goal.get("selfEditCycle") is not True or goal.get("status") != "active"
                or leader["submission_id"] not in (goal.get("trials") or [])):
            continue
        binding = dict(kind="strata.selfedit.editor_binding", accepted=True,
                       server_url=server.rstrip("/"), model_id=model,
                       adapter_id=leader["adapter_id"], applies="next_request",
                       trial_runtime=leader["trial_runtime"], submission_id=leader["submission_id"])
        write(agent / "selfedit-bindings" / path.name, binding)
        bound.append(path.stem)
    return bound


def retained(root, parent):
    """Replay acquired capabilities from the chain; use the original frozen case bodies."""
    history = set()
    extra = {}
    while parent:
        if parent in history or not re.fullmatch("[a-f0-9]{24}", parent):
            raise ValueError("Broken leader ancestry")
        history.add(parent)
        rec = load(root / "trials" / "accepted" / (parent + ".json"))
        if rec["adapter_id"] != parent:
            raise ValueError("Broken acceptance record")
        for c in rec["skills"]:
            extra.setdefault(key(c), dict(c, case="retain-"+key(c)[:20], regression=True,
                                          held_out=False, fresh_replay=True))
        parent = rec["parent"]
    return list(extra.values())

