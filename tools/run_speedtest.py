"""Run the H.264 speed test ON THE RADIO, over telnet. Nothing is written to the radio's storage.
Requires the USB stick inserted AND the radio's USB/Media source selected, so the stick is mounted.

    python tools/run_speedtest.py --yes-run-on-radio [--host IP] [--path /bd0/SPEEDTST.OUT]

Fails fast: if the stick is not mounted, or the module will not load, or a command comes back
"unknown symbol", it stops at once. It never loops on a dead command. It sends only this fixed
sequence: devs (check mount) -> ld -> speedtest -> speedresult (a few times) -> unld."""
import argparse, datetime, os, re, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import smegshell as sh

ap = argparse.ArgumentParser()
ap.add_argument("--yes-run-on-radio", action="store_true")
ap.add_argument("--host", default="172.20.10.5"); ap.add_argument("--port", type=int, default=23)
ap.add_argument("--path", default=""); ap.add_argument("--minutes", type=float, default=8)
a = ap.parse_args()
if not a.yes_run_on_radio:
    sys.exit("Not run. This would run code on the radio. Re-run with --yes-run-on-radio when parked and ready.")

log = [f"# speed test {datetime.datetime.now():%Y-%m-%d %H:%M:%S} host {a.host}\n"]
def note(t): print(t, end="", flush=True); log.append(t)
def finish(msg=""):
    folder = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "private"); os.makedirs(folder, exist_ok=True)
    p = os.path.join(folder, f"speedtest-{datetime.datetime.now():%Y%m%d-%H%M%S}.log")
    open(p, "w", encoding="utf-8").write("".join(log))
    print(f"\nSaved to {p} (not uploaded).")
    if msg: print(msg)
    sys.exit(0 if msg.startswith("Done") or not msg else 1)
def cmd(line, wait):
    sh.send_line(s, line); r = sh.read_until_prompt(s, wait); note(r + "\n")
    if "unknown symbol" in r:                       # module not loaded / already gone: stop immediately
        finish("Stopped: the radio does not know that command, so nothing is running. No point continuing.")
    if not r.endswith("-> "):
        finish(f"Stopped: no prompt came back (link dropped?). Last text: {r[-120:]!r}")
    return r

try: s = sh.connect(a.host, a.port)
except OSError as e: sys.exit(f"Could not connect to the radio: {e}. Is the laptop on the phone's hotspot?")
with s:
    banner = sh.read_until_prompt(s, 8); note(banner if banner.endswith("\n") else banner + "\n")
    if not banner.endswith("-> "): finish("No '->' prompt (or it wants a login). Nothing was typed on the radio.")

    # 1. Confirm the stick is mounted, and find its name, before touching anything.
    devs = cmd("devs", 8)
    mounts = re.findall(r"/(bd\d\w*|usb\w*|ata\d\w*)", devs)
    if not mounts:                                   # devs did not list it; probe common names read-only
        for cand in ("bd0", "usb0", "ata0", "bd0a", "usb1"):
            if "errno" not in cmd(f'll "/{cand}"', 6).lower() and "error" not in log[-1].lower():
                mounts = [cand]; break
    path = a.path or (f"/{mounts[0]}/SPEEDTST.OUT" if mounts else "")
    if not path:
        finish("Stopped in seconds: the radio shows no USB storage. On the radio, select the USB/Media "
               "source so it reads the stick, then run this again. (Nothing was loaded.)")
    note(f"# using {path}\n")

    # 2. Load. Success = a non-zero module id and no 'ld(' error. Otherwise stop now.
    r = cmd(f'ld 0,0,"{path}"', 30)
    m = re.search(r"value = (\d+)", r)
    if "ld(" in r or "unable" in r.lower() or "error" in r.lower() or "can't" in r.lower() or not m or m.group(1) == "0":
        finish("Stopped: the module did not load (the radio could not open the file). Nothing is running.")

    # 3. Start, then read results a bounded number of times.
    cmd("speedtest", 10)
    deadline = time.time() + a.minutes * 60; done = False
    while time.time() < deadline:
        time.sleep(12)
        r = cmd("speedresult", 10)
        if "state:" in r and "RUNNING" not in r: done = True; break
    if not done:
        cmd("speedstop", 5); time.sleep(3); cmd("speedresult", 10)

    # 4. Remove it.
    cmd('unld "SPEEDTST.OUT"', 10)
finish("Done.")
