<div align="center">

# Kabbu Katavu (ಕಬ್ಬು ಕಟಾವು)

**A harvest plan for sugar mills: it tells every farm which day to cut, so the mill never waits for cane and cut cane never waits for the mill.**

TiE LEAP Hackathon, Mysuru 2026 · Problem 11 (Agritech) · one HTML file, no server, no sign-up, works offline · 8 tests

[**Open the live app**](https://incandescent-bienenstitch-3d1560.netlify.app) ·
[**Watch the 3-min demo**](https://github.com/TUSHARARORATA/kabbu-katavu/releases/download/v1.0/kabbu-katavu-demo.mp4) ·
[**Pitch deck (PDF)**](docs/Kabbu-Katavu-Pitch.pdf) ·
[**Results (JSON)**](docs/data/results.json)

<a href="https://github.com/TUSHARARORATA/kabbu-katavu/releases/download/v1.0/kabbu-katavu-demo.mp4">
  <img src="docs/img/video-poster.png" alt="Demo video: Kabbu Katavu plans a 120-farm season near Mandya and cuts waiting at the mill from 3.1 days to 0" width="820">
</a>

<sub>▶ Click the picture to play the demo video (captions in <a href="docs/video/kabbu-katavu-demo.vtt"><code>kabbu-katavu-demo.vtt</code></a>). Every screen in it is the real live app.</sub>

</div>

---

## Contents

1. [The problem](#1-the-problem)
2. [What Kabbu Katavu does](#2-what-kabbu-katavu-does)
3. [See it](#3-see-it)
4. [Try it in 60 seconds](#4-try-it-in-60-seconds)
5. [How it works](#5-how-it-works)
6. [Results on the sample season](#6-results-on-the-sample-season)
7. [Project layout](#7-project-layout)
8. [Honest limits and next steps](#8-honest-limits-and-next-steps)
9. [Sources and credits](#9-sources-and-credits)

---

## 1. The problem

Sugar mills in Mandya issue cane-cutting orders by **registration date and contractor availability, with limited data on actual crop maturity** (TiE LEAP problem brief). So on some days the crusher runs half empty, and on others cut cane waits at the gate in the sun, losing weight.

| | |
|---|---|
| **8 lakh t** | what Mysugar (Mandya), Karnataka's only state-owned sugar mill, can crush in a season ([The Hindu, May 2022](https://www.thehindu.com/news/national/karnataka/mysugar-can-crush-8-lakh-tonnes-of-cane/article65376216.ece)) |
| **~2 lakh t** | what it crushed in 2024-25, against a 2.5 lakh t target ([Nudi Karnataka, Nov 2024](https://nudikarnataka.com/2-01-lakh-tonnes-of-sugarcane-processed/)); it stopped in November while other mills kept crushing ([The Hindu, Jan 2025](https://www.thehindu.com/news/national/karnataka/minister-seeks-reasons-for-mysugar-failing-to-meet-crushing-target/article69155248.ece)) |
| **5 days** | farmers' cane sat "drying under the harsh sun" at the Mysugar gate in August 2024 ([The Hans India](https://www.thehansindia.com/karnataka/mysugar-factory-faces-backlash-amid-technical-issues-and-farmer-unrest-901408)) |
| **200–300 t** | cane reaching Mysugar "every other day" in Nov 2026, against a 2,500–3,000 t a day crusher, before it stopped again ([Times of India, 16 Nov 2026](https://timesofindia.indiatimes.com/city/mysuru/karnatakas-mysugar-halts-crushing-over-cane-and-labour-shortages-remaining-cane-to-be-procured-from-farmers-through-nearby-private-sugar-factories/articleshow/135896070.cms)) |
| **~25,000** | cane growers in Mandya and Mysuru districts (TiE LEAP problem brief) |

The state cane growers' association put it in one line: without a coordinated harvest calendar, cane "will have to wait for days outside the sugar factories, leading to a dip in recovery rate" ([The Hindu, Apr 2022](https://www.thehindu.com/news/national/karnataka/sugarcane-farmers-demand-digital-infrastructure/article65356830.ece)).

## 2. What Kabbu Katavu does

| Step | What happens |
|---|---|
| **Load the farm list** | Uses data a mill already has: farmer, village, variety, planting date, acres, yield per acre, distance. Paste it, open a CSV, or use the 120 built-in sample farms. Bad rows are caught with their line number. |
| **Find each farm's best window** | Early varieties ripen 10–12 months after planting, mid-late ones 12–14 months. |
| **Plan every day of the season** | Each day it takes the farms that are ripe (or within a set number of days of ripe), cuts the one whose window **closes soonest** first, breaks ties by **distance to the mill**, and stops at exactly what the **mill and crews can handle** that day. |
| **Compare with today** | Side-by-side cards: days cut cane waits at the mill, tonnes and rupees lost, cane cut after its window, unused mill capacity, season length. A chart shows the pile of cane waiting at the gate. |
| **Tell the farmer and the field staff** | Each farm gets its cutting day and a short message that fits one SMS on a basic phone. The whole plan downloads as a spreadsheet. |
| **Ask "what if?"** | Change the mill capacity, crew size, season start or early-cutting limit, and the plan redraws at once. |

## 3. See it

| Today vs with the plan | Cut cane waiting at the mill |
|---|---|
| [![Comparison cards](docs/img/kabbu-cards.png)](https://incandescent-bienenstitch-3d1560.netlify.app) | ![Chart of cane waiting at the mill](docs/img/kabbu-chart.png) |
| **Day one, farm by farm** | **One farm's window and cutting day** |
| ![Day one of the plan](docs/img/kabbu-day1.png) | ![Farm detail](docs/img/kabbu-farm.png) |

<p align="center"><img src="docs/img/plan.gif" alt="Animation: the live app's comparison cards and chart after pressing Make plan; waiting drops from 3.1 days to 0" width="760"></p>

## 4. Try it in 60 seconds

**No install:** open the [live app](https://incandescent-bienenstitch-3d1560.netlify.app) (or the same file on [GitHub Pages](https://tushararorata.github.io/kabbu-katavu/)) and press **Make plan**. Then set the mill capacity to 120 and press it again.

**On your machine** (any browser; Node.js 20+ only for the tests and scripts):

```bash
git clone https://github.com/TUSHARARORATA/kabbu-katavu.git
cd kabbu-katavu
open docs/index.html          # or: npm run serve, then http://localhost:8080
npm test                      # 8 tests, nothing to install
npm run results               # re-measure every number from the live app -> docs/data/results.json
```

**Your own farm list:** a CSV with the columns `name,village,variety,planted,acres,yield,km`, where `variety` is `early` or `mid` and `planted` is a date like `2025-10-12`.

## 5. How it works

```mermaid
flowchart LR
  list[Farm list<br/>CSV or sample] --> win[Best window per farm<br/>planted + 10-12 or 12-14 months]
  win --> day{Each day of the season}
  day --> ready[Farms ripe or within<br/>the early limit]
  ready --> sort[Window closes soonest first,<br/>then nearest to the mill]
  sort --> fill[Fill up to the smaller of<br/>mill and crew capacity]
  fill --> day
  fill --> out[Cutting day per farm,<br/>SMS text, spreadsheet]
  list --> today[Model of today:<br/>cut on first ripe day,<br/>first come first served]
  today --> cards[Comparison cards and chart]
  out --> cards
```

- **One HTML file.** About 470 lines of plain HTML, CSS and JavaScript. It loads nothing from the internet, needs no server or account, and keeps settings and the farm list in the browser (`localStorage`).
- **The plan never makes cut cane wait,** because it never cuts more in a day than the mill can crush that day.
- **The plan never cuts after a farm's window closes.** It may cut up to the early limit (15 days by default) before a window opens, to keep the crusher full; the mill chooses that limit.
- **"Today" is a simple model,** not a record: every farmer cuts on the first ripe day and the mill crushes first come, first served. Cut cane loses 1% of its weight for each day it waits (a setting).
- **Built with:** HTML, CSS and JavaScript (the app), the Node.js test runner (tests), python-pptx (deck), ffmpeg (GIF and thumbnail).

## 6. Results on the sample season

120 sample farms in 7 villages near Mandya, 15,289.2 t of cane, mill 150 t a day, crews 160 t a day, season from 1 Nov 2026. Every number below comes from running the live app's own code ([`docs/data/results.json`](docs/data/results.json), made by `npm run results`).

| Measure | Today's way | With the plan |
|---|---|---|
| Average days cut cane waits at the mill | 3.1 days | **0 days** |
| Cane weight lost while waiting | 467.1 t (₹16,58,102) | **0 t** |
| Cane cut after its best window | 0 t | **0 t** |
| Mill capacity left unused | 1,960.8 t | **10.8 t** |
| Season finished in | 115 days | **102 days** |

- **Peak pile today:** 1,524.6 t waiting at the gate on 1 Nov 2026, more than 10 days of crushing.
- **Day one with the plan:** Basavaraj N. (window closes 12 Dec) goes first with 89.7 t, then the nearer of two farms whose windows close on 13 Dec. The day stops at exactly 150 t.
- **Smaller mill (120 t a day):** today's way, cane waits 10.7 days and 1,643.5 t (₹58,34,595) is lost; the plan still keeps waiting at **0**.
- **No early cutting allowed (limit 0):** waiting and loss stay at **0**, but unused capacity goes back to 1,960.8 t. The shorter season comes from the early-cutting allowance.
- **Scale:** 25,080 farms (about the size of Mandya and Mysuru's grower base) are planned in under 0.1 s, checked by a test.

## 7. Project layout

| Path | What it is |
|---|---|
| `docs/index.html` | **The app.** The same file that runs on Netlify; GitHub Pages serves it from `docs/` |
| `docs/data/results.json` | Every number used in this README, the deck and the video |
| `docs/img/` | Real screenshots of the app, the GIF, the thumbnail and gallery images |
| `docs/video/` | The demo video and its captions |
| `docs/Kabbu-Katavu-Pitch.pptx`, `.pdf` | The 13-slide pitch deck |
| `scripts/make-results.mjs` | Runs the app's own planning code (live URL or local file) and saves the results |
| `scripts/make-deck.py` | Builds the deck from `results.json` and the screenshots |
| `scripts/make-media.sh` | Makes the GIF, thumbnail and gallery images |
| `tests/` | 8 tests that load the app file and check its promises |

## 8. Honest limits and next steps

- **Sample data.** The 120 farms are made up (the same every time). The numbers show how the plan behaves, not what Mysugar would save.
- **"Today" is a model.** Real mills don't cut every farm on its first ripe day; the model makes the comparison fair and repeatable.
- **Ripeness comes from the planting date and variety,** not a field test, so some farms may be ripe earlier or later.
- **Waiting in the field is not priced.** The plan keeps every farm inside its window, but doesn't put a cost on a few days' wait within it.
- **English only** for now, and the cane office copies the farmer message; it isn't sent automatically.

Next: Kannada messages, sending the SMS directly, a sugar-meter (Brix) reading to adjust each window, replanning when rain or a breakdown stops cutting, and a pilot with one mill's real farm list.

## 9. Sources and credits

- **Problem:** TiE LEAP Hackathon Mysuru 2026, Problem 11, "Sugarcane harvesting schedules do not match what mills need", plus the news reports linked in [section 1](#1-the-problem).
- **The app** (`docs/index.html`) was typed by Tushar Arora. The helper scripts, tests and documents were written with help from Cursor, an AI coding assistant.
- **Deck:** built with [python-pptx](https://github.com/scanny/python-pptx) (MIT). **Media:** [ffmpeg](https://ffmpeg.org).

---

<sub>MIT licence · built by Tushar Arora for the TiE LEAP Hackathon, Mysuru 2026</sub>
