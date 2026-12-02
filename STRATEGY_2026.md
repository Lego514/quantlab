# Case Study: Volatility-Targeted Cross-Asset Momentum Portfolio

> **Verdict (2026-11-17): volatility-targeted beta, no demonstrated timing edge.** A falsification test with thresholds fixed in advance ([`reports/falsify_p1.md`](reports/falsify_p1.md)) held each leg at the strategy's own average exposure every day, with no timing at all. That static portfolio scores a Sharpe of 0.99 against the strategy's 1.08; the difference, +0.09, has a 95% interval of −0.42 to +0.57 (p = 0.39), and turns negative at triple costs. The QQQ leg's timing shows nothing either way: it trails its static holding (0.78 vs 0.87), but that gap's 95% interval runs from −0.57 to +0.40, and its random-timing control p is 0.22. Only the BTC leg times better than chance (control p = 0.008), on one asset chosen in hindsight. Most of the gain over buy & hold (0.88) comes from *how much* of each asset it holds on average, mostly very little Bitcoin, not from *when*. A second test ([`reports/falsify_p2.md`](reports/falsify_p2.md)) ran the same rules on 13 assets fixed in advance, each over its full history: they beat a static holding on only 5 of 13, and the equal-risk combination is no better than holding (Sharpe 0.48 vs 0.54; strategy minus static −0.06, 95% interval −0.32 to +0.23; the −0.34 first reported here came from a weighting bug, corrected 2026-12-02). The BTC result does not generalize. Read the rest of this page with that in mind.

> First published 2026-07-05; restated 2026-09-30 and **again 2026-10-28** — see the two corrections below. **Every number is walk-forward out-of-sample** — measured on data the parameter search never saw — and net of 0.1% fees + 0.05% slippage, with trades filled at the next day's open. Data through 2026-09-30. Reproduction commands at the bottom.

This is a worked example of what the engine is for: take a plausible idea, subject it to out-of-sample validation, and report the result honestly whether or not it flatters the idea.

**Since the end of October 2026 the portfolio also trades forward**, on rules frozen with the final fold's parameters (QQQ 90-day lookback, BTC 120-day, 15% volatility target), recorded daily by GitHub Actions in [`forward/ledgers/portfolio_2026/`](forward/ledgers/portfolio_2026/). Every number on this page is a backtest; that ledger is the out-of-sample record nobody can fit after the fact.

## Second restatement (2026-10-28)

Same data (through 2026-09-30); only the method changed. Each change came from a lesson learned the hard way in sibling research projects (Polymarket and funding-rate scanners, a crypto paper-trading system):

