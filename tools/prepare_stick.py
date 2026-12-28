"""Copy the built module onto a FAT32 stick under the radio-friendly name SPEEDTST.OUT.
Usage: python tools/prepare_stick.py E:   (the drive letter of the empty FAT32 stick)"""
import hashlib, os, shutil, sys
drive = sys.argv[1] if len(sys.argv) > 1 else sys.exit("Give the stick's drive letter, e.g. E:")
src = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "build", "speedtest.out")
dst = os.path.join(drive + os.sep if not drive.endswith("\\") else drive, "SPEEDTST.OUT")
shutil.copyfile(src, dst)
h = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
print(f"Copied -> {dst}  ({os.path.getsize(dst)} bytes)  hash_match={h(src) == h(dst)}")
print("Put nothing else on the stick. In the car, the radio will show it; then run tools/run_speedtest.py.")
