"""Turn counted instructions and cache misses into frame rates for a 396 MHz e300.
Counts come from run.py. The three processor assumptions are estimates, not measurements."""
COUNTS = {"still_1M": (5.21, 65077), "slide_3M": (17.36, 80655), "navigate_1500k": (20.73, 78770),
          "navigate_3M": (25.99, 87128), "navigate_6M": (32.85, 93070)}
CASES = {"worst": (0.7, 80), "middle": (0.9, 50), "best": (1.2, 30)}  # instructions per clock, clocks per miss
print("clip | whole CPU worst/middle/best fps | 60% of CPU worst/middle/best fps")
for clip, (minstr, misses) in COUNTS.items():
    fps = [396 / (minstr / ipc + misses * lat / 1e6) for ipc, lat in CASES.values()]
    print(clip, "|", "/".join(f"{f:.0f}" for f in fps), "|", "/".join(f"{f * .6:.0f}" for f in fps))
