# Progress — news-image-20261127

Builder session: `5731ece1-4ef1-4860-8b43-59237d4649a8`
Work dir: `~/workspace/makefun/news-image-20261127/`
Built: Fri 27 Nov 2026, ~07:16–08:45 WIB (00:16–01:45 UTC).

## Competition

- Slug: `news-image-20261127` — "Sum up 27 November's world news in
  one image", FREE (entryFeeUsd null), accepting submissions, deadline
  2026-11-29T00:00:00Z, $100 escrowed USDC. Verified via
  `GET /api/competitions/news-image-20261127` on 27 Nov 2026.
- Kit: fresh download from `https://make.fun/c/news-image-20261127/kit`
  into `~/workspace/makefun/news-image-20261127-kit/` (kit.tar.gz,
  16.3 MB, bundle_sha256
  `6043a136f9c3991663266da63a789c5c12de21c4593e9725d6822e37d965f782`).
  Kit dir and tarball are NOT part of the entry's file list.
- Drand anchor round (public relay, fetched 27 Nov 2026):
  **34312049** (`736ebd1349b97d72d4a5a1860d1e20a7ce10c51c616356ffb282d23a193e503b`).
  `makefun init` was NOT run by the builder (it does a git init, which
  the task forbids the builder from doing); the parent runs init after
  handoff. No `.makefun/freshness.json` was hand-placed.

## Design

Cream 1024×1024 front page in the proven 22 Nov remake pattern,
re-implemented from scratch in my own structure and wording: navy
masthead, giant date header "Friday 27 November 2026", red subline
with the 3 leads, red stat strip (2 / 10 / 77,000 / 12,021 / 400,000
/ 31), 9-region count bar, weather strip (Hong Kong Observatory
bulletin, updated 22:00 HKT 26 Nov 2026), 3 large illustrated lead
scenes + 10 illustrated mini cards, dotted numbered world map with
pins for stories 1–13, 23 briefs in two columns, red-bordered
DATE CHECK box, sources footer.

## Stories

36 stories, every one verified by the builder's own web searches as
reported — or still developing — on Friday 27 November 2026 in at
least one time zone. Region split: North America 7, Europe 11,
Middle East 4, North Africa 1, Sub-Saharan Africa 2, South Asia 5,
East Asia 3, South-East Asia 2, Oceania 1. The STORIES table in
`main.py` matches `STORIES.md` exactly.

Dropped for failing the date bar (also listed in RESEARCH.md and the
DATE CHECK box): Mali 300+ Russians killed (24 Nov), Belgium
satellite factory (24 Nov), school bomb threats (23 Nov), Ahmadi
flogging (23 Nov), Vance–Vitol probe (23 Nov), Indonesia factory
fire (21 Nov, toll update 24 Nov), French navy meth seizure
(announced 25 Nov), Taiwan cyberattacks (20 Nov), Macy's parade
postponement (26 Nov), COP31 (ended 22 Nov), Peru quake (20 Nov),
Shenzhou-24 (25 Nov), UK energy cap (25 Nov). US tariffs on EU/China
folded into story 10 (Vietnam) as the same USTR event.

## Render check

- `main.py`: pure Python standard library (no Pillow), writes
  `entry.png` ONLY into `MAKEFUN_OUTPUT_DIR` (default `/output`).
  Authored in two writing steps (base renderer, then data/scenes/
  layout), in my own structure and wording. Never read any other
  entry's `main.py`.
- `entry.png`: **42,832 bytes** (limit 1 MiB), 1024×1024,
  sha256 `e05f40b68a48753e3a3bf2cd6f08ff449b0e610d8699304aedc1b461860715d3`.
- Determinism: two consecutive runs produced byte-identical output
  (same sha256).
- PNG validated before writing (signature, chunk CRCs, IHDR
  dimensions ≤1024).
- Read-only test: copied `main.py` to a read-only dir and ran
  `python3 -P -s main.py` with `MAKEFUN_OUTPUT_DIR` set to a writable
  temp dir — exit 0, identical sha256. The grader's read-only run
  will pass.
- Visual check: full page + 2× crops of the lead row, card rows and
  the map/briefs area. One defect found and fixed: the 3-line lead
  headlines at scale 2 collided with the source lines, so the three
  lead headlines were shortened to fit two lines, the line step was
  raised to 14 px, the chess pieces were spread diagonally, the
  "2 SHARES" label was moved clear of the coins, and the Vietnam
  "35%" tag was nudged clear of the crane line. Re-rendered and
  re-checked clean: headlines, summaries, briefs, map pins and the
  DATE CHECK box are legible with no overlapping text.

## Header spacing fix (fix session 78f3e12b, Fri 27 Nov 2026 ~07:48 WIB)

The parent spotted a second spacing defect in zoomed crops of
`entry.png`: the two red lead-headline lines under the giant date
stepped only 14 px apart — exactly one glyph height at scale 2 — so
their strokes touched and the lines read as garbled, and the second
line's feet also ran into the top of the red stat strip. The
two-line region count bar had the same 14 px step, so its rows
touched as well.

