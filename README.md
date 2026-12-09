# NVDA vs ANT correlation

A small script that measures how closely Nvidia (`NVDA`) and Anthropic (`ANT`) stock prices move together.

It reports three numbers:

- **Price correlation (Pearson)** on raw closing prices. Treat this one with caution: any two trending series can look correlated or anti-correlated on levels alone.
- **Return correlation (Pearson)** on daily percent changes. This is the more meaningful measure.
- **Return correlation (Spearman)** on the ranks of daily returns. It is less sensitive to a few outsized moves.

## Setup

Requires Python 3.10+.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Usage

Download prices with yfinance, starting from the ANT IPO date (default `2026-11-19`):

```bash
python correlation.py
```

Choose a different start date or ticker:

```bash
python correlation.py --start 2026-12-01
python correlation.py --ant-ticker ANT
```

Or use your own CSV exports instead of downloading:

```bash
python correlation.py --nvda nvda.csv --ant ant.csv
```

CSV files need a `Date` column and a `Close` (or `Adj Close`) column.

## Example output

```
Overlap: 2026-11-19 -> 2026-12-08 (13 days, 12 daily returns)

Price correlation  (Pearson): -0.300
Return correlation (Pearson): +0.180
Return correlation (Spearman): +0.497

Warning: only 12 observations -- treat these numbers as anecdotal, not statistically meaningful.
```

## Caveats

- ANT has only a few weeks of trading history, so the correlation is based on very few observations. The script prints a warning when there are fewer than 30.
- Only dates where both stocks traded are used.
- Data comes from Yahoo Finance via `yfinance`, an unofficial interface that can change or break.
- This is a descriptive statistic, not investment advice.
