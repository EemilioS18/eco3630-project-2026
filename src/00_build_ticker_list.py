# 00_build_ticker_list.py  (Member 1 - Data lead)
#
# Makes the list of funds that 01_build_data.py downloads.
# Professor's guidance: scrape mutual fund tickers from Yahoo (at least 1000),
# then separate active funds from passive (index) funds.
#
# Run from the repo's top folder:   python src/00_build_ticker_list.py
#
# Writes (small files, committed to git):
#   inputs/tickers.csv                  one row per ACTIVE share class (every class, not just one per fund)
#   inputs/ticker_selection_log.csv     every share class Yahoo listed, and why it was kept or dropped
#   inputs/expense_ratios.csv           Yahoo's expense ratio for each fund (never overwritten)
#   inputs/expense_ratio_spotcheck.csv  30 random funds to check by hand against the prospectus
#
# Selection rules (the numbers for the report are in DATA_DICTIONARY.md):
#   R1  Yahoo's fund screener: the 9 Morningstar US equity style categories, Nasdaq-listed.
#   R2  Share classes of the same fund are GROUPED, not dropped: every class is kept, and
#       fund_id (the name without the class words) says which fund it belongs to.
#       oldest_class = True marks the class with the longest price history.
#   R3  Index funds and ETFs dropped: "Index", "Indx", "Idx" or "ETF" in the name of any
#       share class of the fund (then every class of that fund goes).
#   R4  Funds with an expense ratio under 0.15% are printed, to look at by hand.
#   R5  Funds we dropped by hand after that look: inputs/exclude_manual.csv
#       (every share class of a listed fund is dropped, not just the listed ticker).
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


# ---------- Step 2: group share classes into funds (R2) ----------
# "AB Growth A" and "AB Growth C" are the same fund. We remove the share-class words
# from the end of the name ("AB Growth") and use that as fund_id. Every class is KEPT:
# the Quant scripts use fund_id to cluster classes of one fund together.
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


screen["fund_id"] = screen["fund_name"].apply(remove_class_words)
screen = screen.sort_values(["fund_id", "first_trade"])   # oldest class of each fund comes first
screen["dropped_because"] = ""

# True for the first (oldest) class of each fund, False for the others. Nothing is dropped.
screen["oldest_class"] = ~screen.duplicated(subset="fund_id")
print("Distinct funds:", screen["fund_id"].nunique(), "- share classes kept:", len(screen))


# ---------- Step 3: drop index funds, ETFs (R3) and the manual list (R5) ----------
# These rules work on the whole fund: if ANY class of a fund is an index fund, ETF or on
# the manual list, every class of that fund is dropped (so no passive class slips through).
is_index = screen["fund_name"].str.contains("index|indx|idx", case=False)
index_funds = screen.loc[is_index, "fund_id"].unique()
still_in = screen["dropped_because"] == ""
screen.loc[still_in & screen["fund_id"].isin(index_funds), "dropped_because"] = "index fund (name)"

is_etf = screen["fund_name"].str.contains("ETF")         # the plan says no ETFs
etf_funds = screen.loc[is_etf, "fund_id"].unique()
still_in = screen["dropped_because"] == ""
screen.loc[still_in & screen["fund_id"].isin(etf_funds), "dropped_because"] = "ETF (name)"

manual = pd.read_csv("inputs/exclude_manual.csv")         # made by hand after looking at R4
manual_funds = screen.loc[screen["ticker"].isin(manual["ticker"]), "fund_id"].unique()
still_in = screen["dropped_because"] == ""
screen.loc[still_in & screen["fund_id"].isin(manual_funds), "dropped_because"] = "manual exclude (exclude_manual.csv)"

kept = screen[screen["dropped_because"] == ""]
print("Active share classes kept:", len(kept), "in", kept["fund_id"].nunique(), "distinct funds")
print(kept["category"].value_counts())
if kept["fund_id"].nunique() < 1000:
    print("WARNING: fewer than 1000 funds")

screen["first_trade"] = screen["first_trade"].dt.strftime("%Y-%m-%d")
kept = screen[screen["dropped_because"] == ""]
tickers = kept[["ticker", "fund_name", "category", "first_trade", "fund_id", "oldest_class"]]
tickers = tickers.sort_values("ticker")
tickers.to_csv("inputs/tickers.csv", index=False)
log = screen[["ticker", "fund_name", "category", "first_trade", "fund_id", "oldest_class", "dropped_because"]]
log.to_csv("inputs/ticker_selection_log.csv", index=False)
print("Saved inputs/tickers.csv and inputs/ticker_selection_log.csv")


