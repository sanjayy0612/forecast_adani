# Model mathematics

## Historical bootstrap

Given adjusted-price simple returns `r[1..T]`, each simulated session samples
one observed return uniformly with replacement. Each simulated path compounds
those sampled returns from the latest unadjusted close. Replacement allows a
historical day to appear more than once and treats daily returns as independent;
this loses time ordering and volatility clustering.

## Geometric Brownian motion

For annualized price drift `mu`, annualized volatility `sigma`, and `dt=1/252`,
the simulated log increment is `(mu - sigma^2/2)dt + sigma*sqrt(dt)*Z`. If
`m` and `s` are the sample mean and standard deviation of daily log returns,
the historical price drift estimate is `252*(m + s^2/2)`. The `s^2/2` term
converts mean log return to price drift; the simulation then subtracts its
variance correction once. The zero-drift case assumes no expected price growth.
The benchmark case uses an estimated return beta times benchmark drift. All
three are assumptions, not reliable estimates of future expected return.

## Moving-block bootstrap

The model samples a start date, then takes `L` adjacent observed returns. This
retains some local ordering and volatility clustering inside blocks. It does
not preserve dependencies across block boundaries. The configured block length
must be selected with validation results, not final test outcomes.

## Risk conventions

Terminal loss is `-return`. VaR at 95% is the 95th percentile of that loss;
Expected Shortfall is the mean loss at or beyond that quantile. Maximum
drawdown is measured within each simulated path from its running peak. These
are different quantities: a path can fall sharply and recover before the
terminal date.

## Walk-forward evaluation

At each origin, the fit window ends at the origin. The future horizon is used
only to score the forecast. By default origins advance by the horizon, which
avoids overlapping target windows. CRPS is evaluated in price units; Brier
score is for the event that terminal price exceeds the origin price. A score
from a small or historically unrepresentative sample does not prove future
calibration.