1. **Fills at the next open.** The engine used to earn the move from the signal bar's close onward, which amounts to buying at the very price that produced the signal. It now trades at the next bar's open. Portfolio Sharpe went from **1.05 to 1.08**, CAGR from 10.8% to 11.1%, max drawdown from -16.4% to -15.6%. The old fill did not flatter this strategy; the QQQ leg improved slightly (0.78 to 0.82) and BTC, which trades around the clock so its open is its previous close, did not move.
2. **Sortino.** It now divides by the standard downside deviation, taken over every day. The old version used the standard deviation of losing days only, which leaves out the many flat days of a strategy that is often out of the market. Portfolio Sortino went from 1.30 to **1.55**: the old formula understated it here.
3. **Error bars.** A block bootstrap puts the portfolio Sharpe's 95% interval at **0.34 to 1.78**. At 1.08, about 3.3 years of returns would make *a single trial* statistically significant, and there are 8.5. But this is one survivor of hundreds of backtested configurations ([`research/TRIALS.md`](research/TRIALS.md)), so it is **not called significant** here unless its Deflated Sharpe Ratio, which corrects for that, exceeds 0.95 ([`research/DSR_EXERCISE.md`](research/DSR_EXERCISE.md); not yet computed).
4. **Signal-quality gate.** The out-of-sample trades fail two of its checks — see [Known weaknesses](#known-weaknesses-the-honest-section).
5. **Data source.** The BTC history is Yahoo's, not Binance's: the loader tried Binance, got HTTP 451 (US addresses are blocked), and fell back silently. The numbers do not change; results now say which source they came from.
6. **The Polymarket side study was rerun** with tradeable entry prices (actual trades instead of the price-history series), a staleness check, and five times the sample. The favorite bias it reported does not exist; see the side study.

## Correction (2026-09-30)

The first version of this page reported a portfolio Sharpe of **1.29**. The figure is now **1.05**. Two separate things moved it:

- **Three more months of out-of-sample data** account for most of the change. Re-running the original, unfixed pipeline on data through 2026-09-30 gives 1.09.
- **Three calendar bugs**, all now fixed and covered by tests in `tests/`:
  1. **Annualization.** `metrics.py` annualized every daily series over 365 periods, including stock series that only trade about 252 days a year. That overstated equity Sharpe by about 20% (√(365/252)) and CAGR by more.
  2. **The same rule inside the strategy.** `VolMomentum` kept its own copy of that rule, so it overestimated QQQ's volatility and held positions about 17% smaller than its volatility target asked for.
  3. **Dropped weekends.** The portfolio took each leg's daily returns and then dropped every day where either leg was missing. QQQ has no weekend bars, so Bitcoin's Saturday and Sunday returns were discarded instead of carried into Monday.

The bugs pushed in opposite directions. On today's data, fixing annualization alone takes the Sharpe from 1.09 to 0.91; restoring the weekend returns brings it to 1.01; fixing the strategy's sizing brings it to 1.05. Fixing only the most obvious bug would have understated the result.

The leverage experiment had a related fourth bug: it charged financing once per trading day, so weekends were free. That is fixed too, and it matters more there (see the appendix).

## The rules

Two legs, 50% of capital each: **QQQ** (Nasdaq-100 ETF) and **BTC**. Each leg runs independently:

1. **Entry signal** — trailing return over 60–120 days > 0 → hold; otherwise flat. The walk-forward picks the lookback for each fold.
2. **Position sizing** — `position % = target volatility ÷ trailing 30-day realized annualized volatility`, capped at 100%. The walk-forward chose a 15% target in most folds.
   - Example: BTC realized vol at 60% annualized → deploy only 25% of that leg's capital.
   - Size shrinks automatically when markets get violent and expands in calm uptrends. This is where the drawdown reduction comes from, not from a better entry signal.
3. **Execution cadence** — check the signal once per day at the close and trade at the next open. Entries and exits happen when the signal flips: out of sample, 38 trades on QQQ (from Feb 2018) and 71 on BTC (from May 2016). In between, the position size is re-targeted daily; those small rebalances are charged costs too.

## Out-of-sample results (Feb 2018 – Sep 2026)

| Same window, Feb 2018 – Sep 2026 | Sharpe | Annualized return | Max drawdown |
|---|---|---|---|
| **50/50 portfolio** | **1.08** (95% CI 0.34–1.78) | **11.1%** | **-15.6%** |
| Reference: QQQ buy & hold | 0.88 | 19.8% | -35.1% |
| Reference: BTC buy & hold | 0.71 | 27.5% | **-76.6%** |

Each leg over its own out-of-sample span: **QQQ** 0.82 Sharpe, 10.7% a year, -16.0% max drawdown (from Feb 2018); **BTC** 1.34 Sharpe, 19.3% a year, -24.3% max drawdown (from May 2016).

Out-of-sample return correlation between the two legs is **0.15** — the diversification is real, not an artifact.

The portfolio's annualized return is lower than either asset held outright because volatility targeting deliberately trades upside for risk control. On a risk-adjusted basis it beats both: a portfolio that returns 11.1% at a 15.6% drawdown is a materially different instrument from Bitcoin returning 27.5% at a 76.6% drawdown, or QQQ returning 19.8% at 35.1%. The interval is wide, though: its lower end, 0.34, is below either asset held outright. And beating buy & hold is the wrong bar: see the falsification test below.

## Why it looked like a real effect, and what the falsification test found

These were the reasons given in July. Each is true, and none of them shows that the rules time the market:

1. **Walk-forward is positive in every one of 4 time folds, on 3 assets** (QQQ, BTC, ETH). But a static holding of the same assets is positive in most of those folds too: positive is not better than not timing.
2. **Momentum is among the most durable anomalies in the literature** (Jegadeesh & Titman 1993 onward). That is evidence for momentum in general, not for this implementation on these two assets.
3. **It has a behavioral basis**: investors under-react to news, so trends persist.
4. **Parameters are not sensitive.** Confirmed: lookbacks from 30 to 250 days give a plateau, not a spike (QQQ 0.70–0.96, BTC 1.21–1.50). But on QQQ the whole plateau sits at or below buy & hold (0.87).

**The test that was missing** ([`experiments/falsify_portfolio.py`](experiments/falsify_portfolio.py), results in [`reports/falsify_p1.md`](reports/falsify_p1.md)): compare the strategy with the same average exposure held every day, so that only timing differs. Pass criteria were written down before the run: portfolio Sharpe above the static one with p < 0.10, and each leg beating its random-timing control with p < 0.10.

| Out of sample | Strategy | Momentum signal only | Vol target only | Static, same avg exposure | Buy & hold |
|---|---|---|---|---|---|
| QQQ leg (avg exposure 0.64) | 0.78 | 0.78 | **0.89** | 0.87 | 0.87 |
| BTC leg (avg exposure 0.17) | **1.37** | 1.33 | 1.16 | 1.09 | 1.09 |
| 50/50 portfolio | 1.08 | 1.11 | 1.00 | 0.99 | 0.88 |

- **Portfolio:** strategy minus static is +0.09 Sharpe (95% interval −0.42 to +0.57, p = 0.39). Triple costs: −0.15. Fills one bar later: +0.07. **Fails.**
- **QQQ:** the full rule trails holding, 0.78 vs 0.87 static, but the gap (−0.08; paired block bootstrap on the same inputs, 95% interval −0.57 to +0.40) is indistinguishable from zero in either direction. Random-timing control p = 0.22: 22% of random timings do at least as well, so the timing is no better than chance, and no evidence that it hurts either. **Fails** (the rule needs p < 0.10).
- **BTC:** the only part that times better than chance (control p = 0.008), and the lookback plateau stays above buy & hold. But it is one asset, picked in 2026 as a past winner, whose profit came from a handful of trends (see below).

Conclusion: the portfolio is a sensible way to *size* two volatile assets, mostly by holding little Bitcoin. It is not evidence of timing skill.

**The follow-up test** ([`experiments/falsify_universe.py`](experiments/falsify_universe.py), [`reports/falsify_p2.md`](reports/falsify_p2.md)) asked whether the BTC result was trend following or hindsight. Thirteen assets were fixed before the run (SPY QQQ IWM EFA EEM TLT IEF LQD GLD DBC VNQ BTC ETH), each tested out of sample over its whole history, back to 1997 for SPY. Pass required more than half to beat their static holding and the equal-risk combination to beat its static twin with p < 0.10.

- Beat static: QQQ, EFA, GLD, BTC, ETH: **5 of 13**. Small caps, bonds, commodities and real estate all lose to simply holding (IWM 0.11 vs 0.47, IEF 0.16 vs 0.47).
- Equal-risk combination, with the same weights for both sides: **0.48 vs 0.54** for the static holdings, strategy minus static −0.06 (95% interval −0.32 to +0.23). No edge, but not reliably worse either. The first version reported 0.28 vs 0.55 and −0.34; that came from a bug that gave a sleeve flat for 60 days an infinite weight and zeroed the combination on about a third of the days (corrected 2026-12-02).
- **Fails.** Where the rule looks good, it is on the assets that went up most in the last decade, which is what hindsight would also produce.

## Known weaknesses (the honest section)

- **On its own, the QQQ leg does not beat holding QQQ**: 0.82 Sharpe against 0.88. What it does is halve the drawdown (-16.0% against -35.1%). The portfolio's edge comes from combining two weakly correlated legs, not from a better signal on either one.
- **The profit rests on a few big trends.** The signal-quality gate fails on the 109 out-of-sample trades: mean +3.3% a trade, but median -0.2%, 39% winners, and the best 5% of trades earn 77% of the P&L (t = 2.2). That is the normal shape of trend following, which loses small and often and wins big rarely, so the gate's thresholds (written for arbitrage signals) are not loosened to let it pass. Split by leg, QQQ passes (median +0.4%, best 5% earn 22%); BTC fails hard (best 5% earn 93%, t = 1.6, and about 108 trades would be needed for its average trade to clear zero; it has 71). Miss a handful of Bitcoin trends and the BTC leg's result is gone.
- **Choppy, range-bound markets are the failure mode.** Momentum gets whipsawed: the BTC leg's out-of-sample Sharpe fell to 0.55 in 2021–2024 and to 0.22 in 2024–2026.
- **One fold looks overfit.** QQQ's first fold (2018–2020, through the COVID crash) scored 1.96 in-sample and only 0.25 out-of-sample.
- **The volatility target is barely identified.** While positions stay under the 100% cap, a higher target just scales exposure, so Sharpe hardly moves and the grid's pick between 15%, 25% and 40% can flip between runs — it did for one ETH fold, with an identical out-of-sample Sharpe (0.32) either way. Drawdown changes a lot (ETH's stitched drawdown went from -16% to -37%), so the target is really a risk choice the backtest cannot optimize, not a parameter it discovers.
- ~11% annualized is not spectacular; it's "sustainably decent." Any strategy claiming a stable 50%+ should be treated as suspect until proven out-of-sample.
- Taxes and exchange counterparty risk are not modeled.
- The last 8 years contained a historic tech and crypto bull market. In a prolonged bear market the strategy correctly goes flat — that's the protection mechanism working, but flat periods earn nothing.

