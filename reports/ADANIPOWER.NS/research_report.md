# Quantitative research report: ADANIPOWER.NS

## Data and historical observations

- Provider: Yahoo Finance via yfinance; observations: 1236.
- Completed-session period: 2021-12-10 to 2026-12-09; source retrieval: 2026-12-10T05:39:52.022488+00:00 UTC.
- Latest unadjusted observation: ₹191.45 on 2026-12-10 at 11:09 IST (intraday; verify with broker before trading).
- Adjusted-price annualized historical return: 56.4%; annualized volatility: 48.8%.
- Historical maximum drawdown: -67.8%.
- Data quality flags: 0 large returns; 13 volume spikes; 1 action dates.
- Incomplete session rows excluded from estimation and walk-forward scoring: 1.
- Log-return skewness 0.721; excess kurtosis 5.710; lag-1 autocorrelation 0.109.
- D’Agostino-Pearson normality test statistic 245.562, p=4.75e-54; this tests distribution shape, not predictability.
- Relative performance, correlation, and beta outputs are in `relative_performance.csv`; association is not causation.
- Five-year total return on common dates: ADANIPOWER 798.3%; Nifty 50 48.1%.
- Nifty 50 daily-return correlation: 0.368; beta: 1.295.
- Peer and Nifty Energy comparisons are in `relative_performance.csv`; common-date returns are descriptive, not causal.
- Historical observations are descriptive and do not establish future returns or undervaluation.

## Simulation estimates

Probabilities below are conditional on each model and its assumptions; they are not guaranteed real-world probabilities.

