# Current limitations

- No real market history has been retrieved yet. The yfinance call failed DNS resolution for `guce.yahoo.com` in this environment. Synthetic fixtures are used only in tests.
- OpenBB V4 would route historical equity prices to the yfinance provider. OpenBB V5 removed the shared equity router and yfinance extension. Neither is an independent workaround for a Yahoo outage.
- No real forecast, walk-forward score, or buy/avoid conclusion can be calculated until validated source data is available.
- Historical bootstrap assumes independent identically distributed daily returns. GBM assumes continuous lognormal price dynamics and constant drift/volatility. Block bootstrap preserves local sequences only.
- Default modeling is not a complete strategy backtest. There is no trade execution model, slippage estimate, or calibrated Indian transaction/tax schedule yet.
- yfinance fields and adjusted-price methodology are vendor-controlled. Preserve the provider response and manifest and verify corporate actions against exchange/company sources before consequential use.
- Company fundamentals, valuation, governance, and point-in-time disclosures are not yet implemented.
