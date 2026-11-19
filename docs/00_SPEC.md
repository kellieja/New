# Gate 1 — SPEC: 24/7 Systematic Trading Agent

Status: **DRAFT, awaiting approval.** No code beyond this document exists yet. No backtest has been run.
Every performance cell below is `NOT RUN`. Numbers marked *(assumption)* or *(verify)* are not measured.

---

## 0. Why this spec has no performance numbers yet

The build container that wrote this spec cannot reach any exchange or market-data host
(`fapi.binance.com`, `data.binance.vision`, `api.bybit.com` all returned proxy 403). Rule #1 of the brief is
"never invent backtest numbers", so the comparison table is a **protocol**, not results. Results are produced at
Gate 3 by code, logged with the trial count, and reviewed by you before anything is deployed.

Also unreachable: `agenkit.xyz`. I could not read Agenkit's own docs, so this repo follows the gate sequence you
named (spec → architecture → plan → test-first build → review → ship) as plain files under `docs/`, one per gate.
If Agenkit expects a specific file layout or CLI, tell me and I'll conform to it.

---

## 1. System overview

| Item | Proposal | Status |
|---|---|---|
| Asset class | Crypto **USDⓈ-margined perpetual futures** (+ spot leg only for the carry candidate) | Proposed |
| Instruments | **BTCUSDT, ETHUSDT only** at launch. Deepest books, longest history, lowest survivorship risk | Proposed |
| Venue | **Binance USDⓈ-M Futures** if you're eligible; fallback Bybit or OKX. Not available to US residents. See §2 | **Needs your answer** |
| Hours | 24/7/365, funding settles every 8h (00:00/08:00/16:00 UTC on Binance for these symbols, *verify*) | Documented, verify |
| Why this market | It's the only liquid market that really trades 24/7, and it has public, timestamped funding/OI data you can't get in most other markets | — |
| Chosen approach | Run 6 candidate strategies plus 2 null baselines through one cost-aware, leak-tested backtester. Deploy **at most 2** that pass every gate in §5. "Deploy none" is a valid outcome | — |
| Human control | Agent never withdraws, transfers or changes leverage settings. API key has **trade-only, no withdrawal, IP-whitelisted** permissions. Going from paper to live, and every size increase, needs your sign-off | Hard rule |

### Current regime

**Unmeasured.** I won't describe "the current regime" from memory, because that would be the hype/gut-feel input
the brief forbids. Gate 4 ships `tradeagent regime-report`, which computes, from live public data:

| Dimension | Metric | Trade / stand-aside rule (*proposal, tuned only on train data*) |
|---|---|---|
| Trend | sign and t-stat of 30d/90d log-return slope | Trend strategies on only if \|t\| > 1 on 90d |
| Volatility | 30d realized vol, annualized; percentile vs trailing 2y | Cut size above the 90th pct; all entries off above the 99th pct |
| Liquidity | top-of-book spread, depth within 10bp, 24h volume | No entries if spread > 3× its 30d median, or depth < 20× intended order |
| Funding | 8h funding rate, 7d mean, z-score vs 90d | Feeds the carry and crowding candidates |
| Open interest | OI level, 24h % change, OI/volume | Feeds the crowding candidate |
| Macro events | FOMC, US CPI, NFP release times (static calendar file, updated by hand) | No new entries from 30 min before to 30 min after a release |
| Venue health | exchange status endpoint, websocket gaps, REST error rate | Any anomaly → no new risk |

---

## 2. Market & venue facts (to verify in Gate 2 against live docs)

Values from public Binance documentation as I know it. **All marked *verify***: fee tiers and limits change, and
Gate 2's first task is to fetch them from the API (`/fapi/v1/exchangeInfo`, `/fapi/v1/commissionRate`) and fail
the build if they differ from config.

