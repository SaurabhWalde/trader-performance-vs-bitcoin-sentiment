"""
analyze.py
----------
This code analyzes whether trader performance changes under different
Bitcoin market sentiment conditions (Fear vs. Greed).

It generates:
- 6 charts in outputs/figures/
- Summary tables in outputs/tables/ (.csv and .xlsx)

Run with:
    python analyze.py

Note:
Win rate is calculated using only closed trades (`closed_pnl != 0`), since
open trades have no realized profit or loss and should not be included in
the calculation.
"""

import pandas as pd
import matplotlib
matplotlib.use("Agg")   # Save figures without displaying them
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

from data_prep import build_merged_datasets

BASE_DIR = Path(__file__).resolve().parent
FIG_DIR = BASE_DIR / "outputs" / "figures"
TABLE_DIR = BASE_DIR / "outputs" / "tables"
FIG_DIR.mkdir(parents=True, exist_ok=True)
TABLE_DIR.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------------------
# Set a consistent style and color palette for all charts.
# Colors represent the different market sentiment categories.
# ---------------------------------------------------------------------------
sns.set_theme(style="whitegrid", rc={
    "axes.edgecolor": "#4a4a4a",
    "axes.titleweight": "bold",
    "axes.titlesize": 14,
    "axes.labelsize": 11,
    "figure.facecolor": "white",
})

SENTIMENT_ORDER = ["Extreme Fear", "Fear", "Neutral", "Greed", "Extreme Greed"]
SENTIMENT_COLORS = {
    "Extreme Fear": "#7B241C",   # deep red   - panic
    "Fear":         "#E74C3C",   # soft red   - caution
    "Neutral":      "#95A5A6",   # grey       - flat
    "Greed":        "#52BE80",   # soft green - optimism
    "Extreme Greed":"#145A32",   # deep green - euphoria
}
PALETTE = [SENTIMENT_COLORS[s] for s in SENTIMENT_ORDER]


def save(fig, name: str):
    """Save a figure with a consistent layout."""
    fig.tight_layout()
    fig.savefig(FIG_DIR / f"{name}.png", dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"Saved outputs/figures/{name}.png")


