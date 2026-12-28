"""Find the radio on a hotspot and read two facts from it. Changes nothing on the radio.
  python tools/find_radio.py               search, then run the commands in COMMANDS
  python tools/find_radio.py --host IP     use a known address (add --port N if needed)
Only hotspot networks are searched: 192.168.137.x (Windows hotspot) and 172.20.10.x (iPhone hotspot)."""
import argparse, concurrent.futures as cf, datetime, os, re, socket, subprocess, sys, time

COMMANDS = ("version", "memShow")        # read-only; the only text this tool ever sends
NETWORKS = {"192.168.137.": range(1, 255), "172.20.10.": range(1, 15)}
PORTS = {23: "telnet", 3333: "GPS service", 20000: "status service"}

def is_open(ip, port):
    try:
        with socket.create_connection((ip, port), 1.5): return ip, port, "open"
    except ConnectionRefusedError: return ip, port, "refused"
    except OSError: return ip, port, None

def search():
    mine = set(re.findall(r"\d+\.\d+\.\d+\.\d+", subprocess.run(["ipconfig"], capture_output=True, text=True, errors="replace").stdout))
    nets = [n for n in NETWORKS if any(m.startswith(n) for m in mine)]
    if not nets: sys.exit("This PC is not on a hotspot network yet. Nothing was searched.")
    own = {m for m in mine if any(m.startswith(n) for n in nets)}
    print("Searching", ", ".join(n + "x" for n in nets))
    jobs = [(f"{n}{i}", p) for n in nets for i in NETWORKS[n] if f"{n}{i}" not in own for p in PORTS]
    with cf.ThreadPoolExecutor(128) as ex: hits = [r for r in ex.map(lambda j: is_open(*j), jobs) if r[2]]
    for ip, port, how in hits: print(f"  {ip} port {port} ({PORTS[port]}): {how}")
    if not hits: sys.exit("No device answered.")
    found = sorted({ip for ip, port, how in hits if port == 23 and how == "open"})
    if not found: sys.exit("A device answered, but its telnet port is closed.")
    if len(found) > 1: sys.exit("Several devices have telnet open. Choose one with --host.")
    return found[0]

def read(s, seconds):
    """Read until the '-> ' prompt, refusing every telnet option the other side proposes."""
    raw, end = b"", time.time() + seconds
    s.settimeout(0.5)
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

ap = argparse.ArgumentParser(); ap.add_argument("--host"); ap.add_argument("--port", type=int, default=23); a = ap.parse_args()
host = a.host or search()
print(f"Connecting to {host} port {a.port}")
try: s = socket.create_connection((host, a.port), 5)
except OSError as e: sys.exit(f"Could not connect: {e}")
with s:
    log = read(s, 8)
    if not log.endswith("-> "): sys.exit(f"Stopped: no '->' prompt, so nothing was typed. The device said: {log[-200:]!r}")
    for c in COMMANDS:
        s.sendall(c.encode() + b"\r\n"); part = read(s, 10); log += part
        if not part.endswith("-> "): print(f"No full answer to {c}, stopping."); break
print(log)
folder = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "private"); os.makedirs(folder, exist_ok=True)
name = os.path.join(folder, f"radio-{datetime.datetime.now():%Y%m%d-%H%M%S}.log")
open(name, "w", encoding="utf-8").write(log); print("Saved in the private folder (not uploaded).")
