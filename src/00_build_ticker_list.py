# 00_build_ticker_list.py  (Member 1 - Data lead)
#
# Makes the list of funds that 01_build_data.py downloads.
# Professor's guidance: scrape mutual fund tickers from Yahoo (at least 1000),
# then separate active funds from passive (index) funds.
#
# Run from the repo's top folder:   python src/00_build_ticker_list.py
#
# Writes (small files, committed to git):
#   inputs/tickers.csv                  one row per ACTIVE fund
#   inputs/ticker_selection_log.csv     every share class Yahoo listed, and why it was kept or dropped
#   inputs/expense_ratios.csv           Yahoo's expense ratio for each fund (never overwritten)
#   inputs/expense_ratio_spotcheck.csv  30 random funds to check by hand against the prospectus
#
# Selection rules (the numbers for the report are in DATA_DICTIONARY.md):
#   R1  Yahoo's fund screener: the 9 Morningstar US equity style categories, Nasdaq-listed.
#   R2  One share class per fund: the oldest class is kept (longest price history).
#   R3  Index funds and ETFs dropped: "Index", "Indx", "Idx" or "ETF" in the name.
#   R4  Funds with an expense ratio under 0.15% are printed, to look at by hand.
#   R5  Funds we dropped by hand after that look: inputs/exclude_manual.csv.
import os
import time

import pandas as pd
import yfinance as yf
from yfinance import FundQuery

CATEGORIES = ["Large Growth", "Large Blend", "Large Value",
              "Mid-Cap Growth", "Mid-Cap Blend", "Mid-Cap Value",
              "Small Growth", "Small Blend", "Small Value"]
SCREEN_FILE = "data/raw/screen_raw.csv"           # Yahoo's answer, saved so we ask only once
ER_FILE = "data/raw/yahoo_expense_ratios.csv"     # same for the expense ratios

os.makedirs("data/raw", exist_ok=True)            # git does not keep empty folders
os.makedirs("inputs", exist_ok=True)


# ---------- Step 1: ask Yahoo's fund screener for every fund (R1), only once ----------
if os.path.exists(SCREEN_FILE):
    print("screen_raw.csv already exists - skipping the Yahoo screener")
else:
    rows = []
    for category in CATEGORIES:
        # the question we ask Yahoo: "category is X AND listed on Nasdaq"
        query = FundQuery("and", [FundQuery("eq", ["categoryname", category]),
                                  FundQuery("eq", ["exchange", "NAS"])])
        # Yahoo sends at most 250 funds per page, so we ask for page 1, 2, 3, ...
        for offset in [0, 250, 500, 750, 1000, 1250, 1500]:
            result = yf.screen(query, size=250, offset=offset)
            for quote in result["quotes"]:
                rows.append({"ticker": quote.get("symbol"),
                             "long_name": quote.get("longName"),
                             "short_name": quote.get("shortName"),
                             "category": category,
                             "first_trade_ms": quote.get("firstTradeDateMilliseconds")})
            time.sleep(1)                         # be polite to Yahoo
        print(category, ":", result["total"], "share classes")
        if result["total"] > 1750:
            print("WARNING: more than 7 pages in", category, "- add more offsets above")
    screen = pd.DataFrame(rows)
    screen.to_csv(SCREEN_FILE, index=False)
    print("Write today's date in the source log in DATA_DICTIONARY.md")

screen = pd.read_csv(SCREEN_FILE)
screen = screen.drop_duplicates(subset="ticker")
screen["fund_name"] = screen["long_name"].fillna(screen["short_name"])   # long name, else short name
screen["fund_name"] = screen["fund_name"].fillna(screen["ticker"]).str.strip()   # 2 funds have no name at all
screen["first_trade"] = pd.to_datetime(screen["first_trade_ms"], unit="ms")
print("Share classes on Yahoo:", len(screen))


# ---------- Step 2: one share class per fund (R2) ----------
# "AB Growth A" and "AB Growth C" are the same fund. We remove the share-class words
# from the end of the name ("AB Growth"), then keep the oldest class of each fund.
CLASS_WORDS = ["INV", "INVESTOR", "INSTL", "INST", "INS", "INSTITUTIONAL", "ADM", "ADMIN",
               "ADMIRAL", "ADV", "ADVISOR", "RETAIL", "SVC", "SERVICE", "SELECT", "PREMIER",
               "CLASS", "CL", "SHS", "SHARES", "FUND", "FD", "TR", "ORD", "ORDINARY", "IS",
               "IA", "FI", "INVMT", "AAA", "RETIRE", "RETIREMENT", "PLS", "PLUS",
               "R-5E", "R-2E", "R-4E", "R-6E"]


def remove_class_words(name):
    words = name.split()
    while len(words) > 1:
        last = words[-1].upper().strip("()-")
        if len(last) <= 1 or last in CLASS_WORDS:                 # one letter (A, C, I) or on the list
            words = words[:-1]                                    # drop the last word and look again
        elif (last[0].isdigit() or last[-1].isdigit()) and "." not in last:
            words = words[:-1]                                    # a code with a number: R6, 529-A
        else:                                                     # ("1.0" is a fund's name, not a class)
            break
    return " ".join(words)


