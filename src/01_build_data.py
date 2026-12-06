# 01_build_data.py  (Member 1 - Data lead)
#
# Builds the two files Sophia's scripts (03 and 04) read. Columns follow DATA_CONTRACT.md:
#   data/clean/fund_month.parquet   one row per fund per month
#   data/clean/fund_day.parquet     one row per fund per trading day
#
# Run from the repo's top folder:   python src/01_build_data.py
# Needs: pip install pandas-datareader   (same package as the FRED notebook)
#
# Inputs, made by src/00_build_ticker_list.py:
#   inputs/tickers.csv          the active share classes (ticker, fund_id, oldest_class, ...)
#   inputs/expense_ratios.csv   ticker, exp_ratio, named_bench, manager, source_url, date_checked
#
# Cleaning rules (each one prints how many rows it removes - the numbers go in the report):
#   C1  Days with no price are dropped, never filled.
#   C2  Bad Yahoo prices: a DAILY return beyond +/-20% (the biggest real market day in our
#       sample is under 10%) removes that fund-day and the fund's whole month.
#   C3  Only dates that also have French factors are kept.
import os
import time

import pandas as pd
import pandas_datareader.data as web
import yfinance as yf

BENCH = "SPY"                             # S&P 500 ETF: the benchmark
START = "1994-12-01"                      # one month before 1995, so Jan 1995 has a return
PRICE_FILE = "data/raw/prices.parquet"    # saved prices, so Yahoo is asked only once

os.makedirs("data/raw", exist_ok=True)    # git does not keep empty folders
os.makedirs("data/clean", exist_ok=True)


# ---------- Step 1: the ticker list ----------
ticker_info = pd.read_csv("inputs/tickers.csv")
tickers = ticker_info["ticker"].tolist()
print("Share classes on our list:", len(tickers), "in", ticker_info["fund_id"].nunique(), "funds")


# ---------- Step 2: download prices ONCE ----------
# Only tickers that are not in prices.parquet yet are downloaded, and added to the file.
# So after the list grows (all share classes instead of one per fund) only the new ones are asked.
# Tickers Yahoo had nothing for are remembered in TRIED_FILE so they are not asked every run.
TRIED_FILE = "data/raw/prices_tried.csv"
if os.path.exists(PRICE_FILE):
    prices = pd.read_parquet(PRICE_FILE)
else:
    prices = pd.DataFrame()
tried = pd.read_csv(TRIED_FILE)["ticker"].tolist() if os.path.exists(TRIED_FILE) else []
missing = [t for t in tickers + [BENCH] if t not in prices.columns and t not in tried]
print("Tickers to download:", len(missing), "(already saved:", prices.shape[1], ")")

if len(missing) > 0:
    pieces = [prices]
    for i in range(0, len(missing), 50):              # Yahoo blocks huge requests: 50 at a time
        batch = missing[i:i + 50]
        print("Downloading", i, "to", i + len(batch), "of", len(missing))
        raw = yf.download(batch, start=START, auto_adjust=False, progress=False)
        adj = raw["Adj Close"]                        # adjusted close includes distributions
        if isinstance(adj, pd.Series):                # a batch of one ticker comes back as a Series
            adj = adj.to_frame(batch[0])
        pieces.append(adj.dropna(axis=1, how="all"))  # leave out tickers with no prices at all
        time.sleep(2)                                 # be polite to Yahoo
    prices = pd.concat(pieces, axis=1)                # put the batches side by side
    prices = prices.loc[:, ~prices.columns.duplicated()]
    prices.to_parquet(PRICE_FILE)
    pd.DataFrame({"ticker": tried + missing}).to_csv(TRIED_FILE, index=False)
    print("Saved", PRICE_FILE, "- write today's date in the source log in DATA_DICTIONARY.md")

prices = pd.read_parquet(PRICE_FILE)
prices = prices.reindex(columns=tickers + [BENCH])    # exactly our funds + SPY, in that order
print("Price table:", prices.shape[0], "days x", prices.shape[1], "tickers")


