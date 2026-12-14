"""Reproduce short workspace branches from an observed trajectory."""


def describe(leg, cursor, limit):
    trajectory = leg.get("trajectory") or {}
    checkpoints = trajectory.get("checkpoints") or []
    events = leg.get("events") or []
    steps = {item["step"] for item in checkpoints}
    page = events[cursor:cursor + limit]
    return {
        "proof": leg.get("adapter_proof"),
        "events": [
            {"step": event["step"], "action": event["action"],
             "observation": (event.get("observation") or "")[:600],
             "checkpoint_before": event["step"] - 1 if event["step"] - 1 in steps else None}
            for event in page
        ],
        "checkpoints": sorted(steps),
        "next_cursor": cursor + len(page) if cursor + len(page) < len(events) else None,
    }


def make_bundle(leg, source, checkpoint, event, branches, max_tokens, reasoning_effort, max_steps):
    if not isinstance(event, str) or not event.strip():
        raise ValueError("Describe the observed decision the branches are meant to distinguish.")
    if type(checkpoint) is not int or checkpoint < 0:
        raise ValueError("checkpoint must be a non-negative integer")
    if type(max_steps) is not int or max_steps < 1:
        raise ValueError("max_steps must be a positive integer")
    trajectory = leg.get("trajectory") or {}
    saved = next((item for item in trajectory.get("checkpoints", []) if item["step"] == checkpoint), None)
    if not saved:
        raise ValueError("Checkpoint unavailable. Inspect trajectory_checkpoints or rerun with capture_checkpoints.")
    if not isinstance(branches, list) or len(branches) < 3 or not all(isinstance(arm, dict) for arm in branches):
        raise ValueError("Provide observed, intervention and control branches.")
    roles = [arm.get("role") for arm in branches]
    if roles.count("observed") != 1 or "intervention" not in roles or "control" not in roles:
        raise ValueError("Provide exactly one observed branch and at least one intervention and one control.")
    native = "message_refs" in saved
    messages = ([trajectory["message_blobs"][ref] for ref in saved["message_refs"]] if native else
                trajectory["messages"][:saved["message_count"]])
    files = {path: trajectory["blobs"][digest] for path, digest in saved["files"].items()}
    cases = []
    seen = set()
    for arm in branches:
        name, role = arm.get("id"), arm.get("role")
        if not isinstance(name, str) or not name.strip() or name in seen:
            raise ValueError("Each branch needs a distinct non-empty id.")
        if role not in ("observed", "intervention", "control"):
            raise ValueError(f"{name}: unknown branch role")
        updates, observation = arm.get("files", {}), arm.get("observation")
        if not isinstance(updates, dict) or not all(isinstance(v, str) for v in updates.values()):
            raise ValueError(f"{name}: files maps relative paths to replacement text")
        if observation is not None and not isinstance(observation, str):
            raise ValueError(f"{name}: observation must be text")
        if role == "observed" and (updates or observation is not None):
            raise ValueError(f"{name}: the observed branch keeps the exact archived prefix and files")
        if not arm.get("graders"):
            raise ValueError(f"{name}: specify independent graders for the predicted action or outcome")
        branched = messages
        if observation is not None:
            role_at_boundary = "toolResult" if native else "user"
            if len(messages) < 3 or messages[-1]["role"] != role_at_boundary:
                raise ValueError(f"{name}: choose a checkpoint after a recorded observation")
            replacement = (dict(messages[-1], content=[{"type": "text", "text": observation}]) if native else
                           {"role": "user", "content": "OBSERVATION:\n" + observation})
            branched = messages[:-1] + [replacement]
        seen.add(name)
        cases.append({
            "id": name, "driver": {"id": "pi_workspace" if native else "workspace"}, "graders": arm["graders"],
            "oracle": arm.get("oracle", {}), "diagnostic_role": role, "fresh_replay": role == "control",
            "input": {"task": "Continue from the archived checkpoint.", "resume_messages": branched, "files": files | updates,
                      "max_steps": max_steps, "step_tokens": max_tokens, "capture_checkpoints": True},
        })
    return {
        "promotion": "diagnostic", "max_tokens": max_tokens, "reasoning_effort": reasoning_effort,
        "experiment": {"source": source, "checkpoint": checkpoint, "event": event, "roles": dict(zip(
            (case["id"] for case in cases), roles))},
        "groups": [{"id": "trajectory-branches", "cases": cases}],
    }
