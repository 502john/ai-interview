# GW-41: Throttled free-plan clients are never let back in

**Reporter:** API support, on behalf of a free-plan customer.

> A customer's SDK retries every second after a 429. Free plan is 1 request
> every 2 seconds sustained, so we expected it to get a request through every
> other retry. Instead it was rejected for over ten minutes straight, until
> they stopped the job and came back later. Our usual "wait for Retry-After"
> clients are fine.
>
> Separately, our SRE reviewed the idle-client cleanup last week and asked
> whether it can change who gets admitted. Nobody could say.

Reproduce:

```bash
.venv/bin/python -c "
from throttle import RateLimiter
rl = RateLimiter()
for _ in range(10):
    rl.allow('acme', 'free', 0.0)               # use up the burst at t=0
admitted = [t for t in range(1, 13) if rl.allow('acme', 'free', float(t)).allowed]
print(admitted)
"
# expected: [2, 4, 6, 8, 10, 12]
```

## Acceptance criteria

1. Tokens accrue continuously at `plan.rate` per second up to `plan.burst`, and
   no progress is lost between calls however they are spaced. The repro
   admits a request at t = 2, 4, 6, 8, 10, 12.
2. `allow` admits a request iff the bucket holds at least `cost` tokens, and a
   denied request changes nothing. `Decision.retry_after` is the exact number
   of seconds until the same request would be admitted if nothing else
   happened: waiting that long and retrying succeeds, and retrying any earlier
   fails.
3. Idle-client cleanup is a memory optimisation only. For any sequence of
   calls, every decision (including `retry_after`) must be exactly what it
   would be if the limiter never forgot a client. A client that has been idle
   long enough to be indistinguishable from a brand-new one is still freed by
   a sweep (`len(limiter)` shrinks); the sweep must keep running.
4. Unchanged: method signatures; `ValueError` for a `cost` outside
   `1..burst`; `KeyError` for an unknown plan; `allow` stays O(1) amortised
   (no scan over all clients on every call; the periodic sweep stays).

## Out of scope

- Non-monotonic or wall-clock `now` values; thread safety; sharing state
  between gateway processes; persistence.
- The HTTP layer and how `Retry-After` is rounded for the header.
- The plan table (`PLANS`) values.
