# Sentinel: handover for Claude Code

Sentinel is Dzejs's digital robot for **finance and technology decisions**. This folder holds everything made in the claude.ai chat of 24 December 2026: the live page, its database, the market data, the build steps, the tests and the pictures. Read this file first, then `HISTORY.md` for what he asked for and in what order.

## Where things are

| Path | What it is |
|---|---|
| `app/` | **The source of truth.** The exact files of the live page: `index.html` (interface and logic), `robot.js` (hologram, brain, wisp), `body.json` (his 3D body), `core.json` (155 pieces of starting knowledge) |
| `app.capabilities.json` | What the live page is allowed to use |
| `data/db/` | Export of the live database: calls, memory, assets, mind (his own thoughts), lab (his own tests), docs |
| `data/market/` | Raw market data pulled for PLTR, SPY and BTC |
| `docs/BLUEPRINT.md` | Design for the self-evolving engine. **Not built, and not yet approved** |
| `docs/DAILY-THINKING.md` | The daily unattended run. **Scheduled on 24 December 2026 at his request**, as "Sentinel daily thinking", 5:38am UK time |
| `dev/serve.py` | Local preview with the exported data: `python3 dev/serve.py` |
| `tests/` | Browser tests. The full one is `t11.py`, with `t10.py` for talk, files and documents, `t12.py` for the voice on the public page, and `t13.py` for Cillian inside Claude and `t14.py` for a whole conversation on one press (both use `standin.py` and need ffmpeg) |
| `build/` | How the page was built, in order: `gen.py` (body), then `p4, p6, p7, p8, p9, p10, p11`. Kept as a record |
| `index.html`, `.nojekyll` | GitHub Pages entry: loads `app/` with the `data/db/` snapshot, like `dev/serve.py` does |
| `screenshots/` | Test pictures |
| `references/` | The images he gave as inspiration. Film stills owned by others, so git ignores them: never commit them to this repo |

From now on edit `app/` directly. Do not rerun the `build/` scripts: they overwrite `app/`.

## The live page

- Artifact: https://claude.ai/artifact/CYdAeN1jsNUBVsFmibD4NS (private to him), slug `5d7eded1-f4c8-488c-acc1-9e9221fbd8e7`, version `1798142380-541f` after one press opens the whole conversation. The public site is still on the version before it.
- To update it you need the claude-artifacts tools on his account. Fetch the live version first, declare any new capability before publishing code that uses it, then publish the changed files. Without those tools, edit and test here and say it has not gone live.
- The database keeps changing on the live page. `data/db/` is a snapshot, so never write it back over live data without asking.
- Full analyses, web search and live prices run **only inside the artifact**. The local preview and the public site show the page, charts, 3D view, memory and self-testing. There Talk answers from stored data (`fromStore`) and says so.
- Voice: the microphone starts a hands-free conversation. On the public site he speaks with the browser's own speech (`PITCH`, `PACE`), because it can be pitched down, over a quiet hum. Claude's `tts` cannot go deep and its sound cannot be changed, so it is the last resort. Inside the artifact the browser's microphone is blocked, so his ears are Claude's `dictation`. Original voice: never imitate a film character.
- One press, whole conversation: `dictation` can only be opened by a press, so never call `dic.stop()` between turns (doing so was why he had to press Talk every time). It stays open while he thinks and speaks. `settled()` waits a quarter to half a second for the rest of a sentence, `send()` joins what is added while he is still thinking, and `hearing()` stops him when you talk over him. It hears him too, so `others()` removes his own words by word order; with his real deep voice through a real recogniser, 2 of 87 snippets got past it, both at very poor sound. He closes the microphone after five quiet minutes.
- One button: `#mic` and `#quick` share a place, and `face()` shows one of them. Empty box: "Talk" (Stop while he listens, Interrupt while he thinks or speaks). Something typed: "Ask". He found a separate Talk button and microphone confusing, so do not split them again. The view is called Chat, though the code still says `talk`.
- Cillian: inside the artifact he speaks as Cillian, a stock ElevenLabs voice he chose on 24 December 2026 ("2. deep.mp3"), through his own `Elevenlabs MCP` connector. The page may not download sound, so `record()` asks for a line, `PACK` has ElevenLabs' sandbox shrink it and return it as text (it keeps only the last 8,000 characters of each output), `unpack()` rebuilds it and `deepen()` lowers it. It cannot work on the public site: a static page cannot hide a key.
- Delay: he called the first version a "massive delay", because it waited for the whole answer. `reply()` now takes the answer while Claude writes it and speaks sentence by sentence. Each piece needs about 4 seconds at best, so do not go back to whole answers. Until then a ready-made line answers at once, and one more follows if the wait is long.
- Refusals: the free plan's queue sometimes turns a line away ("busy", nothing charged). He asks once more for that line only; if it is refused again, or over 9 seconds late, the other voice says that one sentence. Two misses in a row and he leaves ElevenLabs alone for a minute or more. Before 24 December 2026 one refusal cost him Cillian for the whole answer. Any other failed line is never asked for twice, because it may have been charged.
- `voice/` in the database holds his five short lines ("I am listening.", "One moment." and so on), put there on 24 December 2026, and `voice/times`, the last 20 delays in milliseconds: `words` first sentence written, `sound` first heard, `hold` short line heard, `missed`, `lost`, `why` and `gave` for what went wrong. None of his words are kept. Read it before guessing about speed.
- Truly instant Cillian needs ElevenLabs' live agent service, which this page's security rules block and the public site allows. A locked agent for it, "Sentinel live voice" (`look_up` tool, one conversation at a time, 30 a day, no recordings), is in his ElevenLabs account. It is **not connected to anything and never tested by voice**: this container cannot open live connections. The free plan has about 15 minutes of live talk a month. Ask before unlocking it or using it on the public site, and never commit its id.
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
- Never tell him to buy, sell or bet, or how much. No live trading, wallets or exchange keys.
- Numbers come from stored data, never typed by the model. Unsourced figures are dropped or marked.
- Never store passwords, keys, account, card or ID numbers, health details or other private people's details.
- Shut down writes `killed: true` to `mind/state`. Anything that runs by itself must read that first and stop.
- He asked about the "dangerously skip permissions" flag. If the engine is ever built, use it only inside an isolated container with no keys or personal files.