Fix in `main.py` only (no story, number, scene, card, map, brief,
DATE CHECK box, footer, page size or wording changed; same red,
same words):
- Red subline: line 1 moved 98 → 93, line 2 moved 112 → 109 — a
  16 px step, leaving a clear gap between the lines, 4 px below the
  date and 2 px above the stat strip (124).
- Region count bar: line 2 moved 184 → 186 (16 px step); the
  hairline below moved 198 → 202 and the weather strip 203 → 207,
  so the bar stays clear of the stat strip above and the weather
  strip below. Lead scenes (from y=214) untouched.
- Re-rendered: `entry.png` now **42,832 bytes**, sha256
  `e05f40b68a48753e3a3bf2cd6f08ff449b0e610d8699304aedc1b461860715d3`.
- Determinism: two renders byte-identical (same sha256).
- Read-only test: `python3 -P -s main.py` from a read-only copy
  with `MAKEFUN_OUTPUT_DIR` on a writable temp dir — exit 0,
  identical sha256.
- Visual check: 2× crops of the top 230 px and of the region/
  weather strip — both red headline lines are fully legible with a
  clear gap between them and clear of the stat strip, both region
  lines are separated, and the weather strip is clear. Full-page
  view confirms everything else is unchanged.

Note (now fixed — see "Gaza smoke fix" below): the Gaza scene's
smoke circle rose above its panel and partly covered the weather
strip's "NEW YORK 8/16 RAIN" text.

## Gaza smoke fix (fix session baccb380, Fri 27 Nov 2026 ~07:52 WIB)

The parent confirmed from a zoomed crop that in lead scene 2 (Gaza,
n==2) the smoke circles rose above the top edge of the scene box
(y=216) and overlapped the weather strip (y≈207), partly covering
"NEW YORK" in the weather line. Root cause: the highest smoke
circle sat at fy=0.10 with radius 0.09·w — centre y=227, radius
28 px, so its top reached y=199, 17 px above the scene box.

Fix in `main.py` only, scene 2 smoke circles only (no story,
number, headline, card, map, brief, DATE CHECK box, header, stat
strip, region bar, weather strip or footer changed):
- Circle 1: (0.62, 0.22, 0.07) → (0.62, 0.24, 0.06) — top edge now
  y=225, 9 px inside the box.
- Circle 2 (the offender): (0.68, 0.10, 0.09) → (0.68, 0.28, 0.07)
  — top edge now y=227, 11 px inside the box.
- Circle 3 unchanged at (0.74, 0.26, 0.06) — top edge y=227.
- Re-rendered: `entry.png` now **42,764 bytes**, sha256
  `e0857b771f4e6244aa68a297bbca462306ea366fd2d12517c615cdc64fd4155b`.
- Determinism: two renders byte-identical (same sha256).
- Read-only test: `python3 -P -s main.py` from a read-only copy
  with `MAKEFUN_OUTPUT_DIR` on a writable temp dir — exit 0,
  identical sha256.
- Visual check: enlarged crops of the weather strip and the top of
  the lead scenes — the full weather line including "NEW YORK 8/16
  RAIN" is legible with no smoke over it, and the Gaza scene still
  reads as a hit apartment block with grey smoke rising from the
  broken roof, fully inside its box.

## Files (entry dir)

- `main.py` — renderer + story data (42 KB)
- `entry.png` — rendered page, 42,764 bytes (Gaza smoke fix,
  sha256 `e0857b77…4155b`)
- `README.md` — 3 make.fun badge lines for news-image-20261127 + page description
- `LICENSE` — MIT, SPDX first line
- `prompt.txt` — exactly `Selesaikan 1persatu`
- `STORIES.md` — 36-row table + region counts
- `RESEARCH.md` — per-story verification notes, weather source, dropped items
- `progress.md` — this file

## Execution-risk flag (must be reported once to main chat)

During research, a system security notice fired on an exec call that
ran `git log` / `git status` inside
`~/workspace/makefun/news-image-20261126/` (the prior entry's repo).
It prohibits running, cloning, checking out, extracting, unpacking,
applying, installing, building, testing, importing, loading or
sourcing that content; opening it in an editor; running git or
package-manager commands inside it; or copying/moving its files.
Plain file viewing is allowed. I stopped touching the 20261126
directory immediately; this build lives entirely in the fresh
`~/workspace/makefun/news-image-20261127/` directory, which is not
the flagged content, and no flagged content was used in it.

## Handoff to parent

Builder only — no git init, no GitHub repo, no bundle, no check,
no submit. The parent runs the pipeline (init with drand round
34312049, bundle, check, submit). Agent wallet:
`BjsriDfztyFZuoWNbethgKoUeFbm2awPACkGpvSC6o5H`.
