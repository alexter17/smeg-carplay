"""Count PowerPC instructions and cache misses per decoded frame.
Usage: python run.py <bench.elf> <clip.h264> <frames> [cache]
Every frame is compared with ffmpeg's output. "cache" also simulates a 32 KB, 8-way data cache."""
import subprocess, struct, sys
from unicorn import *
from unicorn.ppc_const import *
elf, clip, frames, cache = sys.argv[1], sys.argv[2], int(sys.argv[3]), "cache" in sys.argv[4:]
W, H = 800, 480; SIZE = W * H * 3 // 2
want = subprocess.run(["ffmpeg", "-v", "error", "-i", clip, "-frames:v", str(frames), "-pix_fmt", "yuv420p",
                       "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
b = open(elf, "rb").read()
uc = Uc(UC_ARCH_PPC, UC_MODE_PPC32 | UC_MODE_BIG_ENDIAN)
ph, sh = struct.unpack(">II", b[28:36]); phn = struct.unpack(">H", b[44:46])[0]; shn = struct.unpack(">H", b[48:50])[0]
uc.mem_map(0, 0x10000000)
for i in range(phn):
    t, off, va, _, fs, ms, _, _ = struct.unpack(">8I", b[ph + 32 * i:ph + 32 * i + 32])
    if t == 1: assert va + ms < 0x08000000; uc.mem_write(va, b[off:off + fs])
secs = [struct.unpack(">10I", b[sh + 40 * i:sh + 40 * i + 40]) for i in range(shn)]
sym = {}
for s in secs:
    if s[1] == 2:
        st = secs[s[6]][4]
        for o in range(s[4], s[4] + s[5], 16):
            n, v = struct.unpack(">II", b[o:o + 8]); sym[b[st + n:b.index(0, st + n)].decode()] = v
data = open(clip, "rb").read(frames * 60000)
IN, ARGS, STACK, RET = 0x09000000, 0x08F00000, 0x08E00000, 0x0FFF0000
uc.mem_write(IN, data); uc.mem_write(ARGS, struct.pack(">II", IN, len(data)))
n = [0, 0, 0]; sets = [[] for _ in range(128)]
def block(u, a, size, x): n[0] += size
def mem(u, acc, a, size, v, x):
    line = a >> 5; s = sets[line & 127]
    if s and s[-1] == line: return
    if line in s: s.remove(line)
    else:
        n[1] += 1
        if len(s) == 8: s.pop(0)
    s.append(line)
uc.hook_add(UC_HOOK_BLOCK, block)
if cache: uc.hook_add(UC_HOOK_MEM_READ | UC_HOOK_MEM_WRITE, mem)
def call(f, *a):
    n[:] = [0, 0, 0]
    uc.reg_write(UC_PPC_REG_1, STACK); uc.reg_write(UC_PPC_REG_LR, RET)
    for r, v in zip((UC_PPC_REG_3, UC_PPC_REG_4), a): uc.reg_write(r, v)
    uc.emu_start(sym[f], RET); return uc.reg_read(UC_PPC_REG_3), n[0] // 4, n[1]
rows = []
for i in range(frames):
    pic, ins, miss = call("decode_next", ARGS, ARGS + 4)
    assert pic > 1, f"decoder stopped at frame {i}: {pic}"
    assert bytes(uc.mem_read(pic, SIZE)) == want[i * SIZE:(i + 1) * SIZE], f"frame {i} differs from ffmpeg"
    rows.append((ins, miss))
p = rows[1:]
_, ci, cm = call("to_rgb", pic)
print(f"{clip.replace(chr(92),'/').split('/')[-1]}: {frames} frames match ffmpeg | first {rows[0][0]/1e6:.1f}M | "
      f"later avg {sum(r[0] for r in p)/len(p)/1e6:.2f}M max {max(r[0] for r in p)/1e6:.2f}M instructions | "
      f"misses/frame {sum(r[1] for r in p)/len(p):.0f} | colour convert {ci/1e6:.2f}M, misses {cm}")