# ---------- Step 3: share classes with no prices at all ----------
# These are download failures, NOT a count of dead funds: the screener only lists funds
# that still exist today, so closed funds never reach our list (the report must say so).
n_prices = prices.count()                             # number of prices per ticker
no_data = n_prices[n_prices == 0].index.tolist()
print("Tickers with NO price data:", len(no_data), no_data)


# ---------- Step 4: daily and monthly returns ----------
daily = prices.pct_change(fill_method=None)           # fill_method=None: a missing price stays missing
month_prices = prices.resample("ME").last()           # last price of each month
monthly = month_prices.pct_change(fill_method=None)

# first month with a price, for every fund (before we cut to the two eras)
first = month_prices.reset_index().melt(id_vars="Date", var_name="ticker", value_name="price")
first = first.dropna()
first["first_month"] = first["Date"].dt.strftime("%Y-%m")
first_month = first.groupby("ticker")["first_month"].min().reset_index()

# keep only the two eras: dot-com 1995-2002 and AI 2022 onward
# (Sophia's quant_common.py drops the partial year 2026 itself)
year = daily.index.year
daily = daily[((year >= 1995) & (year <= 2002)) | (year >= 2022)]
year = monthly.index.year
monthly = monthly[((year >= 1995) & (year <= 2002)) | (year >= 2022)]


# ---------- Step 5: wide table -> long table (one row per fund per date) ----------
day = daily.reset_index().melt(id_vars="Date", var_name="ticker", value_name="ret")
day = day.rename(columns={"Date": "date"})
rows_before = len(day)
day = day.dropna()                                    # C1: drop days with no price, never fill
print("C1 removed", rows_before - len(day), "empty fund-days (days before a fund existed, gaps)")

month = monthly.reset_index().melt(id_vars="Date", var_name="ticker", value_name="ret_net")
month["month"] = month["Date"].dt.strftime("%Y-%m")
month = month.drop(columns="Date")
month = month.dropna()

# SPY's return becomes its own column, bench_ret, next to every fund-month
spy = month[month["ticker"] == BENCH][["month", "ret_net"]]
spy = spy.rename(columns={"ret_net": "bench_ret"})
month = month[month["ticker"] != BENCH]
month = month.merge(spy, on="month", how="left")

day = day[day["ticker"] != BENCH]                     # the daily file has no benchmark column


# ---------- Step 6: C2, remove bad Yahoo prices ----------
day["month"] = day["date"].dt.strftime("%Y-%m")
bad_days = day[day["ret"].abs() > 0.20]               # a fund moving 20% in one day: a price error
bad_days.to_csv("data/raw/bad_price_days.csv", index=False)
bad_months = bad_days[["ticker", "month"]].drop_duplicates()
print("C2 found", len(bad_days), "fund-days beyond +/-20% in", bad_days["ticker"].nunique(), "funds")

# indicator=True adds a column _merge: "both" = this fund-month is a bad one
month = month.merge(bad_months, on=["ticker", "month"], how="left", indicator=True)
day = day.merge(bad_months, on=["ticker", "month"], how="left", indicator=True)
print("C2 removed", (month["_merge"] == "both").sum(), "fund-months and",
      (day["_merge"] == "both").sum(), "fund-days")
month = month[month["_merge"] == "left_only"].drop(columns="_merge")
day = day[day["_merge"] == "left_only"].drop(columns=["_merge", "month"])


# ---------- Step 7: Ken French factors (pandas_datareader, like the FRED notebook) ----------
# [0] is the first table in each file: the monthly or daily returns (value-weighted for industries)
ff_day = web.DataReader("F-F_Research_Data_Factors_daily", "famafrench", start=START)[0]
ind_day = web.DataReader("12_Industry_Portfolios_daily", "famafrench", start=START)[0]
ff_month = web.DataReader("F-F_Research_Data_Factors", "famafrench", start=START)[0]
ind_month = web.DataReader("12_Industry_Portfolios", "famafrench", start=START)[0]