## Side study: Polymarket favorite–longshot bias

**Verdict (rerun 2026-10-28): no favorite bias. Strong favorites are fairly priced at tradeable prices, and the July result came from a small sample of untradeable ones.**

The question: do markets priced 0.90–0.98 two weeks before they resolve win more often than their price says? `experiments/polymarket_favorite_bias.py` (version 2) took 3,000 clean binary markets that resolved on schedule in 2026, found the **last actual trade** 14 days before each scheduled end, and recorded how stale that trade was. 587 had a trade in range.

| Entry price bucket | n | Avg entry | Win rate (95% CI) | Edge | Fresh trades only (≤6h old) |
|---|---|---|---|---|---|
| 0.90–0.98 (strong favorites) | 40 | 0.94 | 85.0% (70.9–92.9%) | **-9.3%** | n=25: 96.0% vs 0.94, edge **+1.7%** (CI 80.5–99.3%) |
| 0.70–0.90 | 73 | 0.79 | 78.1% (67.3–86.0%) | -1.4% | n=44: edge +5.9% (CI 73.3–93.6%) |
| 0.02–0.10 (longshots) | 193 | 0.05 | 9.3% (6.0–14.3%) | +4.1% | n=59: edge **-1.5%** |

How to read it:

- **Across all 40 favorites, buying lost about 10% a trade.** The win rate's upper bound, 92.9%, sits below the 0.94 average price.
- **That loss lives in the stale prints.** The 15 favorites whose last trade was more than 6 hours old won only 67%: a market can move on news while its last print still shows the old price, and nobody can buy at that print. On the 25 fresh trades, favorites won 96% against a 94% price, an edge of +1.7% with an interval from 80% to 99%. That is fair pricing, not an edge.
- **The longshot "edge" is the same artifact in reverse.** Stale longshot prints show +6.6%; fresh ones show -1.5%.
- No bucket's fresh-only edge is distinguishable from zero. The signal-quality gate fails the favorites (trimmed mean -6.1%, t = -1.7).
- Outcomes within one event (teams in one tournament) are correlated, so the effective sample is smaller than the counts.