| horizon_trading_days | model | mean_terminal_price | median_terminal_price | expected_return | prob_positive | prob_loss_gt_10pct | price_percentiles | var_95_terminal_return_loss | es_95_terminal_return_loss | prob_path_drawdown_gt_10pct | two_share_median_pnl_after_fixed_cost_inr |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 30 | historical_bootstrap | 205.2 | 201.4 | 0.07166 | 0.623 | 0.1617 | {'5': 156.11884157774753, '25': 180.86737453742526, '50': 201.38342874594787, '75': 224.63654477100206, '95': 268.72865216141315} | 0.1845 | 0.2343 | 0.6255 | 19.87 |
| 30 | gbm_historical_drift | 204.7 | 201.8 | 0.06918 | 0.622 | 0.1664 | {'5': 154.11746356278576, '25': 180.3306164082091, '50': 201.82453125210407, '75': 225.6565283499653, '95': 266.3366997294823} | 0.195 | 0.2453 | 0.7071 | 20.75 |
| 30 | gbm_zero_drift | 191.4 | 188.7 | -8.91e-05 | 0.4634 | 0.294 | {'5': 144.13247313300096, '25': 168.6473234353811, '50': 188.74868659140418, '75': 211.03665190050017, '95': 249.08122889300597} | 0.2472 | 0.2942 | 0.8047 | -5.403 |
| 30 | gbm_benchmark_drift | 194.1 | 191.4 | 0.01397 | 0.4991 | 0.2655 | {'5': 146.14180755062173, '25': 171.00927829350695, '50': 191.40088210774425, '75': 214.01168496087848, '95': 252.6095154210688} | 0.2367 | 0.2843 | 0.7884 | -0.09823 |
| 30 | block_bootstrap_5d | 205.4 | 200.1 | 0.07275 | 0.6088 | 0.1688 | {'5': 154.35929050797773, '25': 180.10311630764988, '50': 200.13498173056627, '75': 224.74110431256645, '95': 274.9367324708639} | 0.1937 | 0.2457 | 0.6134 | 17.37 |
| 30 | block_bootstrap_10d | 205.6 | 199.8 | 0.07409 | 0.6054 | 0.149 | {'5': 155.24297685723045, '25': 180.9880096357821, '50': 199.80449913986848, '75': 223.59738132229842, '95': 275.83618739279103} | 0.1891 | 0.2719 | 0.6031 | 16.71 |
| 30 | block_bootstrap_20d | 206.3 | 200.1 | 0.07776 | 0.6075 | 0.142 | {'5': 157.68782815575273, '25': 181.11188579002697, '50': 200.13666958496214, '75': 223.9969079220741, '95': 275.23023664749974} | 0.1763 | 0.2848 | 0.6112 | 17.37 |
| 60 | historical_bootstrap | 219.3 | 212.3 | 0.1456 | 0.6675 | 0.1812 | {'5': 146.47314301941447, '25': 181.57948730396254, '50': 212.27021284877918, '75': 249.3930731463732, '95': 316.01401024933284} | 0.2349 | 0.2964 | 0.8807 | 41.64 |
| 60 | gbm_historical_drift | 218.3 | 212.8 | 0.1403 | 0.6682 | 0.1853 | {'5': 145.64906474390148, '25': 181.13646699509238, '50': 212.7701066917519, '75': 248.32415991796594, '95': 311.1582749752768} | 0.2392 | 0.3057 | 0.9297 | 42.64 |
| 60 | gbm_zero_drift | 190.9 | 186.1 | -0.002658 | 0.4507 | 0.3742 | {'5': 127.38775143848574, '25': 158.42578374663037, '50': 186.0932338456631, '75': 217.18956050574408, '95': 272.1456060172761} | 0.3346 | 0.3927 | 0.9711 | -10.71 |
| 60 | gbm_benchmark_drift | 196.3 | 191.4 | 0.02559 | 0.499 | 0.3329 | {'5': 130.9727999274021, '25': 162.89869216782284, '50': 191.3597450261732, '75': 223.3500653458736, '95': 279.89044795905676} | 0.3159 | 0.3757 | 0.9642 | -0.1805 |
| 60 | block_bootstrap_5d | 220.8 | 212.5 | 0.1535 | 0.6669 | 0.1837 | {'5': 144.93145431897042, '25': 181.6221450548774, '50': 212.53953481699233, '75': 251.10864540620042, '95': 326.6433760955421} | 0.243 | 0.3113 | 0.8853 | 42.18 |
| 60 | block_bootstrap_10d | 220.8 | 211.5 | 0.1533 | 0.6624 | 0.1862 | {'5': 144.10411793140108, '25': 180.70634240375978, '50': 211.53726449295772, '75': 248.76683162178455, '95': 330.0573314485828} | 0.2473 | 0.331 | 0.8809 | 40.17 |
| 60 | block_bootstrap_20d | 223.1 | 211.5 | 0.1655 | 0.6711 | 0.1757 | {'5': 141.41057719405268, '25': 182.26515943790454, '50': 211.4620928025831, '75': 249.7321607155837, '95': 346.1745812058143} | 0.2614 | 0.3734 | 0.8871 | 40.02 |
| 90 | historical_bootstrap | 234.4 | 223.3 | 0.2245 | 0.7145 | 0.1761 | {'5': 141.73480122057327, '25': 185.70463556717993, '50': 223.3489295294466, '75': 271.9706638110687, '95': 362.2661978848038} | 0.2597 | 0.3384 | 0.9628 | 63.8 |
| 90 | gbm_historical_drift | 233.5 | 224 | 0.2198 | 0.714 | 0.1777 | {'5': 140.64329072392877, '25': 185.47358774465548, '50': 223.95027283870655, '75': 271.21137408463187, '95': 358.8406814755131} | 0.2654 | 0.346 | 0.981 | 65 |
| 90 | gbm_zero_drift | 191 | 183.2 | -0.00229 | 0.4392 | 0.416 | {'5': 115.04002745407281, '25': 151.709239141973, '50': 183.18147565448416, '75': 221.8389783114235, '95': 293.5158985266671} | 0.3991 | 0.465 | 0.9946 | -16.54 |
| 90 | gbm_benchmark_drift | 199.2 | 191 | 0.0404 | 0.4956 | 0.3564 | {'5': 119.9352939924712, '25': 158.1825775673673, '50': 191.01227477742907, '75': 231.34025278677143, '95': 306.1217225796758} | 0.3735 | 0.4423 | 0.9934 | -0.8754 |
| 90 | block_bootstrap_5d | 236.7 | 223.6 | 0.2362 | 0.6991 | 0.1822 | {'5': 139.85984280990724, '25': 183.18570667000978, '50': 223.55496851029633, '75': 275.36635760549655, '95': 379.5329776740052} | 0.2695 | 0.3481 | 0.9639 | 64.21 |
| 90 | block_bootstrap_10d | 237.8 | 224.1 | 0.2421 | 0.7055 | 0.1854 | {'5': 137.45640027747402, '25': 184.0446758739757, '50': 224.12491851877664, '75': 275.63754696825475, '95': 383.7565099278423} | 0.282 | 0.3669 | 0.9634 | 65.35 |
| 90 | block_bootstrap_20d | 240 | 223.8 | 0.2536 | 0.7044 | 0.1825 | {'5': 134.00376880573504, '25': 183.8769805491389, '50': 223.80162380342807, '75': 277.29190033743276, '95': 396.1353972344088} | 0.3001 | 0.4065 | 0.97 | 64.7 |

