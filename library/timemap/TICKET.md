# TM-9: `TimeMap.get` returns stale or phantom values

**Reporter:** a teammate using `TimeMap` for config snapshots

> Running the README example, `get("foo", 4)` returns `"bar"` instead of
> `"bar2"`. In our snapshot job we also saw a config value show up for a time
> *before* it was ever written. All the tests are green, so I'm not sure
> what's going on.

Reproduce:

```bash
.venv/bin/python -c "
from timemap import TimeMap
tm = TimeMap(); tm.set('foo','bar',1); tm.set('foo','bar2',4)
print(repr(tm.get('foo',0)), repr(tm.get('foo',1)), repr(tm.get('foo',4)), repr(tm.get('foo',5)))
"
# expected: '' 'bar' 'bar2' 'bar2'
```

## Acceptance criteria

1. `get(key, t)` where `t` equals a write's timestamp returns **that** write's value.
2. `get(key, t)` where `t` is after the last write returns the last value.
3. `get(key, t)` where `t` is before the first write for that key returns `""`.
4. Unchanged: lookups between two writes, unknown keys, `latest`, `history`,
   `len`. `get` stays O(log n) per call.

## Out of scope

- Public API / method signatures.
- Out-of-order or duplicate timestamps in `set` (the contract says callers
  never do this).
