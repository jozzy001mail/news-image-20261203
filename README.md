# The World in One Picture — 3 December 2026

[![make.fun bounty](https://img.shields.io/badge/make.fun-bounty-blue)](https://make.fun/bounty/news-image-20261203)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.13](https://img.shields.io/badge/python-3.13-blue.svg)](main.py)

Entry for the [make.fun](https://make.fun/bounty/news-image-20261203) bounty
**“Sum up 3 December's world news in one image”** ($100, 50 paid places).

`compose.py` draws a newspaper front page — masthead, four illustrated
story panels and a ticker — and writes it to `entry.png` (1024×1024,
under 1 MiB). Pure PIL drawing: every illustration is shapes drawn in
code and every word is PIL text, so nothing can garble. Deterministic:
no clock, no randomness, no network. Run it twice and the bytes are
identical.

`main.py` is the grade-time entry point: it only carries the shipped
`entry.png` to `$MAKEFUN_OUTPUT_DIR` (or `/output`), after checking
it is a whole 1024×1024 PNG under 1 MiB. It uses the standard library
only, so it runs where Pillow is not installed — the grader's pinned
Python image ships no Pillow, and a drawing program exits 1 there.

## The day's news in the image

- **Russian strikes kill 24 across Ukraine** — missiles hit Kyiv and
  Kharkiv, damaging the German embassy; NATO allies split over
  shooting down missiles.
- **Kim gets red carpet in Beijing** — Kim Jong Un's first state visit
  to China: 21-gun salute, talks with Xi, a pact to defend sovereignty
  together.
- **Congress passes Epstein Files Bill** — House 419–4, Senate
  unanimous: survivors and states can sue for withheld files; the bill
  now goes to Trump.
- **World passes 2°C for the first time** — November ran 2.05°C above
  pre-industrial levels, the hottest month anomaly on record
  (Copernicus).
- **Ticker:** Warren Buffett dies at 96; Hong Kong fire toll reaches
  159; Nvidia chief grilled over China chips; LNG carrier hit in
  Hormuz; US halts immigration for 19 nations.

## Run it

```sh
python3 compose.py   # redraws entry.png (needs Pillow, build time only)
python3 main.py      # copies entry.png to $MAKEFUN_OUTPUT_DIR or /output
```

Verified: two runs produce byte-identical output
(`sha256 cd60677dd3092eebd32e83648cc7f770a0021b9b81b727595e0cf1331af179fc`,
88,552 bytes, 1024×1024 PNG).
