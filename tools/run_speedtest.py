"""Run the H.264 speed test ON THE RADIO, over telnet. Nothing is written to the radio's storage.
This REQUIRES a USB stick already inserted in the radio holding only build/speedtest.out (shown as /bd0).

    python tools/run_speedtest.py --yes-run-on-radio [--host IP] [--path /bd0/speedtest.out]

Without --yes-run-on-radio it does nothing: there is no accidental run. It sends only this fixed sequence:
    ld 0,0,"<path>"      load the module into RAM (adds only speedtest/speedresult/speedstop)
    speedtest            start the timing task at priority 250
    speedresult          read progress, repeated until it reports finished/stopped/no-memory
    unld "speedtest.out" remove the module from RAM
It types no other command. It stops at once if the radio ever asks for a login."""
import argparse, datetime, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import smegshell as sh

ap = argparse.ArgumentParser()
ap.add_argument("--yes-run-on-radio", action="store_true", help="required; without it nothing happens")
ap.add_argument("--host", default="172.20.10.5"); ap.add_argument("--port", type=int, default=23)
ap.add_argument("--path", default="/bd0/speedtest.out"); ap.add_argument("--minutes", type=float, default=12)
a = ap.parse_args()
if not a.yes_run_on_radio:
    sys.exit("Not run. This command would run code on the radio. Re-run with --yes-run-on-radio when you are parked and ready.")

log = [f"# speed test {datetime.datetime.now():%Y-%m-%d %H:%M:%S} host {a.host} path {a.path}\n"]
def note(t): print(t, end=""); log.append(t)
def save():
    folder = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "private"); os.makedirs(folder, exist_ok=True)
    p = os.path.join(folder, f"speedtest-{datetime.datetime.now():%Y%m%d-%H%M%S}.log")
    open(p, "w", encoding="utf-8").write("".join(log)); print(f"\nSaved to {p} (not uploaded).")

try: s = sh.connect(a.host, a.port)
except OSError as e: sys.exit(f"Could not connect to the radio: {e}")
with s:
    banner = sh.read_until_prompt(s, 8); note(banner if banner.endswith("\n") else banner + "\n")
    if not banner.endswith("-> "):
        save(); sys.exit("No '->' prompt (or it asked for a login). Nothing was typed on the radio.")
    # Load the module.
    sh.send_line(s, f'ld 0,0,"{a.path}"'); r = sh.read_until_prompt(s, 30); note(r + "\n")
    if "can't" in r.lower() or "error" in r.lower() or "No such" in r or not r.endswith("-> "):
        save(); sys.exit("Loading failed. Nothing is running; the module was not loaded. Check the stick and path.")
    # Start it.
    sh.send_line(s, "speedtest"); note(sh.read_until_prompt(s, 10) + "\n")
    # Poll until it is no longer RUNNING, up to the time limit.
    deadline = time.time() + a.minutes * 60; done = False
    while time.time() < deadline:
        time.sleep(15)
        sh.send_line(s, "speedresult"); r = sh.read_until_prompt(s, 10); note(r + "\n")
        if "RUNNING" not in r and "state:" in r: done = True; break
    if not done:
        sh.send_line(s, "speedstop"); note(sh.read_until_prompt(s, 5) + "\n"); time.sleep(3)
        sh.send_line(s, "speedresult"); note(sh.read_until_prompt(s, 10) + "\n")
    # Remove the module.
    sh.send_line(s, 'unld "speedtest.out"'); note(sh.read_until_prompt(s, 10) + "\n")
save()
