# smeg-carplay

Research into running **real Apple CarPlay on the original touchscreen of a 2014 Peugeot 508 SW**
(SMEG+ radio, PowerPC, VxWorks 6.7), using software only.

> **Status: research. There is no working CarPlay here and nothing to install.**
> Nothing from this project has run on a car yet.

## Where it stands
| Question | Answer so far |
|---|---|
| Which radio version is it? | SMEG5.43.A.R2 (5.x), confirmed on the car. No built-in CarPlay |
| Can we reach the radio's software? | **Yes.** Its VxWorks shell answers over the phone's Bluetooth hotspot, read-only so far |
| Is there room to run on it? | Yes. ~227 MB free, and the radio's own tasks sit idle, so a low-priority test won't disturb them |
| Can the USB port do it? | Likely. Other open-source receivers work from a normal USB host port |
| Can it authenticate to the iPhone? | Open. The radio has its own Apple chip, but its version is unknown |
| Is the processor fast enough? | **Being measured next.** Still screens look fine; moving maps are the question. A RAM-only test is ready ([speedtest/](speedtest/)) |

Details and sources: [NOTES.md](NOTES.md). Next steps: [PLAN.md](PLAN.md). Dangers: [RISKS.md](RISKS.md).

## The benchmark
`bench/` compiles an H.264 decoder for the radio's processor family, runs it in an emulated CPU, checks every
frame against ffmpeg and counts the instructions. Needs Python, git and ffmpeg:

```sh
pip install ziglang unicorn
git clone https://github.com/oneam/h264bsd
python bench/make_clips.py clips
python bench/build.py h264bsd bench.elf
python bench/run.py bench.elf clips/navigate_3M.h264 12
python bench/run.py bench.elf clips/navigate_3M.h264 4 cache
python bench/estimate.py
```

`estimate.py` holds the counts from our run; edit them there if yours differ.

## The speed test
`speedtest/` holds a small module that will measure the real decoding speed on the radio, in RAM only.
It has only been tested on a PC so far. See [speedtest/README.md](speedtest/README.md).

## Rules
No vendor firmware, Apple keys or certificates in this repository. No flashing without a backup and a tested way back.

No personal data either: no names, e-mail addresses, VIN, positions, photos or radio logs.
`tools/check_private.py` checks this before every commit and push. Git does not copy hooks, so in a new clone
create `.git/private-words.txt` with your own private words and call the script from `pre-commit` (`staged`)
and `pre-push` (`history`).

Not affiliated with Apple, Peugeot or Stellantis. Use at your own risk. Licence: [MIT](LICENSE).