## Data shapes

- `assets/<SYM>`: `{sym, at, j}` where `j` is a JSON string: `{sym,name,kind,at,fAt,series:[{n,u,f,off,pts:[{d,v,ok,x,u}]}],news:[{t,why,d,s,w,u,seen}],px:{src,d,w,at,wAt},trips,docs}`. `px.w` must be split-adjusted.
- `calls/<id>`: `{q, claim, p, raw, by, at, out: null|0|1, m, self, auto:{sym,op,v,on}}`. `m` is the whole analysis as a string.
- `memory/<id>`: `{t, at, q, u, ut, kind}`; `kind: "self"` came from his own research.
- `mind/state`: `{at, killed, empty}`; `mind/j<date>`: `{at,q,why,found,conf,changed,next,src}`.
- `lab/<SYM>`: `{sym,key,at,r}`; `r` is a JSON string of tests, `ok: 1` means it held up on unseen data.

## Facts worth knowing

- Alpha Vantage free key: 25 requests a day, 1 a second. News sentiment and adjusted daily prices need a paid plan, so news comes from web search with links.
- Crypto.com returns 50 daily candles, as text with a sentence before the JSON.
- Claude calls inside an artifact cannot mix page tools with web search in one call; `find_documents` makes its own search call instead.
- Websites' images cannot load inside the artifact, so sources open as links.

## Not done

- Talk's new tools have been tested with real market data and a stand-in Claude, not yet confirmed live.
- The daily run was saved without its market data connectors (Alpha Vantage, Crypto.com). Until he adds them in the task's settings, it uses public price data and the web.
- The voice is live in both places. He tried it on 24 December 2026 and said it works, without saying which device or which of the two versions, so the other is still only tested with a stand-in microphone and speaker.
- Cillian spoke two real answers in the live page on 24 December 2026, slowly. At 19:22 that day one refused line lost him Cillian for a whole answer; the version that fixes this, and keeps the microphone open, has been tested only with stand-ins. How he reads prices aloud has not been checked by ear.
- The self-evolving engine in `docs/BLUEPRINT.md` (needs his yes).

## Check your work

```
python3 dev/serve.py                       # look at it: http://localhost:8130
pip install playwright && playwright install chromium
cd tests && python3 t11.py                 # about 6 minutes, 3 screen sizes
```
