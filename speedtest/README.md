# Speed test for a real SMEG+ 5.x radio

**Status: never run on a radio.** Built and tested on a PC only. Do not use it on a 6.x radio.

It measures how fast the radio decodes 800x480 H.264 while its own software keeps running. That number decides
whether CarPlay on this radio is realistic (goal: about 15 fps on the moving map).

## What it does and does not do
- Loads into RAM. Nothing is installed, so a restart should remove it (LIKELY, untested).
- Uses 1.2 MB for itself and 12 MB while running; about 230 MB was free on a real C4.
- Runs at priority 250 of 255, below the radio's own tasks, and stops after 40 s per pass (two passes per clip).
- Calls seven system functions: start task, read clock (2), wait, print, get memory, return memory.
  The build **refuses** any other function, floating-point code and privileged instructions.

## Remaining risks
- A module runs with full rights. A mistake the tests missed could freeze the radio until it restarts.
- The radio has its own monitoring tasks. How they react to a busy processor is unknown.
- Loading over telnet with `ld` is listed on a real unit, but we have not tried it.

## Build and test
```sh
pip install ziglang unicorn
git clone https://github.com/oneam/h264bsd
python bench/make_clips.py clips
python speedtest/build.py h264bsd clips out
python speedtest/test_module.py out          # also: far, nomem, stop
```
The fps shown by the PC test come from a fake clock and mean nothing. The pixels are compared with ffmpeg.

## Planned use on the radio (only parked, only after the owner's yes)
```
ld 1,0,"/bd0/speedtest.out"     load from the USB stick into RAM
speedtest                       start
speedresult                     show results, repeat until "finished"
unld "speedtest.out"            remove (only when finished)
```
