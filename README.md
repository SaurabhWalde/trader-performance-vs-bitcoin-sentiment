# Trader Performance vs. Bitcoin Market Sentiment

This project analyzes whether Hyperliquid trader performance (profit, win rate,
position size, and buy/sell behavior) changes under different Bitcoin market
sentiment conditions (Fear and Greed).

The win-rate calculation uses only closed trades (`closed_pnl != 0`) to ensure
that open positions are not included in the performance metrics.

## Folder Structure

```text
trader-performance-vs-bitcoin-sentiment/
├── data/
│   ├── historical_data.csv       # Raw Hyperliquid trade data (211,224 trades)
│   └── fear_greed_index.csv      # Daily Bitcoin Fear & Greed Index (2018–2025)
├── notebooks/
│   └── analysis.ipynb            # Jupyter notebook containing the complete analysis
├── outputs/
│   ├── figures/                  # Generated charts
│   └── tables/                   # Summary tables (.csv and .xlsx)
├── data_prep.py                  # Loads, cleans, and merges the datasets
├── analyze.py                    # Performs the analysis and generates outputs
├── requirements.txt
├── REPORT.md                     # Summary of the analysis and findings
└── README.md                     # Project documentation
```

## Setup in VS Code

1. **Open the project folder in VS Code**
   - `File` → `Open Folder...`
   - Select the `trader_sentiment_analysis` folder.

2. **Open a terminal** (`Ctrl + ``) and install the required packages:

   ```bash
   pip install -r requirements.txt
   ```

3. **Select the Python interpreter**
   - Press `Ctrl + Shift + P`
   - Choose **Python: Select Interpreter**
   - Select the Python environment where the requirements were installed.

4. **Run the analysis**

   ```bash
   python data_prep.py
   python analyze.py
   ```

   Alternatively, open `notebooks/analysis.ipynb` in VS Code and run all cells.

## Project Files

- **`data_prep.py`** — Loads, cleans, and merges the trading and sentiment datasets.
- **`analyze.py`** — Performs the analysis and generates the charts and summary tables.
- **`notebooks/analysis.ipynb`** — Contains the complete analysis in Jupyter Notebook format.

## Outputs

- `outputs/figures/` — Generated charts.
- `outputs/tables/` — Summary tables in CSV and Excel formats.
- `REPORT.md` — Summary of the analysis, results, and conclusions.

## Notes

- Win rate is calculated using **closed trades only** (`closed_pnl != 0`).
- This analysis identifies relationships between trader performance and market sentiment but does not establish causation.
- The daily Fear & Greed Index score shows little linear relationship with daily trading profit (correlation ≈ -0.08).
- Trading performance is concentrated among a small number of accounts, so the results should be interpreted within the context of this dataset.

For additional details, charts, and results, refer to **`REPORT.md`**.