# news-image-20261203

[![make.fun](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/Lightbeteceh/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/Lightbeteceh/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203)

Sum up Thursday 3 December 2026's world news in one image.

`main.py` draws a 1024×1024 newspaper page from `stories.json` — three
illustrated lead stories, ten briefs, and twenty-five more on the wires —
and writes it to `entry.png`. It uses only the standard library plus
Pillow to draw; if drawing is unavailable it falls back to copying the
committed render. The program runs with no network and is deterministic:
two runs write identical bytes.

## Run

```sh
python3 main.py
```

The image is written to `$MAKEFUN_OUTPUT_DIR`, else `/output`, else the
folder holding `main.py`.

## Stories

38 stories, all first reported on 3 December 2026 or in the hours before
it: Kim Jong Un wraps up his first state visit to China, Russian strikes
kill 19 across Ukraine, and 224 die as a migrant boat capsizes off
Mauritania. See `stories.json` for the full list.

## License

MIT — see `LICENSE`.
