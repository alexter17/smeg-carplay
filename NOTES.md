# NOTES: findings and sources
Updated 2026-12-28. Labels: VERIFIED (seen in a document, log or my own test), LIKELY, GUESS.
"Real unit" = someone else's SMEG+, not this 508.

## Phase 0: which radio
- Version of this car: **SMEG5.43.A.R2, CD 26482, dated 19-09-17, screen version 32.00**. VERIFIED (read by the owner
  on the System Information screen, 2026-12-28). So it is a SMEG+ iV1 (5.x), not a 6.x.
- Same version, CD number and date as the Peugeot 208 used by KRoperUK. That car's boot software has the same build date
  (26 May 2017) as the Citroen C4 in the bousqi logs, so their findings LIKELY apply here too.
- It has built-in maps, so it is LIKELY the NAV variant with 512 MB RAM. To confirm with memShow.
- 3.x = SMEG, 5.x = SMEG+ iV1, 6.x = SMEG+ iV2. LIKELY (several forum/GitHub sources agree).
- The 508 got its 7" touchscreen with the September 2014 facelift. VERIFIED (press).
  A 2014 508 with touchscreen is therefore LIKELY a 5.x. 6.x is not ruled out.
- 6.x is a different board from 5.x, and 5.x firmware cannot be updated to 6.x. LIKELY: several independent
  forums and a seller say so, and the two have separate Brazilian approvals (5.x: March 2014, 6.x: June 2015).
  Those dates suggest a 2014 car has 5.x. The radio is a supplier part that changed during the car's production.
  https://peugeot-community.nl/forum/viewtopic.php?t=7642 , https://www.mittns.de/thread/29-smeg-software-update-faq/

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

## This exact radio, read over telnet (2026-12-28)
Reached from the laptop at `172.20.10.5` over the iPhone Bluetooth hotspot. VERIFIED, read-only.
- `version`: VxWorks 6.7, Freescale MPC5121E ADS, boot name DB600, built 26 May 2017 — same build as the other cars studied.
- `memShow`: about **227 MB free**, largest free block ~220 MB. Plenty for the test and for CarPlay buffers.
- `i` (tasks): the radio's own tasks run at priority 0-56 and sit idle (PEND/DELAY). Our test at priority 250 cannot
  starve them. Telnet shell is open with no login.
- Saved locally under private/ (never uploaded).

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
- **This car's radio browser opened google.com.** VERIFIED by the owner (2026-12-28). The radio lists no Wi-Fi, so the
  link is LIKELY the iPhone's Bluetooth hotspot. Telnet not tried yet.
- iPhone hotspot over Bluetooth: one owner reports success (308, iPhone 6S+), one reports
  failure (2014 308, iPhone 5S). Search summaries only; the forum refused direct reading.

## CarPlay protocol (corrected 2026-12-28)
- **The USB blocker reported earlier was wrong.** The iPhone changes mode after a USB vendor request
  (0xC0 / 0x52 / index 4), then the host selects the CarPlay configuration (6), which offers USBMUX + NCM
  networking. The receiver stays USB host. LIKELY: AllPlay reports this on a real iPhone with Linux and macOS;
  LIVI says "any USB port (no OTG required)". Not tried by us, and not tried on an iPhone 15.
- Authentication: receivers can use a genuine Apple coprocessor over I2C. carplayd reports full sessions with a
  2.0C chip. The radio's chip is MFI337S2313; its version is UNKNOWN. Register 0x02 gives the protocol version.
  Using the car's own chip needs no key extraction. We do not use certificate/key files from other products.
- 800x480 is a standard CarPlay size. The receivers we read offer 30-60 fps; whether an iPhone accepts less is UNKNOWN.
- VxWorks has an `ld` shell command that loads a module into RAM. VERIFIED as listed on a real C4.
  Loading our own module that way, without flashing, is LIKELY possible but untested.

## H.264 speed on the radio's processor family
Tools: bench/. The decoder (h264bsd, plain C) is compiled for PowerPC 603e and run in an emulated CPU.
Instructions are **counted**, so emulator speed does not matter. 12 frames per clip, all identical to ffmpeg's
output. Cache misses come from a simulated 32 KB, 8-way data cache (4 frames). VERIFIED counts.

| Clip (synthetic, 800x480) | Instructions/frame | fps, whole CPU (worst / middle / best) | fps, 60% of CPU |
|---|---|---|---|
| Mostly still screen | 5.2 M | 31 / 44 / 63 | 19 / 26 / 38 |
| Map sliding | 17.4 M | 13 / 17 / 23 | 8 / 10 / 14 |
| Map turning and zooming, 1.5 Mbit/s | 20.7 M | 11 / 15 / 20 | 7 / 9 / 12 |
| Same, 3 Mbit/s | 26.0 M | 9 / 12 / 16 | 5 / 7 / 10 |
| Same, 6 Mbit/s | 32.9 M | 7 / 10 / 13 | 4 / 6 / 8 |

The fps columns are LIKELY at best: clocks per instruction, memory delay and the 60% share are assumptions
(bench/estimate.py). First frames cost 14-54 M instructions. Drawing is not included; the simple colour
conversion used here costs another 18 M instructions, so it must be done better or by the graphics hardware.
The decoder is not tuned for this chip, so there is also room for improvement.

An earlier estimate scaled from PC timings (measure/h264_cycles.py). It gave similar numbers and is kept as a cross-check.

## Sources
- Repos: jlfernandes22/SMEG5.43.A.R2, botioni/smeg-companion, KRoperUK/smeg-plus-patches, bousqi/SMEG_PLUS
- CarPlay receivers read (not copied): UnmetDecade/AllPlay 9086b0d, f-io/LIVI cd10cf0, AdamEXu/cars beb904f, lvalen91/carplayd 4eb2544
- H.264 decoder: https://github.com/oneam/h264bsd (42bcb5d, Apache 2.0)
- Version screen: https://peugeot.navigation.com/product-list/Catalog/Catalog_RCZ_2020/en_US/PeugeotSA/USD
- 508 facelift: https://www.carsales.com.au/editorial/details/paris-motor-show-facelifted-peugeot-508-debut-45997
- 6.x and CarPlay: https://www.frenchcarforum.co.uk/forum/viewtopic.php?p=795633
- iPhone hotspot success: https://www.forum-peugeot.com/Forum/threads/smeg-tuto-connexion-internet-partage-connection.9448/latest
- iPhone hotspot failure: https://www.forum-peugeot.com/Forum/threads/partage-de-connexion-smeg-et-iphone-5s.9378/latest
- iOS background servers: https://developer.apple.com/forums/thread/798468
