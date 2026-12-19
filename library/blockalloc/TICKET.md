# ALC-212: Partial fills allocate shares we never bought

**Reporter:** Middle office, trade support.

> This morning's PENSION / GROWTH / INCOME block only got 3 shares done
> before the PM cancelled it. The allocation screen booked 4 shares across
> the three accounts, so the custodian rejected the bookings and we had to
> fix them by hand. Bigger fills look right as far as we can tell.
>
> Separately, the INCOME PM says they "never win the odd share" against
> GROWTH when the two orders are the same size, even on days their order
> went in first. Compliance wants to know if that's bad luck or a bug.

Reproduce (orders in `orders.csv`):

```bash
python allocator.py orders.csv 3
# TOTAL should be 3
```

## Acceptance criteria

1. For any valid input, the allocated shares add up to exactly `filled`.
2. Each account gets its pro-rata share rounded down, plus at most one of the
   leftover shares (see README, "Allocation policy").
3. Leftover shares go to the largest remainders first. Ties go to the
   account whose order arrived first (lowest `seq`).
4. Unchanged: function signatures; every account appears in the result, in
   the same order as `orders`; `ValueError` for an empty order list, a
   non-positive or duplicate order, or `filled` outside `0..total`;
   `allocate_block` books every account at the block's average price.

## Out of scope

- Minimum lot sizes, odd-lot rules, and accounts that opt out of partial fills.
- Allocating each fill separately (the whole block's filled quantity is
  allocated at once).
- The CSV format and the command-line output.