| Item | Value | Source / note |
|---|---|---|
| Taker / maker fee (VIP0) | 0.050% / 0.020% *(verify)* | Binance fee schedule; `commissionRate` endpoint gives the account's real rate |
| Min order | BTCUSDT min notional ≈ 100 USDT, step 0.001 BTC *(verify)* | `exchangeInfo` filters `MIN_NOTIONAL`, `LOT_SIZE` |
| REST limits | weight-based, ~2400 weight/min per IP *(verify)*; order-count limits per 10s and per minute | `exchangeInfo.rateLimits`, response headers `X-MBX-USED-WEIGHT-*` |
| Market data | WebSocket `@kline_1m`, `@bookTicker`, `@markPrice` (funding), user-data stream | Needs listenKey keepalive |
| Testnet | `testnet.binancefuture.com` | Used for order-path testing, **not** for fill realism |
| Latency (*assumption*) | 20–200 ms from a cloud VM in a nearby region | Measured in Gate 4. Strategies here are ≥15m bars, so latency is not the edge |
| History | `data.binance.vision`: klines (2019→), fundingRate, daily `metrics` with OI (~2020→) *(verify start dates)* | REST `openInterestHist` keeps only ~30 days, so OI backtests depend on the bulk files |

**Network access needed for Gate 3:** `data.binance.vision`, `fapi.binance.com` (read-only public endpoints).
Live/paper later also needs `fstream.binance.com` and the testnet hosts.

---

## 3. Candidate strategies

Signals are pure functions `f(bars_up_to_t) -> target_position`. Execution is a separate layer (§6). Every candidate
is listed **before** any testing so the trial count is honest.

| ID | Strategy | Edge (one sentence) | Who's on the other side | Entry | Exit / stop | Hold | Freq. (*estimate*) |
|---|---|---|---|---|---|---|---|
| **S1** | Time-series trend (Donchian breakout, vol-targeted) | Crypto returns have shown time-series momentum because information and flows (new entrants, forced deleveraging) arrive slowly and in cascades | Mean-reversion traders, early profit-takers, hedgers paying to reduce exposure | Close > N-day high (long) / < N-day low (short), N ∈ {20,40,60,80,100} on daily or 4h | Opposite M-day channel (M = N/2) or 3×ATR trailing stop | days–weeks | 10–30/yr/symbol |
| **S2** | Funding carry (long spot / short perp) | Leveraged longs pay a persistent premium (positive funding) to hold perp exposure; a delta-neutral book collects it | Retail and levered directional longs who prefer perps to spot | 7d mean funding annualized > threshold T ∈ {5,10,15,20}% *after* round-trip costs | Funding 7d mean < T/2, or basis blowout > X, or venue risk flag | weeks | 2–10/yr |
| **S3** | Crowding fade (funding + OI extremes) | When funding z-score and OI change are both extreme, positions are crowded and liquidation cascades revert partly | Over-levered late entrants being liquidated | funding z > k AND OI 24h Δ > q pct AND 1h close reverses vs prior 4h; fade the crowd | Fixed 1.5×ATR stop, 24–72h time stop, take-profit 2×ATR | hours–3 days | 10–40/yr |
| **S4** | Short-horizon mean reversion (15m z-score) | Intraday overreactions to order-flow imbalance partly revert | Impatient takers | z(close vs 20-bar VWAP) < −k long / > +k short | z back to 0, stop 2×ATR, 4h time stop | minutes–hours | 500+/yr |
| **S5** | Cross-sectional momentum (top-20 perps) | Coins that outperformed over 1–4 weeks keep outperforming over the next week | Holders of laggards, contrarian rotators | Weekly long top quintile / short bottom quintile by L-day return | Weekly rebalance, per-leg stop 15% | 1 week | 52 rebalances/yr |
| **S6** | Session seasonality (US-open / weekend effects) | Documented intraday/weekday return patterns from flow timing | Whoever trades at those times for non-price reasons | Long/short in the historically best/worst UTC hour bucket | Bucket end | hours | 365+/yr |
| **B0** | Buy & hold BTC (null) | — | — | — | — | — | — |
| **B1** | Random entry, same holding-time distribution and sizing as each candidate (null) | — | — | — | — | — | — |

