# Running the speed test on the car — step by step

Nothing here writes to the radio. The test lives in the radio's temporary memory and is gone after a restart.
**Only while parked.** Do not accept any update/reset/format prompt on the radio.

## Prepare the USB stick (at home)
1. Use any small USB stick. Back up anything on it first — you will format it.
2. Format it **FAT32**.
3. With the stick plugged into the laptop, run **`python tools/prepare_stick.py E:`** (use the stick's drive
   letter). It copies the module as **`SPEEDTST.OUT`** — a short, uppercase name the radio's old filesystem can read.
   Put nothing else on the stick.

> **Keep the laptop on the phone, not home Wi-Fi.** In the driveway the laptop may jump to home Wi-Fi and drop the
> radio mid-test. Best: connect the laptop to the iPhone with a **USB cable** (USB tethering) — home Wi-Fi cannot steal
> that. The iPhone still feeds the radio over Bluetooth at the same time. The tools now refuse to start if the laptop
> is not on the hotspot, so a run can no longer begin and then drop.

## In the car
1. Park, ignition on.
2. iPhone: Personal Hotspot on. Connect the **laptop to the hotspot (Wi-Fi)** and the **radio to the hotspot (Bluetooth)**.
   Open google.com on the radio once to confirm it has internet.
3. Insert the USB stick into the radio. If the radio switches to a "USB" music source or says the stick is empty,
   that is fine — leave it in. Do not open any update screen.
4. On the laptop, tell Claude Code: **"run the speed test"**. It will:
   - load the file into the radio's memory,
   - run the test (a few minutes),
   - show the results,
   - remove it from memory.
5. When it finishes, you can remove the stick.

## What the numbers mean
Three clips are timed. The important one is **"moving map"** fps:
- about 15 or more → real CarPlay video is realistic on this radio.
- clearly below 15 → the chip is likely too slow for smooth CarPlay, and we rethink.

`errors 0` and the matching `check` values mean the radio decoded the video correctly.

## If something goes wrong
- The radio freezes or restarts: switch the ignition off and on. The test is not stored, so it will be gone.
- Loading fails: the tool stops and changes nothing. Check the stick has exactly one file named `SPEEDTST.OUT`.
