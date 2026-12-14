"""ARC-AGI-2 public tasks in native Pi. Exact grids, one attempt, no external grader code."""
import json
from pathlib import Path
import re
import argparse
import research_gate as gate

REV="f3283f727488ad98fe575ea6a5ac981e4a188e49"
DATA=gate.ROOT/"bench/external/ARC-AGI-2"/REV/"data"
def make(split,name,limit):
    if split not in ("training","evaluation") or not re.fullmatch("[a-f0-9]{8}",name):
        raise ValueError("Invalid ARC source")
    task=gate.load(DATA/split/(name+".json"))
    visible=dict(train=task["train"],test=[{"input":p["input"]} for p in task["test"]])
    answers=[p["output"] for p in task["test"]]
    code=("import json, pathlib\n"
          "x=json.loads(pathlib.Path('answer.json').read_text(encoding='utf8'))\n"
          "assert isinstance(x,list) and all(type(n) is int for grid in x for row in grid for n in row)\n"
          "assert x=="+repr(answers)+"\n")
    return dict(id="arc-"+name, family="ARC-AGI-2",held_out=split=="evaluation",fresh_replay=True,
                source=dict(dataset="ARC-AGI-2",revision=REV,id=name,grader="exact grids, pass@1",
                            url=f"https://github.com/arcprize/ARC-AGI-2/blob/{REV}/data/{split}/{name}.json"),
                driver={"id":"pi_workspace","version":"1"},graders=[{"id":"workspace_tests"}],
                max_tokens=limit,reasoning_effort="max",
                input={"task":f"ARC-AGI-2 {name}. Read task.json. Infer the common transformation from the training pairs. Write answer.json as a JSON list of predicted output grids in test order, even for one test. Each grid is a list of rows of integers. No other keys.",
                       "files":{"task.json":json.dumps(visible,separators=(",",":"))},
                       "capture_checkpoints":True,"max_steps":12,"step_tokens":min(8192,limit)},
                oracle={"tests_code":code})

def build(split,offset,count,limit):
    if offset<0 or not 1<=count<=120 or not 1<=limit<=60000: raise ValueError("Invalid slice or budget")
    paths=sorted((DATA/split).glob("*.json"))
    if offset+count>len(paths): raise ValueError("Slice exceeds dataset")
    cases=[make(split,p.stem,limit) for p in paths[offset:offset+count]]
    bundle=dict(promotion="diagnostic",reasoning_effort="max",max_tokens=limit,
                budget={"max_total_tokens":count*2*(limit+60000)},groups=[dict(id="arc2",cases=cases)])
    path=gate.ROOT/"trials/manifests"/f"arc2-{split}-{offset}-{count}-{limit}.json"
    path.write_text(json.dumps(bundle,ensure_ascii=True),encoding="utf-8")
    return str(path.relative_to(gate.ROOT))

if __name__=="__main__":
    cli=argparse.ArgumentParser()
    cli.add_argument("split",choices=["training","evaluation"])
    cli.add_argument("offset",type=int)
    cli.add_argument("count",type=int)
    cli.add_argument("--limit",type=int,default=30000)
    print(build(**vars(cli.parse_args())))

