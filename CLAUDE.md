# Sentinel: handover for Claude Code

Sentinel is Dzejs's digital robot for **finance and technology decisions**. This folder holds everything made in the claude.ai chat of 24 December 2026: the live page, its database, the market data, the build steps, the tests and the pictures. Read this file first, then `HISTORY.md` for what he asked for and in what order.

## Where things are

| Path | What it is |
|---|---|
| `app/` | **The source of truth.** The exact files of the live page: `index.html` (interface and logic), `robot.js` (hologram, brain, wisp), `desk.js` (the rules of the paper trading desk), `logos.js` (the logos of the coins and the two stocks, with where each came from), `body.json` (his 3D body), `core.json` (155 pieces of starting knowledge) |
| `live/` | **The live talk page** on the public site: `index.html`, `talk.js` (his pass, the open line, the microphone) and `sound.js` (the two sound workers: `ear` and `mouth`) |
| `relay/` | **Sentinel prices**, his own connector: `perps.js` reads Bitunix and Hyperliquid, `api/mcp.js` is the connector (one tool, `get_candles`), `README.md` is how to put it on Vercel and add it to Claude. No key, no orders |
| `load.js` | Loads `app/` with the snapshot. Shared by the public page and the live talk page |
| `app.capabilities.json` | What the live page is allowed to use |
| `data/db/` | Export of the live database: calls, memory, assets, mind (his own thoughts), lab (his own tests), docs |
| `data/market/` | Raw market data pulled for PLTR, SPY and BTC |
| `docs/BLUEPRINT.md` | Design for the self-evolving engine. **Not built, and not yet approved** |
| `docs/DAILY-THINKING.md` | The daily unattended run. **Scheduled on 24 December 2026 at his request**, as "Sentinel daily thinking", 5:38am UK time |
| `dev/desk-run.js` | One working session of the paper desk from the command line: the daily run uses it |
| `dev/desk-history.js` | Tests a kind of setup on past prices, chosen on older months and judged on later ones. `dev/desk-prices.js` downloads the prices for it |
| `dev/serve.py` | Local preview with the exported data: `python3 dev/serve.py` |
| `tests/` | Browser tests. The full one is `t11.py`, with `t10.py` for talk, files and documents, `t12.py` for the voice on the public page, `t13.py` for Cillian inside Claude, `t14.py` for a whole conversation on one press, `t15.py [width] [part 1, 2 or 3]` for live talk, and `t16.py` for the opening screen and the trading desk (these four use `standin.py` and need ffmpeg). `node --test tests/desk.test.js tests/relay.test.js` checks the desk's rules and the connector. `t16.py 1` and `t16.py 2` are its two halves, to run side by side |
| `build/` | How the page was built, in order: `gen.py` (body), then `p4, p6, p7, p8, p9, p10, p11`. Kept as a record |
| `index.html`, `.nojekyll` | GitHub Pages entry: loads `app/` with the `data/db/` snapshot through `load.js`, like `dev/serve.py` does |
| `screenshots/` | Test pictures |
| `references/` | The images he gave as inspiration. Film stills owned by others, so git ignores them: never commit them to this repo |

From now on edit `app/` directly. Do not rerun the `build/` scripts: they overwrite `app/`.

## The live page

