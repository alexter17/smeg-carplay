import ctypes,subprocess,sys,re
from ctypes import wintypes
k=ctypes.WinDLL('kernel32',use_last_error=True)
k.QueryProcessCycleTime.argtypes=[wintypes.HANDLE,ctypes.POINTER(ctypes.c_ulonglong)]
k.SetProcessAffinityMask.argtypes=[wintypes.HANDLE,ctypes.c_size_t]
def run(f,scalar):
    a=['ffmpeg','-hide_banner','-threads','1','-benchmark']+(['-cpuflags','0'] if scalar else [])+['-i',f,'-fps_mode','passthrough','-an','-f','null','-']
    p=subprocess.Popen(a,stderr=subprocess.PIPE,text=True); h=int(p._handle); ok=k.SetProcessAffinityMask(h,1<<2); e=p.stderr.read(); p.wait()
    c=ctypes.c_ulonglong(); assert k.QueryProcessCycleTime(h,ctypes.byref(c))
    n=int(re.findall(r'frame= *(\d+)',e)[-1]); u=re.findall(r'utime=([\d.]+)s',e)[-1]
    return n,c.value,float(u),p.returncode
for f in sys.argv[1:]:
    for s in (1,0):
        r=[run(f'{f}.h264',s),run(f'{f}_x10.h264',s)]
        (n1,c1,u1,_),(n2,c2,u2,rc)=r
        print(f"{f:10} {'scalar' if s else 'SIMD':6} rc={rc} frames={n1}/{n2} refcyc/frame={(c2-c1)/(n2-n1)/1e6:.2f}M ms/frame={(u2-u1)/(n2-n1)*1000:.3f}")
