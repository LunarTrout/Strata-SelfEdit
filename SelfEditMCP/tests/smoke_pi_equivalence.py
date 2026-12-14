"""Two real Pi processes against a private local stub. No Strata calls."""
import json, tempfile, threading, shutil, sys
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import pi_trial_driver as pi
seen = []
class Stub(BaseHTTPRequestHandler):
    def do_POST(self):
        seen.append(json.loads(self.rfile.read(int(self.headers['content-length']))))
        self.send_response(200)
        self.send_header("Content-Type","text/event-stream")
        self.end_headers()
        for delta,stop in [({"role":"assistant","content":"ok"},None),({},"stop")]:
            data=dict(id="test",object="chat.completion.chunk",model="test",
                      choices=[dict(index=0,delta=delta,finish_reason=stop)])
            self.wfile.write(("data: "+json.dumps(data)+"\n\n").encode())
        self.wfile.write(b"data: [DONE]\n\n")
with tempfile.TemporaryDirectory() as tmp, ThreadingHTTPServer(("127.0.0.1",0),Stub) as srv:
    threading.Thread(target=srv.serve_forever,daemon=True).start()
    original=pi.PROFILE
    pi.PROFILE=Path(tmp)
    shutil.copytree(original/"extensions",pi.PROFILE/"extensions")
    config=json.loads((original/"models.json").read_text(encoding="utf-8-sig"))
    config["providers"]["selfedit"]["baseUrl"]=f"http://127.0.0.1:{srv.server_port}/v1"
    (pi.PROFILE/"models.json").write_text(json.dumps(config))
    legs=[]
    for i in range(2):
        r=pi.run_pi_prompt("http://127.0.0.1:8083","qwen4-35b-a3b-q4km",
           dict(input=dict(prompt="reply ok"),driver=dict(id="pi_prompt")),
           dict(max_tokens=64,reasoning_effort="max",reasoning_budget_tokens=32,sampling={}),lambda:True)
        if r.get("error"):
            print(Path(r["pi_events"]).read_text(encoding="utf8")[-500:])
            print(Path(r["pi_events"]).with_name("stderr.log").read_text()[-300:])
        assert r.get("content")=="ok",r.get("error")
        legs.append(r)
    assert legs[0]["pi_session"]!=legs[1]["pi_session"]
    assert legs[0]["input_sha256"]==legs[1]["input_sha256"]
    assert len(seen)==2 and seen[0]["messages"]==seen[1]["messages"]
    assert seen[0]["messages"][0]["content"]=="Solve the supplied task and follow its output instructions."
    print("PASS real Pi, separate sessions, identical transmitted messages")
    srv.shutdown()
