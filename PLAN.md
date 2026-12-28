# PLAN: real CarPlay on the original screen
The mini dashboard is dropped (owner's decision, 2026-12-28).

- [x] **0. Identify the radio.** SMEG5.43.A.R2 (5.x), confirmed 2026-12-28. No built-in CarPlay.
- [x] **1. Can it work on 5.x?** Not ruled out. USB: LIKELY fine. Apple chip and speed: open.
- [ ] **2. Answer the open questions on the car**, parked, each step with the owner's yes:
  1. [x] Reach the radio's telnet shell over the iPhone's Bluetooth hotspot; read-only commands. Done 2026-12-28 (172.20.10.5).
  2. Load a small module into RAM only (no flashing) that times the H.264 decoder.
     Module is ready and tested on the PC: [speedtest/](speedtest/README.md). Not yet run on a radio.
  3. Ask the Apple chip for its version number, nothing else.
- [ ] **GO / NO-GO:** go if about 15 fps is realistic and the car's own Apple chip can authenticate.
- [ ] **3. Build the receiver**, in order: USB mode switch, iAP2 and authentication, network over USB,
      AirPlay session, video, touch, audio. Test each part on the PC first.
- [ ] **4. Install permanently.** Only with a backup and a tested recovery method.
