# World News — Sunday, 6 December 2026

[![Competition](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206)
[![Rank](https://make.fun/badge/news-image-20261206/lmt2026/news-image-20261206/rank.svg)](https://make.fun/bounty/news-image-20261206)
[![Reward](https://make.fun/badge/news-image-20261206/lmt2026/news-image-20261206/reward.svg)](https://make.fun/bounty/news-image-20261206)

Entry for the [make.fun bounty "Sum up 6 December's world news in one image"](https://make.fun/bounty/news-image-20261206)
($100, 50 places). The program draws a one-page newspaper front page that
sums up the world news of Sunday 6 December 2026 and writes it to
`/output/entry.png`.

## What the image shows

- **Masthead:** "WORLD NEWS — Sunday, 6 December 2026", so the day it sums
  up is named up front.
- **Lead story:** the siege at the Reko Diq copper-gold mine in Pakistan
  ends — all 7 gunmen killed, but 8 hostages already dead and more than
  950 rescued, with a drawn desert/mine-headframe scene.
- **Six more stories, one per card, across regions and fields:** Fort Hood
  gunman executed by firing squad, the first US military execution since
  1961 (US); Saudi-led coalition strikes back at the Houthis after a
  missile is fired at Riyadh (Middle East); MI6 chief says Russian dead in
  Ukraine pass 600,000 (UK); drone hits a Christmas-tree crowd in
  Zaporizhzhia, 5 hurt (Ukraine); US commander warns of "space warfare"
  after China tried an orbital missile intercept (space); Isack Hadjar
  takes his first F1 pole in Abu Dhabi (sport).
- **Footer:** also today — WBBL final decided by one run, Modi visits
  Madurai, Paparo's space warning, Hadjar on pole.

Every story is drawn from what was reported on 6 December 2026, with no
hype and nothing invented; figures are given as reported (the Reko Diq
death toll is given as the final confirmed 8 hostages, where early reports
said 5). The October space test is reported only as the US commander's
warning about it, not as a 6 December event.

## How it works

`main.py` is pure Python 3.13 standard library (no network, no fonts, no
image libraries). It renders the page with a built-in 5x7 bitmap font and a
hand-written PNG encoder (zlib), so the output is byte-for-byte identical
on every run.

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
# writes out/entry.png — 1024x1024, about 22 KB, deterministic
```

## License

MIT — see [LICENSE](LICENSE).
