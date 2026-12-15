# Market Context: The Dot-Com Era and the AI Boom

## 1. Introduction

The purpose of this section is to examine the economic and financial conditions surrounding the dot-com era (1995–2002) and the artificial intelligence (AI) boom (2022–September 2026). Both periods experienced technological innovation, increased investor interest, and rising expectations about future corporate earnings. However, differences in monetary policy, company profitability, valuations, and market concentration may influence the ability of actively managed mutual funds to outperform the market.

## 2. The Dot-Com Era (1995–2002)

The dot-com boom was driven by the rapid expansion of the internet and expectations that technology would transform business operations. Investors placed substantial amounts of capital into internet and technology companies, including businesses that had limited revenue and little or no profitability.

As investor enthusiasm increased, stock prices often grew faster than the underlying earnings of these companies. This created concerns about whether market valuations could be justified by economic fundamentals.

Monetary policy also played an important role. The Federal Reserve raised its federal funds target rate to 6.5% in 2000. Higher interest rates increased borrowing costs and reduced the present value of expected future earnings. Following the market decline and the 2001 recession, the Federal Reserve reduced the target rate to 1.75% by December 2001 and 1.25% by November 2002.

The project divides this period into two phases:

- Boom: January 1995–March 2000.
- Bust: April 2000–December 2002.

During the boom, active funds with greater technology exposure may have benefited from rising technology stock prices. During the bust, funds with lower technology exposure or more diversified portfolios may have been better positioned to limit losses. These possibilities will be evaluated using the actual financial data.

## 3. The AI Era (2022–September 2026)

The AI boom reflects growing expectations that artificial intelligence will improve productivity, increase corporate earnings, and create new business opportunities. The release of ChatGPT in November 2022 helped increase public and investor interest in generative AI.

Unlike many companies associated with the dot-com boom, several major companies benefiting from AI investment already have established businesses, substantial revenues, and profitable operations. However, high expectations about future earnings can still cause stock prices to rise beyond levels justified by current financial performance.

The monetary policy environment also differs. The Federal Reserve increased interest rates throughout 2022 and the first half of 2023 to address inflation. By July 2023, the federal funds target range reached 5.25%–5.50%.

Despite higher borrowing costs, enthusiasm surrounding artificial intelligence supported demand for technology-related investments. The Federal Reserve's May 2026 Financial Stability Report also indicated that S&P 500 equity valuations remained elevated relative to historical levels.

The initial market phases are:

- Correction: January–September 2022.
- Boom: October 2022–September 2026.

An alternative boom starting date of December 2022 will be examined as a robustness check. Additional market declines of at least 20% will also be evaluated before finalizing the phase classifications.

## 4. Technology and Market Concentration

Both periods demonstrate the importance of technology exposure in explaining investment performance.

During a technology-driven boom, a small group of companies can account for a substantial portion of market performance. Actively managed funds that overweight these companies may outperform their benchmark, while funds that maintain diversified portfolios or underweight technology may underperform.

However, outperforming the benchmark does not necessarily demonstrate superior investment skill. Performance may instead reflect exposure to a rapidly appreciating industry.

This project uses the Business Equipment portfolio from the Kenneth French Data Library as a proxy for technology performance. Technology returns will be compared with SPY and the broader market. Where appropriate historical industry weights are available, technology's contribution to broader market returns will also be calculated.

## 5. Implications for Active Fund Performance

The comparison between the two periods provides an opportunity to determine whether active fund performance changes during technological booms and market downturns.

The analysis examines benchmark returns, cumulative returns, market drawdowns, technology exposure, and differences between market phases. These results will support the group's statistical analysis of whether active funds generate positive excess returns and risk-adjusted alpha.

The AI period is described as a boom rather than a confirmed speculative bubble because elevated valuations alone do not establish the existence of a bubble.

## 6. Empirical Market Findings

During the dot-com boom, SPY generated a cumulative return of 258.95%, while the technology portfolio returned 677.80%. During the subsequent bust, SPY declined by 39.15%, compared with a technology decline of 75.32%.

During the AI boom, SPY gained 124.88%, while technology gained 226.73%.

The maximum month-end drawdown during the dot-com era was 44.73%, compared with 23.93% during the AI research period. No additional month-end drawdown of 20% or more occurred between January 2023 and September 2026.

Technology accounted for an estimated 64.61% of broader market gains in 1999, 59.52% in 2023, 51.50% in 2024, and 75.06% during the first nine months of 2026.

The estimated market capitalization share of the Business Equipment industry increased from 11.29% in January 1995 to 42.71% in September 2026.

These findings suggest that technology exposure may help explain active fund performance during technological booms. However, further regression analysis is necessary to distinguish investment skill from industry exposure.

The weighted contribution estimates represent the broader US equity market rather than the S&P 500 specifically.

## 7. Research Limitations

The study is subject to survivorship bias because funds that closed or merged may be excluded from the available historical data. This could overstate the performance of actively managed funds, particularly during the dot-com era.

Additionally, the Business Equipment portfolio is an imperfect proxy for the entire technology sector. September 2026 is the selected data cutoff, meaning 2026 represents a partial calendar year.

The market analysis was rerun using the Data Lead's original financial datasets, containing 144,114 monthly observations and 3,018,529 daily observations. The regenerated results were compared with the preliminary analysis, and the key reported financial findings remained unchanged when rounded to two decimal places. All 381 monthly technology market weights were successfully reproduced using the original Kenneth French industry portfolio tables, with no missing comparisons and a maximum numerical difference of approximately 8.33 × 10⁻¹⁷. Simulated data was used exclusively for testing and was not included in the empirical findings..

## References

- Federal Reserve. (2010). Monetary Policy and the Housing Bubble. https://www.federalreserve.gov/newsevents/speech/bernanke20100103a.htm
- Federal Reserve. Open Market Operations and Historical Federal Funds Rates. https://www.federalreserve.gov/fomc/fundsrate.htm
- Federal Reserve. (2026). Financial Stability Report, May 2026. https://www.federalreserve.gov/publications/2026-may-financial-stability-report-overview.htm
- French, K. R. Data Library. Dartmouth College. https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html
## 8. Methodology and Reproducibility

Monthly and annual benchmark returns were calculated by compounding monthly total returns. Market drawdowns were measured relative to the highest accumulated portfolio value.

Technology exposure was represented using the Business Equipment portfolio from the Kenneth French 12 Industry Portfolios dataset.

Industry market capitalization was estimated by multiplying the number of firms by their average firm size. Technology market weights were calculated by dividing Business Equipment capitalization by total industry capitalization. The weights were lagged by one month to avoid look-ahead bias.

Monthly technology contribution was calculated by multiplying the lagged technology weight by the monthly technology return. Annual contributions were calculated using accumulated broader market wealth.

To reproduce the market analysis, run the following command from the repository's root directory:

`python src/02_market.py --weights inputs/tech_weights.csv`

The script requires `data/clean/fund_month.parquet` and produces five CSV tables and four PNG charts.

The technology market weights were successfully reproduced from the original Kenneth French industry portfolio tables. The market analysis was subsequently rerun using the Data Lead's original financial dataset, confirming that the key empirical findings remained unchanged at the reported precision. All financial tables and charts have been regenerated using the group's original data. The methodology remains subject to final group review.