Simulation-count stability checks (1,000 / 10,000 / 50,000 paths) are in `simulation_count_sensitivity.csv`.

## Walk-forward forecast evaluation

Walk-forward forecasts scored: 1344. Forecast origins use only data available at the origin; default windows do not overlap within each horizon.

| window | horizon | model | forecasts | mae | rmse | directional_accuracy | prediction_interval_90_coverage | prediction_interval_90_width | brier_score | crps |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 126 | 30 | block_bootstrap_10d | 36 | 16 | 21.94 | 0.5556 | 0.75 | 60.76 | 0.2791 | 12.08 |
| 126 | 30 | block_bootstrap_20d | 36 | 15.49 | 21.67 | 0.5556 | 0.6944 | 58.02 | 0.286 | 12.09 |
| 126 | 30 | block_bootstrap_5d | 36 | 16.66 | 22.23 | 0.5278 | 0.8056 | 62.9 | 0.2782 | 12.03 |
| 126 | 30 | gbm_benchmark_drift | 36 | 12.9 | 19.59 | 0.4444 | 0.8889 | 58.32 | 0.2541 | 10.15 |
| 126 | 30 | gbm_historical | 36 | 17.05 | 23 | 0.5278 | 0.7778 | 62.63 | 0.2845 | 12.39 |
| 126 | 30 | gbm_zero | 36 | 12.72 | 19.28 | 0.5278 | 0.8611 | 57.38 | 0.2506 | 9.987 |
| 126 | 30 | historical_bootstrap | 36 | 17.7 | 23.32 | 0.4722 | 0.7778 | 62.65 | 0.2896 | 12.55 |
| 126 | 30 | no_change | 36 | 12.67 | 18.89 | 0.4444 | 0 | 0 | 0.5556 | 12.67 |
| 126 | 60 | block_bootstrap_10d | 18 | 32.52 | 41.35 | 0.4444 | 0.6667 | 100.4 | 0.3971 | 24.24 |
| 126 | 60 | block_bootstrap_20d | 18 | 31.45 | 40.03 | 0.4444 | 0.5 | 95.43 | 0.401 | 23.36 |
| 126 | 60 | block_bootstrap_5d | 18 | 32.53 | 40.93 | 0.3889 | 0.6667 | 100.7 | 0.3926 | 23.96 |
| 126 | 60 | gbm_benchmark_drift | 18 | 22.49 | 29.24 | 0.5556 | 0.7222 | 83.72 | 0.2646 | 16.63 |
| 126 | 60 | gbm_historical | 18 | 31.55 | 40.33 | 0.4444 | 0.7778 | 97.96 | 0.3846 | 23.2 |
| 126 | 60 | gbm_zero | 18 | 21.94 | 29.3 | 0.4444 | 0.7778 | 80.97 | 0.2515 | 16.48 |
| 126 | 60 | historical_bootstrap | 18 | 32.74 | 41.45 | 0.3889 | 0.7778 | 97.61 | 0.4031 | 23.8 |
| 126 | 60 | no_change | 18 | 22.29 | 28.83 | 0.4444 | 0 | 0 | 0.5556 | 22.29 |
| 126 | 90 | block_bootstrap_10d | 12 | 51.4 | 60.44 | 0.4167 | 0.4167 | 124.9 | 0.4318 | 37.37 |
| 126 | 90 | block_bootstrap_20d | 12 | 52.53 | 62.79 | 0.5 | 0.3333 | 125.1 | 0.4438 | 39.14 |
| 126 | 90 | block_bootstrap_5d | 12 | 51.66 | 59.94 | 0.3333 | 0.5833 | 124.9 | 0.4159 | 36.23 |
| 126 | 90 | gbm_benchmark_drift | 12 | 33.36 | 39.69 | 0.4167 | 0.6667 | 105.3 | 0.2621 | 22.85 |
| 126 | 90 | gbm_historical | 12 | 52.9 | 62.36 | 0.3333 | 0.6667 | 130.4 | 0.4205 | 37.52 |
| 126 | 90 | gbm_zero | 12 | 33.63 | 40.6 | 0.3333 | 0.6667 | 99.76 | 0.2781 | 23.02 |
| 126 | 90 | historical_bootstrap | 12 | 52.43 | 60.73 | 0.3333 | 0.5833 | 129.6 | 0.4277 | 36.94 |
| 126 | 90 | no_change | 12 | 32.67 | 38.82 | 0.3333 | 0 | 0 | 0.6667 | 32.67 |
| 252 | 30 | block_bootstrap_10d | 32 | 15.17 | 20.33 | 0.3438 | 0.875 | 64.86 | 0.3083 | 11.23 |
| 252 | 30 | block_bootstrap_20d | 32 | 15.03 | 20.15 | 0.3438 | 0.8438 | 63.32 | 0.3125 | 11.22 |
| 252 | 30 | block_bootstrap_5d | 32 | 15.57 | 20.71 | 0.375 | 0.875 | 66.85 | 0.3136 | 11.33 |
| 252 | 30 | gbm_benchmark_drift | 32 | 11.93 | 18.23 | 0.4688 | 0.875 | 63.99 | 0.2609 | 9.697 |
| 252 | 30 | gbm_historical | 32 | 15.22 | 20.43 | 0.375 | 0.8438 | 67.21 | 0.3059 | 11.31 |
| 252 | 30 | gbm_zero | 32 | 11.54 | 18.11 | 0.5312 | 0.875 | 62.8 | 0.2549 | 9.576 |
| 252 | 30 | historical_bootstrap | 32 | 15.52 | 20.65 | 0.375 | 0.875 | 67.27 | 0.3078 | 11.36 |
| 252 | 30 | no_change | 32 | 11.41 | 18.18 | 0.4375 | 0 | 0 | 0.5625 | 11.41 |
| 252 | 60 | block_bootstrap_10d | 16 | 29.94 | 34.36 | 0.25 | 0.6875 | 101.2 | 0.4002 | 21.01 |
| 252 | 60 | block_bootstrap_20d | 16 | 30.34 | 34.93 | 0.25 | 0.625 | 96.51 | 0.4204 | 21.34 |
| 252 | 60 | block_bootstrap_5d | 16 | 30.24 | 35.17 | 0.1875 | 0.6875 | 101.8 | 0.3992 | 20.94 |
| 252 | 60 | gbm_benchmark_drift | 16 | 20.47 | 26.63 | 0.5625 | 0.875 | 94.37 | 0.2518 | 15.43 |
| 252 | 60 | gbm_historical | 16 | 29.87 | 35 | 0.1875 | 0.875 | 105 | 0.3746 | 20.34 |
| 252 | 60 | gbm_zero | 16 | 19.91 | 27.22 | 0.5625 | 0.875 | 90.46 | 0.2462 | 15.46 |
| 252 | 60 | historical_bootstrap | 16 | 30.24 | 35.5 | 0.1875 | 0.875 | 105.3 | 0.3928 | 20.6 |
| 252 | 60 | no_change | 16 | 20.25 | 26.83 | 0.5 | 0 | 0 | 0.5 | 20.25 |
| 252 | 90 | block_bootstrap_10d | 10 | 38.82 | 44.7 | 0.3 | 0.6 | 122.7 | 0.3825 | 27.6 |
| 252 | 90 | block_bootstrap_20d | 10 | 39.36 | 44.88 | 0.3 | 0.6 | 114.6 | 0.401 | 28.62 |
| 252 | 90 | block_bootstrap_5d | 10 | 37.82 | 43.08 | 0.3 | 0.7 | 129.3 | 0.3764 | 26.58 |
| 252 | 90 | gbm_benchmark_drift | 10 | 30.54 | 34.29 | 0.6 | 1 | 106.7 | 0.2767 | 19.98 |
| 252 | 90 | gbm_historical | 10 | 38.03 | 42.9 | 0.3 | 0.7 | 120.8 | 0.3647 | 26.05 |
| 252 | 90 | gbm_zero | 10 | 28.7 | 32.75 | 0.3 | 1 | 100 | 0.264 | 18.99 |
| 252 | 90 | historical_bootstrap | 10 | 38.71 | 43.42 | 0.3 | 0.8 | 121.8 | 0.371 | 26.03 |
| 252 | 90 | no_change | 10 | 28.07 | 31.52 | 0.3 | 0 | 0 | 0.7 | 28.07 |
| 504 | 30 | block_bootstrap_10d | 24 | 16.45 | 21.64 | 0.5 | 0.875 | 78.13 | 0.2537 | 11.94 |
| 504 | 30 | block_bootstrap_20d | 24 | 16.38 | 21.61 | 0.5 | 0.875 | 79.6 | 0.2541 | 12.03 |
| 504 | 30 | block_bootstrap_5d | 24 | 16.36 | 21.72 | 0.5 | 0.9167 | 81.74 | 0.2538 | 11.88 |
| 504 | 30 | gbm_benchmark_drift | 24 | 16.21 | 21.22 | 0.4167 | 0.9167 | 76.55 | 0.2637 | 11.49 |
| 504 | 30 | gbm_historical | 24 | 16.39 | 21.31 | 0.5 | 0.9167 | 79.49 | 0.2589 | 11.68 |
| 504 | 30 | gbm_zero | 24 | 15.71 | 21.35 | 0.5417 | 0.9167 | 75.07 | 0.2601 | 11.41 |
| 504 | 30 | historical_bootstrap | 24 | 16.24 | 21.6 | 0.5 | 0.9167 | 80.09 | 0.2572 | 11.81 |
| 504 | 30 | no_change | 24 | 15.52 | 21.06 | 0.5 | 0 | 0 | 0.5 | 15.52 |
| 504 | 60 | block_bootstrap_10d | 12 | 25.71 | 34.54 | 0.5 | 0.9167 | 119 | 0.2463 | 18.61 |
| 504 | 60 | block_bootstrap_20d | 12 | 26.46 | 35.19 | 0.5 | 0.9167 | 119.7 | 0.2558 | 19.08 |
| 504 | 60 | block_bootstrap_5d | 12 | 24.47 | 34.52 | 0.5 | 0.9167 | 124 | 0.2321 | 18.21 |
| 504 | 60 | gbm_benchmark_drift | 12 | 22.39 | 33.31 | 0.5833 | 0.9167 | 107.7 | 0.2503 | 17.27 |
| 504 | 60 | gbm_historical | 12 | 25.15 | 34.33 | 0.5 | 0.9167 | 116.3 | 0.2381 | 18.02 |
| 504 | 60 | gbm_zero | 12 | 21.98 | 34.15 | 0.5 | 0.9167 | 103.4 | 0.2552 | 17.45 |
| 504 | 60 | historical_bootstrap | 12 | 25.23 | 34.14 | 0.5 | 0.9167 | 118 | 0.2466 | 18.38 |
| 504 | 60 | no_change | 12 | 22.03 | 33.63 | 0.5 | 0 | 0 | 0.5 | 22.03 |
| 504 | 90 | block_bootstrap_10d | 8 | 34.15 | 41.04 | 0.625 | 0.875 | 157.1 | 0.2463 | 24.58 |
| 504 | 90 | block_bootstrap_20d | 8 | 33.4 | 40.31 | 0.625 | 0.875 | 148 | 0.2311 | 24.87 |
| 504 | 90 | block_bootstrap_5d | 8 | 33.39 | 40.22 | 0.625 | 1 | 162.1 | 0.2315 | 24.31 |
| 504 | 90 | gbm_benchmark_drift | 8 | 30.9 | 38.53 | 0.75 | 0.875 | 133.2 | 0.2437 | 22.22 |
| 504 | 90 | gbm_historical | 8 | 33.78 | 39.81 | 0.625 | 1 | 148.4 | 0.2218 | 23.26 |
| 504 | 90 | gbm_zero | 8 | 31.73 | 39.9 | 0.375 | 0.75 | 125.3 | 0.2688 | 22.96 |
| 504 | 90 | historical_bootstrap | 8 | 33.31 | 40.19 | 0.625 | 1 | 152.2 | 0.223 | 23.2 |
| 504 | 90 | no_change | 8 | 31.45 | 38.46 | 0.375 | 0 | 0 | 0.625 | 31.45 |

