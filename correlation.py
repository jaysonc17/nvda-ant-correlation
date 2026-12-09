#!/usr/bin/env python3
"""Price correlation between NVDA and ANT (Anthropic).

Usage:
    python correlation.py                      # download via yfinance
    python correlation.py --nvda n.csv --ant a.csv   # use CSV exports instead

CSV files need a date column (Date) and a close column (Close or Adj Close).
Correlation is computed on daily returns (not raw prices, which give
misleadingly high correlations for any two trending series).
"""
import argparse
import sys

import pandas as pd


def load_csv(path: str) -> pd.Series:
    df = pd.read_csv(path, parse_dates=["Date"], index_col="Date")
    col = "Adj Close" if "Adj Close" in df.columns else "Close"
    return df[col].sort_index()


def load_yf(ticker: str, start: str | None) -> pd.Series:
    import yfinance as yf

    df = yf.download(ticker, start=start, period=None if start else "3mo",
                     auto_adjust=True, progress=False)
    if df.empty:
        sys.exit(f"No data returned for {ticker}")
    close = df["Close"]
    if isinstance(close, pd.DataFrame):  # newer yfinance returns a 1-col frame
        close = close.iloc[:, 0]
    close.index = pd.to_datetime(close.index).tz_localize(None)
    return close


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--nvda", help="CSV of NVDA prices")
    p.add_argument("--ant", help="CSV of ANT prices")
    p.add_argument("--start", default="2026-11-19", help="start date (ANT IPO day)")
    p.add_argument("--ant-ticker", default="ANT")
    args = p.parse_args()

    if args.nvda and args.ant:
        nvda, ant = load_csv(args.nvda), load_csv(args.ant)
    else:
        nvda = load_yf("NVDA", args.start)
        ant = load_yf(args.ant_ticker, args.start)

    prices = pd.concat({"NVDA": nvda, "ANT": ant}, axis=1).dropna()
    rets = prices.pct_change().dropna()
    n = len(rets)

    print(f"Overlap: {prices.index[0].date()} -> {prices.index[-1].date()} "
          f"({len(prices)} days, {n} daily returns)\n")
    print("Last closes:")
    print(prices.tail(5).round(2).to_string(), "\n")
    print(f"Price correlation  (Pearson): {prices['NVDA'].corr(prices['ANT']):+.3f}")
    print(f"Return correlation (Pearson): {rets['NVDA'].corr(rets['ANT']):+.3f}")
    # Spearman = Pearson on ranks (avoids a scipy dependency)
    ranks = rets.rank()
    print(f"Return correlation (Spearman): {ranks['NVDA'].corr(ranks['ANT']):+.3f}")
    if n < 30:
        print(f"\nWarning: only {n} observations -- treat these numbers as "
              "anecdotal, not statistically meaningful.")


if __name__ == "__main__":
    main()