**Why each edge might persist (or not):**
- S1: trend following has decades of cross-asset evidence (Moskowitz, Ooi & Pedersen 2012) and crypto-specific evidence (Liu & Tsyvinski 2021). It persists because it's a risk premium for bearing crash/whipsaw risk, not an informational secret. **Expected to be the most robust; also the most regime-dependent (long chop kills it).**
- S2: economically the cleanest, but since 2024 large delta-neutral products (e.g. Ethena) have competed for the same funding, so **expect compressed returns. Counterparty/venue risk dominates the tail.**
- S3: plausible mechanism, but few independent events, so **high overfitting risk**.
- S4: **expected to fail on costs.** Included as a deliberate cost-sensitivity check on the backtester. If it passes, suspect a bug first.
- S5: needs symbols that were later delisted, or **survivorship bias inflates it**. Only testable if delisted-symbol history can be obtained (data.binance.vision keeps some; *verify*).
- S6: **closest to data-mining.** Kept so the multiple-testing correction has a realistic family of weak ideas.

---

## 4. Data & validation protocol (the backtest is code-reviewed before it's believed)

**Data**
- Source: Binance bulk files (klines 1m→aggregated, fundingRate, metrics/OI), checksummed (`.CHECKSUM` files), stored as Parquet with `event_time` and `available_time`.
- **Point-in-time rule:** a value can be used at time *t* only if `available_time ≤ t`. A bar is available at its close plus a 1s latency buffer. Funding is known at settlement. OI metrics get +5 min (publication lag, *assumption*).
- Gaps, duplicates and outliers (bad ticks) are reported, never silently filled. Strategy code can't see the store, only a `PointInTimeView` that raises on any future access.

**Splits (by time only)**

| Segment | Range | Use |
|---|---|---|
| Train | 2020-01-01 → 2023-06-30 | Parameter search |
| Validation | 2023-07-01 → 2024-12-31 | Choosing among survivors, walk-forward |
| **Holdout** | 2025-01-01 → latest full month | **Opened once**, after strategies and parameters are frozen and committed (git hash recorded) |

Plus anchored walk-forward on train+validation (6-month steps) to check that parameters are stable.

**Costs (per side)**
- Base: taker fee 5.0bp + slippage `max(1bp, 0.1 × spread_bp + impact)`, where impact uses the square-root model on 1m volume (*assumption*) + funding paid/received on held perps.
- Stress: 2× and 3× base costs. **A strategy must stay profitable at 2×.**

**Robustness**
- Parameter plateau: on the train grid, ≥ 70% of immediate neighbors of the chosen point must have Sharpe ≥ 50% of the chosen point. Otherwise reject ("only works at one setting").
- Multiple testing: every (strategy × parameter × symbol × timeframe) evaluated is counted in `trials.jsonl`. Report the **Deflated Sharpe Ratio** (Bailey & López de Prado 2014) using that count, and compare each candidate against B1 (random-entry null, 1,000 draws).
- Regime split: report results separately for bull / bear / chop (defined ex ante by 90d trend t-stat).
- Beta check: regress returns on BTC buy-and-hold. Trend "alpha" that is only long beta does not pass.

**Metrics reported for every candidate:** annualized Sharpe (with 95% bootstrap CI), max drawdown, win rate,
profit factor, number of trades, avg trade net of costs in bp, exposure %, turnover, DSR, trial count, 1×/2×/3× cost results.

### Comparison table (filled at Gate 3 by code — **no numbers until then**)

