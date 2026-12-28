"""Find where the radio mounted the USB stick and what the file is really called. Read-only.
Lists devices, then lists the contents of each likely USB mount. Usage: python tools/probe_usb.py [--host IP]"""
import argparse, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import smegshell as sh
ap = argparse.ArgumentParser(); ap.add_argument("--host", default="172.20.10.5"); ap.add_argument("--port", type=int, default=23)
a = ap.parse_args()
s = sh.connect(a.host, a.port)
with s:
    log = sh.read_until_prompt(s, 8)
    if not log.endswith("-> "): sys.exit(f"No prompt: {log[-160:]!r}")
    def run(line):
        sh.send_line(s, line); r = sh.read_until_prompt(s, 8); print(r); return r
    run("devs")
    for cand in ("/bd0", "/usb0", "/ata0", "/bd0a", "/usb1", "/bd1"):
        run(f'll "{cand}"')      # ll lists a directory; harmless if the device is absent
