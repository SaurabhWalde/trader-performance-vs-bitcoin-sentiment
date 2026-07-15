# Trader Performance vs. Bitcoin Market Sentiment

## What I was trying to find out

I wanted to see if trader performance on Hyperliquid actually changes depending
on whether the overall Bitcoin market is fearful or greedy that day. Basically:
does sentiment matter for how well people trade, or is it just noise?

## The data I used

I worked with two files:

- `historical_data.csv` — 211,224 individual trades from Hyperliquid, across
  32 accounts and 246 different coins. Has account, coin, price, size, side,
  timestamp, closed PnL, fees, etc.
- `fear_greed_index.csv` — the daily Bitcoin Fear & Greed Index, 2,644 days of
  data going back to 2018, classifying each day as Extreme Fear, Fear,
  Neutral, Greed, or Extreme Greed.

I joined these two on date, so every trade got tagged with whatever the
sentiment was that day. Only 6 out of 211,224 trades didn't have a matching
sentiment date, so I just dropped those — not worth worrying about.

## Methodology note on win rate

Roughly half of all rows in this dataset are trades that only *open* a
position — they haven't been closed yet, so they show `closed_pnl == 0`.
Since those trades are neither a win nor a loss (they simply haven't
resolved), win rate here is calculated as (winning trades) / (closed
trades only), not / (all trades). This gives an accurate picture of how
often traders actually won once a position was closed out. The same
filtering is applied to the PnL distribution chart, so the zero-PnL
opening trades don't crowd out the real win/loss spread.

## What I found

### Average profit per trade is highest during Extreme Greed and Fear

| Sentiment | Avg PnL/Trade | Total PnL | Trade Count | Win Rate | Total Volume |
|---|---:|---:|---:|---:|---:|
| Extreme Fear | $34.54 | $739,110 | 21,400 | 76.2% | $114.5M |
| Fear | $54.29 | $3,357,155 | 61,837 | 87.3% | $483.3M |
| Neutral | $34.31 | $1,292,921 | 37,686 | 82.4% | $180.2M |
| Greed | $42.74 | $2,150,129 | 50,303 | 76.9% | $288.6M |
| Extreme Greed | $67.89 | $2,715,171 | 39,992 | 89.2% | $124.5M |

![Average Closed PnL per Trade by Market Sentiment](outputs/figures/01_avg_pnl_by_sentiment.png)

The average trade was most profitable during Extreme Greed and Fear, and
least profitable during Neutral and Extreme Fear. What I found interesting is
that win rate doesn't follow a clean line from Fear to Greed — Extreme Greed
has the best win rate (89.2%), but plain Greed is actually just as low as
Extreme Fear (both around 76-77%). So it's not simply "the greedier it gets,
the better people do."

![Win Rate by Market Sentiment (Closed Trades Only)](outputs/figures/02_win_rate_by_sentiment.png)

Here's the spread of individual trade outcomes behind those averages —
worth a look since a few big wins/losses can otherwise hide in a simple
average:

![Distribution of Closed PnL per Trade by Sentiment](outputs/figures/05_pnl_distribution_by_sentiment.png)

### People trade a lot more during Fear than during Greed

Fear had both the most trades (61,837) and the most dollar volume ($483M) —
noticeably more than Extreme Greed, which only saw 39,992 trades and $124.5M.
That actually makes sense to me: fear tends to bring out more activity in
general (people panic-selling, others buying dips, liquidations happening),
while a greedy market tends to be a calmer, steadier grind upward.

![Total Trading Volume and Trade Count by Sentiment](outputs/figures/03_volume_and_activity_by_sentiment.png)

### Sell-side activity spikes during Extreme Greed

The buy/sell split stays pretty balanced across most sentiment categories,
but during Extreme Greed, sell trades jump to about 55% of all activity.
That lines up with what I'd expect — when things get euphoric, some traders
start taking profit or fading the rally instead of chasing it higher.

