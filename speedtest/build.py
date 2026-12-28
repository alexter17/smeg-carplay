"""Build speedtest.out, a VxWorks RAM module. Usage: python build.py <h264bsd checkout> <clips folder> <out folder>
The build fails if the module needs anything outside ALLOWED."""
import concurrent.futures as cf, glob, os, struct, subprocess, sys
ALLOWED = {"taskSpawn", "tickGet", "sysClkRateGet", "taskDelay", "printf", "malloc", "free"}
ENTRY = {"speedtest", "speedresult", "speedstop"}
FRAMES = 30
src, clips, out = sys.argv[1:4]; here = os.path.dirname(os.path.abspath(__file__)); os.makedirs(out, exist_ok=True)
CC = [sys.executable, "-m", "ziglang", "cc", "-target", "powerpc-linux-musleabi", "-mcpu=603e", "-O3", "-std=c23", "-DNDEBUG",
      "-ffreestanding", "-fno-builtin", "-fno-sanitize=all", "-fno-stack-protector", "-fno-pic", "-fno-unwind-tables",
      "-fno-asynchronous-unwind-tables", "-mlongcall", "-fno-common", "-Wno-everything", "-nostdlib",
      "-I", f"{here}/../bench/shim", "-I", f"{src}/src"]
def cut(name):  # keep the first FRAMES pictures (a picture starts at a slice, type 1 or 5, whose first block is 0)
    d = open(f"{clips}/{name}.h264", "rb").read(); n = i = 0
    while (i := d.find(b"\0\0\1", i)) >= 0:
        if d[i + 3] & 31 in (1, 5) and d[i + 4] & 128:
            n += 1
            if n > FRAMES: d = d[:i - (d[i - 1] == 0)]; break
        i += 3
    p = f"{out}/{name}.cut.h264"; open(p, "wb").write(d); return p.replace("\\", "/")
cl = [cut(n) for n in ("still_1M", "navigate_1500k", "navigate_3M")]
def cc(f):
    o = f"{out}/{os.path.basename(f)[:-2]}.o"; mine = f.endswith("speedtest.c")
    extra = [f'-DCLIP{i}="{p}"' for i, p in enumerate(cl)] if mine else ["-Dmalloc=st_malloc", "-Dfree=st_free"]
    subprocess.run([*CC, *extra, "-c", f, "-o", o], check=True); return o
with cf.ThreadPoolExecutor(6) as ex: objs = list(ex.map(cc, [f"{here}/speedtest.c", *sorted(glob.glob(f"{src}/src/*.c"))]))
tmp = f"{out}/linked.o"
subprocess.run([sys.executable, "-m", "ziglang", "ld.lld", "-m", "elf32ppc", "-r", *objs, "-o", tmp], check=True)

# Make every symbol private except the three commands, so nothing in the radio can link to our code.
b = bytearray(open(tmp, "rb").read())
sh, = struct.unpack(">I", b[32:36]); num, = struct.unpack(">H", b[48:50])
S = [list(struct.unpack(">10I", b[sh + 40 * i:sh + 40 * i + 40])) for i in range(num)]
t = next(i for i, s in enumerate(S) if s[1] == 2); off, size = S[t][4:6]; strs = S[S[t][6]][4]
syms = [bytearray(b[off + i:off + i + 16]) for i in range(0, size, 16)]
name = lambda s: (lambda o: b[o:b.index(0, o)].decode())(strs + struct.unpack(">I", s[:4])[0])
undef = {name(s) for s in syms[1:] if s[14:16] == b"\0\0"}
if undef - ALLOWED: sys.exit(f"REFUSED: module needs {sorted(undef - ALLOWED)}")
for s in syms[1:]:
    if s[14:16] != b"\0\0" and name(s) not in ENTRY: s[12] &= 15; s[13] = 0
order = sorted(range(len(syms)), key=lambda i: syms[i][12] >> 4 != 0); new = {o: n for n, o in enumerate(order)}
b[off:off + size] = b"".join(syms[i] for i in order)
S[t][7] = sum(syms[i][12] >> 4 == 0 for i in order); b[sh + 40 * t:sh + 40 * t + 40] = struct.pack(">10I", *S[t])
kinds = set()
for s in S:
    if s[1] == 4:
        for o in range(s[4], s[4] + s[5], 12):
            info, = struct.unpack(">I", b[o + 4:o + 8]); kinds.add(info & 255)
            b[o + 4:o + 8] = struct.pack(">I", new[info >> 8] << 8 | info & 255)
# The task runs without floating-point support, so using those registers would corrupt other tasks. Also refuse
# system calls and privileged instructions.
code = 0
for s in S:
    if s[1] == 1 and s[2] & 4:
        for o in range(s[4], s[4] + s[5], 4):
            w, = struct.unpack(">I", b[o:o + 4]); op = w >> 26; xo = w >> 1 & 1023; code += 1
            if 48 <= op <= 63 or op in (4, 17) or op == 31 and xo in (146, 178, 210, 242, 306, 370, 535, 567, 599, 631, 663, 695, 727, 759, 983) \
               or op == 19 and xo == 50 or op == 31 and xo == 467 and (w >> 11 & 1023) not in (0x20, 0x100, 0x120):
                sys.exit(f"REFUSED: forbidden instruction {w:08x}")
open(f"{out}/speedtest.out", "wb").write(b)
print(f"speedtest.out: {len(b)//1024} KB, {code} instructions checked, calls only {sorted(undef)}, relocation types {sorted(kinds)}")
