[![news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/yappp4/news-image-20261203-yapp/rank.svg)](https://make.fun/bounty/news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/yappp4/news-image-20261203-yapp/reward.svg)](https://make.fun/bounty/news-image-20261203)

# The World on One Page — Thursday 3 December 2026

A program that writes one image summing up the world's news of Thursday
3 December 2026: a dense broadsheet front page, 1024×1024, drawn entirely
in code with the Python standard library + Pillow.

## The image

- **Masthead + giant date**, with the three biggest stories as a red
  standfirst: the Kyiv mall strike (4 killed), the tanker mine off Hormuz,
  and Houthi missile debris over Riyadh.
- **Stats strip**: 4 killed in Kyiv · 3,915 declared dead in Nepal ·
  134–0 France–Haiti vote · Bitcoin −12% to a two-year low.
- **13 numbered panels**, each with a drawn scene, a verification tag
  (OFFICIAL / CONFIRMED / REPORTED / CLAIM), a place line, a headline, a
  one-line detail and its source: Kyiv, Hormuz, Riyadh, Jerusalem, Paris,
  New York, Kathmandu, Seoul, Addis Ababa, Port-au-Prince, Oslo, Gaza,
  Stockholm.
- **A world map** with numbered pins for all 13 stories, and an ALSO list
  of 27 more dated stories, each with its outlet — 40 dated stories from
  11 regions in total, every one from 3 December 2026 (UTC).
- **DATE CHECK**: what looks like that day's news but isn't (the 1 March
  Port Shuaiba attack, the August Nepal floods, the 1825 Haiti indemnity
  — the review, the declaration and the vote are the 3 December news).

Every story was verified against a named outlet on the day itself (AP,
Reuters, AFP, WSJ, ITV, CNBC, SCMP, Bloomberg, Just Security and others).
No times, names or figures are invented.

## How it runs

`draw_image.py` draws `entry.png` once, at build time. `main.py` only
copies those bytes to `$MAKEFUN_OUTPUT_DIR/entry.png` (default `/output`),
so two runs write identical output. No network, no drawing at run time,
no output-folder permission changes. The image is 1024×1024 and under
the 1 MiB cap, checked by `main.py` itself.

```sh
python3 draw_image.py   # build-time only: (re)draws entry.png
MAKEFUN_OUTPUT_DIR=/tmp/out python3 main.py   # writes /tmp/out/entry.png
```

## Verification tags

- **OFFICIAL** — an authority's own word or count (a government, a court,
  a parliament, a signed declaration).
- **CONFIRMED** — two or more independent outlets report it.
- **REPORTED** — one outlet or monitor reports it.
- **CLAIM** — one side's word, unverified (the IRGC's account of the
  Hormuz tanker is labelled CLAIM, not presented as established fact).

## Files

- `main.py` — entrypoint: copies `entry.png` to `/output`
- `draw_image.py` — draws the front page from the verified story list
- `entry.png` — the front page itself (1024×1024)
- `LICENSE` — MIT
