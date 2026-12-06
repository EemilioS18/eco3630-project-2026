# eco3630-project-2026
Project for eco3630.

## Quant scripts (Member 3)

Methods 1-5 of the project plan. They read `data/clean/fund_month.parquet` and `data/clean/fund_day.parquet`
(columns in [DATA_CONTRACT.md](DATA_CONTRACT.md)) and write CSV tables to `output/tables/`.

```
python src/03_regressions.py     # Methods 1-4: excess returns, alpha/beta by year, boom vs bust, tech factor
python src/04_persistence.py     # Method 5: winner/loser, quintiles, luck check, cross-era
```

Until the real data exists, test on fake data with known alphas:

```
python tests/make_fake_data.py
python src/03_regressions.py --data-dir data/fake --out output/fake_tables
python src/04_persistence.py --data-dir data/fake --out output/fake_tables
python tests/check_fake_recovery.py
```

**Share classes.** The data keep every share class (about 5,000 tickers in about 1,640 funds), with
`fund_id` saying which fund each class belongs to. Classes of one fund hold the same stocks, so the
scripts never treat them as independent:
- each share class gets its own regressions (`m2_alpha_fund_year.csv`), and 03 also runs them once per
  fund on the fund's average daily return over its classes (`m2_alpha_fund_level.csv`);
- means (H1, boom vs bust) use SEs clustered by year **and** fund (`se_type` says when the two-way
  formula was not valid with only 4 AI-era years, and the larger one-way SE was used instead);
- anything that counts funds (share beating, t-tests across funds, flagged funds, winner/loser,
  quintiles, luck) counts each fund once.

Run from the repo root with `python src/...`. Week-1 settings (last year, minimum days, benchmark) live in `src/quant_common.py`.
