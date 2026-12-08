# How to run the project (VS Code or Colab)

The easiest way: open **`run_all.ipynb`** and click **Run All**. It runs every member's script in
order and shows each result table with its graph. Use the **`integration`** branch: it has
everyone's code together (Member 1 data, Member 2 market, Member 3 methods, the graphs).

## The data files are not on GitHub

`data/clean/fund_month.parquet` and `data/clean/fund_day.parquet` are too big for GitHub.
They are on the group Google Drive. Everything else (code, ticker list, result tables, graphs) is on GitHub.

## VS Code

1. Clone the repo, switch to the `integration` branch, and open the folder in VS Code.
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
.venv/bin/python src/05_figures.py
```

## Google Colab

1. **Make the Drive folder visible to Colab (one time).** If someone shared the data folder with you,
   Colab cannot see it yet. In Google Drive, right-click the folder → **Add shortcut to Drive** → My Drive.
   - Its path in Colab is then like `/content/drive/MyDrive/ECO3630/data/clean`.
   - If it is in a **Shared Drive**, the path starts with `/content/drive/Shareddrives/...`
2. **Open the notebook.** In Colab: **File → Open notebook → GitHub**, paste
   `https://github.com/EemilioS18/eco3630-project-2026`, pick the `integration` branch, open `run_all.ipynb`.
   (If the repo is private: tick **Include private repos** and sign in to GitHub first.)
3. In the first code cell, set `DRIVE_FOLDER` to the path from step 1.
4. **Runtime → Run all.** Allow Google Drive access when asked.

Do **not** run `pip install -r requirements.txt` in Colab. Those versions are for VS Code
(pandas 3 and Jupyter packages) and can break the Colab runtime. The notebook installs the one
package Colab is missing (`pandas-datareader`).

### Only if the repo is private: a GitHub token

While the repo is public, skip this. If it is private, the notebook needs a token to download the code.

**Emilio makes one read-only token (one time).** A fine-grained token can only reach repos owned by
the person who makes it, so the repo owner makes it and shares it with the group:
1. GitHub → your picture → **Settings** → **Developer settings** → **Personal access tokens** →
   **Fine-grained tokens** → **Generate new token**.
2. Name: `eco3630 colab`. Expiration: the end of the semester. Resource owner: `EemilioS18`.
3. Repository access: **Only select repositories** → `eco3630-project-2026`.
4. Permissions → Repository permissions → **Contents: Read-only** (Metadata: Read-only is added by itself).
5. **Generate token**, copy it, and send it to the group privately (not in the repo, not in a public chat).

**Everyone, in Colab (one time):**
1. Click the **key icon (Secrets)** on the left.
2. **Add new secret**: Name `GITHUB_TOKEN`, Value = the token.
3. Turn on **Notebook access** for it.

The notebook reads the token from Secrets, never prints it, and removes it from the downloaded copy.

## Order of the scripts

| Step | Script | Member | Reads | Writes |
|---|---|---|---|---|
| 0 | `src/00_build_ticker_list.py` | 1 Data | Yahoo screener | `inputs/tickers.csv` |
| 1 | `src/01_build_data.py` | 1 Data | `inputs/`, Yahoo prices, French factors | `data/clean/*.parquet` |
| 2 | `src/02_market.py` | 2 Market | `fund_month.parquet` | `output/tables/market/`, `reports/figures/market/` |
| 3 | `src/03_regressions.py` | 3 Quant | both parquet files | `output/tables/m1_* … m4_*` |
| 4 | `src/04_persistence.py` | 3 Quant | tables from step 3 | `output/tables/m5_*` |
| 5 | `src/05_figures.py` | all | tables from steps 2-4 | `reports/figures/part1_* … part3_*` |

Steps 0 and 1 download from Yahoo and take about an hour, so the notebook skips them unless you
set `RUN_DOWNLOADS = True`. If Yahoo blocks the download, 01 stops and saves nothing (your data
files stay as they were); wait a few hours and try again. Details on the data: `DATA_DICTIONARY.md`.
Columns: `DATA_CONTRACT.md`.

## If something goes wrong

| Message | What to do |
|---|---|
| `Could not find fund_month.parquet` | `DRIVE_FOLDER` is wrong, or the shared folder was not added with "Add shortcut to Drive" (see Colab step 1) |
| `Could not download the code from GitHub` | Private repo: add `GITHUB_TOKEN` in Colab Secrets with Notebook access on. Also check `BRANCH` |
| `Run this notebook from the repo's top folder` | VS Code: open the whole repo folder, not just the notebook |
| `No module named pandas_datareader` | VS Code: `.venv/bin/pip install -r requirements.txt`. Colab: run the setup cell again |
| `STOP: Yahoo sent prices for only ...` | Yahoo is rate-limiting you. Nothing was saved. Wait a few hours |
| `Run 02_market.py, 03_regressions.py and 04_persistence.py first` | 05 needs their tables: run the notebook from the top |