ff_day["tech_ret"] = ind_day["BusEq"]                 # Business Equipment = our tech factor
ff_month["tech_ret"] = ind_month["BusEq"]

ff_day = ff_day / 100                                 # French publishes PERCENTS -> decimals
ff_month = ff_month / 100

new_names = {"Mkt-RF": "mkt_rf", "SMB": "smb", "HML": "hml", "RF": "rf"}
ff_day = ff_day.rename(columns=new_names).reset_index()
ff_month = ff_month.rename(columns=new_names).reset_index()

# dates in the same format as our fund data
# French dates come back as periods or as dates depending on the pandas version; this works for both
ff_day["date"] = pd.PeriodIndex(ff_day["Date"], freq="D").to_timestamp()
ff_month["month"] = pd.PeriodIndex(ff_month["Date"], freq="M").astype(str)   # "2026-09"
ff_day = ff_day.drop(columns="Date")
ff_month = ff_month.drop(columns="Date")
print("French factors end in", ff_month["month"].max())


# ---------- Step 8: merge everything ----------
# C3, inner merge: keep only dates that have BOTH a fund return and French factors
rows_before = len(month)
day = day.merge(ff_day, on="date", how="inner")
month = month.merge(ff_month, on="month", how="inner")
print("C3 removed", rows_before - len(month), "fund-months with no French factors")

# fund_id: which fund each share class belongs to (the Quant scripts cluster on it)
month = month.merge(ticker_info[["ticker", "fund_id"]], on="ticker", how="left")
day = day.merge(ticker_info[["ticker", "fund_id"]], on="ticker", how="left")

info = pd.read_csv("inputs/expense_ratios.csv")
info = info[["ticker", "exp_ratio", "named_bench", "manager"]]
month = month.merge(info, on="ticker", how="left")
month = month.merge(first_month, on="ticker", how="left")
print("Funds still missing an expense ratio:", month[month["exp_ratio"].isna()]["ticker"].nunique())


# ---------- Step 9: checks ----------
month["year"] = month["month"].str[:4].astype(int)

# Sophia's loader stops if any return is above 100%. After C2 there should be none.
too_big = month[month["ret_net"].abs() > 1.0]
if len(too_big) > 0:
    print("WARNING: returns above 100% are left - Sophia's loader will stop:")
    print(too_big[["ticker", "month", "ret_net"]])

big_months = month[month["ret_net"].abs() > 0.30]
print("Monthly returns bigger than 30% (look at them; Feb 2000 tech moves are real):", len(big_months))
print(big_months[["ticker", "month", "ret_net"]].head(20))

# months where a fund is more than 10 points away from SPY: worth a look by hand
far = month[(month["ret_net"] - month["bench_ret"]).abs() > 0.10]
print("Fund-months more than 10 points away from SPY (check by hand):", len(far))
far[["ticker", "month", "ret_net", "bench_ret"]].to_csv("data/raw/months_to_check.csv", index=False)

print("Share classes and distinct funds per year - Member 3 needs these counts:")
print(month.groupby("year").agg(share_classes=("ticker", "nunique"), funds=("fund_id", "nunique")))


# ---------- Step 10: save, in the exact columns of DATA_CONTRACT.md ----------
month_columns = ["ticker", "fund_id", "month", "ret_net", "bench_ret", "rf", "mkt_rf", "smb", "hml",
                 "tech_ret", "exp_ratio", "named_bench", "first_month", "manager"]
day_columns = ["ticker", "fund_id", "date", "ret", "rf", "mkt_rf", "smb", "hml", "tech_ret"]

month = month[month_columns].sort_values(["ticker", "month"])
day = day[day_columns].sort_values(["ticker", "date"])

month.to_parquet("data/clean/fund_month.parquet", index=False)
day.to_parquet("data/clean/fund_day.parquet", index=False)
print("Saved data/clean/fund_month.parquet:", len(month), "rows")
print("Saved data/clean/fund_day.parquet:", len(day), "rows")