# ---------- Step 4: Yahoo's expense ratio for every share class, only once ----------
# The course PDF warns Yahoo's number is often missing or wrong, so Step 6 checks a sample by hand.
# Share classes of one fund have DIFFERENT expense ratios (that is the point of classes), so we
# ask for every class. Tickers already in the saved file are not asked again.
done = []
if os.path.exists(ER_FILE):
    done = pd.read_csv(ER_FILE)["ticker"].tolist()
    tried = pd.read_csv(ER_FILE.replace(".csv", "_tried.csv"))["ticker"].tolist() \
        if os.path.exists(ER_FILE.replace(".csv", "_tried.csv")) else []
    done = done + tried
to_ask = [t for t in tickers["ticker"] if t not in done]
print("Expense ratios still to ask Yahoo for:", len(to_ask), "(about 0.7 seconds each)")
if len(to_ask) > 0:
    er_rows = []
    for ticker in to_ask:
        try:
            ops = yf.Ticker(ticker).funds_data.fund_operations
            er_rows.append({"ticker": ticker,
                            "exp_ratio_yahoo": ops.loc["Annual Report Expense Ratio", ticker]})
        except Exception:
            print("  no expense ratio from Yahoo for", ticker)   # missing, or Yahoo said no
        time.sleep(0.5)
    new = pd.DataFrame(er_rows, columns=["ticker", "exp_ratio_yahoo"])
    if os.path.exists(ER_FILE):
        new = pd.concat([pd.read_csv(ER_FILE), new], ignore_index=True)
    new.to_csv(ER_FILE, index=False)
    # remember which tickers we asked, so ones Yahoo had nothing for are not asked every run
    tried_file = ER_FILE.replace(".csv", "_tried.csv")
    old_tried = pd.read_csv(tried_file)["ticker"].tolist() if os.path.exists(tried_file) else []
    pd.DataFrame({"ticker": old_tried + to_ask}).to_csv(tried_file, index=False)

er = pd.read_csv(ER_FILE)
er = tickers[["ticker"]].merge(er, on="ticker", how="left")    # one row per fund on our list
print("Funds with a Yahoo expense ratio:", er["exp_ratio_yahoo"].notna().sum(), "of", len(er))
print("If many are missing, Yahoo blocked us: delete", ER_FILE, "and run again later")


# ---------- Step 5: very cheap "active" funds may be index funds (R4) ----------
cheap = er[er["exp_ratio_yahoo"] < 0.0015]
cheap = cheap.merge(tickers[["ticker", "fund_name"]], on="ticker")
print("Funds with an expense ratio under 0.15% (look: are they passive?):", len(cheap))
print(cheap)

# the file 01_build_data.py reads. Rows already in it are never overwritten, so hand
# corrections are safe; share classes not in it yet are ADDED at the bottom.
out = er.rename(columns={"exp_ratio_yahoo": "exp_ratio"})
out["named_bench"] = None
out["manager"] = None
out["source_url"] = "yahoo funds_data"
out["date_checked"] = pd.Timestamp.today().strftime("%Y-%m-%d")
if os.path.exists("inputs/expense_ratios.csv"):
    old = pd.read_csv("inputs/expense_ratios.csv")
    new_rows = out[~out["ticker"].isin(old["ticker"])]
    pd.concat([old, new_rows], ignore_index=True).to_csv("inputs/expense_ratios.csv", index=False)
    print("inputs/expense_ratios.csv: kept", len(old), "rows, added", len(new_rows), "new share classes")
else:
    out.to_csv("inputs/expense_ratios.csv", index=False)
    print("Saved inputs/expense_ratios.csv")


# ---------- Step 6: 30 random funds to check by hand against the prospectus ----------
if not os.path.exists("inputs/expense_ratio_spotcheck.csv"):
    check = er.sample(30, random_state=3630)      # random_state: the same 30 funds every time
    check["exp_ratio_prospectus"] = None          # fill in by hand
    check["source_url"] = None
    check.to_csv("inputs/expense_ratio_spotcheck.csv", index=False)
    print("Saved inputs/expense_ratio_spotcheck.csv: fill in the prospectus column by hand")
