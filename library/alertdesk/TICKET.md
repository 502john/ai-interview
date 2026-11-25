# ALR-23: Users receive alerts they never set; Bob's MSFT alert never fired

**Reported by:** support desk, after the 2024-05-01 evening run

Two complaints from the same run:

- **Carol** only has one alert (NVDA above 1000, which didn't trigger), but she
  was sent "AAPL above 200", "TSLA below 150" and "AAPL below 180". Alice and
  Bob also got alerts that aren't theirs.
- **Bob** has an alert "MSFT above 420". MSFT traded at 421.30 at 13:33:05Z,
  but he never got a notification for it.

Reproduce with the sample data:

```sh
.venv/bin/python -m alertdesk.cli data/alerts.json data/ticks.csv
.venv/bin/python -m alertdesk.cli data/alerts.json data/ticks.csv --owner carol
```

## Acceptance criteria

1. Each user is notified only for alerts in their own watchlist.
2. Every alert that is hit fires exactly once, for its owner (README rules 1-2),
   including alerts loaded from the nightly export.
3. Symbols are matched case-insensitively and ignore surrounding spaces,
   no matter how the alert was created (web form or nightly export).
4. Output format of the CLI does not change.
5. Add tests that would have caught both problems.

## Out of scope

- Changing the nightly export format or editing the data files to make the problem go away.
- Delivery (email/push), persistence, performance.