## Decision status

The quantitative evidence does not justify a confident buy recommendation. Historical upside is strong, but the model has high drawdown risk, probabilities change materially with drift assumptions, and walk-forward samples are too small to establish reliable calibration. For a two-share learning position (about ₹383 at this observed price), a buyer who can accept a near-total loss may view the rupee exposure as small; the analysis supports waiting rather than buying on the simulation alone. This is a conditional research view, not a guarantee.

## Evidence supporting and opposing the purchase

**Supports:** strong five-year price appreciation versus the Nifty 50; H1 FY27 PLF and continuing EBITDA improved; two shares are a small cash exposure at the observed quote.
**Opposes / unresolved:** historical maximum drawdown was 67.8% and annualized volatility 48.8%; returns strongly reject a normal distribution; 90-session scenario downside varies from roughly ₹100 to ₹153 on two shares at the 5th percentile; small walk-forward samples cannot select a reliable model; debt rose and earnings include material prior-period revenue recognition. Peer-relative valuation, governance review, taxes/fees, and a strategy backtest are incomplete.

## Cost assumptions

Configured fixed cost: ₹0.00 per share per side. This currently excludes broker charges, STT, exchange charges, GST, stamp duty, and sell-side DP charges; reported monetary outcomes must therefore be treated as gross/incomplete.

