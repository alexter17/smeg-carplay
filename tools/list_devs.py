"""Ask the radio for its device/mount list. Sends only 'devs' (read-only). Usage: python tools/list_devs.py [--host IP]"""
import argparse, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import smegshell as sh
ap = argparse.ArgumentParser(); ap.add_argument("--host", default="172.20.10.5"); ap.add_argument("--port", type=int, default=23)
a = ap.parse_args()
s = sh.connect(a.host, a.port)
with s:
    log = sh.read_until_prompt(s, 8)
    if not log.endswith("-> "): sys.exit(f"No prompt: {log[-160:]!r}")
    sh.send_line(s, "devs"); log += sh.read_until_prompt(s, 8)
print(log)
