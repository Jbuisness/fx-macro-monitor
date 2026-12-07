# fx-macro-monitor

A G10 FX dashboard built on ECB reference rates. Shows spot and 1-week / 1-month moves for the major dollar pairs, and can export a standalone HTML dashboard or CSV.

Uses the free [Frankfurter](https://frankfurter.dev) API (European Central Bank data). No key, no dependencies, just Python 3.8+.

## Usage

```bash
# Print the table
python3 fx_monitor.py

# Export a CSV and a standalone HTML dashboard
python3 fx_monitor.py --csv fx.csv --html dashboard.html
```

## Example output

```
ECB reference rates as of 2026-12-07 (per 1 USD)
Pair            Spot     1w %     1m %
--------------------------------------
USD/EUR       0.9204   +0.27%   +2.76%
USD/JPY     160.4300   +0.49%   +1.33%
USD/CHF       0.8522   +1.43%   +4.07%
```

## How it works

- Pulls the latest fix plus the fixes from 7 and 30 days ago, all against a USD base.
- Percent moves are simple spot changes, so +2.76% on USD/EUR means the dollar bought 2.76% more euros than a month ago (USD strength).
- The HTML export is a single self-contained file you can drop anywhere.

## Ideas for extensions

- Add rate differentials from central bank policy rates for a carry-trade screen
- Flag pairs trading more than 2 standard deviations from their 1-year mean