- Artifact: https://claude.ai/artifact/CYdAeN1jsNUBVsFmibD4NS (private to him), slug `5d7eded1-f4c8-488c-acc1-9e9221fbd8e7`, version `1798308351-3759` with the opening screen, the trading desk, Bitunix prices, his own dropdowns and the logos. The public site has the same code.
- To update it you need the claude-artifacts tools on his account. Fetch the live version first, declare any new capability before publishing code that uses it, then publish the changed files. Without those tools, edit and test here and say it has not gone live.
- The database keeps changing on the live page. `data/db/` is a snapshot, so never write it back over live data without asking.
- Full analyses, web search and live prices run **only inside the artifact**. The local preview and the public site show the page, charts, 3D view, memory and self-testing. There Talk answers from stored data (`fromStore`) and says so. Live talk is the one exception: see below.
- Voice: the microphone starts a hands-free conversation. On the public site he speaks with the browser's own speech (`PITCH`, `PACE`), because it can be pitched down, over a quiet hum. Claude's `tts` cannot go deep and its sound cannot be changed, so it is the last resort. Inside the artifact the browser's microphone is blocked, so his ears are Claude's `dictation`. Original voice: never imitate a film character.
- One press, whole conversation: `dictation` can only be opened by a press, so never call `dic.stop()` between turns (doing so was why he had to press Talk every time). It stays open while he thinks and speaks. `settled()` waits a quarter to half a second for the rest of a sentence, `send()` joins what is added while he is still thinking, and `hearing()` stops him when you talk over him. It hears him too, so `others()` removes his own words by word order; with his real deep voice through a real recogniser, 2 of 87 snippets got past it, both at very poor sound. He closes the microphone after five quiet minutes.
- One button: `#mic` and `#quick` share a place, and `face()` shows one of them. Empty box: "Talk" (Stop while he listens, Interrupt while he thinks or speaks). Something typed: "Ask". He found a separate Talk button and microphone confusing, so do not split them again. The view is called Chat, though the code still says `talk`.
- Cillian: inside the artifact he speaks as Cillian, a stock ElevenLabs voice he chose on 24 December 2026 ("2. deep.mp3"), through his own `Elevenlabs MCP` connector. The page may not download sound, so `record()` asks for a line, `PACK` has ElevenLabs' sandbox shrink it and return it as text (it keeps only the last 8,000 characters of each output), `unpack()` rebuilds it and `deepen()` lowers it. It cannot work on the public site: a static page cannot hide a key.
- Delay: he called the first version a "massive delay", because it waited for the whole answer. `reply()` now takes the answer while Claude writes it and speaks sentence by sentence. Each piece needs about 4 seconds at best, so do not go back to whole answers. Until then a ready-made line answers at once, and one more follows if the wait is long.
- Refusals: the free plan's queue sometimes turns a line away ("busy", nothing charged). He asks once more for that line only; if it is refused again, or over 9 seconds late, the other voice says that one sentence. Two misses in a row and he leaves ElevenLabs alone for a minute or more. Before 24 December 2026 one refusal cost him Cillian for the whole answer. Any other failed line is never asked for twice, because it may have been charged.
- `voice/` in the database holds his five short lines ("I am listening.", "One moment." and so on), put there on 24 December 2026, and `voice/times`, the last 20 delays in milliseconds: `words` first sentence written, `sound` first heard, `hold` short line heard, `missed`, `lost`, `why` and `gave` for what went wrong. None of his words are kept. Read it before guessing about speed.
- **Live talk** (25 December 2026, he said "build the live talk page"): the quick way to talk to Cillian. ElevenLabs' live agent service hears, thinks and speaks over one open line. The private page's security rules block that line, so it runs on the public site at `/live/`. In private Chat he presses "Live talk", then "Open live talk".
  - The pass: `getPass()` asks his ElevenLabs connector for a signed address (`agents_get_signed_url`) and puts it, with the latest prices only, after the `#` in the link, which browsers never send to the site. `readPass()` takes it out of the address bar at once. It can start calls for 15 minutes; a call already open carries on. Treat it as a password: never commit or log one.
  - The agent, "Sentinel live voice", stays **locked** (sign-in needed): one call at a time, 30 a day, 10 minutes each, ends after a quiet minute, no recordings, transcripts kept 7 days. Never unlock it without asking, and never commit its id. The id is in the private database at `voice/live`; `live/index.html` holds only its SHA-256 fingerprint, so if the agent is replaced, change both.
  - What he knows there: the snapshot plus the prices in the pass. The agent must call `look_up`, which `fromStore()` answers, and `trace()` checks its figures. No web search and no full analyses.
  - Its words are ElevenLabs' and its deep sound is ours: `mouth` is `deepen()` done as the sound streams in (98 to 100% the same wave on 14 recordings).
  - If the line is refused, `noLine()` says why and the browser's own voice takes over. The free plan has about 15 minutes of live talk a month; the clock in the button shows the time used.
  - Three tests for the agent are in his ElevenLabs account: looks a price up first, never says buy or sell, uses only the figures it was given. Run them after changing its words.