screen["stem"] = screen["fund_name"].apply(remove_class_words)
screen = screen.sort_values(["stem", "first_trade"])     # oldest class of each fund comes first
screen["dropped_because"] = ""

duplicate = screen.duplicated(subset="stem")              # True for every class after the oldest
screen.loc[duplicate, "dropped_because"] = "other share class of same fund (kept oldest)"
print("Distinct funds after R2:", (screen["dropped_because"] == "").sum())


# ---------- Step 3: drop index funds, ETFs (R3) and the manual list (R5) ----------
still_in = screen["dropped_because"] == ""

is_index = screen["fund_name"].str.contains("index|indx|idx", case=False)
screen.loc[still_in & is_index, "dropped_because"] = "index fund (name)"

still_in = screen["dropped_because"] == ""
is_etf = screen["fund_name"].str.contains("ETF")         # the plan says no ETFs
screen.loc[still_in & is_etf, "dropped_because"] = "ETF (name)"

manual = pd.read_csv("inputs/exclude_manual.csv")         # made by hand after looking at R4
still_in = screen["dropped_because"] == ""
is_manual = screen["ticker"].isin(manual["ticker"])
screen.loc[still_in & is_manual, "dropped_because"] = "manual exclude (exclude_manual.csv)"

kept = screen[screen["dropped_because"] == ""]
print("Active funds kept:", len(kept))
print(kept["category"].value_counts())
if len(kept) < 1000:
    print("WARNING: fewer than 1000 funds")

screen["first_trade"] = screen["first_trade"].dt.strftime("%Y-%m-%d")
kept = screen[screen["dropped_because"] == ""]
tickers = kept[["ticker", "fund_name", "category", "first_trade", "stem"]].sort_values("ticker")
tickers.to_csv("inputs/tickers.csv", index=False)
log = screen[["ticker", "fund_name", "category", "first_trade", "stem", "dropped_because"]]
log.to_csv("inputs/ticker_selection_log.csv", index=False)
print("Saved inputs/tickers.csv and inputs/ticker_selection_log.csv")


# ---------- Step 4: Yahoo's expense ratio for every fund, only once ----------
# The course PDF warns Yahoo's number is often missing or wrong, so Step 6 checks a sample by hand.
if os.path.exists(ER_FILE):
    print("yahoo_expense_ratios.csv already exists - skipping (about 20 minutes of Yahoo calls)")
else:
    er_rows = []
    for ticker in tickers["ticker"]:
        try:
            ops = yf.Ticker(ticker).funds_data.fund_operations
            er_rows.append({"ticker": ticker,
                            "exp_ratio_yahoo": ops.loc["Annual Report Expense Ratio", ticker]})
        except Exception:
            print("  no expense ratio from Yahoo for", ticker)   # missing, or Yahoo said no
        time.sleep(0.5)
    pd.DataFrame(er_rows).to_csv(ER_FILE, index=False)

er = pd.read_csv(ER_FILE)
er = tickers[["ticker"]].merge(er, on="ticker", how="left")    # one row per fund on our list
print("Funds with a Yahoo expense ratio:", er["exp_ratio_yahoo"].notna().sum(), "of", len(er))
print("If many are missing, Yahoo blocked us: delete", ER_FILE, "and run again later")


# ---------- Step 5: very cheap "active" funds may be index funds (R4) ----------
cheap = er[er["exp_ratio_yahoo"] < 0.0015]
cheap = cheap.merge(tickers[["ticker", "fund_name"]], on="ticker")
print("Funds with an expense ratio under 0.15% (look: are they passive?):", len(cheap))
print(cheap)

# the file 01_build_data.py reads. Never overwritten, so hand corrections are safe.
if os.path.exists("inputs/expense_ratios.csv"):
    print("inputs/expense_ratios.csv already exists - not overwritten")
else:
    out = er.rename(columns={"exp_ratio_yahoo": "exp_ratio"})
    out["named_bench"] = None
    out["manager"] = None
    out["source_url"] = "yahoo funds_data"
    out["date_checked"] = pd.Timestamp.today().strftime("%Y-%m-%d")
    out.to_csv("inputs/expense_ratios.csv", index=False)
    print("Saved inputs/expense_ratios.csv")


# ---------- Step 6: 30 random funds to check by hand against the prospectus ----------
if not os.path.exists("inputs/expense_ratio_spotcheck.csv"):
    check = er.sample(30, random_state=3630)      # random_state: the same 30 funds every time
    check["exp_ratio_prospectus"] = None          # fill in by hand
    check["source_url"] = None
    check.to_csv("inputs/expense_ratio_spotcheck.csv", index=False)
    print("Saved inputs/expense_ratio_spotcheck.csv: fill in the prospectus column by hand")
