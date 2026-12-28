import re as _re, subprocess as _sub
def local_ipv4s():
    try: out = _sub.run(["ipconfig"], capture_output=True, text=True, errors="replace").stdout
    except OSError: return []
    return _re.findall(r"\d+\.\d+\.\d+\.\d+", out)
def on_same_hotspot(host):
    """True unless host is a hotspot address and this PC has no address on that hotspot."""
    for net in ("172.20.10.", "192.168.137."):
        if host.startswith(net): return any(ip.startswith(net) for ip in local_ipv4s())
    return True
"""Shared helpers for talking to the SMEG+ VxWorks shell over telnet. Read/parse only; callers choose what to send."""
import re, socket, time
def connect(host="172.20.10.5", port=23, timeout=5):
    if not on_same_hotspot(host):
        raise OSError(f"This laptop has no {host.rsplit('.',1)[0]}.x address, so it is not on the phone's hotspot "
                      "with the radio. Reconnect the laptop to the hotspot (a USB cable to the iPhone is steadier), then retry.")
    return socket.create_connection((host, port), timeout)
def read_until_prompt(s, seconds=10):
    """Read, answering every telnet negotiation with a refusal, until the '-> ' prompt or a login request."""
    raw, end = b"", time.time() + seconds; s.settimeout(0.5)
    while time.time() < end:
        try: d = s.recv(4096)
        except socket.timeout: d = None
        if d == b"": break
        if d:
            for verb, opt in re.findall(rb"\xff([\xfb\xfd])(.)", d, re.S):
                s.sendall(b"\xff" + (b"\xfe" if verb == b"\xfb" else b"\xfc") + opt)
            raw += d
        clean = strip(raw)
        if clean.endswith("-> ") or re.search(r"(login|password)\s*:\s*$", clean, re.I): return clean
    return strip(raw)
def strip(raw):
    return re.sub(rb"\xff[\xfb-\xfe].", b"", raw, flags=re.S).decode("latin-1").replace("\r", "").replace("\0", "")
def send_line(s, text):
    """Send one shell line. Only ever called with fixed, reviewed commands."""
    s.sendall(text.encode("latin-1") + b"\r\n")