def main():
    trades, daily = build_merged_datasets()

    # Remove trades without matching sentiment data.
    trades = trades.dropna(subset=["sentiment"]).copy()
    daily = daily.dropna(subset=["sentiment"]).copy()
    trades["sentiment"] = pd.Categorical(trades["sentiment"], categories=SENTIMENT_ORDER, ordered=True)
    daily["sentiment"] = pd.Categorical(daily["sentiment"], categories=SENTIMENT_ORDER, ordered=True)

    # -----------------------------------------------------------------
    # 1. Average / total PnL per trade, by sentiment
    # -----------------------------------------------------------------
    # Calculate the average and total PnL for each sentiment category.
    pnl_by_sentiment = (
        trades.groupby("sentiment", observed=True)["closed_pnl"]
        .agg(mean="mean", total="sum", trades="count")
        .reindex(SENTIMENT_ORDER)
    )
    pnl_by_sentiment.to_csv(TABLE_DIR / "pnl_by_sentiment.csv")

    fig, ax = plt.subplots(figsize=(8, 5))
    sns.barplot(x=pnl_by_sentiment.index, y=pnl_by_sentiment["mean"], hue=pnl_by_sentiment.index,
                palette=PALETTE, legend=False, ax=ax)
    ax.set_title("Average Closed PnL per Trade, by Market Sentiment")
    ax.set_ylabel("Average Closed PnL (USD)")
    ax.set_xlabel("")
    ax.axhline(0, color="black", linewidth=0.8)
    for i, v in enumerate(pnl_by_sentiment["mean"]):
        ax.text(i, v + (1 if v >= 0 else -3), f"${v:,.0f}", ha="center", fontsize=9, fontweight="bold")
    save(fig, "01_avg_pnl_by_sentiment")

    # -----------------------------------------------------------------
    # 2. Win rate by sentiment (CORRECTED — only counts closed trades)
    # -----------------------------------------------------------------
    # Calculate the win rate using only closed trades.
    closed_trades = trades[trades["is_closed_trade"]]
    win_rate_by_sentiment = (
        closed_trades.groupby("sentiment", observed=True)["closed_pnl"]
        .apply(lambda x: (x > 0).mean() * 100)
        .reindex(SENTIMENT_ORDER)
    )
    win_rate_by_sentiment.name = "win_rate_pct"
    win_rate_by_sentiment.to_csv(TABLE_DIR / "win_rate_by_sentiment.csv")

    fig, ax = plt.subplots(figsize=(8, 5))
    sns.barplot(x=win_rate_by_sentiment.index, y=win_rate_by_sentiment.values, hue=win_rate_by_sentiment.index,
                palette=PALETTE, legend=False, ax=ax)
    ax.set_title("Win Rate by Market Sentiment (Closed Trades Only)")
    ax.set_ylabel("Win Rate (%)")
    ax.set_xlabel("")
    ax.axhline(50, color="black", linestyle="--", linewidth=1, label="Coin-flip (50%)")
    ax.set_ylim(0, 100)
    for i, v in enumerate(win_rate_by_sentiment.values):
        ax.text(i, v + 1.5, f"{v:.1f}%", ha="center", fontsize=9, fontweight="bold")
    ax.legend(loc="lower right", fontsize=9)
    save(fig, "02_win_rate_by_sentiment")

    # -----------------------------------------------------------------
    # 3. Trading volume & activity by sentiment
    # -----------------------------------------------------------------
   # Calculate trading volume and trade count for each sentiment category.
    volume_by_sentiment = trades.groupby("sentiment", observed=True)["size_usd"].sum().reindex(SENTIMENT_ORDER)
    trades_count_by_sentiment = trades.groupby("sentiment", observed=True).size().reindex(SENTIMENT_ORDER)

    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    sns.barplot(x=volume_by_sentiment.index, y=volume_by_sentiment.values / 1e6, hue=volume_by_sentiment.index,
                palette=PALETTE, legend=False, ax=axes[0])
    axes[0].set_title("Total Trading Volume by Sentiment")
    axes[0].set_ylabel("Volume (Millions USD)")
    axes[0].set_xlabel("")
    axes[0].tick_params(axis="x", rotation=20)

    sns.barplot(x=trades_count_by_sentiment.index, y=trades_count_by_sentiment.values, hue=trades_count_by_sentiment.index,
                palette=PALETTE, legend=False, ax=axes[1])
    axes[1].set_title("Number of Trades by Sentiment")
    axes[1].set_ylabel("Trade Count")
    axes[1].set_xlabel("")
    axes[1].tick_params(axis="x", rotation=20)
    save(fig, "03_volume_and_activity_by_sentiment")

    # -----------------------------------------------------------------
    # 4. Buy vs Sell behavior by sentiment
    # -----------------------------------------------------------------
    # Compare buy and sell activity across sentiment categories.
    side_sentiment = pd.crosstab(trades["sentiment"], trades["side"], normalize="index").reindex(SENTIMENT_ORDER) * 100

    fig, ax = plt.subplots(figsize=(9, 5))
    side_sentiment.plot(kind="bar", stacked=True, ax=ax, color=["#2E86C1", "#CB4335"])
    ax.set_title("Buy vs. Sell Share of Trades, by Market Sentiment")
    ax.set_ylabel("Share of Trades (%)")
    ax.set_xlabel("")
    ax.tick_params(axis="x", rotation=20)
    ax.legend(title="Side", loc="upper right")
    save(fig, "04_buy_sell_ratio_by_sentiment")

    # -----------------------------------------------------------------
    # 5. Distribution of PnL per trade, by sentiment
    # -----------------------------------------------------------------
    # Use only closed trades and clip the displayed PnL values to the
    # 1st and 99th percentiles to reduce the effect of extreme outliers.
    # This only changes the visualization, not the underlying data.
    closed_for_plot = trades[trades["is_closed_trade"]].copy()
    lo, hi = closed_for_plot["closed_pnl"].quantile([0.01, 0.99])
    closed_for_plot["closed_pnl_clipped"] = closed_for_plot["closed_pnl"].clip(lo, hi)

    fig, ax = plt.subplots(figsize=(9, 5))
    sns.boxplot(data=closed_for_plot, x="sentiment", y="closed_pnl_clipped", order=SENTIMENT_ORDER,
                hue="sentiment", palette=PALETTE, legend=False, ax=ax, showfliers=False)
    ax.set_title("Distribution of Closed PnL per Trade, by Sentiment\n(closed trades only, view clipped at 1st/99th percentile)")
    ax.set_ylabel("Closed PnL (USD)")
    ax.set_xlabel("")
    ax.axhline(0, color="black", linewidth=0.8)
    save(fig, "05_pnl_distribution_by_sentiment")

    # -----------------------------------------------------------------
    # 6. Daily total PnL vs. sentiment score over time
    # -----------------------------------------------------------------
    # Compare daily total PnL with the daily Fear & Greed Index score.
    daily_market = (
        trades.groupby("date")
        .agg(total_pnl=("closed_pnl", "sum"), sentiment_score=("sentiment_score", "first"))
        .reset_index()
    )
    daily_market["date"] = pd.to_datetime(daily_market["date"])
    daily_market = daily_market.sort_values("date")

    fig, ax1 = plt.subplots(figsize=(13, 5))
    ax2 = ax1.twinx()
    ax1.bar(daily_market["date"], daily_market["total_pnl"], color="#2E86C1", alpha=0.55, width=1.0, label="Total Daily PnL")
    ax2.plot(daily_market["date"], daily_market["sentiment_score"], color="#E67E22", linewidth=1.6, label="Sentiment Score")
    ax1.set_ylabel("Total Daily Closed PnL (USD)", color="#2E86C1")
    ax2.set_ylabel("Fear/Greed Score (0 = Extreme Fear, 100 = Extreme Greed)", color="#E67E22")
    ax1.set_title("Daily Total Trader PnL vs. Market Sentiment Score, Over Time")
    ax1.axhline(0, color="black", linewidth=0.6)
    save(fig, "06_daily_pnl_vs_sentiment_timeseries")

    # -----------------------------------------------------------------
    # 7. Correlation check
    # -----------------------------------------------------------------
    # Calculate the correlation between sentiment score and trading performance.
    corr_pnl = daily_market[["total_pnl", "sentiment_score"]].corr().iloc[0, 1]
    corr_win = daily[["win_rate", "sentiment_score"]].corr().iloc[0, 1]
    print(f"\nCorrelation between daily total PnL and sentiment score: {corr_pnl:.4f}")
    print(f"Correlation between per-account daily win rate and sentiment score: {corr_win:.4f}")

    # -----------------------------------------------------------------
    # 8. Account-level performance
    # -----------------------------------------------------------------
    account_perf = (
        daily.groupby("account", observed=True)
        .agg(total_pnl=("total_pnl", "sum"), avg_win_rate=("win_rate", "mean"), num_days=("date", "count"))
        .sort_values("total_pnl", ascending=False)
    )
    account_perf.to_csv(TABLE_DIR / "account_performance_ranked.csv")

    # -----------------------------------------------------------------
    # Create the final summary table.
    # -----------------------------------------------------------------
    summary = pd.DataFrame({
        "avg_pnl_per_trade": pnl_by_sentiment["mean"],
        "total_pnl": pnl_by_sentiment["total"],
        "trade_count": pnl_by_sentiment["trades"],
        "win_rate_pct": win_rate_by_sentiment,
        "total_volume_usd": volume_by_sentiment,
    })
    summary.to_csv(TABLE_DIR / "summary_by_sentiment.csv")

    # Save all tables to a single Excel workbook.
    with pd.ExcelWriter(TABLE_DIR / "all_tables.xlsx") as writer:
        summary.to_excel(writer, sheet_name="summary_by_sentiment")
        pnl_by_sentiment.to_excel(writer, sheet_name="pnl_by_sentiment")
        win_rate_by_sentiment.to_frame().to_excel(writer, sheet_name="win_rate_by_sentiment")
        account_perf.to_excel(writer, sheet_name="account_performance")

    print("\n=== Final Summary Table ===")
    print(summary)
    print("\nAll tables saved to outputs/tables/ (individual .csv files + all_tables.xlsx)")
    print("All charts saved to outputs/figures/")


if __name__ == "__main__":
    main()
