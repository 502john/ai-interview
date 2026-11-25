# CACHE-12: `LRUCache` drops keys it shouldn't and misses keys it has

**Reporter:** a teammate using `LRUCache` to hold per-client rate-limit counters

> Two things we've seen in the counter service. First, when the cache is full
> and we bump a counter that's *already cached*, some other client's counter
> disappears. Second, a client whose counter is at 0 always reads back as a
> miss (`-1`), even right after we `put` it. All the tests are green.

Reproduce:

```bash
.venv/bin/python -c "
from lrucache import LRUCache
c = LRUCache(2); c.put('a', 1); c.put('b', 2); c.put('b', 20)
print(c.get('a'), c.get('b'))
z = LRUCache(2); z.put('hits', 0)
print(z.get('hits'))
"
# expected:
# 1 20
# 0
```

## Acceptance criteria

1. `put` on a key that is already in the cache replaces its value, never
   evicts any key, and counts as a use of that key.
2. `get` on a key that is in the cache returns its stored value, including
   `0`, and counts as a use of that key.
3. Inserting a new key into a full cache evicts exactly one key: the least
   recently used one.
4. Unchanged: misses return `-1`; `peek` does not count as a use; `keys()`
   order; `len`; `capacity < 1` raises. `get` and `put` stay O(1).

## Out of scope

- Public API / method signatures.
- Thread safety.
- Negative values (the contract says values are `>= 0`).
