# PLAN
- [ ] **Phase 0** Read the radio version (photo of System Information). If 6.x: stop, test USB CarPlay first.
- [x] **Phase 1** CarPlay on 5.x: **NO-GO** (2026-12-28). Reasons in NOTES.md and RISKS.md.
- [ ] **Phase 2** Mini CarPlay
  1. Car check, parked, no changes made: does the radio's browser open a plain http page through the iPhone's Bluetooth hotspot?
  2. Dashboard with fake data on the PC (800x480, ES3/ES5, large buttons, day/night, reconnect, "phone not connected").
  3. Emulator, only if a legally obtained firmware package is available. It needs Linux.
  4. Car, parked. Page opened from the browser; nothing installed or written.
  - Starting choice: hosted plain-http page, no iPhone app. Speed and clock from the radio itself.
  - Fallback if step 1 fails: a page on a USB stick, using car data only.
- [ ] **Phase 3** Extras, only after Phase 2 works.