| Strategy | Edge | Market | Timeframe | Sharpe (holdout) | Max DD | Trades | Cost sensitivity (Sharpe @1×/2×/3×) | Verdict |
|---|---|---|---|---|---|---|---|---|
| S1 Trend | TS momentum | BTC, ETH perp | 4h / 1d | NOT RUN | NOT RUN | NOT RUN | NOT RUN | Prior: most likely to survive |
| S2 Funding carry | Levered-long premium | BTC, ETH spot+perp | 8h | NOT RUN | NOT RUN | NOT RUN | NOT RUN | Prior: survives if venue risk accepted; low return |
| S3 Crowding fade | Liquidation reversal | BTC, ETH perp | 1h | NOT RUN | NOT RUN | NOT RUN | NOT RUN | Prior: likely overfit |
| S4 Intraday MR | Overreaction | BTC, ETH perp | 15m | NOT RUN | NOT RUN | NOT RUN | NOT RUN | Prior: dies on costs |
| S5 XS momentum | Relative momentum | Top-20 perps | 1d / 1w | NOT RUN | NOT RUN | NOT RUN | NOT RUN | Prior: survivorship risk |
| S6 Seasonality | Flow timing | BTC perp | 1h | NOT RUN | NOT RUN | NOT RUN | NOT RUN | Prior: data-mined |
| B0 / B1 | Null | — | — | NOT RUN | NOT RUN | NOT RUN | — | Benchmark |

"Prior" = my expectation before testing, written down now so you can check later whether testing changed my mind.

### Deployment gate (all must hold, or the strategy is not deployed)
1. Holdout Sharpe > 0.5 net of **2×** costs, and DSR probability > 0.90 given the full trial count.
2. Beats B1 random-entry null at the 95th percentile.
3. Parameter plateau passes.
4. Max DD at target vol < 20%. Profit factor > 1.15. ≥ 30 holdout trades (S1/S2 may run fewer; their CI is reported and you decide).
5. Not negative in more than one of three regimes, *or* the regime filter that switches it off was fixed **before** holdout.
6. Independent code review (Gate 5) of the backtest found no leak.

---

## 5. Execution & risk (hard-coded, rules beat models)

**Architecture principle:** `Signal → TargetPortfolio → RiskGate → OrderManager → BrokerAdapter`. `RiskGate` is the
**only** code path that can create an order. It is deterministic, has no ML/LLM inputs, and can only *reduce* or
*veto* risk, never increase it. An LLM may write reports and summaries; it has no import path to `OrderManager` (enforced by an architecture test).

**Sizing:** volatility targeting at 10% annualized per strategy (*proposal*), capped by **¼-Kelly** from validation-period
estimates with shrinkage. The smaller of the two wins. Full Kelly is unreachable in code (`kelly_fraction ≤ 0.5` asserted at config load).

**Hard limits (proposed defaults; you approve the numbers)**

| Limit | Default | Action |
|---|---|---|
| Max position notional per symbol | 1.0× equity | Order clipped |
| Max gross leverage (all strategies) | 2.0× | Order clipped |
| Max risk per trade (stop distance × size) | 0.5% equity | Order clipped |
| Max daily loss (UTC day, realized + unrealized) | 2% | Flatten, halt until next UTC day |
| Max drawdown from high-water mark | 8% → halt new entries; 12% → **kill** | Kill needs a human re-arm |
| Stale market data | no WS message for 10s, or a missing 1m bar | No new orders; existing exchange-side stops stay |
| Stale data, prolonged | > 120s | Cancel resting entries; keep reduce-only stops |
| API errors | ≥ 5 errors or ≥ 3 order rejects in 60s | Halt and alert |
| Rate-limit headroom | used weight > 70% of limit | Throttle; > 90% → halt |
| Clock drift vs exchange | > 500 ms | Halt |
| Position reconciliation | local ≠ exchange position | Halt, trust exchange, alert |
| Protective stop | Every position has an **exchange-side reduce-only STOP_MARKET** placed with the entry | Missing stop → flatten |

