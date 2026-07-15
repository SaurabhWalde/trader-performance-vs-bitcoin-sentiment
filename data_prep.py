"""
data_prep.py
------------

This code loads, cleans, and prepares the trading and market sentiment
datasets for analysis. It standardizes column names, converts data types,
and merges the trade data with the daily Fear & Greed Index based on the
trade date.
"""

import pandas as pd
import numpy as np
from pathlib import Path

# Define the paths to the input datasets.
BASE_DIR = Path(__file__).resolve().parent
TRADES_PATH = BASE_DIR / "data" / "historical_data.csv"
SENTIMENT_PATH = BASE_DIR / "data" / "fear_greed_index.csv"


def load_sentiment() -> pd.DataFrame:
    """
    Load and prepare the Fear & Greed Index dataset.
    """
    fg = pd.read_csv(SENTIMENT_PATH)

    # Convert the date column to a datetime format.
    fg["date"] = pd.to_datetime(fg["date"]).dt.date

    # Keep the required columns and rename them.
    fg = fg[["date", "value", "classification"]].rename(
        columns={"value": "sentiment_score", "classification": "sentiment"}
    )

    # Create a simplified sentiment grouping.
    fg["sentiment_group"] = fg["sentiment"].map({
        "Extreme Fear": "Fear",
        "Fear": "Fear",
        "Neutral": "Neutral",
        "Greed": "Greed",
        "Extreme Greed": "Greed",
    })

    return fg


def load_trades() -> pd.DataFrame:
    """
    Load and prepare the Hyperliquid trading dataset.
    """
    df = pd.read_csv(TRADES_PATH)

    df = df.rename(columns={
        "Account": "account",
        "Coin": "coin",
        "Execution Price": "execution_price",
        "Size Tokens": "size_tokens",
        "Size USD": "size_usd",
        "Side": "side",
        "Timestamp IST": "timestamp_ist",
        "Start Position": "start_position",
        "Direction": "direction",
        "Closed PnL": "closed_pnl",
        "Fee": "fee",
    })

    # Convert timestamps to datetime format.
    df["timestamp_ist"] = pd.to_datetime(
        df["timestamp_ist"], format="%d-%m-%Y %H:%M", errors="coerce"
    )
    df["date"] = df["timestamp_ist"].dt.date

    # Remove rows with invalid timestamps.
    before = len(df)
    df = df.dropna(subset=["date"])
    after = len(df)
    if before != after:
        print(f"[load_trades] Dropped {before - after} rows with unreadable timestamps.")

    # Identify trades with realized profit or loss.
    df["is_closed_trade"] = df["closed_pnl"] != 0

    return df


def build_merged_datasets():
    """
    Merge the trade and sentiment datasets and return both the trade-level
    and daily aggregated datasets.
    """
    trades = load_trades()
    sentiment = load_sentiment()

    trades_merged = trades.merge(sentiment, on="date", how="left")

    daily = (
        trades_merged
        .groupby(["date", "account"], as_index=False)
        .agg(
            total_pnl=("closed_pnl", "sum"),
            num_trades=("closed_pnl", "count"),
            num_closed_trades=("is_closed_trade", "sum"),   # Number of closed trades
            total_volume_usd=("size_usd", "sum"),
            avg_trade_size_usd=("size_usd", "mean"),
            win_trades=("closed_pnl", lambda x: (x > 0).sum()),
        )
    )

    # Calculate the win rate using only closed trades.
    daily["win_rate"] = daily["win_trades"] / daily["num_closed_trades"].replace(0, np.nan)

    daily = daily.merge(sentiment, on="date", how="left")

    return trades_merged, daily


if __name__ == "__main__":
    trades_merged, daily = build_merged_datasets()
    print("Trade-level merged shape:", trades_merged.shape)
    print("Daily aggregated shape:", daily.shape)
    print("\nTrades with no matching sentiment date:", trades_merged["sentiment"].isna().sum())
    print("\nSample of daily aggregated rows:\n", daily.head())
