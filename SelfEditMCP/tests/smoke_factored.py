"""Verify the composition and Strata lease contract without taking a second GPU slot."""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT.parent / "Strata/runtime/bin"))

import projection_tools
import server
from serve.selfedit_lease import LeaseError, SelfEditLease, load_coordinator


def main():
    points = server.list_editable_tensors()["factored_targets"]
    qsa = next(point for point in points if ".attn_output." in point["tensor"])
    gdn = next(point for point in points if ".ssm_out." in point["tensor"])
    coordinator = load_coordinator(ROOT)
    with TemporaryDirectory() as work:
        work = Path(work)
        (work / "adapters").mkdir()

        def proposal(point):
            artifact = work / (point["tensor"] + ".json")
            artifact.write_text(json.dumps({"tensor": point["tensor"], "rank": 1,
                                            "lefts": [[1] + [0] * (point["output_dim"] - 1)],
                                            "rights": [[1] + [0] * (point["input_dim"] - 1)]}))
            return {"proposal": str(artifact)}

        with patch.object(server, "ROOT", work), patch.object(projection_tools, "ROOT", work):
            first = server.pack_factored_adapter([proposal(qsa)], "first")["adapter_id"]
            second = server.pack_factored_adapter([proposal(qsa), proposal(gdn)], "extend", first)["adapter_id"]
            adapter = server.load("adapters", second)
            assert [item["rank"] for item in adapter["components"]] == [
                2 if item["tensor"] == qsa["tensor"] else 1 for item in adapter["components"]
            ]
            assert adapter["parent"] == first
        slots = ",".join(f"{p['layer']}:4:{p['input_dim']}:{p['output_dim']}:{kind}"
                         for p, kind in [(qsa, "qsa"), (gdn, "gdn")])
        info = {"selfedit": 1, "selfedit_layer": qsa["layer"], "selfedit_width": qsa["output_dim"],
                "selfedit_factored_slots": slots}
        lease = SelfEditLease(work, work / "run", coordinator, lambda: info, lambda: server.MODEL.name)
        snapshot = lease.snapshot_adapter(second)
        descriptor = Path(snapshot["factored_cfg"]).read_text().splitlines()
        assert len(descriptor) == 2
        assert f"factored_id={second}" in lease.keys(snapshot)
        lease.note_applied(snapshot)
        assert lease.applied is None
        lease.note_applied(snapshot, second)
        assert lease.applied["adapter"] == second
        info["selfedit_factored_slots"] = slots.replace(":gdn", ":qsa")
        try:
            lease.snapshot_adapter(second)
        except LeaseError:
            pass
        else:
            raise AssertionError("a shape-identical slot of the wrong kind must be rejected")
    print(f"PASS factored composition, shape/type validation and native attestation on {len(points)} model outputs")


if __name__ == "__main__":
    main()
