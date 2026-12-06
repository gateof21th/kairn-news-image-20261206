# The World in One Page — news-image-20261206

[![Competition](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206)
[![Rank](https://make.fun/badge/news-image-20261206/gateof21th/kairn-news-image-20261206/rank.svg)](https://make.fun/bounty/news-image-20261206)
[![Reward](https://make.fun/badge/news-image-20261206/gateof21th/kairn-news-image-20261206/reward.svg)](https://make.fun/bounty/news-image-20261206)

A one-page broadsheet that sums up the world news of **Sunday, 6 December
2026** in a single 1024×1024 image — drawn pixel by pixel by a Python
program that uses nothing but the standard library. No image file is
shipped: `main.py` *is* the printing press. It carries its own hand-drawn
5×7 bitmap typeface, a tiny rasteriser (rectangles, Bresenham lines,
discs, scanline polygons), and a set of spot illustrations, and it sets
the whole front page from a list of the day's stories.

**Bounty:** [Sum up 6 December's world news in one image](https://make.fun/bounty/news-image-20261206) on [make.fun](https://make.fun) · Category: **growth**

## The front page

- **Masthead** — "THE WORLD IN ONE PAGE" between two wire globes, over a
  red date band that names the day: SUNDAY · 6 DECEMBER 2026.
- **Lead story** — the first U.S. military execution in 65 years: Fort
  Hood gunman Nidal Hasan dies by firing squad in Texas after the
  Supreme Court refused a stay. Spot art: the flag at half-staff.
- **Four panels, four regions:**
  - *China* — a fire in an expressway tunnel in the east kills 26.
  - *Ukraine · Russia* — Ukrainian drones hit the Redkino fuel plant in
    Tver, which Kyiv says made cruise-missile fuel.
  - *Pakistan · Balochistan* — gunmen raid the Reko Diq mine; eight are
    killed, foreign workers among them, and the hostages are freed.
  - *Middle East* — the Saudi-led coalition strikes back at the Houthis;
    an intercept over Riyadh.
- **Ticker** — Gaza braces for a new storm after 103,000 tents were
  damaged; MI6 puts Russian troops killed in Ukraine at 600,000; Trump
  names Mike Waltz press secretary; the Strait of Hormuz stays shut;
  UNESCO honours henna; Gukesh draws game 8 of the world title match.

## How it is drawn

Three layers, all in `main.py`:

1. **Type** — a 5×7 bitmap face stored as rows of `#` and `.`, with a
   greedy word-wrap measured in pixels, so every headline is set to fit
   its column before a single pixel lands.
2. **Press** — a small RGB canvas with filled rectangles, stamped
   Bresenham lines, discs, an even-odd scanline polygon fill, and a
   nearest-neighbour blit that shrinks spot art drawn at design size
   into the panels. The PNG is encoded by hand (`zlib` + CRC chunks).
3. **The page** — masthead, red date band, lead story, four framed
   panels and a three-line ticker, composed from the `LEAD`, `PANELS`
   and `TICKER` story tables at the top of the composition section.

## Run it

```sh
mkdir -p out
MAKEFUN_OUTPUT_DIR=out python3 main.py   # writes out/entry.png
```

The drawing is fully deterministic — two runs write byte-identical
files (20,710 bytes, well under the 1 MiB gate).

## License

MIT — see [LICENSE](LICENSE).
