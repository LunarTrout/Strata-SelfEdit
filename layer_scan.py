"""Generate and queue matched site controls across live factored outputs."""
import json
from urllib.request import urlopen
from pathlib import Path
import re
import argparse
import projection_tools as pt


def plans(slots, position, layers=None):
    # Site-specific attestations are keyed like "23:attn_output"; only plain layer keys are slots.
    selected = sorted(int(k) for k in slots if str(k).isdigit()) if layers is None else layers
    if not selected or len(set(selected)) != len(selected):
        raise ValueError("Select distinct live slots")
    for first in range(0,len(selected),32):
        targets={}
        for i in selected[first:first+32]:
            kind=slots[str(i)]["kind"]
            operation={"qsa":"qsa_output","gdn":"ssm_output"}[kind]
            targets[f"L{i}"]=dict(operation=operation,layer=i,position=position)
        yield dict(targets=targets,arms={"sham":{k:{"kind":"self"} for k in targets}})


def scan(adapter_id,tokens,position,layers=None,margin_tokens=None,parent=None):
    if not 0 <= position < len(tokens)-1 or not 2 <= len(tokens) <= 8192:
        raise ValueError("Use a zero-based prefill position before the last prompt token")
    with urlopen(pt.HOT_SERVER+"/v1/adapter-leases/capabilities",timeout=5) as response:
        caps=json.load(response)
    if not caps.get("diagnostic_scratch"):
        raise ValueError("No isolated diagnostic scratch")
    batch=list(plans(caps["factored_slots"],position,layers))
    return {"runs":[pt.launch_projection_run(adapter_id,tokens,["--prefill-chunk","1024","--capture-parent",parent],margin_tokens,p,1) if parent else pt.start_circuit_diagnostic(adapter_id,tokens,p,margin_tokens) for p in batch],
            "layers":[i["layer"] for p in batch for i in p["targets"].values()],
            "scope":"Published parent with native proof" if parent else "Bare diagnostic only. Setup ID is metadata. Sham and rollback measure noise; use donor arms for causal evidence."}


def compare(source, donor):
    """Prioritize expensive causal swaps. Never interpret distance as proof."""
    import numpy as np
    def collect(ids):
        out={}
        for job in ids:
            if not re.fullmatch("[0-9a-f]{32}",job): raise ValueError("bad run id")
            folder=pt.WORK/job/"output"
            report=json.loads((folder/"result.json").read_text(encoding="utf-8"))
            circuit=report["circuit"]
            if len(circuit["arms"])!=3 or circuit["arms"][1] not in ("sham","same"):
                raise ValueError("Expected matched control scan")
            for label,(op,layer,pos) in circuit["targets"].items():
                if layer in out: raise ValueError("Repeated layer")
                paths=[folder/f"{a}.{label}.before.f32" for a in circuit["arms"]]
                vectors=np.stack([np.fromfile(p,dtype="<f4") for p in paths]).astype(float)
                if not np.isfinite(vectors).all():raise ValueError("Nonfinite capture")
                out[layer]=(report["engine_pid"],op,paths[0],vectors)
        return out
    a,b=collect(source),collect(donor)
    if a.keys()!=b.keys() or not a:raise ValueError("Need equal coverage")
    result=[]
    for i,(pid,op,path,x) in a.items():
        pid2,op2,other,y=b[i]
        if (pid,op)!=(pid2,op2):raise ValueError("Engine or site changed")
        noise=max(np.linalg.norm(v-v.mean(0),axis=1).max() for v in (x,y))
        distance=np.linalg.norm(x.mean(0)-y.mean(0))
        scale=max(np.linalg.norm(x.mean(0)),np.linalg.norm(y.mean(0)),1e-12)
        result.append(dict(layer=i,operation=op,signal=float(distance/scale),noise=float(noise/scale),
                           priority=float((distance-2*noise)/scale),source=str(path),donor=str(other)))
    return sorted(result,key=lambda r:-r["priority"])


if __name__=="__main__":
    cli=argparse.ArgumentParser()
    sub=cli.add_subparsers(dest="action",required=True)
    capture=sub.add_parser("scan")
    capture.add_argument("setup_id")
    capture.add_argument("tokens")
    capture.add_argument("position",type=int)
    comp=sub.add_parser("compare")
    comp.add_argument("--source",nargs="+",required=True)
    comp.add_argument("--donor",nargs="+",required=True)
    args=cli.parse_args()
    if args.action=="scan":
        tokens=list(map(int,re.split(r"[,\s]+",Path(args.tokens).read_text().strip())))
        print(json.dumps(scan(args.setup_id,tokens,args.position)))
    else:print(json.dumps(compare(args.source,args.donor)))

