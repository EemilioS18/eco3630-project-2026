# How to run the project (VS Code or Colab)

The easiest way: open **`run_all.ipynb`** and click **Run All**. It runs every member's script in
order and shows the results. The steps below say how to open it on each setup.

## The data files are not on GitHub

`data/clean/fund_month.parquet` and `data/clean/fund_day.parquet` are too big for GitHub.
They are on the group Google Drive. Everything else (code, ticker list, result tables) is on GitHub.

## VS Code

1. Clone the repo and open the folder in VS Code.
2. One time only, in the terminal:
   ```
   python3 -m venv .venv
   .venv/bin/pip install -r requirements.txt
   ```
   On Windows use `python -m venv .venv` and `.venv\Scripts\pip install -r requirements.txt`.
3. Put the two parquet files from the group Drive into `data/clean/`.
4. Open `run_all.ipynb`, pick the `.venv` kernel (top right), click **Run All**.

You can also run the scripts one by one from the repo's top folder:
```
.venv/bin/python src/02_market.py --weights inputs/tech_weights.csv
.venv/bin/python src/03_regressions.py
.venv/bin/python src/04_persistence.py
```

## Google Colab

1. **Make the Drive folder visible to Colab (one time).** If someone shared the data folder with you,
   Colab cannot see it yet. In Google Drive, right-click the folder → **Add shortcut to Drive** → My Drive.
   - Its path in Colab is then like `/content/drive/MyDrive/ECO3630/data/clean`.
   - If it is in a **Shared Drive**, the path starts with `/content/drive/Shareddrives/...`
2. In Colab: **File → Open notebook → GitHub**, paste
   `https://github.com/EemilioS18/eco3630-project-2026`, pick the branch, open `run_all.ipynb`.
3. In the first code cell, set `DRIVE_FOLDER` to the path from step 1 (and `BRANCH` if needed).
4. **Runtime → Run all.** Allow Google Drive access when asked.

Do **not** run `pip install -r requirements.txt` in Colab. Those versions are for VS Code
(pandas 3 and Jupyter packages) and can break the Colab runtime. The notebook installs the one
package Colab is missing (`pandas-datareader`).

## Order of the scripts

| Step | Script | Member | Reads | Writes |
|---|---|---|---|---|
| 0 | `src/00_build_ticker_list.py` | 1 Data | Yahoo screener | `inputs/tickers.csv` |
| 1 | `src/01_build_data.py` | 1 Data | `inputs/`, Yahoo prices, French factors | `data/clean/*.parquet` |
| 2 | `src/02_market.py` | 2 Market | `fund_month.parquet` | `output/tables/market/`, `reports/figures/market/` |
| 3 | `src/03_regressions.py` | 3 Quant | both parquet files | `output/tables/m1_* … m4_*` |
| 4 | `src/04_persistence.py` | 3 Quant | tables from step 3 | `output/tables/m5_*` |

Steps 0 and 1 download from Yahoo and take about an hour, so the notebook skips them unless you
set `RUN_DOWNLOADS = True`. Details on the data: `DATA_DICTIONARY.md`. Columns: `DATA_CONTRACT.md`.

## If something goes wrong

| Message | What to do |
|---|---|
| `Could not find fund_month.parquet` | `DRIVE_FOLDER` is wrong, or the shared folder was not added with "Add shortcut to Drive" (see Colab step 1) |
| `Run this notebook from the repo's top folder` | VS Code: open the whole repo folder, not just the notebook |
| `No module named pandas_datareader` | VS Code: `.venv/bin/pip install -r requirements.txt`. Colab: run the setup cell again |
| `src/02_market.py is not on this branch yet` | Normal until Richard's branch is merged; set `BRANCH` to a branch that has it |
