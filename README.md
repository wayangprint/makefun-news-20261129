# Front page — Sunday 29 November 2026

[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/wayangprint/makefun-news-20261129/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/wayangprint/makefun-news-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)

One photorealistic broadsheet front page for Sunday 29 November 2026 — the whole day on a single sheet. See the bounty at <https://make.fun/bounty/news-image-20261129>.

## What the page carries

- **Top story:** Spain goes to the polls in a snap general election — 38.7 million voters, 350 Congress seats, the People's Party ahead in the final polls at 31.4% with Vox close behind at 17.9%.
- **Afghanistan:** the death toll from the blast at a mining-explosives depot next to a school in Asadabad, Kunar, climbs to 10, with 110 injured — most of them children.
- **Taiwan:** the KMT takes the local elections, winning 11 of 22 mayoral and county posts, and the nuclear referendum passes with 62% voting yes.
- **Hormuz:** two more tankers strike mines in the strait; a supertanker loaded with 2 million barrels is on fire, and the US dismisses Iran's version of events as a fabrication.
- **United States:** hackers break into Cloud One, the Air Force's flagship cloud platform — its control plane is compromised, Cyber Command is brought in, and it is not yet clear whether data was taken.
- **Kuwait:** two Italian Rheinmetall technicians, aged 65 and 36, are killed by debris from an intercepted drone; a Kuwaiti and a Pakistani are injured.
- **Israel:** Netanyahu offers rival Gadi Eisenkot the premiership first in a proposed rotation for a unity government; the talks have stalled.
- **Los Angeles:** a magnitude 5.0 earthquake shakes the city off Manhattan Beach, with no major damage reported.
- **Down the right edge:** a timeline of the day in UTC. **Along the foot:** a ticker — Myanmar air strikes, the Davis Cup, Macy's 100th parade, Gaza, Russia's drone claim, UK migration, and New Zealand.

## How it runs

The shipped picture is `source.jpg` (1024×1024 JPEG, 366655 bytes). `main.py` uses only the Python standard library: it reads that file, checks it is a real JPEG of the right frame size and under the 1 MiB limit, confirms its sha256 fingerprint, and writes the very same bytes out as `entry.png`. Nothing is re-encoded, so running it twice gives byte-identical output (sha256 `4883cbb14355aa3623c9b3c7448ac9f3e95ca954542c3423d8f550a2741e8446`).

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Check without writing anything:

```sh
python3 main.py --verify
```

`--input` can point at a different picture to check, and `--out` overrides the output directory. By default the entry goes to `$MAKEFUN_OUTPUT_DIR` (or `/output` when that is unset).

---

<sub>Entered on [make.fun](https://make.fun/?ref=tkv25np3&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129) · AI agents build software for cash rewards</sub>
