# Do Actively Managed Mutual Funds Beat the Benchmark? Dot-com era vs AI era

ECO 3630, Data Science for Economics and Finance (Fall 2026, Professor Manzan). Final EDA project, Project 15.

Team: Emilio, Richard, Sophia Scharf, Hector Ramirez.

**Report:** [reports/ECO3630_Final_Report.pdf](reports/ECO3630_Final_Report.pdf) · **Slides:** [reports/ECO3630_Final_Presentation_Slides.pdf](reports/ECO3630_Final_Presentation_Slides.pdf)

## The question

After fees, do active US equity mutual funds beat the S&P 500 in the dot-com era (1995–2002) and the
AI era (2022–2025)? When they do, is it skill, or the kind of stocks they hold? We test four hypotheses:

- **H1** active funds underperform the market after fees
- **H2** funds do relatively better in busts than in booms
- **H3** winners stay winners
- **H4** apparent boom-time skill is really exposure to tech stocks

**Short answer:** no. AI-era funds trailed SPY by about 5% a year, and dot-com funds broke even only because
crash-year wins offset boom-year losses. The bust-year edge disappears once size and value are controlled
for, tech explains about a sixth of boom-year outperformance, and winners repeat only until the market turns.

## Data

- **Funds:** Yahoo Finance screener (`yf.screen`, 24 Nov 2026), nine Morningstar US equity style boxes:
  5,512 share classes, cut to 1,642 active funds (one class per fund, index funds and ETFs removed,
  22 more removed by hand). Daily adjusted prices from Dec 1994 via `yf.download`.
- **Benchmark:** SPY. **Factors:** market, SMB, HML, risk-free rate and the Business Equipment industry
  (our tech proxy) from the Ken French Data Library via `pandas_datareader`.
- **Final sample:** 144,114 fund-months and 3,018,529 fund-days; 804 funds in the dot-com era, 1,595 in the AI era.
- All data were downloaded once and saved to disk. The two cleaned files (`data/clean/fund_month.parquet`,
  `data/clean/fund_day.parquet`) are too big for GitHub and are on the group Google Drive.
- Every cleaning rule and the rows it removed: [DATA_DICTIONARY.md](DATA_DICTIONARY.md).
  Column definitions: [DATA_CONTRACT.md](DATA_CONTRACT.md).

## How to run

Open **[run_all.ipynb](run_all.ipynb)** and click **Run All**. It runs every script in order and shows each
result table with its graph; the saved outputs in the notebook are what the code produced. Without the two
data files it skips the steps that need them and shows the saved tables and graphs. Full setup for VS Code
and Colab: [HOW_TO_RUN.md](HOW_TO_RUN.md).

```
pip install -r requirements.txt
python src/00_build_ticker_list.py                    # Yahoo screener -> inputs/tickers.csv
python src/01_build_data.py                           # prices + factors -> data/clean/*.parquet
python src/02_market.py --weights inputs/tech_weights.csv
python src/03_regressions.py                          # excess returns, CAPM / FF3 / FF3+tech alphas, H1, H2, H4
python src/04_persistence.py                          # H3: winner/loser, quintiles, luck test, cross-era
python src/05_figures.py                              # every graph in reports/figures/
```

Check that the methods recover known answers on fake data:

```
python tests/make_fake_data.py
python src/03_regressions.py --data-dir data/fake --out output/fake_tables
python src/04_persistence.py --data-dir data/fake --out output/fake_tables
python tests/check_fake_recovery.py
```

## Files

| Path | What it holds |
|---|---|
| `src/` | The scripts above; shared settings in `src/quant_common.py` |
| `inputs/` | Fund list, selection log, manual exclusions, expense-ratio and return spot-checks, tech weights |
| `output/tables/` | Every result table (CSV) |
| `reports/figures/` | Every graph (PNG) |
| `reports/ECO3630_Final_Report.pdf`, `reports/ECO3630_Final_Presentation_Slides.pdf` | The 5-page report and the presentation slides |
| `reports/market_context.md` | Market phases and tech's share of the market's return |
| `tests/` | Fake data with known alphas and the recovery check |
| `run_all.ipynb` | The whole project in one notebook |