![Buy vs Sell Share of Trades by Market Sentiment](outputs/figures/04_buy_sell_ratio_by_sentiment.png)

### Sentiment barely correlates with daily PnL

I checked whether the raw 0–100 sentiment score has a straight-line
relationship with daily PnL, and it really doesn't:

- Sentiment score vs. daily total PnL: **-0.08**
- Sentiment score vs. daily win rate: **+0.05**

![Daily Total Trader PnL vs. Market Sentiment Score Over Time](outputs/figures/06_daily_pnl_vs_sentiment_timeseries.png)

Both are basically zero. This tells me the differences I found above aren't
about sentiment smoothly predicting performance — they're more about
behavior shifting between distinct states (Fear vs. Greed as categories),
not sentiment acting like a dial you can read off directly. Makes sense,
since sentiment is one single daily number and PnL depends on a lot of
other things — which coin, position size, entry timing, and just how good
the trader is.

### A handful of accounts are doing most of the work

- The top account made **+$2.14M** across 256 trading days.
- The second-best made **+$1.60M** in just 24 days.
- The worst-performing account lost **-$167.6K** over 92 days.
- The top 2 accounts (out of 32 total) account for about **36.5%** of all
  the profit in this dataset.
- **3 of the 32 accounts** ended up net negative overall.

This is the part I'd flag most — any claim like "traders do better during
Greed" is really being driven by a fairly small number of very active
accounts, not a broad pattern across everyone. Good win rates on average
don't mean every single trader made money.

## What I'd take away from this

1. **Don't assume Greed = profit and Fear = losses.** In this data, plain
   Fear was actually more profitable per trade than plain Greed, and saw way
   more volume. I wouldn't have guessed that going in.
2. **Win rate is solid everywhere (76%+).** Even during Extreme Fear, traders
   were still winning the majority of their closed trades. It's not as bad
   as I originally thought before I caught my calculation mistake.
3. **Watch the sell-side spike during Extreme Greed** — that felt like the
   clearest behavioral signal in the whole dataset.
4. **Sentiment alone isn't a great predictor.** The correlation is basically
   zero, so I wouldn't build a strategy that just reacts to the sentiment
   score directly — it'd need to be combined with other signals.
5. **Which account is trading probably matters more than market mood.** The
   spread between the best and worst accounts is way bigger than any
   difference between sentiment categories.

## Files I generated

```
outputs/
├── figures/
│   ├── 01_avg_pnl_by_sentiment.png
│   ├── 02_win_rate_by_sentiment.png
│   ├── 03_volume_and_activity_by_sentiment.png
│   ├── 04_buy_sell_ratio_by_sentiment.png
│   ├── 05_pnl_distribution_by_sentiment.png
│   └── 06_daily_pnl_vs_sentiment_timeseries.png
└── tables/
    ├── pnl_by_sentiment.csv
    ├── win_rate_by_sentiment.csv
    ├── summary_by_sentiment.csv
    ├── account_performance_ranked.csv
    └── all_tables.xlsx
```

## Things I'd still be careful about

- There's no leverage column in this dataset, so I couldn't factor that in
  at all — would've liked to have it.
- Sentiment is just one number per day for the whole market — it doesn't
  capture how sentiment might shift within a single day, which probably
  matters for short-term trades.
- May–Nov 2023 barely has any trades (a few hundred a month), so I wouldn't
  put much weight on conclusions from that specific window. Most of the data
  (about 90%) is from Nov 2024 onward.
- A few really big trades skew the PnL numbers, so for the boxplot chart I
  clipped the *view* at the 1st/99th percentile just so it's readable — none
  of the actual numbers in the tables are touched by this, only that one chart.
- Everything here is correlation, not causation — I'm not claiming sentiment
  *causes* any of this, just that it lines up this way in the data.
- This is only 32 accounts on one exchange, so I wouldn't assume it
  generalizes to how all crypto traders behave.