## Current fundamental evidence (exchange filing)

The company’s unaudited consolidated H1 FY27 filing (approved 23 Oct 2026) reports 18,150 MW operating capacity and 74.1% PLF versus 64.8% in H1 FY26. It reports total debt of ₹61,860 crore and net debt of ₹45,846 crore at 30 Sep 2026, up from ₹53,556 crore and ₹45,022 crore at 31 Mar 2026. H1 FY27 continuing EBITDA rose 20.1%, but fuel costs also rose 36%; H1 includes ₹3,809 crore of prior-period revenue recognition, so reported growth is not all recurring. Q2 power sales under PPAs rose 29.7% and tariff realization was ₹6.4/kWh; merchant/short-term realization rose 33.1% to ₹7.2/kWh while supplied volumes fell 43% as open capacity shifted to medium-term contracts.
Using FY26 EPS ₹6.62, subtracting H1 FY26 EPS ₹3.26, and adding H1 FY27 EPS ₹6.08 gives a simple trailing EPS estimate of ₹9.44. At the observed ₹191.45 price, that implies about 20.3x trailing earnings. This is a rough calculation from unaudited interim EPS and a partial intraday price, and EPS may reflect one-time items; it is not a full valuation. Peer multiples and historical valuation ranges remain incomplete.
Source: [NSE-filed Q2 FY27 results and investor presentation](https://archives.nseindia.com/corporate/ADANIPOWER_23102026143517_APLoutcomeBM23102026final.pdf). These are company disclosures; coal-price exposure, PPA recovery, tariff regulation, expansion execution, and governance risks need further diligence.
