# Sentinel

A hologram robot for thinking through finance and technology decisions. Ask a question and Sentinel recalls what it already knows, researches it, argues for and against, and ends with a probability that is scored later against what really happened.

![Sentinel reasoning through an S&P 500 question](screenshots/L3.jpg)

## Try it

**[Open the live preview](https://folahanduh.github.io/sentinel/)**

Or run it yourself, then open http://localhost:8130:

```
python3 dev/serve.py
```

The preview shows the page, charts, 3D view, memory and self-testing, using a saved snapshot from 24 December 2026. Full analyses, web search and live prices only run in the private claude.ai version.

**Talk to him.** Tap Talk and speak. He answers in a deep voice, then listens again until you say "stop listening". Try "How is Palantir looking?" or "What have you been learning?" Here he answers only from his stored data. Your browser turns your speech into text, and some browsers, Chrome included, send the sound to their own speech service to do it.

There is also a [live talk page](https://folahanduh.github.io/sentinel/live/) with quicker answers. It only connects with a pass from the owner's private page.

## What it does

- **Reasoning you can check.** Eight lines of thought: Facts, Memory, History, For, Against, Risk, Gaps and Verdict. Figures come from stored data with sources.
- **A track record.** Every call is logged and scored. After 10 judged calls Sentinel corrects its own percentages.
- **3D projections.** 6,000 paths made by reshuffling real weekly moves. A range of outcomes, not a forecast.
- **A mind of its own.** Tests its own ideas on past prices, then checks them on data it has not seen.
- **A paper trading desk.** In the private version he trades perpetuals and holds stocks with made-up money, on Bitunix's real prices and with fees counted, and shows every trade on a live chart. It cannot place a real order.
- **A kill switch.** Shut down stops anything running by itself.

## What is in here

| Path | What it is |
|---|---|
| `app/` | The page itself. Edit this |
| `index.html` | Loads `app/` with the saved snapshot, for GitHub Pages |
| `live/` | The live talk page |
| `relay/` | The small connector that brings Bitunix and Hyperliquid prices into the private page. It cannot place an order |
| `data/` | Snapshot of the database and the raw market data |
| `docs/` | How the daily run works, and a design that is not built yet |
| `tests/` | Browser tests |
| `build/` | How the page was made, kept as a record |

To carry on in Claude Code, open this folder and say: **"Read CLAUDE.md and HISTORY.md, then show me the preview."**

## Not financial advice

Sentinel is a personal research project. It never says to buy, sell or bet. The trading desk uses paper money only. Market data came from Alpha Vantage, Bitunix, Hyperliquid, Crypto.com and Yahoo Finance and belongs to its owners.
