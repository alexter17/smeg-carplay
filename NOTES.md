# NOTES: findings and sources
Updated 2026-12-28. Labels: VERIFIED (seen in a document, log or my own test), LIKELY, GUESS.
"Real unit" = someone else's SMEG+, not this 508.

## Phase 0: which radio
- Version of this car: **UNKNOWN, still needed**.
- 3.x = SMEG, 5.x = SMEG+ iV1, 6.x = SMEG+ iV2. LIKELY (several forum/GitHub sources agree).
- The 508 got its 7" touchscreen with the September 2014 facelift. VERIFIED (press).
  A 2014 508 with touchscreen is therefore LIKELY a 5.x. 6.x is not ruled out.
- 6.x is a different board from 5.x. LIKELY (KRoperUK HARDWARE.md; separate approval file).

## Hardware (5.x), from the Magneti Marelli datasheet, 14/10/13
- MPC5121 at 396 MHz, 512 MB RAM, 800x480. VERIFIED for the NAV unit in the datasheet.
  256 MB software variants also exist (AUDIO_BT_256).
- Apple authentication chip MFI337S2313, for iPod/iPhone USB. VERIFIED.
  Its generation, and whether CarPlay accepts it, is unknown.
- USB goes through an internal hub even on one-port units. VERIFIED.
- No Wi-Fi hardware listed. VERIFIED (the datasheet copy lacks some pages).

## Real-unit logs (bousqi, Citroen C4, build of May 2017)
- Free RAM 232-247 MB, largest block about 225 MB. VERIFIED.
- Bluetooth network PAN0 up, with a DHCP address. VERIFIED (phone type not stated).
- USB network device cdc0 also came up. VERIFIED. This contradicts the
  "no network driver" statement in KRoperUK CAPABILITIES.md.
- Audio decoders MP3, WAV, OGG, FLAC, AAC, WMA. No H.264 name found in the symbol lists. VERIFIED.
- Kernel SSL symbols stop at TLS 1.0. VERIFIED. The browser may carry its own copy,
  but modern HTTPS will LIKELY fail.

## What each repo proves on real hardware
| Repo | Proven | Not proven |
|---|---|---|
| KRoperUK | Patched 5.43.A.R2 accepted and running on one 2015 208 (AUX changes) | Any 508; browser work; CarPlay (it says impossible) |
| jlfernandes22 | Owner report: extra themes on one 208, after a logo hang | Internet or browser over Bluetooth, even in the emulator |
| bousqi | Telnet, memory, tasks and network on a real C4 | Custom pages, video |
| smeg-companion | Code targets a real unit; Android only | No car photo or test log found; docs/page.png is a simulator picture |

## Useful for Phase 2 (read from smeg-companion/car.html, not tested by us)
- The radio's browser offers GetCar (Speed, Mileage, Autonomy, DrivingState),
  GetCurrentPosition, GetCarTrip1, GetDestination (with ETA), GetCarTime, LaunchGuidance.
  So speed and clock can come from the car, not the phone. No "next turn" call found.
- Setting internet.Speed_Internet_Lock can block Internet above a set speed.
- iPhone hotspot over Bluetooth: one owner reports success (308, iPhone 6S+), one reports
  failure (2014 308, iPhone 5S). Search summaries only; the forum refused direct reading.

## H.264 measurement
Script: measure/h264_cycles.py. ffmpeg 9.1, one thread, vector code off, 800x480, 30 fps
test clips, 6000 frames each, Core Ultra 7 155H. Reference clock 2.995 GHz.

| Clip | Measured cycles/frame (PC) |
|---|---|
| Moving map, baseline | 4.14 M |
| Moving map, high profile | 5.92 M |
| Mostly still screen | 1.96 M |

Scaling: instructions = cycles x (turbo / 2.995) x PC instructions-per-clock;
e300 cycles = instructions / e300 instructions-per-clock; fps = 396 M / e300 cycles.
Assumed best/mid/worst: turbo 4.0/4.5/4.8 GHz, PC 2.0/2.75/3.5, e300 0.9/0.6/0.4.

| Clip | fps, whole CPU (worst / mid / best) | fps, 60% of CPU |
|---|---|---|
| Moving map, baseline | 7 / 14 / 32 | 4 / 8 / 19 |
| Moving map, high | 5 / 10 / 23 | 3 / 6 / 14 |
| Mostly still | 14 / 29 / 68 | 9 / 18 / 41 |

The PC cycles are measured. The scaling and the 60% share are GUESSES. Colour conversion
and drawing are not included, so real figures would be lower.

## Sources
- Repos: jlfernandes22/SMEG5.43.A.R2, botioni/smeg-companion, KRoperUK/smeg-plus-patches, bousqi/SMEG_PLUS
- USB role swap for CarPlay: https://www.qnx.com/developers/docs/6.6.0.update/com.qnx.doc.dev_pub.ref_guide/topic/usblauncher_config_supported_applications.html
- 508 facelift: https://www.carsales.com.au/editorial/details/paris-motor-show-facelifted-peugeot-508-debut-45997
- 6.x and CarPlay: https://www.frenchcarforum.co.uk/forum/viewtopic.php?p=795633
- iPhone hotspot success: https://www.forum-peugeot.com/Forum/threads/smeg-tuto-connexion-internet-partage-connection.9448/latest
- iPhone hotspot failure: https://www.forum-peugeot.com/Forum/threads/partage-de-connexion-smeg-et-iphone-5s.9378/latest
- iOS background servers: https://developer.apple.com/forums/thread/798468
