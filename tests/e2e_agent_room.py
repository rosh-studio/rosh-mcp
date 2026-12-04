"""End to end (manual, needs a local portal on :5001): an agent builds a room through rosh-mcp, including one line the room must refuse; prints the socket address for rosh-godot/tests/room_peek.gd and the history.
Run: cd ~/dev/rosh-mcp && uv run python tests/e2e_agent_room.py"""
import json, os, sys, time, urllib.request

os.environ["ROSH_API_BASE"] = "http://127.0.0.1:5001"
os.environ["ROSH_API_KEY"] = open(os.path.expanduser("~/.config/rosh-mcp-test/local_key")).read().strip()
import rosh_mcp.server as s

slug = f"e2e-{int(time.time())}"
print("create:", s.rosh_create_room(slug, name="End to end")[:200])
lines = "\n".join([
    "create object hut_1", "set hut_1.shape to cube", "set hut_1.color to red",
    "set hut_1.width to 3", "set hut_1.height to 2", "set hut_1.x to -3",
    "create object tree_1", "set tree_1.shape to cone", "set tree_1.color to darkgreen",
    "set tree_1.height to 4", "set tree_1.x to 3",
    "create object stone_1", "set stone_1.color to grey", "set stone_1.stands_on to hut_1",
    "set tree_1.color to notacolour",   # should be refused
])
out = json.loads(s.rosh_room_do(slug, lines, stop_on_refusal=False, because="e2e: an agent builds a hut, a tree and a stone"))
print("confirmed:", out.get("confirmed"), "refused:", [(r["line"], r.get("message")) for r in out["results"] if not r["ok"]])
owner, _ = s._room_ref(slug)
info = s._api("GET", f"/api/v1/world/{owner}/{slug}")
ws = "ws://127.0.0.1:5001" + info["ws_url"][info["ws_url"].index("/ws/"):]
print("WS", ws)
print("PAGE", f"http://127.0.0.1:5001/world/{owner}/{slug}")
hist = json.load(urllib.request.urlopen(f"http://127.0.0.1:5001/world/{owner}/{slug}/history?format=json"))
for row in hist["changes"]:
    print("HIST", row["at"], row["by"], row["kind"], row["rosh"].replace("\n", " / ")[:90])