- **Opening screen** (25 December 2026): Chat is open from the start and shows his latest finding, the desk, his open predictions and his next question. The first message replaces it.
- **Trading desk** (25 December 2026): the Trading view, private page only. The button stays hidden until `desk/state` exists, so the public site never shows it.
  - `desk.js` holds every rule and touches no network. It decides on finished candles only, in time order, so the page and the daily run get the same result from the same prices and a candle is never counted twice. If a candle touches both stop and target, the stop counts. Fees, slippage and funding are included.
  - Half a percent of the balance is at risk on each trade, at most 8 at once. Perpetuals can be scalps, day trades or swings. Stocks are long-term holdings only, looked at once a week and bought at the next real close.
  - A setup is rested after 100 trades that lost money and returns after 100 good ones without money. On older prices, judging after 20 or 50 mostly measured luck.
  - **Prices are Bitunix's** (25 December 2026: "can easily replace with bitunix api and actual perpetual sites API's. not crypto.com or major companies."). The daily run reads them directly and leaves a coin alone if Hyperliquid's last hourly close is more than 2% away. The open page may only use connectors and Bitunix has none, so it reads them through `Sentinel prices` (`relay/`), which Dzejs put on Vercel and added to Claude the same day. If it is ever missing, the page shows the stored Bitunix candles with their time and says how to connect. Do not put Crypto.com back for the desk, and never mix two exchanges in one series: stored candles carry `src`, and the page ignores any other.
  - **Dropdowns** (25 December 2026: "its just a classic dropdown and doesnt fit with the website"): never use a plain `<select>`. `pick()` makes the site's own, used for the coin (real logos, live prices) and in Tripwires. The browsers' new way of styling a `<select>` was left out on purpose: Firefox and older iPhones still show the plain one. The list shows a price only if it is under 90 seconds old. A coin without a logo in `logos.js` shows its ticker.
  - **Logos** (26 December 2026, he said "Add logos there too"): `logo()` also draws them on open trades, the portfolio and closed trades. If a coin or stock is added to the desk, add its real logo to `logos.js`. `PERP` and `CASH` are plain marks, not anyone's logo.
  - The daily run catches up on everything since the page was last open. The page saves `desk/state` only when something in it changed: saving it every minute made the daily run's own save fail. The report he speaks (`dkReport`) is put together from stored numbers, not written by a model.
  - **The 90% goal** is shown beside profit per trade on purpose. Settings tuned to win 90% or more lost money in 7 of 8 tests on past prices: one loss wipes out about 20 wins. Never reach it by shrinking targets or widening stops.
  - **No proven edge.** Replays of nearly the same settings ended anywhere from a fifth down to a third up. Say so when asked how good he is.
  - **Real money is locked** and there is no code behind the switch. It needs a paper record (100 trades over three months, up after fees), a connection that can place orders (`relay/` only reads prices; Bitunix takes orders by API, but the key would have to live on a server of his, never in the page, the repo or a chat), a check of the local rules, and Dzejs's clear yes with a maximum loss. In the UK, firms may not sell crypto derivatives to ordinary customers.
  - **Private, never in this repo or `data/db/`:** the notes the setups came from, the setups and their numbers, and everything in `desk`, `trades` and `candles`.
- ElevenLabs credits: the free plan gives 10,000 a month. A line costs about half a credit a character, plus 2 to 4 for each sandbox call, so a usual 400-character answer costs about 210. He stops at about 660 characters, and repeats come from memory. On any failure he says why. The free plan is for non-commercial use and asks for attribution.

## Rules he set

1. **Always show him what it will look like before giving prompts or anything to paste.**
2. **It is for real decisions. Never show fake data.** Test data must say TEST and never reach `app/` or the live database.
3. Hologram version only. No pupils. Calm, minimal interface; he called the earlier one tacky.
4. Each part of the brain is a real line of thinking: Facts, Memory, History, For, Against, Risk, Gaps, Verdict.
5. The brain shows whenever he thinks. Red means bearish news, blue means bullish.
6. Pressing a For, Against or Risk point opens the 3D projection, charts, facts and sources.
7. He should keep learning without being asked, inside his own box, with a kill switch.

## Limits Claude keeps

