import json
C={
"Valuation":"""A price is a claim on future cash, so growth only adds value when it earns more than the cost of the money used to fund it
Price to sales ignores profit entirely, so compare it only between companies with similar margins
A high price to earnings ratio means buyers already expect strong growth; the risk is that growth merely meets expectations
Enterprise value adds debt and subtracts cash, which makes companies with different balance sheets comparable
Discounted cash flow results depend mostly on the growth and discount rates chosen, so show a range, never one number
Long-term growth assumed forever cannot exceed the growth of the whole economy
When interest rates rise, cash expected far in the future is worth less today, so long-duration growth stocks tend to be hit hardest
A share price falling does not make a stock cheap; the value per share has to have fallen by less
Reverse the question: work out what growth the current price needs, then ask whether that has ever been done
Free cash flow yield is free cash flow divided by market value, and can be compared with bond yields as a sanity check
Compare a valuation with the company's own history and with peers, because either one alone can mislead
Market value uses shares outstanding; use the diluted count when options and stock awards are large""",
"Reading company accounts":"""Revenue growth is most useful year on year, because many businesses are seasonal
Accelerating growth and slowing growth can sit behind the same headline growth rate, so look at the direction over several quarters
Gross margin shows how much of each sale is left after direct costs, and a falling one often signals price pressure
Operating margin shows whether growth is becoming more profitable as the company gets bigger
Net income can be moved by one-off tax items, investment gains and write-downs, so check operating income as well
Free cash flow is operating cash flow minus capital spending, and is harder to flatter than earnings
Profit rising while operating cash flow falls is a warning sign worth explaining
Receivables growing much faster than revenue can mean customers are paying late or sales were pulled forward
Inventory growing much faster than sales can come before discounts and write-downs
Stock-based pay is a real cost to shareholders because it dilutes them, even when it is left out of adjusted figures
Adjusted earnings are defined by the company itself, so always read what was removed
Deferred revenue is cash received for work not yet done, and can hint at future revenue in subscription businesses
Remaining performance obligations show contracted revenue still to be recognised, but not when it will arrive
Net dollar retention above 100% means existing customers are spending more than a year ago
Customer concentration is a risk: check how much revenue comes from the largest few customers
Segment figures often tell the real story that the company total hides
A balance sheet is a photograph of one day, while cash flow and income cover a period
Net cash means cash exceeds debt, which gives a company time to survive mistakes
Check when debt has to be refinanced, not only how much there is
Goodwill comes from acquisitions, and writing it down means the company overpaid""",
"Company documents":"""A 10-K is the audited annual report to the US regulator, and its risk factors and notes hold details that press releases leave out
A 10-Q is the quarterly report and is not fully audited
An 8-K reports important events between quarterly reports
A Form 4 discloses trades by company insiders
A 13F lists large managers' US stock holdings, is filed up to 45 days after quarter end, and leaves out short positions
A proxy statement shows how executives are paid and what they are rewarded for
Changes in wording between one annual report and the next are often more telling than the wording itself
On earnings calls, compare prepared remarks with answers to analysts, where evasions show up
Guidance is a management choice and is often set to be beaten
An auditor's going concern warning means there is real doubt the company can survive the next year""",
"Earnings and expectations":"""Prices react to the gap between results and expectations, not to whether results were good
A stock can fall on record results if guidance or expectations disappoint
Options prices before earnings show the size of move the market expects, not the direction
Beating estimates is common, because estimates are often lowered before the report
Whisper expectations can be higher than published estimates for popular stocks
The first move after earnings often happens in thin trading and can reverse
Analyst price targets tend to follow the price and are weak evidence on their own""",
"Markets and trading":"""Short-term price moves are close to unpredictable, so claims of certainty should lower trust
Volatility clusters: large moves tend to be followed by more large moves, in either direction
Correlations between assets often rise in a crisis, just when diversification is needed most
Liquidity can vanish quickly, so the price on the screen may not be available for a large order
A loss of 50% needs a gain of 100% to recover
Leverage multiplies losses as well as gains, and can force a sale before a view has time to be right
Position size usually matters more to survival than entry price
A stop order limits loss only if the market trades through it, because prices can gap past it
Expected value is the win rate times the average win, minus the loss rate times the average loss
A high win rate can still lose money if the losses are much larger than the wins
Trading costs, funding and slippage can turn a small paper edge into a real loss
Momentum and mean reversion both exist, over different time spans, so a rule needs a stated horizon
Short interest shows how many shares are sold short, and a high level can fuel sharp rallies as well as reflect real problems
Index inclusion can cause buying that has nothing to do with the company's value
Low volume moves are weaker evidence than high volume moves
Seasonal patterns found by searching past data are often luck""",
"Futures and leverage":"""A perpetual future has no expiry, and funding payments keep its price near the spot price
Positive funding means long positions pay short positions, and shows leaned-long positioning
Extreme funding shows crowding, but crowded trades can stay crowded for a long time
Liquidation happens when margin falls below the maintenance requirement, and arrives sooner with higher leverage
Falling open interest during a price drop suggests positions are being closed rather than new ones opened
Cascading liquidations can push price well past any fundamental reason
Cross margin puts the whole account behind one position, while isolated margin caps the loss at what was assigned""",
"Prop firm challenges":"""A prop firm challenge fee is a certain cost, set against an uncertain chance of a payout
Drawdown rules matter more than the profit target, because one breach ends the account
A trailing drawdown rises with profits and is much stricter than a static one
Daily loss limits may include open losses, so check exactly how the firm measures them
The chance of passing and the chance of ever receiving a payout are different numbers
Consistency rules can void a large single-day profit
Check payout proof, rule changes and how long the firm has operated before paying a fee
Trading larger to hit a target faster raises the chance of failing even when the strategy has an edge""",
"Crypto":"""Bitcoin's supply is capped at 21 million coins, and the reward for new blocks halves roughly every four years
Market value of a token uses circulating supply, while fully diluted value counts every token that will exist
Large token unlocks add supply on known dates, so check the schedule before judging a price
Most token prices move closely with Bitcoin, so separate a token's own story from the market's
A stablecoin is only as good as its reserves and its redemption process
Total value locked can rise just because token prices rose
On-chain volume can be inflated by wash trading
Exchange proof of reserves means little without proof of what the exchange owes
Smart contract audits reduce risk but do not remove it
Low liquidity lets a small amount of money move a token price a long way
Self-custody removes exchange risk and adds the risk of losing the keys""",
"New token launches":"""Most new memecoins lose nearly all their value, so the default expectation for any one launch is failure
Check whether the creator can still mint new tokens or freeze wallets
Unlocked liquidity can be withdrawn by whoever controls it, leaving nobody to sell to
Several wallets funded from the same source shortly before launch may be one buyer in disguise
A few wallets holding a large share of supply can end the market in minutes
A deployer's past launches are evidence, but shared funding does not prove shared identity
Trading bots can create the look of demand, so count distinct funded wallets rather than trades""",
"Economy":"""Central banks influence growth and prices with long and uncertain delays
Markets react to changes in expected interest rates, so a widely expected decision may move nothing
Core inflation leaves out food and energy to show the underlying trend
Economic data is often revised, sometimes enough to reverse the first story
An inverted yield curve has come before many US recessions, but the timing varied widely
A stronger dollar lowers the reported foreign sales of US companies
Credit spreads widen when lenders grow worried, and can warn before share prices do
Real interest rates are nominal rates minus inflation, and matter more for valuation than headline rates""",
"Statistics":"""Start with how often this kind of thing happens, then adjust for what is special about the case
Small samples swing widely, so a perfect record over five tries is weak evidence
Testing many ideas guarantees that some will look good by luck, so report how many were tried
A backtest must use only what was known at the time, or it is cheating without meaning to
Keep a final stretch of data untouched and look at it once
Datasets of today's companies leave out the ones that failed, which makes the past look better than it was
Correlation can come from chance, a shared cause or reversed cause, and none of these is proof of effect
Averages hide the spread, so ask for the median and the bad cases too
Overlapping time periods are not independent, so they count for less than their number suggests
Statistical significance says nothing about whether an effect is large enough to matter
Extreme results tend to be followed by more ordinary ones without any cause
Fat tails mean the worst loss so far is a poor guide to the worst loss possible
A probability can only be judged over many forecasts, not from one outcome
Being well calibrated means things given 70% happen about 70% of the time""",
"Judgement traps":"""Confirmation bias: people search for support, so ask first what would prove the idea wrong
Anchoring: the first number heard pulls every later estimate towards it, including a purchase price
Sunk cost: money already spent should not affect whether to spend more
Loss aversion leads people to hold losers too long and sell winners too early
A good story is not evidence, and vivid examples feel more common than they are
Hindsight makes past events look more predictable than they were
Judge a decision by what was known at the time, not by how it turned out
Overconfidence grows with the amount of information faster than accuracy does
Consensus can be right, so being contrarian is not an edge by itself
Urgency is a common tool of people selling something
If the reason for buying has gone, a new reason invented afterwards is a warning sign""",
"Weighing evidence":"""Primary sources beat reports about them, so trace a claim to the filing, the dataset or the statement
Several articles repeating one source count as one source
Ask who gains if this is believed
Old numbers quoted without a date are a common cause of wrong conclusions
An absence of evidence only matters if someone looked in the right place
Separate what happened, what someone says it means, and what they predict
Reversible decisions deserve speed, and irreversible ones deserve more evidence
Write down what would change your mind before the result is known
The option of waiting has value when more information is coming soon and delay is cheap
Consider the worst realistic outcome first, and whether it can be survived""",
"Business and technology":"""Switching costs, network effects, scale and brand are the usual reasons a company keeps high margins
Fast revenue growth bought with rising sales spending may stop when the spending does
Software has high gross margins, but heavy AI computing costs can push them down
Government contracts can be long and sticky, but depend on budgets, politics and award timing
A company that depends on one supplier, platform or customer carries that party's risks as well
Founder control can protect a long-term plan or shield poor decisions, and share classes show which is possible
A technology can change the world while most early investors in it lose money
Pilots and signed letters are not revenue
Customer acquisition cost should be judged against the profit a customer brings over time, not against revenue""",
"Clients and freelancing":"""A client's payment history is better evidence of future payment than their enthusiasm
Unclear scope is the most common cause of unprofitable projects, so write down what is not included
A deposit filters out clients who are not serious
Price against the value and the risk of the work, not only the hours
Relying on one client for most income is the same risk as customer concentration in a company"""}
out=[{"k":k,"t":t.strip()+"."} for k,v in C.items() for t in v.split("\n")]
assert len({o['t'] for o in out})==len(out)
json.dump(out,open('../app/core.json','w'),ensure_ascii=False,separators=(',',':'))
print(len(out),'items')
