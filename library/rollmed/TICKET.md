# SURV-58: Rolling median disagrees with a spreadsheet on some windows

**Reporter:** an analyst on the surveillance desk. The price-band check flags a
print as off-market when it is too far from `RollingMedian`'s median of the
last `k` prints.

> The band check flagged a few prints that looked fine to us. We exported the
> same prices to a spreadsheet and took MEDIAN over each window of 4: some
> windows match, some don't. The thinly traded
> bonds, where the same price prints over and over, seem to be the worst, but
> we haven't pinned one of those down to a small example yet. All the tests
> are green.

Reproduce:

```bash
.venv/bin/python -c "
from rollmed import sliding_median
prices = [99.5, 101.25, 100.75, 98.0, 102.5, 100.0, 97.5, 101.0, 99.0]
print(sliding_median(prices, 4))
"
# expected (spreadsheet MEDIAN over each window of 4):
# [100.125, 101.0, 100.375, 99.0, 100.5, 99.5]
```

## Acceptance criteria

1. After every `add`, `median()` is the true median of the prices currently in
   the window, for any window size `k` and any sequence of prices, whether or
   not `median()` was called after the previous prints. `sliding_median`
   therefore matches the spreadsheet, e.g. the repro above.
2. Repeated prices are ordinary prints. AC1 holds however often a price
   repeats and however the repeats are spread through the stream.
3. Unchanged: `RollingMedian(k)` raises `ValueError` unless `k` is an int
   >= 1; `median()` raises `ValueError` on an empty window and otherwise
   returns a float; `window()`, `len()`, `sliding_median`'s output length;
   method signatures. `add` stays O(log n) amortised: no sorting, scanning or
   rebuilding the window on a print or on a `median()` call.

## Out of scope

- The band check itself (threshold, which prints get flagged). It is not in
  this repo.
- Memory used by the heaps.
- NaN or missing prices; thread safety; persistence.
