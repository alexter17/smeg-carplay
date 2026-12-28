"""Make CarPlay-like 800x480 test clips (synthetic, not recorded from an iPhone). Usage: python make_clips.py <folder>"""
import os, subprocess, sys
d = sys.argv[1]; os.makedirs(d, exist_ok=True)
def ff(*a): return subprocess.Popen(["ffmpeg", "-v", "error", "-y", *a])
big = f"{d}/big.png"
assert ff("-f", "lavfi", "-i", "mandelbrot=size=1600x960:rate=1:end_scale=0.05", "-frames:v", "1", big).wait() == 0
def enc(rate): return ["-t", "3", "-c:v", "libx264", "-profile:v", "baseline", "-preset", "veryfast", "-tune", "zerolatency",
                       "-g", "300", "-b:v", rate, "-maxrate", rate, "-bufsize", rate]
still = ["-loop", "1", "-framerate", "30", "-i", big]
grid = "drawgrid=w=90:h=70:t=3:c=white@0.6"
jobs = [ff(*still, "-vf", f"{grid},crop=800:480:x='200+t*25':y='100+t*12',format=yuv420p", *enc("3M"), f"{d}/slide_3M.h264")]
for r in ("1500k", "3M", "6M"):
    jobs.append(ff(*still, "-vf", f"{grid},rotate='0.15*t':ow=1200:oh=800,scale=w='1200+40*t':h=-2:eval=frame,crop=800:480,format=yuv420p",
                   *enc(r), f"{d}/navigate_{r}.h264"))
jobs.append(ff("-f", "lavfi", "-i", "color=c=0x203040:s=800x480:r=30", "-f", "lavfi", "-i", "testsrc2=s=120x60:r=30",
               "-filter_complex", "[0][1]overlay=600:380,format=yuv420p", *enc("1M"), f"{d}/still_1M.h264"))
assert not any(j.wait() for j in jobs)
