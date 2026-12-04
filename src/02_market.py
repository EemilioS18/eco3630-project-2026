"""Member 2: market analysis. Run from repository root; never edits Member 1 data."""
from pathlib import Path
import argparse
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def analyze(data, out, figures, weights=None, end='2026-09'):
    out, figures = Path(out), Path(figures)
    out.mkdir(parents=True, exist_ok=True)
    figures.mkdir(parents=True, exist_ok=True)
    cols = ['month', 'bench_ret', 'rf', 'mkt_rf', 'tech_ret']
    market = data[cols].copy().drop_duplicates()
    market['month'] = pd.PeriodIndex(market['month'].astype(str), freq='M')
    market = market.sort_values('month')
    market = market[market['month'].between('1995-01', '2002-12') | market['month'].between('2022-01', end)].copy()
    if market['month'].duplicated().any():
        raise ValueError('Inconsistent benchmark or factor values across funds in a month')
    if market[cols[1:]].isna().any().any() or (market[cols[1:]].abs() > 1).any().any():
        raise ValueError('Missing or invalid decimal returns')
    expected = pd.period_range('1995-01', '2002-12', freq='M').append(pd.period_range('2022-01', end, freq='M'))
    if not market['month'].reset_index(drop=True).equals(pd.Series(expected, name='month')):
        raise ValueError('Missing months: check shared dataset and --end')
    market['year'] = market['month'].dt.year
    market['era'] = 'ai'
    market.loc[market['year'] <= 2002, 'era'] = 'dotcom'
    market['phase'] = 'boom'
    market.loc[market['month'].between('2000-04', '2002-12'), 'phase'] = 'bust'
    market.loc[market['month'].between('2022-01', '2022-09'), 'phase'] = 'correction'
    market['phase_dec2022'] = market['phase']
    market.loc[market['month'].between('2022-10', '2022-11'), 'phase_dec2022'] = 'transition'
    market['mkt'] = market['mkt_rf'] + market['rf']
    market['wealth'] = (1 + market['bench_ret']).groupby(market['era']).cumprod()
    market['peak'] = market.groupby('era')['wealth'].cummax().clip(lower=1)
    market['drawdown'] = market['wealth'] / market['peak'] - 1
    # A 20% month-end drawdown since 2023 gets its own phase until the prior high is recovered.
    market['phase_checked'] = market['phase']
    in_bust = False
    for i, row in market[market['month'] >= '2023-01'].iterrows():
        if row['drawdown'] <= -0.20:
            in_bust = True
        if row['drawdown'] >= -1e-12:
            in_bust = False
        if in_bust:
            market.loc[i, 'phase_checked'] = 'bust'
    market['tech_minus_spy'] = market['tech_ret'] - market['bench_ret']
    # Optional verified lagged Business Equipment market-cap weights (decimal).
    # Without weights, relative performance is NOT contribution to market return.
    if weights is not None:
        weights = weights.copy()
        weights['month'] = pd.PeriodIndex(weights['month'].astype(str), freq='M')
        if weights['month'].duplicated().any() or not weights['tech_weight'].between(0, 1).all():
            raise ValueError('Weights must be unique decimal beginning-of-month shares')
        market = market.merge(weights[['month', 'tech_weight']], on='month', how='left', validate='one_to_one')
        market['tech_contribution'] = market['tech_weight'] * market['tech_ret']
    annual = []
    for (era, year), g in market.groupby(['era', 'year']):
        spy = (1 + g['bench_ret']).prod() - 1
        tech = (1 + g['tech_ret']).prod() - 1
        total = (1 + g['mkt']).prod() - 1
        row = dict(era=era, year=year, months=len(g), complete_year=len(g)==12,
                   benchmark_return=spy, tech_return=tech, french_market_return=total,
                   tech_minus_spy=tech-spy, worst_month_end_drawdown=g['drawdown'].min())
        if weights is not None and g['tech_contribution'].notna().all():
            # Link monthly contributions using prior accumulated broad-market wealth.
            prior = (1 + g['mkt']).cumprod().shift(1, fill_value=1)
            row['tech_contribution'] = (prior * g['tech_contribution']).sum()
            row['tech_share_of_market_return'] = row['tech_contribution']/total if abs(total)>1e-8 else float('nan')
        annual.append(row)
    annual = pd.DataFrame(annual)
    annual.to_csv(out/'benchmark_annual.csv', index=False)
    annual.to_csv(out/'tech_analysis.csv', index=False)
    market.to_csv(out/'benchmark_monthly.csv', index=False)
    market[['month','era','phase','phase_dec2022','phase_checked']].to_csv(out/'market_phases.csv', index=False)
    turns = []
    for era, g in market.groupby('era'):
        trough = g.loc[g['drawdown'].idxmin()]
        prior = g[g['month'] <= trough['month']]
        peak = prior.loc[prior['wealth'].idxmax()]
        turns.append(dict(era=era, peak_month=str(peak['month']) if peak['wealth']>=1 else str(g['month'].iloc[0]-1), trough_month=str(trough['month']), drawdown=trough['drawdown']))
        for column, label in [('wealth','Cumulative total return'), ('drawdown','Drawdown')]:
            fig, ax = plt.subplots(figsize=(10,4))
            x = g['month'].dt.to_timestamp(how='end')
            y = (g[column] - 1 if column=='wealth' else g[column])*100
            ax.plot(x, y, label='SPY', color='navy')
            for phase, color in [('boom','#b9dfc5'),('bust','#f2b8b5'),('correction','#f4d49b')]:
                for month in g.loc[g['phase_checked']==phase,'month']:
                    ax.axvspan(month.start_time, month.end_time, color=color, alpha=.28, linewidth=0)
            ax.axhline(0,color='gray',linewidth=.7)
            ax.set(title=f'{era.upper()}: {label}', ylabel='Percent', xlabel='Month')
            ax.legend(); fig.tight_layout()
            fig.savefig(figures/f'{era}_{"cumulative" if column=="wealth" else "drawdown"}.png', dpi=160)
            plt.close(fig)
    pd.DataFrame(turns).to_csv(out/'market_turning_points.csv', index=False)
    print(annual.to_string(index=False))
    print('Months since 2023 at or below -20%:', len(market[(market['month'] >= '2023-01') & (market['drawdown'] <= -.20)]))
    return market, annual


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--data-dir', default='data/clean', type=Path)
    parser.add_argument('--out', default='output/tables/market')
    parser.add_argument('--figures', default='reports/figures/market')
    parser.add_argument('--end', default='2026-09')
    parser.add_argument('--weights', type=Path, help='Optional CSV: month, tech_weight (lagged French market-cap share)')
    args = parser.parse_args()
    data = pd.read_parquet(args.data_dir/'fund_month.parquet', columns=['month','bench_ret','rf','mkt_rf','tech_ret'])
    weights = pd.read_csv(args.weights) if args.weights else None
    analyze(data, args.out, args.figures, weights, args.end)