- An original character. Do not copy Ultron, Marvel's Sentinels or any other owned design.
- Never tell him to buy, sell or bet, or how much. The trading desk uses paper money only: no live trading, wallets or exchange keys.
- Numbers come from stored data, never typed by the model. Unsourced figures are dropped or marked.
- Never store passwords, keys, account, card or ID numbers, health details or other private people's details.
- Shut down writes `killed: true` to `mind/state`. Anything that runs by itself must read that first and stop.
- He asked about the "dangerously skip permissions" flag. If the engine is ever built, use it only inside an isolated container with no keys or personal files.

## Data shapes

- `assets/<SYM>`: `{sym, at, j}` where `j` is a JSON string: `{sym,name,kind,at,fAt,series:[{n,u,f,off,pts:[{d,v,ok,x,u}]}],news:[{t,why,d,s,w,u,seen}],px:{src,d,w,at,wAt},trips,docs}`. `px.w` must be split-adjusted.
- `calls/<id>`: `{q, claim, p, raw, by, at, out: null|0|1, m, self, auto:{sym,op,v,on}}`. `m` is the whole analysis as a string.
- `memory/<id>`: `{t, at, q, u, ut, kind}`; `kind: "self"` came from his own research and `kind: "vault"` from Dzejs's own notes.
- `mind/state`: `{at, killed, empty}`; `mind/j<date>`: `{at,q,why,found,conf,changed,next,src}`.
- `desk/setups`: `{L:[{id,name,kind,say,type,tf,x,n,target,stop,hold,coins,mode,past}],stocks,from,to,ninety}`; `desk/state`: the whole account, as `Desk.fresh()` makes it; `trades/<id>`: one closed trade; `candles/<SYM>`: `{sym,src,at,j}`, where `j` holds up to 300 candles for each time frame, or `w` and `d` closes for a stock.
- `lab/<SYM>`: `{sym,key,at,r}`; `r` is a JSON string of tests, `ok: 1` means it held up on unseen data.

## Facts worth knowing

- Alpha Vantage free key: 25 requests a day, 1 a second. News sentiment and adjusted daily prices need a paid plan, so news comes from web search with links.
- Bitunix's public candles need no key: at most 200 an answer, newest first, finished ones only, each one opening at the last one's close, so an open can sit just outside its own high and low (keep it as it is). PEPE, SHIB, BONK and FLOKI are listed by the thousand (`1000PEPEUSDT`). `tickers` gives the live price in `lastPrice`. No web page can call it directly.
- Hyperliquid needs no key either, includes the candle still forming, and keeps the last 5,000. Its coins by the thousand start with `k` (`kPEPE`).
- Coin questions in Chat use Hyperliquid's daily prices through `Sentinel prices`. Crypto.com is asked only while that is not connected: it returns 50 daily candles, as text with a sentence before the JSON.
- Claude calls inside an artifact cannot mix page tools with web search in one call; `find_documents` makes its own search call instead.
- Websites' images cannot load inside the artifact, so sources open as links.

## Not done

- Talk's new tools have been tested with real market data and a stand-in Claude, not yet confirmed live.
- The daily run was saved without its Alpha Vantage connector. Until he adds it in the task's settings, it uses public price data and the web.
- The voice is live in both places. He tried it on 24 December 2026 and said it works, without saying which device or which of the two versions, so the other is still only tested with a stand-in microphone and speaker.
- Cillian spoke two real answers in the live page on 24 December 2026, slowly. At 19:22 that day one refused line lost him Cillian for a whole answer; the version that fixes this, and keeps the microphone open, has been tested only with stand-ins. How he reads prices aloud has not been checked by ear.
- Live talk has been tested only against a stand-in service (`t15.py`): this container cannot open live connections. Not known until he tries it: whether Cillian, a library voice, is allowed in live calls on the free plan, how it sounds on a real phone, and whether claude.ai keeps the `#` part of the link.
- On 25 December 2026 the desk ran for real in both places: the page got its own prices (then still from Crypto.com), and an unattended run caught up and saved. Not yet seen, because no setup has come up: a live trade opening, closing and teaching him something.
- A note sent along with a manual start of the daily run is read only after the run has finished, so it cannot shorten the run.
- The self-evolving engine in `docs/BLUEPRINT.md` (needs his yes).

## Check your work

```
python3 dev/serve.py                       # look at it: http://localhost:8130
pip install playwright && playwright install chromium
cd tests && python3 t11.py                 # about 6 minutes, 3 screen sizes
```
