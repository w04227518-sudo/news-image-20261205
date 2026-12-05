# Saturday 5 December 2026 — the world in one image

[![make.fun](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/w04227518-sudo/news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/w04227518-sudo/news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205)

One image summing up the world news of Saturday 5 December 2026: 29 stories
across 6 continents, with 11 drawn scenes, a UTC timeline, the day in numbers,
a world map with pins, and a DATE CHECK box listing the near-misses that are
*not* 5 December news.

The day's three biggest stories: Gambians vote as Adama Barrow seeks a third
term; the Fort Hood shooter is executed by firing squad, the first US military
execution since 1961; Russian strikes kill 4 in Ukraine, hit the Kaniv dam and
cut power in six regions.

## How it was made

`draw.py` draws the whole image from scratch with PIL (no network, no
photos): masthead, numbers strip, UTC timeline, 3 large pictured cards, 8
more pictured cards, an ALSO list of 18 more stories, a world map, a DATE
CHECK box and a sources footer. `main.ts` copies the resulting `entry.png` to
the output directory. Every story was verified against a dated source as
having happened or been first reported on 5 December 2026; see
`verification.md`.

## Run it

```sh
python3 draw.py        # writes entry.png (1024x1024, deterministic)
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts   # copies entry.png to out/
```
