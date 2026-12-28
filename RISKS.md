# RISKS
**Rule: no write to the radio without the owner's yes for that exact step.** Nothing has been written.

| Risk | Status / what we do |
|---|---|
| Flashing bricks the radio | No flashing planned. No firmware here has been shown on a 508. One 208 hung on the logo after a theme install and recovered later for unknown reasons. |
| smeg-companion changes settings | Its app can write radio settings over telnet. Do not use those functions. |
| Telnet is not read-only | Any typed command runs on the radio. Use an agreed list of read-only commands. |
| Plain http can be read or altered | Send no messages, contacts or passwords. Protect any position data. |
| Distraction | Parked tests only. Do not disable the radio's speed lock. |
| Apple authentication | No key extraction. The chip in the radio stays untouched. |
| Downloaded repos | Kept outside this project. None of their scripts were run. |
