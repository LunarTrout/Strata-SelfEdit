import json, pathlib

root = "C:/Users/epicc/Desktop/StrataPortable"
p = pathlib.Path(root) / "SelfEditMCP/lease-server/config-hot-8192.json"
c = json.loads(p.read_text())
c["port"] = 8083
c["log"] = root + "/logs/selfedit/lease2/engine.log"
b = root + "/SelfEditMCP/lease-server/b/"
c["env"]["STRATA_SELFEDIT_FILE"] = b.replace("/", "\\") + "startup-base.cfg"
c["env"]["STRATA_FACTORED_ADAPTER_FILE"] = b + "hot-factored.cfg"
out = pathlib.Path(root) / "SelfEditMCP/lease-server/config-b-8083.json"
out.write_text(json.dumps(c, indent=2))
print("port", c["port"])
print("selfedit", c["env"]["STRATA_SELFEDIT_FILE"])
print("adapt", c["env"]["STRATA_FACTORED_ADAPTER_FILE"])