**Kill switch:** `tradeagent kill` (CLI) or creating file `KILL` in the run dir, checked every loop and by an independent
watchdog process. It does: cancel all orders → reduce-only market close of all positions → verify flat via REST → lock the run
until a human deletes the lock. Tested against testnet in CI-adjacent smoke tests.

**Logging:** append-only JSONL per decision: `{ts, strategy, inputs_hash, inputs(summary), signal, target, risk_checks[], order, fill, pnl}`
plus the git commit and config hash. Daily rollup report.

---

## 6. Bear case: how each candidate breaks, and the live kill criteria

| Risk | Where it bites | Mitigation |
|---|---|---|
| Overfitting | S3, S6 most | Plateau test, DSR with honest trial count, one-shot holdout |
| Look-ahead | Funding/OI timestamps, bar-close fills | `available_time` store, `PointInTimeView` raises, a canary test that injects a future-leaking signal and **must** score suspiciously well |
| Survivorship | S5 | Exclude S5 unless delisted history is obtained |
| Cost sensitivity | S4, S6 | 2× cost gate |
| Regime dependence | S1 (chop), S2 (negative funding eras) | Regime-split reporting, regime filter fixed pre-holdout |
| Crowding | S2 (basis-trade products), S1 (CTA crowding) | Monitor funding compression, correlation to a simple CTA proxy |
| Liquidity traps | Liquidation cascades, weekends | Depth check before orders, size ≤ 1% of 1m volume |
| Venue risk | Exchange halt, insolvency, ADL, withdrawal freeze | Only risk capital on venue, exchange-side stops, no rehypothecated earn products |
| Infra SPOF | Single VM, single region, single data feed | Watchdog process, exchange-side stops, heartbeat alerts; second region in a later phase |

**Live kill criteria (automatic halt, needs human review before restart), per deployed strategy:**
1. Live drawdown > 1.5× the worst drawdown seen in backtest at the same vol target.
2. After ≥ 30 live trades, mean trade P&L below the backtest's 5th-percentile bootstrap mean.
3. Realized slippage > 2× modeled for 20 consecutive fills.
4. Live vs paper "shadow" divergence (same signals) > 3σ of expected tracking error.
5. Realized vol > 2× target for 5 days (sizing is broken).

---

## 7. Agenkit build plan (gates; I stop at each one for your approval)

| Gate | Deliverable | Exit criterion |
|---|---|---|
| **1 Spec** | This doc | You approve venue, instruments, limits, candidate list |
| 2 Architecture | `docs/01_ARCHITECTURE.md`, module interfaces, data schemas, live venue facts fetched from API | You approve interfaces |
| 3 Research | Data pipeline + backtester + all candidates, `reports/gate3_results.md` with the filled table and `trials.jsonl` | You pick ≤ 2 strategies to deploy (or none) |
| 4 Build (test-first) | risk gate, OMS, paper broker, live adapter, kill switch, watchdog, regime report | All tests green; kill switch demonstrated on testnet |
| 5 Review | Independent code review (leakage, risk-gate bypass, error handling) + security review of key handling | No open high-severity findings |
| 6 Ship | ≥ 4 weeks paper trading on live data → you approve → live at the **minimum order size** → size increases only with your sign-off | Kill criteria never tripped in paper |

**Repo structure (proposed)**
```
tradeagent/
  data/        # bulk download, checksum, point-in-time store, PointInTimeView
  research/    # backtester, cost model, metrics, DSR, plateau, null models, trials log
  strategies/  # s1_trend.py ... s6_seasonality.py  (pure signal functions)
  portfolio/   # vol targeting, fractional Kelly, target aggregation
  risk/        # RiskGate, limits config, kill switch, watchdog
  execution/   # OrderManager, BrokerAdapter{Paper,BinanceTestnet,BinanceLive}
  monitor/     # decision log, regime report, kill-criteria monitor, alerts
  cli.py
configs/{research,paper,live}.yaml
tests/{unit,property,integration,architecture}/
docs/  reports/
```

