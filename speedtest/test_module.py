"""Load speedtest.out the way VxWorks would, into an emulated PowerPC, and check it.
Usage: python test_module.py <out folder> [far]   ("far" loads it 200 MB away from the system functions)"""
import re, struct, subprocess, sys
from unicorn import *
from unicorn.ppc_const import *
out = sys.argv[1]; BASE = 0x0D000000 if "far" in sys.argv else 0x01000000
b = open(f"{out}/speedtest.out", "rb").read()
assert b[:6] == b"\x7fELF\x01\x02" and struct.unpack(">HH", b[16:20]) == (1, 20), "must be a 32-bit big-endian PowerPC relocatable file"
sh, = struct.unpack(">I", b[32:36]); num, = struct.unpack(">H", b[48:50])
S = [struct.unpack(">10I", b[sh + 40 * i:sh + 40 * i + 40]) for i in range(num)]
uc = Uc(UC_ARCH_PPC, UC_MODE_PPC32 | UC_MODE_BIG_ENDIAN); uc.mem_map(0, 0x10000000)
addr, at = {}, BASE
RW = 0
for i, s in sorted(enumerate(S), key=lambda x: x[1][2] & 1):  # code and constants first, then writable data
    if s[2] & 2:
        if s[2] & 1 and not RW: at = RW = (at + 4095) & ~4095
        at = (at + max(s[8], 1) - 1) // max(s[8], 1) * max(s[8], 1); addr[i] = at
        if s[1] != 8: uc.mem_write(at, b[s[4]:s[4] + s[5]])
        at += s[5]
END = at
t = next(s for s in S if s[1] == 2); st = S[t[6]][4]
KERNEL = 0x00300000; stubs, val, glob = {}, [], {}
for o in range(t[4], t[4] + t[5], 16):
    n, v, z, info, _, sec = struct.unpack(">IIIBBH", b[o:o + 16]); nm = b[st + n:b.index(0, st + n)].decode()
    if sec == 0 and nm: a = KERNEL + 16 * len(stubs); stubs[a] = nm; uc.mem_write(a, struct.pack(">I", 0x4E800020))
    elif sec in addr: a = addr[sec] + v
    else: a = v
    if sec and info >> 4: glob[nm] = a
    val.append(a)
assert set(glob) == {"speedtest", "speedresult", "speedstop"}, glob
for s in S:
    if s[1] == 4 and s[7] in addr:
        for o in range(s[4], s[4] + s[5], 12):
            r, info, add = struct.unpack(">IIi", b[o:o + 12]); p = addr[s[7]] + r; x = val[info >> 8] + add; k = info & 255
            if k == 1: uc.mem_write(p, struct.pack(">I", x & 0xFFFFFFFF))
            elif k in (4, 5, 6): uc.mem_write(p, struct.pack(">H", {4: x, 5: x >> 16, 6: (x + 0x8000) >> 16}[k] & 0xFFFF))
            elif k == 10:
                d = x - p; assert -1 << 25 <= d < 1 << 25, "call too far"
                w, = struct.unpack(">I", uc.mem_read(p, 4)); uc.mem_write(p, struct.pack(">I", w & 0xFC000003 | d & 0x3FFFFFC))
            elif k == 26: uc.mem_write(p, struct.pack(">i", x - p))
            else: raise SystemExit(f"relocation type {k} not handled")
RET, STACK, HEAP = 0x0FFF0000, 0x0C000000, 0x03000000
clock = [0]; task = []; live = set(); text = []; fail = "nomem" in sys.argv
R = [UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_5, UC_PPC_REG_6, UC_PPC_REG_7, UC_PPC_REG_8, UC_PPC_REG_9, UC_PPC_REG_10]
def cstr(a): return bytes(uc.mem_read(a, 200)).split(b"\0")[0].decode()
def stub(u, a, size, x):
    f = stubs.get(a); r = [u.reg_read(q) for q in R]; ret = 0
    if f is None: raise SystemExit(f"jump to unknown address {a:#x}")
    if f == "tickGet": clock[0] += 1; ret = clock[0]
    elif f == "sysClkRateGet": ret = 1000
    elif f == "malloc":
        if not fail: live.add(HEAP); ret = HEAP
    elif f == "free": live.remove(r[0])
    elif f == "taskSpawn": task.append(r[4]); assert r[1] == 250; ret = 0x1234
    elif f == "printf":
        sp = u.reg_read(UC_PPC_REG_1); more = struct.unpack(">8I", u.mem_read(sp + 8, 32)); args = iter([*r[1:], *more])
        text.append(re.sub(r"%(08x|u|s)", lambda m: (lambda v: cstr(v) if m[1] == "s" else format(v, "08x") if m[1] == "08x" else str(v))(next(args)), cstr(r[0])))
    u.reg_write(UC_PPC_REG_3, ret)
uc.hook_add(UC_HOOK_CODE, stub, begin=KERNEL, end=KERNEL + 0x1000)
# Only the module's variables, its memory pool and its stack may be written. Anything else stops the test.
up = lambda x: (x + 4095) & ~4095
uc.mem_write(HEAP, b"\xA5" * (12 << 20)); uc.mem_write(STACK - 0x10000, b"\xA5" * 0x10000)
uc.mem_protect(0, 0x10000000, UC_PROT_READ | UC_PROT_EXEC)
for lo, hi in ((RW, up(END)), (HEAP, HEAP + (12 << 20)), (STACK - 0x10000, STACK + 4096)): uc.mem_protect(lo, hi - lo, UC_PROT_ALL)
def call(a): uc.reg_write(UC_PPC_REG_1, STACK); uc.reg_write(UC_PPC_REG_LR, RET); uc.emu_start(a, RET)
call(glob["speedtest"]); assert len(task) == 1
if "stop" in sys.argv: call(glob["speedstop"])
call(task[0]); text.clear(); call(glob["speedresult"]); print("".join(text), end="")
assert not live, "memory was not returned"
res = "".join(text)
if fail: assert "not enough memory" in res
elif "stop" in sys.argv: assert "stopped early" in res
else:
    assert "state: finished" in res
    for name in ("still_1M", "navigate_1500k", "navigate_3M"):
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{out}/{name}.cut.h264", "-pix_fmt", "yuv420p", "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
        assert len(raw) == 30 * 576000; c = 0
        # the radio code restarts nothing between frames, so one running checksum covers the clip
        for w in struct.unpack(f">{len(raw)//4}I", raw): c = (c * 31 + w) & 0xFFFFFFFF
        assert f"30 frames" in res and f"check {c:08x}, errors 0" in res, f"{name}: expected {c:08x}"
print("PASS", *sys.argv[2:])
