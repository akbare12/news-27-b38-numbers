# Friday 27 November 2026 — The World in One Day

[![make.fun](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/akbare12/news-27-b38-numbers/rank.svg)](https://make.fun/bounty/news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/akbare12/news-27-b38-numbers/reward.svg)](https://make.fun/bounty/news-image-20261127)

One front page summing up Friday 27 November 2026 in a single image:
**38 stories, 6 regions** — 3 illustrated heroes, 12 picture cards, a
numbered world map, 23 more stories, and a two-part DATE CHECK. No
UTC strip is shown: the only verified time of the day in the canon is
the NZ official count at 01:00 UTC, which is listed with story 38.

## The day in numbers

155 drones fired at Ukraine overnight (83 jet-powered Shaheds, 110 shot
down, 27 sites hit) · the EU summit ends with no budget deal and no
EUR 45bn loan · New Zealand's parliament deadlocks 65-65, with
Opportunity (7 seats) deciding who governs · Brent crude about $97.71.
The strip under the date carries the same six figures: 155 · 83 · 110 ·
27 · 65-65 · $97.71.

## The three heroes

1. **Zelenskyy on the BBC** — Trump calling Putin a friend is "like
   befriending Hitler".
2. **EU summit: no deal** — after 12+ hours, no 2028-34 budget and no
   EUR 45bn loan for Ukraine.
3. **155 drones over Ukraine** — the overnight strike on energy and
   rail in 9 regions; power exports halted.

## How to read it

Every story carries a confidence badge: **C** = confirmed (2+ outlets),
**R** = reported (1 outlet), **CL** = claim (one side, unverified).
The DATE CHECK box lists stories deliberately left out because they
happened on earlier days (COP31, 22 Nov; Huawei verdict, 24 Nov;
Macy's parade, Trump tariffs, SpaceX Starmind, 25 Nov) and what has
not happened yet (COP31 final vote, a possible NZ re-election, the
EU summit of 17-18 Dec). All scenes are drawn illustrations, not
photographs. Sources: BBC, Reuters, AP, RNZ, Kyiv Post, Electoral
Commission NZ, Brief Daily, IISS, Anadolu.

## How it is built

`gen.py` (Pillow, build time only) draws `entry.png` at 1024x1024.
`main.py` (Python standard library only) copies `entry.png` into
`MAKEFUN_OUTPUT_DIR`. Run it locally with:

```sh
python3 gen.py
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

## License

MIT — see [LICENSE](LICENSE).
