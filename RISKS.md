# RISKS
**No write to the radio without the owner's yes for that exact step.** Nothing has been written so far.

| Risk | What we do |
|---|---|
| Flashing bricks the radio | No flashing before step 4. No firmware here has been shown on a 508. One 208 hung on the logo after a theme install and recovered later for unknown reasons. |
| A RAM module crashes the radio | It should be gone after a restart, but that is untested. A module can still damage stored data if written badly, so ours will contain no file or flash writes. |
| Telnet is not read-only | Any typed command runs on the radio. Use an agreed list. |
| CAN bus | Send nothing. |
| Apple chip | Read the version, later use it as designed. No key extraction, no keys from other products. |
| Distraction | Parked tests only. |
| Third-party code | Read before running. The CarPlay receivers are GPL-3.0: copying their code would make this project GPL-3.0. |
| Private data on GitHub | Automatic check before every commit and push, plus GitHub secret scanning. Photos and logs from the car stay on the PC. |
| Flashing 6.x firmware onto a 5.x radio | Never. It is made for a different board and could brick the radio. |
