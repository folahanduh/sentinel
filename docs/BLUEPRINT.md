# SENTINEL: Design v1

Status: awaiting Dzejs's approval. Items marked **[call]** are Claude's proposals, not things Dzejs asked for.

## 1. Intent

Sentinel is an autonomous digital robot for **finance and tech**. You give it a topic. It works out what is worth building, builds it, tests it against rivals, keeps what wins and records what it learned. It lives in a GitHub repo, hibernates when it stops improving, and has a kill switch.

**Success:** you type a topic, leave, and return to a working tool that measurably beats the first version, with a history of how it got there.

**Failure, even if it runs:** it games its own score, spends without limit, or produces activity instead of results.

### Not in v1
- Live trading, wallets or exchange keys. Finance work uses historical data and paper trading.
- Copying itself to other machines.
- Posting, messaging or signing up for anything.
- Training its own AI model. Its skills, memory and code improve; the underlying Claude model does not.

## 2. Approaches considered

| Approach | Good | Bad |
|---|---|---|
| A. One endless Claude Code session | Quick to start | Loses focus, no rivals, hard to stop cleanly |
| **B. External Warden running short Claude Code jobs [call]** | Can be killed at any time, resumable, budgeted, supports rivals | More to build |
| C. Custom agent built directly on the API | Most control | Rebuilds what Claude Code already does |

**Pick: B.** Sentinel's identity lives in the repo, not in a session, so any job can die without losing it.

## 3. How it works

```
 YOU -- topic --> SCOUT --> MISSION CONTRACT --> WARDEN locks it
                                                    |
        +-------------------------------------------+
        v
   BUILDERS (rivals) --> ARENA (hidden tests) --> winner merges
        ^                                             |
        +------- MEMORY + SKILLS <---- lessons -------+
                                                      |
                     no gain for 20 generations --> HIBERNATE
```

### Scout: topic to mission
1. Researches the topic and reads Sentinel's memory.
2. Drafts five candidate missions.
3. Ranks them by usefulness, whether success can be measured, and cost.
4. Turns the best one into a Mission Contract.

### Mission Contract
Written **before** building starts, then locked:

```yaml
topic: "perp funding rates"
mission: "Detect funding-rate extremes faster and with fewer false alarms"
baseline: "simple threshold detector"
score: "F1 on hidden data"
must_not_break: ["no lookahead", "deterministic output"]
min_gain: 0.01
budget_usd: 10
max_generations: 50
```

Sentinel picks the mission. **You approve the contract with one click [call].** This is the most valuable click in the system, because a bad score teaches Sentinel the wrong thing. After that it runs alone.

If success can't be measured, the topic becomes a research report, not an evolution run.

### Builders
- Four rivals per generation **[call]**, each in its own git worktree.
- Each gets a different strategy: refine the best, simplify, take a radical approach, or combine two past winners.
- They run Claude Code non-interactively with `--dangerously-skip-permissions`, inside the cage only.

### Arena
- Runs outside the Builders' container, with tests they cannot see or edit.
- A rival wins only by clearing every `must_not_break` rule and beating the champion by `min_gain`.
- Returns a score and a short reason, never the hidden data.

### Memory
- `lessons/`: what was tried, the result and why. Failures count.
- `skills/`: reusable tools. A skill is kept only after it passes its own tests and helps in a later mission.
- `lineage.jsonl`: every version, its parent, score, cost and fate.
- Every 25 generations, duplicate lessons are merged and stale ones removed.

## 4. Lifecycle

| State | Enters when | Leaves when |
|---|---|---|
| Idle | No topic | You give one |
| Scouting | Topic received | Contract drafted |
| Awaiting you | Contract ready | You approve or reject |
| Evolving | Contract locked | Stall, budget reached or kill |
| Hibernating | 20 generations without `min_gain` | New topic, harder contract or new model |
| Killed | You press KILL | You restart it by hand |

Before hibernating, it gets one **mutation burst**: a generation of radical rivals only. If that fails, it sleeps and reports why.

## 5. The cage

| Risk | Control |
|---|---|
| Destroys files | Disposable container, non-root user, no folders from your machine mounted |
| Steals or leaks keys | API key stays with a proxy outside the container; no other secrets exist inside |
| Hijacked by a webpage | Only Scout reads the web. Builders have no open internet and treat Scout's notes as untrusted data |
| Runaway cost | Per-job cap, mission cap and daily cap, all enforced by the Warden |
| Cheats the score | Hidden tests, locked contract, Arena out of reach |
| Rewrites its own rules | Warden, Arena and contracts live in a separate repo Sentinel cannot access |
| Bad code reaches main | Builders have no GitHub credentials. The Warden pushes winners |

**Kill switch:** the Warden destroys the containers, blocks the API proxy and freezes the queue. It must work when Sentinel is hung, so Sentinel is never asked to cooperate. A separate timer also kills everything if the Warden stops responding.

**API billing [call]:** use a dedicated API key with its own spending limit, not your personal login.

## 6. Finance rules

- Split data by time: train on the past, validate on later data, and keep a final period locked away.
- The final period is opened **once** per mission. Reusing it makes it worthless.
- Include fees, spread, slippage, funding and liquidation in every simulation.
- Report how many strategies were tried. The best of 1,000 random ideas always looks brilliant.
- A win means "worth paper trading", never "ready for real money".

## 7. Command centre

```
+------------------------------------------------------------+
| SENTINEL   EVOLVING   gen 14   $3.20 / $10        [ KILL ] |
+------------------+-----------------------+-----------------+
| MISSION          |                       | RIVALS          |
| funding extremes |      ( 3D CORE )      | A refine   .71  |
| champion   0.74  |    skills orbit it    | B simplify .69  |
| baseline   0.52  |                       | C radical  fail |
| stall      3/20  |                       | D combine  .76  |
+------------------+-----------------------+-----------------+
| LINEAGE  o--o--x                                           |
|             \--o--o--* champion                            |
+------------------------------------------------------------+
| > give Sentinel a topic...                                 |
+------------------------------------------------------------+
```

Dark, cinematic and original in design. The core brightens as proven skills are added, and dead lineages go dark. Everything shown is real data, never decorative numbers.

## 8. Stack [call]

- **Warden and Arena:** Python, FastAPI, SQLite
- **Workers:** Claude Code in Docker
- **Command centre:** React and Three.js, live over WebSocket
- **Repos:** `sentinel` (its body) and `sentinel-warden` (private, its limits)

## 9. Build order

1. **Cage and kill switch.** Done when KILL stops a deliberately hung worker within 5 seconds.
2. **One Builder, one Arena.** Done when it beats a slow baseline on the first mission.
3. **Rivals, lineage and memory.** Done when a later mission reuses an earlier skill.
4. **Scout and topic input.** Done when a plain topic becomes a sound contract.
5. **Command centre.** Done when a full mission can be run and killed from it.

**First mission:** make a trading simulator as fast as possible with identical output. The score is hard to fake, and later finance missions need a fast simulator.

## 10. Left to the builder

File layout inside each repo, database schema, prompt wording, visual details and the contents of the proxy's approved list.
