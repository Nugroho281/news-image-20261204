# Friday 4 December 2026: 46 dated stories, 24 regions, 13 drawn scenes, map, UTC timeline, date-checked — Kyiv mourns as Kim comes home

[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/Nugroho281/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/Nugroho281/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)

Entry for the [news-image-20261204 bounty](https://make.fun/bounty/news-image-20261204)
— "Sum up 4 December's world news in one image" ($100, entries close
2026-12-06T00:00:00Z).

## The image

One page of visual newspaper for Friday 4 December 2026, rendered by
`main.py` (pure Python stdlib, deterministic — two runs are byte-identical):

- **46 dated stories** — 13 drawn scenes + 33 in "The Day in Brief",
  every one first reported on 4 December 2026.
- **24 regions**, **13 drawn scenes**, a world map with 20 places marked,
  a UTC timeline (4 verified times), and a date check.
- **Hero: KYIV MOURNS** — Friday 4 December is a day of mourning in Kyiv,
  flags at half-mast, 13 killed in the 2–3 December strikes. Second story:
  Kim returns home after his first state visit to China in 44 years.

Layout (winning variant A, hero tabloid): giant date masthead, big Kyiv
hero scene with a scale-5 headline, a strip of 4 scenes, a 2×4 panel grid,
a two-column brief, map + UTC strip. Variants B (balanced grid) and C
(classic tabloid) were rendered and blind self-judged in
`../variants-self-judge.md`; A won on hero prominence and 300px legibility.

## How it is built

`main.py` needs only Python 3 and the standard library. The PNG is written
by hand (`struct` + `zlib`), the 5×7 bitmap font is defined in the file,
and all 13 scenes are vector-drawn in code (rects, lines, circles,
triangles) — no external art, no network, no third-party packages.

```sh
python3 main.py            # variant A (default) -> ./entry.png
MAKEFUN_VARIANT=B python3 main.py
MAKEFUN_VARIANT=C python3 main.py
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Output: `entry.png`, 1024×1024, well under the 1 MiB limit.

## Sources

BBC, Reuters, AP, KCNA, Meteo-France, UN, IOM, AFAD. No story invented;
no AI images.

---

Referral code: `scz7tdtw`