**Test suite (written before the code it tests)**
- Leakage: future-shift canary, `PointInTimeView` raises on t+1 access, bars aligned to `available_time`.
- Backtester: hand-computed P&L on toy series; fees/funding signs; S4 on random-walk data must lose ≈ costs.
- Risk gate (property-based, `hypothesis`): no sequence of inputs produces an order that breaks any limit; risk gate can only reduce size; daily-loss and DD halts latch.
- Kill switch: flattens from any state, idempotent, works with the main process dead (watchdog).
- Failure injection: WS disconnects, stale bars, 429/418 responses, partial fills, rejected stops, clock skew, position mismatch.
- Architecture test: nothing outside `risk/` imports `execution.OrderManager.submit`; no network calls from `strategies/`.

**First module to build:** `tradeagent/data` (point-in-time store and leak tests). Every later result depends on it,
and a leak there would quietly invalidate the whole table.

**Paper trading command (exists after Gate 4; not runnable today):**
```
python -m tradeagent run --mode paper --config configs/paper.yaml
```
Paper mode = live public market data + simulated fills with the Gate 3 cost model, plus the same orders mirrored to Binance testnet to exercise the real order path.

---

## 8. Open decisions for you (blocking Gate 1 approval)

1. **Jurisdiction / venue**: are you eligible for Binance USDⓈ-M futures? If you're in the US, perps are mostly unavailable and the venue changes (and so does this spec).
2. **Capital & risk appetite**: starting live capital and whether the default limits in §5 are acceptable.
3. **Spot leg for S2**: OK to hold spot BTC/ETH on the same venue (needed for carry)?
4. **Network access**: approve adding `data.binance.vision` and `fapi.binance.com` to this environment so Gate 3 can use real data.
5. **Hosting** for 24/7 run (a VPS you control; this cloud session is ephemeral and **cannot** host a 24/7 agent).

---

## HOW COULD THIS SYSTEM FAIL?

Ordered by how likely and how bad each failure is, survival first:

1. **There is no tradable edge after costs.** The most likely outcome. Mitigation: "deploy none" is an allowed verdict, and the gate makes it the default.
2. **Venue failure (halt, insolvency, frozen withdrawals, auto-deleveraging).** No backtest captures this. Only risk capital lives on the exchange, and S2's "delta-neutral" label hides exactly this risk.
3. **Agent bug sends wrong-size or wrong-side orders.** Worse than any market loss. Mitigation: RiskGate as the only path, property tests, exchange-side stops, reconciliation halts, smallest live size first.
4. **A leak in the backtest.** The weakest assumption in the design is that my timestamp model for funding/OI publication matches reality. If it's off, S2/S3 results are fiction. Gate 5 must check it against live captured data.
5. **The regime changes after deployment.** S1 can have year-long drawdowns in chop. That's survivable at 10% vol, but only if you accept it in advance; the kill criteria make the decision mechanical.
6. **The edge is already arbitraged.** Funding carry is visibly crowded. Trend is widely run, but it persists as a risk premium, not as an arbitrage.
7. **Higher real costs** (worse VIP tier, wider weekend spreads, slippage in cascades). Hence the 2× cost gate; S4/S6 almost certainly fail it.
8. **Data feed or host failure while in a position.** Exchange-side reduce-only stops protect positions with the bot dead. A watchdog and heartbeat alert reach you, and there's no second feed at launch: a known SPOF, accepted at minimum size.
9. **API key compromise.** Trade-only, no withdrawal, IP-whitelisted key, kept in env/secret store, never in the repo.
10. **What I'm probably missing:** tax/reporting obligations, exchange ToS changes for API trading, and the human factor of overriding the kill switch after a drawdown. Write down now what you will *not* do when it's down 10%.
