# The World In One Day - Friday 27 November 2026

[![make.fun · news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/leoether/news-image-20261127-v3/rank.svg)](https://make.fun/bounty/news-image-20261127/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/leoether/news-image-20261127-v3/reward.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)

A [make.fun](https://make.fun) entry for the bounty
**[Sum up 27 November's world news in one image](https://make.fun/bounty/news-image-20261127)**.

[![Competition badge](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127)
[![make.fun](https://make.fun/badge/makefun.svg)](https://make.fun)
[![Bounty](https://make.fun/badge/bounty-news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127)

`main.py` is a Python program (standard library only, no network, no
clock, no randomness) that draws a one-page world-news sheet and writes
it as a PNG. Run it twice and you get exactly the same bytes.

## What the picture shows

A newspaper-style front page for **Friday 27 November 2026** with:

- a dotted world map with a labelled marker for every region,
- a UTC timeline strip of the day,
- 28 story panels, each with a number badge, a region tag and a short
  headline, covering seven regions and politics, diplomacy, war,
  security, law, health, disasters, the economy, tech, science,
  culture and sport.

The day's stories include the EU budget summit ending without a deal,
Trump urging Putin to pull back in Europe, the IAEA bid for a
Zaporizhzhia ceasefire, Ebola in Congo passing 12,000 cases, a Cairo
fuel tanker fire killing at least 31, a Karachi building collapse,
China testing new Taiwan landing tactics, US clearance for SpaceX's
million-satellite plan, the scar on the asteroid NASA rammed,
Depardieu facing trial, and the Bills edging the Chiefs. Every story
happened or was first reported on 27 November 2026 and was checked
against wire reporting of that day before drawing.

## Run it

```sh
mkdir -p out
MAKEFUN_OUTPUT_DIR=out python3 main.py
# writes out/entry.png (1024x1024, about 28 KB)
```

Requires Python 3. The committed `entry.png` is the program's output.

## License

MIT - see [LICENSE](LICENSE).
