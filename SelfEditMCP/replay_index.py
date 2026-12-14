"""List conflicting workspace results for a fixed runtime. Read metadata, never execute stored code."""
import collections
import json
import re
import research_gate as g

def inventory(root):
    leader=g.load(root/"leader.json")
    runtime=leader["trial_runtime"]
    by_input=collections.defaultdict(list)
    for result in (root/"trials").glob("*/result.json"):
        if not re.fullmatch("[a-f0-9]{24}",result.parent.name):continue
        sub=result.parent.with_suffix(".json")
        if not sub.exists():continue
        try:
            body=g.load(result)
            if body.get("summary",{}).get("identity",{}).get("trial_runtime")!=runtime:continue
            packet=g.load(sub)
            if packet.get("target_parent")!=leader.get("adapter_id"):continue
            cases={c["case"]:c for c in g.records(packet)}
            for row in body.get("baseline",[])+body.get("pairs",[]):
                c=cases.get(row["case"])
                if not c or c.get("regression") or c["driver"]["id"] not in ("workspace","pi_workspace"):continue
                if row["base"].get("cached") or c["input"].get("resume_messages"):continue
                checks=row.get("base_graders") or row.get("graders")
                if not checks or any(x["id"]!="workspace_tests" for x in checks):continue
                if row.get("verdict") in ("error","invalid","budget_wall"):continue
                if row["base"].get("contract_budget_exhausted"):continue
                ident=g.digest([c["input"],c["driver"],c["oracle"],c["graders"],row.get("params")])
                by_input[ident].append({"trial_id":result.parent.name,"case_id":c["case"],
                    "recorded_pass":all(x.get("passed") for x in checks)})
        except (ValueError,KeyError,OSError,TypeError):
            continue
    groups=[]
    for k,items in by_input.items():
        good=[i for i in items if i["recorded_pass"]]
        bad=[i for i in items if not i["recorded_pass"]]
        if bad:
            groups.append(dict(input=k,pass_count=len(good),fail_count=len(bad),failure=bad[0],
                               comparison=good[0] if good else None))
    groups.sort(key=lambda i:(not i["pass_count"],-i["fail_count"],i["input"]))
    return {"runtime":runtime,"editor":leader.get("adapter_id"),
            "warning":"Discovery only. Recheck original environment, grader, checkpoints and truncation before use. Different driver versions may confound outcomes.",
            "groups":groups}

if __name__=="__main__":
    print(json.dumps(inventory(g.ROOT),indent=2))

