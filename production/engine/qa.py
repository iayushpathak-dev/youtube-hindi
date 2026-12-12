"""Contact sheet: one still at the middle of every event.  usage: python3 qa.py <slug> out.jpg"""
import sys, json, os, subprocess
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
tl = json.load(open(os.path.join(ROOT, "build", sys.argv[1], "timeline.json")))
ts = [round(e["start"] + min(0.6, (e["end"] - e["start"]) / 2), 2) for e in tl["events"]]
subprocess.run([sys.executable, os.path.join(os.path.dirname(__file__), "render.py"), sys.argv[1], "still", ",".join(map(str, ts)), sys.argv[2]], check=True)
