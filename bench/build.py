"""Build the PowerPC benchmark. Usage: python build.py <h264bsd checkout> <out.elf>"""
import glob, os, subprocess, sys
src, out = sys.argv[1:3]
here = os.path.dirname(os.path.abspath(__file__))
subprocess.run([sys.executable, "-m", "ziglang", "cc", "-target", "powerpc-linux-musleabi", "-mcpu=603e",
                "-O3", "-DNDEBUG", "-ffreestanding", "-fno-builtin", "-fno-sanitize=all", "-fno-stack-protector",
                "-fno-pic", "-fno-pie", "-static", "-nostdlib", "-Wl,-e,decode_next", "-Wno-everything",
                "-I", f"{here}/shim", "-I", f"{src}/src", f"{here}/harness.c", *sorted(glob.glob(f"{src}/src/*.c")), "-o", out], check=True)
