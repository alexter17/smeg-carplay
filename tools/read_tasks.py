"""Read the radio's task list once. Sends only the single read-only command 'i'. Changes nothing.
  python tools/read_tasks.py [--host IP] [--port N]"""
import argparse, datetime, os, re, socket, sys, time
def read(s, seconds):
    raw, end = b"", time.time() + seconds; s.settimeout(0.5)
    while time.time() < end:
        try: d = s.recv(4096)
        except socket.timeout: d = None
        if d == b"": break
        if d:
            for verb, opt in re.findall(rb"\xff([\xfb\xfd])(.)", d, re.S):
                s.sendall(b"\xff" + (b"\xfe" if verb == b"\xfb" else b"\xfc") + opt)
            raw += d
        clean = re.sub(rb"\xff[\xfb-\xfe].", b"", raw, flags=re.S).decode("latin-1").replace("\r", "").replace("\0", "")
        if clean.endswith("-> ") or re.search(r"(login|password)\s*:\s*$", clean, re.I): return clean
    return re.sub(rb"\xff[\xfb-\xfe].", b"", raw, flags=re.S).decode("latin-1").replace("\r", "").replace("\0", "")
ap = argparse.ArgumentParser(); ap.add_argument("--host", default="172.20.10.5"); ap.add_argument("--port", type=int, default=23); a = ap.parse_args()
try: s = socket.create_connection((a.host, a.port), 5)
except OSError as e: sys.exit(f"Could not connect: {e}")
with s:
    log = read(s, 8)
    if not log.endswith("-> "): sys.exit(f"No '->' prompt, nothing typed. Device said: {log[-200:]!r}")
    s.sendall(b"i\r\n"); log += read(s, 10)
print(log)
folder = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "private"); os.makedirs(folder, exist_ok=True)
open(os.path.join(folder, f"tasks-{datetime.datetime.now():%Y%m%d-%H%M%S}.log"), "w", encoding="utf-8").write(log)
print("Saved in the private folder (not uploaded).")
