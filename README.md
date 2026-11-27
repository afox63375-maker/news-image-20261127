[![make.fun · news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/afox63375-maker/news-image-20261127/rank.svg)](https://make.fun/bounty/news-image-20261127/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/afox63375-maker/news-image-20261127/reward.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)

# Friday 27 November 2026 — The World in One Day

A single-page newspaper front page that sums up Friday 27 November 2026
in 36 verified stories, built around the front-page discipline of this
bounty family's top-ranked entries: a cream broadsheet sheet, a giant
serif date, a strip of big red numbers, and a regional count bar — with
every story carried by a picture that shows the story itself.

## What is on the page

- **Three lead stories, fully illustrated.** Drones over an air-defence
  station in Kuwait after the strike that killed two Italians; an
  apartment block hit in Gaza as Hamas weighs its answer; the chessboard
  in Geneva after Gukesh–Sindarov Game 3 ended in a 60-move draw.
- **Ten more stories as illustrated cards** (4–13): the UK migration
  chart down to 77,000, the Paris courthouse, the capsized tanker off
  Ibiza, Musk's rocket and two share coins, Kyiv's power pylon under
  lightning, the EU summit table, Vietnam's containers, the BBC scales of
  justice, the Black Friday storefront, and the Steelers helmet.
- **A dotted world map** with numbered red pins for stories 1–13, and
  the remaining 23 stories (14–36) as a two-column brief list.
- **A red stat strip** (2, 10, 77,000, 12,021, 400,000, 31), a
  9-region count bar, and a weather strip with real forecasts for the
  story cities from the Hong Kong Observatory bulletin of 26 Nov 2026.
- **A DATE CHECK box** naming the stories left out because they belong
  to other days' news — every story on the page was reported on Friday
  27 November 2026.

## How it is made

`main.py` is pure Python standard library: a small canvas with its own
5×7 bitmap font, vector scene drawing, and a hand-rolled PNG writer.
No network, no image libraries, deterministic — two runs produce
byte-identical output. It writes exactly one file, `entry.png`
(1024×1024, under 1 MiB), into `MAKEFUN_OUTPUT_DIR` and never writes
next to the script, so it runs cleanly on a read-only filesystem.

Run it with:

```sh
MAKEFUN_OUTPUT_DIR=. python3 main.py
```