**The original result, for the record (2026-07-05):** 16 of 16 favorites won, from 500 high-volume markets, with a +5.8% mean 14-day return. I called it "the only structural mispricing I found that could plausibly produce very high returns" while noting that 16 samples could not support the claim. They could not: the entry prices were points on the price-history series, not trades, and the sample was about a fifth the size of today's. A larger study in a sibling project (two horizons, 486 and 370 markets) had found the opposite, favorites winning less often than implied. The staleness split suggests both readings came from prices nobody could trade at.

## Appendix: four attempts at 50%+ annualized, and what actually happened

I deliberately went looking for higher returns. All four paths died in out-of-sample testing:

| Path | Full-period backtest | Honest out-of-sample | Verdict |
|---|---|---|---|
| Weekly altcoin rotation (top-N momentum) | 77–132% annualized | **-3% annualized** (2024+) | A mirage propped up by the 2017/2021 altseasons. Dead. |
| 1-hour Donchian breakout | IS Sharpe 4.36 | **OOS Sharpe -0.89** | High frequency + transaction costs = textbook overfitting |
| 1.5x–4x leverage on the validated portfolio | — | 4x returns 12.3% a year at -63% drawdown; the best, 13.0% at 3x, costs -51% | Volatility drag and financing: returns barely move, drawdowns scale almost linearly. Dead. |
| Polymarket favorite bias | 16 of 16 favorites won (July, price-history entries) | Tradeable entries: 96% won at a 0.94 price (n=25), edge +1.7%, not significant | A small sample of stale prices. Dead. |

The leverage row changed the most in the first restatement. The first version reported 26.8% a year at 4x; charging financing on weekends and fixing the calendar bugs above brought that down to 11.2% (12.3% with next-open fills). The verdict did not change; it got stronger.

**The lesson:** the honest way to raise returns is not a cleverer signal. It's either accepting the roughly 1:1.5 return-to-drawdown physics of trend following, or finding a structural mispricing — and then being rigorous about whether the sample size supports the claim, and whether the prices behind it could actually have been traded. The one candidate mispricing here failed both tests.

## Reproduce

```bash
pytest                                   # offline tests, including the calendar and fill fixes
python main.py walkforward --market stock  --symbol QQQ     --strategy vol_momentum --period 10y --end 2026-09-30
python main.py walkforward --market crypto --symbol BTC-USD --strategy vol_momentum --days 2000 --end 2026-09-30
python main.py walkforward --market crypto --symbol ETH-USD --strategy vol_momentum --days 2000 --end 2026-09-30
python experiments/portfolio_2026.py --end 2026-09-30
python experiments/portfolio_2026.py --end 2026-09-30 --fill close   # the pre-2026-10 fill: 1.05
python experiments/leverage_sweep.py --end 2026-09-30
python experiments/falsify_portfolio.py --end 2026-09-30            # the falsification test
python experiments/polymarket_favorite_bias.py --n 3000 --horizon 14
```

`--end` holds the window fixed. Yahoo re-adjusts past prices for dividends, so a fresh download can differ from these figures in the second decimal.
