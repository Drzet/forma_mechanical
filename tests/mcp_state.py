"""Use python tests/mcp_state.py /path/to/forma-mcp or ... node /path/to/forma-mcp.mjs."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

with tempfile.TemporaryDirectory() as tmp:
    proc = subprocess.Popen(sys.argv[1:], cwd=tmp, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
    serial = 0

    def call(name, args, error=False):
        global serial
        serial += 1
        req = {"jsonrpc":"2.0","id":serial,"method":"tools/call","params":{"name":name,"arguments":args}}
        proc.stdin.write(json.dumps(req)+"\n")
        proc.stdin.flush()
        response = json.loads(proc.stdout.readline())
        assert response["id"] == serial, response
        result = response["result"]
        assert bool(result.get("isError",False)) == error, (req,result)
        return result["content"][0]["text"]

    try:
        call("eval", {"code":"span=3\npts=[(0,0),(1,0),(0,1)]\ndef twice(v)=2*v\na=box(twice(span))"})
        call("tx", {"action":"checkpoint","tag":"baseline"})
        call("eval", {"code":"b=box(span)"})
        call("eval", {"code":"stale=extrude2d(pts,0,1)"}, True)
        call("eval", {"code":"stale=box(twice(2))"}, True)
        call("eval", {"code":"span=10\nleak=box(4)\na=box(-1)"}, True)
        call("inspect", {"part":"leak"}, True)
        assert "27.000" in call("eval", {"code":"probe=box(span)"})
        call("tx", {"action":"rollback","tag":"baseline"})
        call("inspect", {"part":"b"}, True)
        call("inspect", {"part":"a"})
        call("eval", {"code":"partial=box(5)", "out":["first.stl","missing.extension"]}, True)
        call("inspect", {"part":"partial"})
        assert Path(tmp,"first.stl").stat().st_size > 84
        call("tx", {"action":"undo"})
        call("inspect", {"part":"partial"}, True)
        call("tx", {"action":"reset"})
        call("inspect", {"part":"a"}, True)
    finally:
        proc.stdin.close()
        proc.wait(timeout=10)
print("MCP scalar, list, macro, rollback, partial export, undo and reset checks passed")
