# TRN-31: Route averages drift, and riders get stuck "checked in"

**Reporter:** a teammate on the transit-ops dashboard, which uses `UndergroundSystem`

> Two things from the dashboard. Busy routes show averages that don't match
> what we get when we average the raw tap logs by hand. Quiet routes with only
> a trip or two look fine. And a rider who finishes a trip and later taps in
> again gets rejected with "already checked in". All the tests are green.

Reproduce:

```bash
.venv/bin/python -c "
from underground import UndergroundSystem
s = UndergroundSystem()
for rider, (t0, t1) in enumerate([(0, 10), (20, 30), (40, 60)]):
    s.checkIn(rider, 'Downtown', t0); s.checkOut(rider, 'Airport', t1)
print(s.getAverageTime('Downtown', 'Airport'))
s.checkIn(7, 'Downtown', 100); s.checkOut(7, 'Airport', 130)
s.checkIn(7, 'Downtown', 200)
print('rider 7 checked in again')
"
# expected:
# 13.333333333333334
# rider 7 checked in again
```

## Acceptance criteria

1. `getAverageTime` returns the exact mean (a float) of every trip recorded
   on the route, however many trips there are. For example, trips of 10, 10
   and 20 average 13.33...
2. Routes are directional: trips from A to B never change the average or the
   trip count of B to A, and the other way round.
3. `checkOut` ends the rider's trip. Afterwards the rider is not checked in
   and can check in again for a new trip. Checking out a second time without
   a new check-in raises `ValueError` and records nothing.
4. Unchanged: checking in twice without checking out raises `ValueError`;
   checking out a rider who never checked in raises `ValueError`;
   `getAverageTime` on a route with no trips raises `ValueError`;
   `tripCount`; method signatures. Every method stays O(1).

## Out of scope

- Validating timestamps (e.g. a check-out earlier than its check-in).
- Normalising station names (case, whitespace).
- Thread safety and persistence.
